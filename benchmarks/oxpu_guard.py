"""Read-only preflight and bounded DMA control for an approved private adapter."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import time
import xml.etree.ElementTree as ET


def validate_deadline(ms):
    if type(ms) is not int or not 1 <= ms <= 60000:
        raise ValueError("timeout must be 1..60000 ms")


def validate_capacity(limit, *sizes):
    if type(limit) is not int or limit <= 0 or not sizes:
        raise ValueError("invalid DMA capacity")
    if any(type(x) is not int or not 0 < x <= limit for x in sizes):
        raise ValueError("DMA capacity exceeded")


def unique_fields(pairs):
    obj = {}
    for name, value in pairs:
        if name in obj:
            raise ValueError("duplicate profile key")
        obj[name] = value
    return obj


def profile(path):
    if not path or not Path(path).is_file():
        raise FileNotFoundError
    obj = json.loads(Path(path).read_text("utf-8-sig"), object_pairs_hook=unique_fields)
    required = {"version", "device", "map_bytes", "offsets", "hwh_sha256",
                "max_transfer_bytes", "s2mm_int32_matrix_protocol",
                "loopback_xor_mask_a_byte", "loopback_xor_mask_b_byte"}
    if not isinstance(obj, dict) or set(obj) != required:
        raise ValueError("profile key set")
    if type(obj["version"]) is not int or obj["version"] != 1:
        raise ValueError("profile version")
    if not isinstance(obj["device"], str) or not re.fullmatch(r"[\w-][\w.-]{0,127}", obj["device"]):
        raise ValueError("device name")
    if not isinstance(obj["hwh_sha256"], str) or not re.fullmatch("[0-9a-f]{64}", obj["hwh_sha256"]):
        raise ValueError("metadata digest")
    if obj["s2mm_int32_matrix_protocol"] != "UNSUPPORTED":
        raise ValueError("v2.5 has no INT32 port")
    masks = [obj[f"loopback_xor_mask_{k}_byte"] for k in "ab"]
    if not any(masks) or any(type(v) is not int or not 0 <= v <= 255 for v in masks):
        raise ValueError("loopback masks")
    size, offsets = obj["map_bytes"], obj["offsets"]
    if type(size) is not int or size < 4 or size % 4 or size > 2**32:
        raise ValueError("map size")
    if not isinstance(offsets, dict) or not offsets or any(not k for k in offsets):
        raise ValueError("offsets")
    if any(type(v) is not int or v % 4 or not 0 <= v <= size-4 for v in offsets.values()):
        raise ValueError("offset alignment or range")
    if len(set(offsets.values())) != len(offsets):
        raise ValueError("duplicate offsets")
    validate_capacity(obj["max_transfer_bytes"], 2304)
    return obj


def metadata_limit(data):
    root = ET.fromstring(data)
    widths = {int(el.get("VALUE")) for el in root.iter()
              if el.get("NAME", "").upper() == "C_SG_LENGTH_WIDTH"}
    if len(widths) != 1 or not 1 <= min(widths) <= 32:
        raise ValueError("ambiguous DMA width")
    return (1 << widths.pop()) - 1


@dataclass(frozen=True)
class Evidence:
    """Trusted, independently acquired board evidence. Never read from profile JSON."""
    approved_profile_hash: str
    approved_hwh_hash: str
    active_bit_hash: str
    device: str
    map_bytes: int
    capacity: int


def profile_hash(cfg):
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def preflight(cfg_path, bit_check, hwh_path, expected_bit_hash, *, evidence=None, present=None):
    # The adapter must match the open device to its sysfs name, map and loaded design.
    try:
        cfg = profile(cfg_path)
    except FileNotFoundError:
        return {"status": "FAIL_CONFIG_MISSING"}
    except (OSError, ValueError, TypeError, RecursionError) as err:
        detail = str(err) if type(err) is ValueError else "unreadable profile"
        return {"status": "FAIL_CONFIG_INVALID", "reason": detail}
    att = bit_check()
    if att["status"] != "FILE_MATCH_ONLY":
        return {"status": att["status"]}
    try:
        data = Path(hwh_path).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        limit = metadata_limit(data)
        if digest != cfg["hwh_sha256"] or cfg["max_transfer_bytes"] > limit:
            raise ValueError
    except (OSError, ValueError, TypeError, ET.ParseError):
        return {"status": "FAIL_METADATA_MISMATCH"}
    if present is None:
        present = Path("/sys/class/fpga_manager/fpga0/state").is_file()
    if not present:
        return {"status": "NO_HARDWARE"}
    if evidence is None:
        return {"status": "BLOCKED_ACTIVE_DESIGN_UNVERIFIED"}
    if (evidence.approved_profile_hash != profile_hash(cfg) or
            evidence.approved_hwh_hash != digest or evidence.active_bit_hash != expected_bit_hash):
        return {"status": "FAIL_ACTIVE_DESIGN_MISMATCH"}
    if (evidence.device != cfg["device"] or type(evidence.map_bytes) is not int or
            evidence.map_bytes != cfg["map_bytes"] or type(evidence.capacity) is not int or
            evidence.capacity < cfg["max_transfer_bytes"]):
        return {"status": "FAIL_DEVICE_MISMATCH"}
    return {"status": "PREFLIGHT_MATCH_ONLY", "capacity": cfg["max_transfer_bytes"],
            "masks": tuple(cfg[f"loopback_xor_mask_{k}_byte"] for k in "ab")}


def poll(check, deadline):
    while time.monotonic() < deadline:
        if check():
            return time.monotonic() < deadline
        time.sleep(0.0001)
    return False


class GuardedDMA:
    """Internal adapter. All driver operations must be nonblocking, including reset.

    Driver owns pinned allocations until both channels stop. Keep quarantined
    buffers alive for the lifetime of a failed session.
    """
    physical = True
    _pinned = []

    def __init__(self, driver, capacity):
        self.driver = driver
        self.capacity = capacity
        self.quarantined = bool(getattr(driver, "quarantined", False))

    def dma_transfer(self, tx_bytes, rx_len, timeout_ms):
        validate_deadline(timeout_ms)
        validate_capacity(self.capacity, len(tx_bytes), rx_len)
        if self.quarantined or getattr(self.driver, "quarantined", False):
            return {"dma_ok": False, "recovered": False}
        d = self.driver
        buffers = []
        active = False
        outcome = {"dma_ok": False}
        deadline = time.monotonic() + timeout_ms / 1000
        try:
            buffers.append(d.allocate(len(tx_bytes)))
            buffers.append(d.allocate(rx_len))
            tx, rx = buffers
            d.prepare(tx, rx, tx_bytes)
            if time.monotonic() >= deadline:
                raise TimeoutError
            active = True
            d.start_rx(rx)
            if time.monotonic() >= deadline:
                raise TimeoutError
            d.start_tx(tx)
            if not poll(d.both_completed_without_error, deadline):
                raise TimeoutError
            active = False
            sent, received = d.actual_counts()
            if (type(sent) is not int or type(received) is not int or
                    (sent, received) != (len(tx_bytes), rx_len)):
                outcome["error"] = "FAIL_DMA_BYTE_COUNT"
            else:
                data = d.read_rx(rx)
                if not isinstance(data, bytes) or len(data) != received:
                    raise ValueError
                outcome.update(dma_ok=True, rx_bytes=data, sent=sent, transferred=received)
        except Exception as err:
            outcome["error"] = "FAIL_DMA_TIMEOUT" if isinstance(err, TimeoutError) else "FAIL_DMA_FAULT"
        finally:
            if active:
                outcome.update(recovery_reset_issued=False, recovered=False)
                self.quarantined = True
                self._pinned.append(buffers)
                try:
                    d.reset_both()
                    outcome["recovery_reset_issued"] = True
                    end = time.monotonic() + timeout_ms / 1000
                    if poll(lambda: d.reset_complete() and d.both_quiescent(), end):
                        active = False
                        self._pinned[:] = [item for item in self._pinned if item is not buffers]
                        self.quarantined = False
                        outcome["recovered"] = True
                except Exception:
                    pass
            if not active:
                for buf in reversed(buffers):
                    try:
                        d.release(buf)
                    except Exception:
                        self.quarantined = True
                        self._pinned.append([buf])
                        outcome.update(dma_ok=False, recovered=False, error="FAIL_DMA_RELEASE")
            if self.quarantined:
                d.quarantined = True
        return outcome

