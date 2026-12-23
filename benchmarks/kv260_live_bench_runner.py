"""KV260 isolated qualification. No implicit device access or overlay load."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zlib

from oxpu_model import MockBackend, dimension, matrix_check, mode_check, encode, decode
from oxpu_guard import preflight, validate_deadline

EXPECTED_V25_BIT_BIN_FILENAME = "kv260_full_soc_v25.bit.bin"
EXPECTED_V25_BIT_BIN_BYTES = 3985604
EXPECTED_V25_BIT_BIN_SHA256 = "c6d0b40490e13d9daf843b8cde6ce9b0db80f229e0c83adfe704bfbf02e5b44f"

BYTES_PER_OPT_BEAT = 36   # 288-bit Dual-Rail beat
LOOPBACK_BEATS = 64       # 64 * 36 = 2,304 B (transport loopback only)
TILES_PER_ROW = 8         # hocs_optical_gemm_tiler TILES_PER_ROW
TILER_LANES = 16          # 16 parallel 16-bit lanes per tiler beat
MACS_PER_BEAT = 20736     # 144 * 144 MACs accounted per optical tile beat


def build_loopback_xor_pattern(n_beats: int = LOOPBACK_BEATS) -> bytes:
    """Fixed complementary Dual-Rail XOR test vector (RESTRICTED TO STAGE 2B LOOPBACK ONLY)."""
    if type(n_beats) is not int or n_beats != LOOPBACK_BEATS:
        raise ValueError("expected 64 beats")
    tx = bytearray(n_beats * BYTES_PER_OPT_BEAT)
    for b in range(n_beats):
        base = b * BYTES_PER_OPT_BEAT
        for lane in range(18):
            val = ((b * 18 + lane) & 0xFF) ^ 0x5A
            tx[base + lane] = val
            tx[base + 18 + lane] = (~val) & 0xFF
    return bytes(tx)


def generate_deterministic_wx(dim: int, seed_offset: int = 0) -> tuple[list[list[int]], list[list[int]]]:
    """Deterministic signed INT8 [-128..+127] W and X matrices covering full dynamic range."""
    dimension(dim)
    if type(seed_offset) is not int:
        raise ValueError("invalid seed")
    boundary = [-128, -127, -95, -64, -31, -17, -16, -8, -1, 0, 1, 7, 8, 15, 16, 33, 63, 96, 126, 127]
    n_b = len(boundary)
    W = [[boundary[(r * 7 + c * 3 + seed_offset) % n_b] for c in range(dim)] for r in range(dim)]
    X = [[boundary[(c * 11 + r * 5 + seed_offset * 2) % n_b] for c in range(dim)] for r in range(dim)]
    return W, X


def compare_int32_matrix_against_golden(
    rx_int32_bytes: bytes,
    tx_stimulus_bytes: bytes,
    golden_int32_matrix: list[list[int]],
) -> dict:
    """Compare returned packed little-endian INT32 matrix 1-by-1 against Python golden W @ X."""
    dim = len(golden_int32_matrix)
    matrix_check(golden_int32_matrix, dim, 32)
    expected_bytes = dim * dim * 4
    if rx_int32_bytes == tx_stimulus_bytes or (
        len(tx_stimulus_bytes) >= expected_bytes and rx_int32_bytes == tx_stimulus_bytes[:expected_bytes]
    ):
        return {
            "status": "FAIL_RAW_TX_ECHO_DETECTED",
            "expected_bytes": expected_bytes,
            "received_bytes": len(rx_int32_bytes),
            "mismatches": dim * dim,
            "max_lsb_error": None,
        }
    if len(rx_int32_bytes) != expected_bytes:
        return {
            "status": "FAIL_BYTE_LENGTH_MISMATCH",
            "expected_bytes": expected_bytes,
            "received_bytes": len(rx_int32_bytes),
            "mismatches": dim * dim,
            "max_lsb_error": None,
        }
    vals = struct.unpack(f"<{dim * dim}i", rx_int32_bytes)
    mismatches = 0
    max_err = 0
    first_bad = None
    idx = 0
    for i in range(dim):
        row = golden_int32_matrix[i]
        for j in range(dim):
            hw_v = vals[idx]
            ref_v = row[j]
            err = abs(hw_v - ref_v)
            if err != 0:
                mismatches += 1
                if err > max_err:
                    max_err = err
                if first_bad is None:
                    first_bad = {"row": i, "col": j, "hw": hw_v, "golden": ref_v}
            idx += 1
    return {
        "status": "PASS_INT32_EXACT_0_LSB" if mismatches == 0 else "FAIL_INT32_MATRIX_MISMATCH",
        "elements_compared": dim * dim,
        "mismatches": mismatches,
        "max_lsb_error": max_err,
        "first_mismatch": first_bad,
    }


BLOCKED = "BLOCKED_NO_S2MM_INT32_PORT_IN_V25_RTL"
PACKED = "PACKED_LE_INT32"
MASK = (1 << 32) - 1
MOCK_PROFILE = {"s2mm_int32_matrix_protocol": PACKED,
                "loopback_xor_mask_a_byte": 165, "loopback_xor_mask_b_byte": 90}


def checked_dims(values):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("empty dimensions")
    dims = [dimension(v) for v in values]
    if len(set(dims)) != len(dims):
        raise ValueError("duplicate dimensions")
    return dims


def parse_dims(value):
    return checked_dims([int(v) for v in value.split(",")])


def reference(w, x):
    n = len(w)
    matrix_check(w, n)
    matrix_check(x, n)
    cols = list(zip(*x))
    return [[sum(a*b for a, b in zip(row, col)) for col in cols] for row in w]


def reference_activation(value, mode, shift):
    mode_check(mode, shift)
    q = value // 2**shift
    if mode == 1 and q <= 0:
        return 0
    if mode == 2 and q < 0:
        return q // 4 if q > -64 else 0
    return max(-128, min(q, 127))


def build_gemm_wx_dma_stimulus(dim, W=None, X=None, act_mode=2, scale_shift=2):
    """Software-only operand planes. No clipped CPU dot products in TX."""
    dimension(dim)
    mode_check(act_mode, scale_shift)
    if (W is None) != (X is None):
        raise ValueError("provide both W and X")
    if W is None:
        W, X = generate_deterministic_wx(dim)
    expected = reference(W, X)
    tx = encode(dim, W, X)
    w2, x2 = decode(dim, tx)
    if w2 != list(map(list, W)) or x2 != list(map(list, X)):
        raise ValueError("operand round trip")
    # Preserve the signed low-nibble correction test on decoded inputs.
    error = digest = 0
    for i, row in enumerate(w2):
        hi = [v // 16 for v in row]
        lo = [(v & 15) - 8 for v in row]
        for j, col in enumerate(zip(*x2)):
            recovered = 16 * sum(a*b for a, b in zip(hi, col))
            recovered += sum(a*b for a, b in zip(lo, col)) + 8 * sum(col)
            error = max(error, abs(recovered - expected[i][j]))
        quantized = bytes(reference_activation(v, act_mode, scale_shift) % 256 for v in expected[i])
        for word, in struct.iter_unpack("<I", quantized):
            digest ^= word
    rows = dim * (dim // TILER_LANES)
    return dict(dim=dim, execution="HOST_OPERAND_FRAME", tx_bytes=tx,
                dma_payload_bytes=len(tx), optical_beats=len(tx)//BYTES_PER_OPT_BEAT,
                host_tx_crc32=zlib.crc32(tx), golden_int32_matrix=expected,
                golden_max_slice_lsb_error=error, expected_rows_delta=rows,
                expected_macs_delta=rows * TILES_PER_ROW * MACS_PER_BEAT,
                expected_gemm_digest=digest, act_mode=act_mode, scale_shift=scale_shift)


def stage1_fpga_attestation(app, dry_run, bit_bin_override=None):
    if dry_run:
        return {"status": "SKIPPED_HOST"}
    path = Path(bit_bin_override) if bit_bin_override else (
        Path("/lib/firmware/xilinx") / app / EXPECTED_V25_BIT_BIN_FILENAME)
    name = path.name == EXPECTED_V25_BIT_BIN_FILENAME
    try:
        matches = (path.stat().st_size == EXPECTED_V25_BIT_BIN_BYTES and
                   hashlib.sha256(path.read_bytes()).hexdigest() == EXPECTED_V25_BIT_BIN_SHA256)
    except OSError:
        return dict(status="FAIL_BITSTREAM_MISSING", filename_verified=name, sha256_verified=False)
    return dict(status="FILE_MATCH_ONLY" if name and matches else "FAIL_BITSTREAM_ATTESTATION_MISMATCH",
                filename_verified=name, sha256_verified=matches)


def delta(before, after, key):
    return (after[key] - before[key]) & MASK


def verify_crcs(tx, rx, after, crc):
    return {"tx_crc_ok": after["tx_crc"] == crc(tx),
            "rx_crc_ok": after["rx_crc"] == crc(rx)}


def transfer(backend, tx, size, timeout, loopback, mode=2, shift=2):
    validate_deadline(timeout)
    if getattr(backend, "quarantined", False):
        return {"status": "FAIL_DMA_RECOVERY"}
    try:
        backend.configure_bridge_and_hub(loopback=loopback, act_mode=mode, scale_shift=shift)
        before = backend.read_counters().copy()
        result = backend.dma_transfer(tx, size, timeout)
    except (OSError, RuntimeError, ValueError):
        backend.quarantined = True
        return {"status": "FAIL_DMA_FAULT"}
    if result.get("dma_ok") is not True:
        recovered = result.get("recovered") is True
        if not recovered:
            backend.quarantined = True
        status = result.get("error")
        if status not in ("FAIL_DMA_BYTE_COUNT", "FAIL_DMA_TIMEOUT", "FAIL_DMA_FAULT", "FAIL_DMA_RELEASE"):
            status = "FAIL_DMA_TIMEOUT_OR_FAULT"
        return dict(status="FAIL_DMA_RECOVERY" if result.get("recovered") is False
                    else status, recovery_verified=recovered,
                    recovery_reset_issued=result.get("recovery_reset_issued") is True)
    try:
        after = backend.read_counters()
        keys = ("beats", "tx_crc", "rx_crc") if loopback else ("beats", "tx_crc", "rx_crc", "rows", "macs", "digest")
        if any(type(snapshot[k]) is not int or not 0 <= snapshot[k] <= MASK
               for snapshot in (before, after) for k in keys):
            return {"status": "FAIL_DMA_COUNTERS"}
    except (OSError, RuntimeError, KeyError, TypeError):
        return {"status": "FAIL_DMA_COUNTERS"}
    rx = result.get("rx_bytes")
    if not isinstance(rx, bytes):
        return dict(status="FAIL_DMA_BYTE_COUNT")
    if rx and (rx == tx or tx.startswith(rx)):
        return dict(status="FAIL_RAW_TX_ECHO_DETECTED", echo_detected=True)
    if result.get("sent") != len(tx) or result.get("transferred") != size or len(rx) != size:
        return dict(status="FAIL_DMA_BYTE_COUNT")
    return before, after, rx


def verify_stage2b_loopback_on_backend(backend, cfg, timeout_ms=500, *, crc=zlib.crc32):
    if getattr(backend, "physical", False) and crc is zlib.crc32:
        return {"status": "BLOCKED_CRC_UNAVAILABLE"}
    a, b = (cfg.get(f"loopback_xor_mask_{key}_byte") for key in "ab")
    if any(type(x) is not int or not 0 <= x <= 255 for x in (a, b)) or not (a or b):
        return {"status": "FAIL_LOOPBACK_CONFIGURATION"}
    tx = build_loopback_xor_pattern()
    result = transfer(backend, tx, len(tx), timeout_ms, True)
    if isinstance(result, dict):
        return result
    before, after, rx = result
    checks = verify_crcs(tx, rx, after, crc)
    expected = bytes(v ^ mask for v, mask in zip(tx, (bytes([a])*18 + bytes([b])*18)*64))
    checks.update(payload_ok=any(rx) and rx == expected,
                  beats_ok=delta(before, after, "beats") == LOOPBACK_BEATS)
    return dict(status="PASS_LOOPBACK_TRANSPORT" if all(checks.values()) else "FAIL_LOOPBACK_TRANSPORT",
                **checks)


def verify_fpga_gemm_dim_on_backend(backend, cfg, dim, timeout_ms=500, *,
                                    W=None, X=None, act_mode=2, scale_shift=2):
    """Legacy entry point for offline doubles only. Never qualifies silicon."""
    dimension(dim)
    if getattr(backend, "physical", False):
        return {"status": BLOCKED}
    protocol = cfg.get("s2mm_int32_matrix_protocol")
    if protocol not in (BLOCKED, PACKED):
        return {"status": BLOCKED}
    stim = build_gemm_wx_dma_stimulus(dim, W, X, act_mode, scale_shift)
    tx = stim["tx_bytes"]
    if stim["golden_max_slice_lsb_error"]:
        return {"status": "FAIL_HOST_ROUNDTRIP"}
    result = transfer(backend, tx, dim*dim*4, timeout_ms, False, act_mode, scale_shift)
    if isinstance(result, dict):
        return result
    before, after, rx = result
    checks = verify_crcs(tx, rx, after, zlib.crc32)
    checks.update(beats_ok=delta(before, after, "beats") == stim["optical_beats"],
                  rows_ok=delta(before, after, "rows") == stim["expected_rows_delta"],
                  macs_ok=delta(before, after, "macs") == stim["expected_macs_delta"],
                  digest_ok=(after["digest"] ^ before["digest"]) == stim["expected_gemm_digest"])
    if not all(checks.values()):
        return dict(status="FAIL_ECHO_OR_COUNTER_DIGEST_MISMATCH", **checks)
    if protocol == BLOCKED:
        return dict(status=BLOCKED, tiler_counters_and_digest_status="PASS_TILER_COUNTERS_AND_DIGEST",
                    execution="MOCK")
    comparison = compare_int32_matrix_against_golden(rx, tx, stim["golden_int32_matrix"])
    status = "PASS_MOCK_INT32_EXACT" if not comparison["mismatches"] else comparison["status"]
    return dict(execution="MOCK", status=status, int32_matrix_comparison=comparison,
                dma_payload_bytes=len(tx), **checks)


def approved_loopback(cfg_path, bit_path, hwh_path, evidence, driver, timeout_ms=500):
    """Private integration hook. Requires a pre-authorized, nonblocking driver."""
    validate_deadline(timeout_ms)
    check = preflight(cfg_path, lambda: stage1_fpga_attestation("", False, bit_path),
                      hwh_path, EXPECTED_V25_BIT_BIN_SHA256, evidence=evidence)
    if check["status"] != "PREFLIGHT_MATCH_ONLY":
        return check
    cfg = dict(zip(("loopback_xor_mask_a_byte", "loopback_xor_mask_b_byte"), check["masks"]))
    if getattr(driver, "quarantined", False):
        return {"status": "FAIL_DMA_RECOVERY"}
    if not callable(getattr(driver, "bridge_crc", None)) or driver.bridge_crc is zlib.crc32:
        return {"status": "BLOCKED_CRC_UNAVAILABLE"}
    from oxpu_guard import GuardedDMA
    dma = GuardedDMA(driver, check["capacity"])
    dma.configure_bridge_and_hub = driver.configure_bridge_and_hub
    dma.read_counters = driver.read_counters
    return verify_stage2b_loopback_on_backend(dma, cfg, timeout_ms, crc=driver.bridge_crc)


def stage3_fpga_gemm_suite(dims, dry_run, xsa_path, cfg, timeout_ms, *, mock=False):
    checked_dims(dims)
    validate_deadline(timeout_ms)
    if not (dry_run or mock):
        return dict(status=BLOCKED, per_dim={})
    results = {}
    for d in dims:
        if mock:
            backend = MockBackend(d)
            lb = verify_stage2b_loopback_on_backend(backend, MOCK_PROFILE, timeout_ms)
            if lb["status"] != "PASS_LOOPBACK_TRANSPORT":
                return dict(status=lb["status"], per_dim=results)
            res = verify_fpga_gemm_dim_on_backend(backend, MOCK_PROFILE, d, timeout_ms)
            res["loopback"] = lb
        else:
            s = build_gemm_wx_dma_stimulus(d)
            res = dict(status="PASS_HOST_ROUNDTRIP" if s["golden_max_slice_lsb_error"] == 0
                       else "FAIL_HOST_ROUNDTRIP", dma_payload_bytes=s["dma_payload_bytes"])
        results[str(d)] = res
        if not res["status"].startswith("PASS_"):
            return dict(status=res["status"], per_dim=results)
    return dict(status="PASS_MOCK" if mock else "PASS_HOST", per_dim=results)


def report(args):
    dims = parse_dims(args.dims)
    validate_deadline(args.dma_timeout_ms)
    mode = "HOST" if args.dry_run else "MOCK" if args.mock else "READ_ONLY"
    if args.dry_run or args.mock:
        result = stage3_fpga_gemm_suite(dims, args.dry_run, None, None,
                                        args.dma_timeout_ms, mock=args.mock)
    else:
        result = preflight(args.board_cfg, lambda: stage1_fpga_attestation(
            args.app, False, args.bit_bin), args.hwh, EXPECTED_V25_BIT_BIN_SHA256)
        result["matrix_readback"] = BLOCKED
    payload = dict(schema=1, mode=mode, dims=dims, fpga_verified=False, optical_verified=False,
                   overall_status=result["status"], result=result)
    payload["report_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return payload


def exit_code(status):
    if status in ("PASS_HOST", "PASS_MOCK"):
        return 0
    if status.startswith("BLOCKED_"):
        return 3
    if status.startswith(("FAIL_CONFIG", "FAIL_LOOPBACK_CONFIGURATION")):
        return 4
    if status.startswith(("FAIL_BITSTREAM", "FAIL_METADATA", "FAIL_DEVICE", "FAIL_ACTIVE")):
        return 5
    if status.startswith(("FAIL_DMA", "FAIL_LOOPBACK", "FAIL_RAW_TX", "FAIL_ECHO")):
        return 6
    if status == "NO_HARDWARE":
        return 7
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--mock", action="store_true")
    ap.add_argument("--dims", default="16,144")
    ap.add_argument("--out", type=Path, default=Path("kv260_report.json"))
    ap.add_argument("--app", default="hocs_lightforge_v25")
    ap.add_argument("--board-cfg")
    ap.add_argument("--bit-bin")
    ap.add_argument("--hwh")
    ap.add_argument("--dma-timeout-ms", type=int, default=500)
    args = ap.parse_args(argv)
    try:
        payload = report(args)
    except ValueError as exc:
        ap.error(str(exc))
    if args.out.exists():
        ap.error("output already exists, choose a fresh report name")
    if args.out.suffix.lower() != ".json" or args.out.is_symlink() or any(
            p and Path(p).resolve() == args.out.resolve()
            for p in (args.board_cfg, args.bit_bin, args.hwh)):
        ap.error("choose a separate JSON output file")
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2)
        stream.write("\n")
    print(payload["overall_status"])
    return exit_code(payload["overall_status"])


if __name__ == "__main__":
    raise SystemExit(main())

