"""
HOCS Integrated - Kria KV260 Hardware Qualification & GEMM Verification Runner
==============================================================================
Zero-false-positive hardware qualification harness for AMD Xilinx Kria KV260.

Key Verification Guarantees:
  1. Report 19 Bitstream Attestation: Verifies exact filename
     `kv260_full_soc_v25.bit.bin` (3,985,604 B) and exact SHA-256 digest
     `c6d0b40490e13d9daf843b8cde6ce9b0db80f229e0c83adfe704bfbf02e5b44f`.
  2. Strict Separation of Loopback vs GEMM:
     - Stage 2B (`stage2b_dma_loopback`) uses the fixed 2,304 B complementary
       XOR pattern strictly for bus transport and CRC32 testing.
     - Stage 3 (`stage3_fpga_gemm`) builds 144B-aligned 288-bit Dual-Rail DMA
       packets directly from real `W` and `X` signed INT8 matrices across both
       `16x16` (4,608 B) and `144x144` (373,248 B).
  3. Zero-Compute / Echo Mock Rejection:
     - Rejects `rx_bytes == tx_bytes`, zero CRCs, zero/mismatched `HUB_GEMM_DIGEST`,
       and any `MAC` or `ROW` counter delta deviating from exact RTL expectations.
  4. Element-by-Element INT32 Matrix Verification & Rule-12 BLOCKED Honesty:
     - Unpacks every `INT32` element from FPGA matrix readback and compares 1-by-1
       against Python golden `W @ X` (`0 LSB` tolerance).
     - Never fabricates unknown hardware protocols: when the loaded bitstream/profile
       does not expose an S2MM `INT32` matrix writeback port (as in current v2.5 RTL,
       where S2MM connects to the 288-bit Dual-Rail bridge conduit), Stage 3 marks
       `BLOCKED_NO_S2MM_INT32_PORT_IN_V25_RTL` and exits with code `3` instead of a
       false-positive pass.
  5. Bounded DMA Timeout & Soft-Reset Recovery (`--dma-timeout-ms`).
"""

import argparse
import hashlib
import json
import mmap
import os
import struct
import subprocess
import sys
import time
import zlib
from datetime import datetime, timezone

EXPECTED_V25_BIT_BIN_FILENAME = "kv260_full_soc_v25.bit.bin"
EXPECTED_V25_BIT_BIN_BYTES = 3985604
EXPECTED_V25_BIT_BIN_SHA256 = "c6d0b40490e13d9daf843b8cde6ce9b0db80f229e0c83adfe704bfbf02e5b44f"

BYTES_PER_OPT_BEAT = 36   # 288-bit Dual-Rail beat
LOOPBACK_BEATS = 64       # 64 * 36 = 2,304 B (transport loopback only)
TILES_PER_ROW = 8         # hocs_optical_gemm_tiler TILES_PER_ROW
TILER_LANES = 16          # 16 parallel 16-bit lanes per tiler beat
MACS_PER_BEAT = 20736     # 144 * 144 MACs accounted per optical tile beat


def run_cmd(cmd: list[str]) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        return r.returncode, (r.stdout + r.stderr).strip()
    except Exception as exc:
        return -1, str(exc)


def sha256_and_size(path: str) -> tuple[str | None, int | None]:
    if not path or not os.path.isfile(path):
        return None, None
    h = hashlib.sha256()
    sz = 0
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
            sz += len(chunk)
    return h.hexdigest(), sz


def load_board_cfg(path: str | None) -> dict | None:
    if not path or not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def resolve_bit_bin_path(app: str, bit_bin_override: str | None) -> str:
    if bit_bin_override:
        return bit_bin_override
    app_dir = f"/lib/firmware/xilinx/{app}"
    canonical = f"{app_dir}/{EXPECTED_V25_BIT_BIN_FILENAME}"
    if os.path.isfile(canonical):
        return canonical
    if os.path.isdir(app_dir):
        for entry in sorted(os.listdir(app_dir)):
            if entry.endswith(".bit.bin"):
                return f"{app_dir}/{entry}"
    return canonical


def stage1_fpga_attestation(app: str, dry_run: bool, bit_bin_override: str | None = None) -> dict:
    if dry_run:
        return {
            "status": "PREFLIGHT_DRYRUN",
            "fpga0_state": "SKIPPED_NO_HARDWARE",
            "expected_filename": EXPECTED_V25_BIT_BIN_FILENAME,
            "expected_sha256": EXPECTED_V25_BIT_BIN_SHA256,
            "bit_bin_sha256": None,
            "sha256_verified": False,
        }
    state = "MISSING"
    state_file = "/sys/class/fpga_manager/fpga0/state"
    if os.path.isfile(state_file):
        with open(state_file, "r", encoding="utf-8") as f:
            state = f.read().strip()
    rc, out = run_cmd(["xmutil", "listapps"])
    fw_path = resolve_bit_bin_path(app, bit_bin_override)
    actual_sha, actual_sz = sha256_and_size(fw_path)
    fname_ok = os.path.basename(fw_path) == EXPECTED_V25_BIT_BIN_FILENAME
    sha_ok = (actual_sha == EXPECTED_V25_BIT_BIN_SHA256 and actual_sz == EXPECTED_V25_BIT_BIN_BYTES)
    status = "OK" if (state == "operating" and fname_ok and sha_ok) else (
        "FAIL_BITSTREAM_ATTESTATION_MISMATCH" if actual_sha is not None and (not fname_ok or not sha_ok)
        else "PENDING_OVERLAY_LOAD"
    )
    return {
        "status": status,
        "fpga0_state": state,
        "xmutil_rc": rc,
        "xmutil_listapps": out[:500],
        "expected_filename": EXPECTED_V25_BIT_BIN_FILENAME,
        "expected_bytes": EXPECTED_V25_BIT_BIN_BYTES,
        "expected_sha256": EXPECTED_V25_BIT_BIN_SHA256,
        "bit_bin_path": fw_path,
        "bit_bin_bytes": actual_sz,
        "bit_bin_sha256": actual_sha,
        "filename_verified": fname_ok,
        "sha256_verified": sha_ok,
    }


def _percentile(vals: list[int], pct: float) -> float:
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int(round((pct / 100.0) * (len(s) - 1)))))
    return float(s[idx])


def stage2a_mmio_latency_crc32(uio_dev: str, dry_run: bool, n_iters: int = 1000) -> dict:
    frame_bytes = struct.pack("<9I", 0x484F4353, 0x00025000, 0x00000001, 0xA5A55A5A,
                              0x12345678, 0x87654321, 0x0F0F0F0F, 0xF0F0F0F0, 0x00000000)
    crc = zlib.crc32(frame_bytes) & 0xFFFFFFFF
    if dry_run or not os.path.exists(uio_dev):
        return {
            "status": "HOST_LOOPBACK_ONLY" if dry_run else "SKIPPED_NO_HARDWARE",
            "device": uio_dev,
            "frame_bits": 288,
            "crc32_hex": f"0x{crc:08X}",
            "samples": 0,
        }
    lats = []
    with open(uio_dev, "r+b", buffering=0) as f:
        mm = mmap.mmap(f.fileno(), 0x1000, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE)
        for _ in range(n_iters):
            t0 = time.perf_counter_ns()
            w0 = int.from_bytes(mm[0:4], "little")
            t1 = time.perf_counter_ns()
            lats.append(t1 - t0)
        w1 = int.from_bytes(mm[4:8], "little")
        mm.close()
    return {
        "status": "LIVE_READ_OK",
        "device": uio_dev,
        "word0_hex": f"0x{w0:08X}",
        "word1_hex": f"0x{w1:08X}",
        "frame_bits": 288,
        "crc32_hex": f"0x{crc:08X}",
        "samples": n_iters,
        "p50_ns": _percentile(lats, 50.0),
        "p99_ns": _percentile(lats, 99.0),
        "p999_ns": _percentile(lats, 99.9),
    }


def build_loopback_xor_pattern(n_beats: int = LOOPBACK_BEATS) -> bytes:
    """Fixed complementary Dual-Rail XOR test vector (RESTRICTED TO STAGE 2B LOOPBACK ONLY)."""
    tx = bytearray(n_beats * BYTES_PER_OPT_BEAT)
    for b in range(n_beats):
        base = b * BYTES_PER_OPT_BEAT
        for lane in range(18):
            val = ((b * 18 + lane) & 0xFF) ^ 0x5A
            tx[base + lane] = val
            tx[base + 18 + lane] = (~val) & 0xFF
    return bytes(tx)


def _rtl_activate_and_clamp_int8(sum24: int, act_mode: int, scale_shift: int) -> int:
    """Bit-accurate match to activate_and_clamp_int8 in hocs_optical_gemm_tiler.v."""
    scaled = sum24 >> scale_shift
    if act_mode == 1:  # ReLU
        activated = 0 if scaled < 0 else scaled
    elif act_mode == 2:  # Gemma Piecewise SiLU
        if scaled <= -64:
            activated = 0
        elif scaled < 0:
            activated = scaled >> 2
        else:
            activated = scaled
    else:  # Linear
        activated = scaled
    if activated > 127:
        return 127
    if activated < -128:
        return -128
    return int(activated)


def generate_deterministic_wx(dim: int, seed_offset: int = 0) -> tuple[list[list[int]], list[list[int]]]:
    """Deterministic signed INT8 [-128..+127] W and X matrices covering full dynamic range."""
    if dim <= 0 or (dim % TILER_LANES) != 0:
        raise ValueError(f"dim must be a positive multiple of {TILER_LANES}, got {dim}")
    boundary = [-128, -127, -95, -64, -31, -17, -16, -8, -1, 0, 1, 7, 8, 15, 16, 33, 63, 96, 126, 127]
    n_b = len(boundary)
    W = [[boundary[(r * 7 + c * 3 + seed_offset) % n_b] for c in range(dim)] for r in range(dim)]
    X = [[boundary[(c * 11 + r * 5 + seed_offset * 2) % n_b] for c in range(dim)] for r in range(dim)]
    return W, X


def build_gemm_wx_dma_stimulus(
    dim: int,
    W: list[list[int]] | None = None,
    X: list[list[int]] | None = None,
    act_mode: int = 2,
    scale_shift: int = 2,
) -> dict:
    """
    Build real W, X DMA TX packet (144-byte aligned, 36-byte 288-bit Dual-Rail beats),
    exact Python golden INT32 matrix (W @ X via nibble-sliced +8*sum(X)), and exact
    expected RTL tiler counters/digest.
    """
    if W is None or X is None:
        W, X = generate_deterministic_wx(dim)
    if len(W) != dim or len(X) != dim or any(len(row) != dim for row in W) or any(len(row) != dim for row in X):
        raise ValueError(f"W and X must both be {dim}x{dim}")

    # 1. Exact golden INT32 matrix Y_ref = W @ X + nibble-slice (+8*sum(X)) self-check
    golden_int32 = [[0] * dim for _ in range(dim)]
    max_slice_err = 0
    col_sums_x = [sum(X[k][j] for k in range(dim)) for j in range(dim)]

    for i in range(dim):
        w_row = W[i]
        wh_row = [v // 16 for v in w_row]
        wls_row = [(v - 16 * wh) - 8 for v, wh in zip(w_row, wh_row)]
        for j in range(dim):
            exact = 0
            sliced = 0
            for k in range(dim):
                xv = X[k][j]
                exact += w_row[k] * xv
                xh = xv // 16
                xlu = xv - 16 * xh
                sliced += 256 * (wh_row[k] * xh) + 16 * (wh_row[k] * xlu + wls_row[k] * xh) + (wls_row[k] * xlu)
            recon = sliced + 8 * col_sums_x[j]
            max_slice_err = max(max_slice_err, abs(exact - recon))
            golden_int32[i][j] = exact

    # 2. Pack real W, X partial-tile dot products into 36-byte (288-bit) Dual-Rail beats:
    #    Each row i and 16-column block cg emits TILES_PER_ROW = 8 beats.
    #    Bytes [0:32] map directly to s_optical_adc_flat[255:0] (16 x int16 LE);
    #    Bytes [32:36] carry non-zero Dual-Rail differential guard bytes.
    col_groups = dim // TILER_LANES
    k_boundaries = [round(p * dim / TILES_PER_ROW) for p in range(TILES_PER_ROW + 1)]
    tx = bytearray()
    digest_acc = 0
    n_rows_tiler = 0

    for i in range(dim):
        w_row = W[i]
        for cg in range(col_groups):
            c0 = cg * TILER_LANES
            acc24 = [0] * TILER_LANES
            for p in range(TILES_PER_ROW):
                ks, ke = k_boundaries[p], k_boundaries[p + 1]
                lanes16 = []
                for ln in range(TILER_LANES):
                    col = c0 + ln
                    part = 0
                    for k in range(ks, ke):
                        part += w_row[k] * X[k][col]
                    # Clamp partial tile sample to signed int16
                    if part > 32767:
                        part = 32767
                    elif part < -32768:
                        part = -32768
                    lanes16.append(part)
                    # Sign-extended 24-bit accumulation matching hocs_optical_gemm_tiler.v
                    acc24[ln] = part if p == 0 else (acc24[ln] + part)
                payload32 = struct.pack("<16h", *lanes16)
                # Differential guard tail (prevents all-0 dead-bus & all-1 saturation)
                g0 = (payload32[0] ^ 0xA5) & 0xFF
                g1 = (~g0) & 0xFF
                guard4 = bytes([g0, g1, (g0 ^ 0x3C) & 0xFF, (g1 ^ 0x3C) & 0xFF])
                tx.extend(payload32 + guard4)

            # End of 8-beat tiler row: quantize 16 INT8 lanes & fold 128b -> 32b XOR digest
            q_bytes = bytes((_rtl_activate_and_clamp_int8(acc24[ln], act_mode, scale_shift) & 0xFF)
                            for ln in range(TILER_LANES))
            w0, w1, w2, w3 = struct.unpack("<4I", q_bytes)
            vec_fold = (w0 ^ w1 ^ w2 ^ w3) & 0xFFFFFFFF
            digest_acc = (digest_acc ^ vec_fold) & 0xFFFFFFFF
            n_rows_tiler += 1

    # Pad to 144-byte LCM(16B AXI, 36B Optical) boundary if needed (128*36=4608 & 10368*36=373248 already %144==0)
    assert (len(tx) % 144) == 0, f"DMA payload {len(tx)} not 144-byte aligned"
    n_beats = len(tx) // BYTES_PER_OPT_BEAT
    tx_bytes = bytes(tx)

    return {
        "dim": dim,
        "tx_bytes": tx_bytes,
        "dma_payload_bytes": len(tx_bytes),
        "optical_beats": n_beats,
        "host_tx_crc32": zlib.crc32(tx_bytes) & 0xFFFFFFFF,
        "golden_int32_matrix": golden_int32,
        "golden_max_slice_lsb_error": max_slice_err,
        "expected_rows_delta": n_rows_tiler,
        "expected_macs_delta": n_beats * MACS_PER_BEAT,
        "expected_gemm_digest": digest_acc,
        "act_mode": act_mode,
        "scale_shift": scale_shift,
    }


def compare_int32_matrix_against_golden(
    rx_int32_bytes: bytes,
    tx_stimulus_bytes: bytes,
    golden_int32_matrix: list[list[int]],
) -> dict:
    """Compare FPGA-returned packed little-endian INT32 matrix 1-by-1 against Python golden W @ X."""
    dim = len(golden_int32_matrix)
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


class PynqHardwareBackend:
    """Live KV260 PYNQ AXI-DMA + Bridge/Hub MMIO backend with timeout & soft-reset recovery."""

    def __init__(self, xsa_path: str, cfg: dict):
        from pynq import Overlay, allocate
        import numpy as np
        self._allocate = allocate
        self._np = np
        self.cfg = cfg
        self.ol = Overlay(xsa_path)
        self.dma = self.ol.axi_dma_0
        self.bridge = getattr(self.ol, cfg["bridge_ip_name"])
        self.hub = getattr(self.ol, cfg["hub_ip_name"])

    def configure_bridge_and_hub(self, loopback: bool, act_mode: int = 2, scale_shift: int = 2) -> None:
        b = self.cfg["bridge_regs"]
        h = self.cfg["hub_regs"]
        self.bridge.write(b["gate"], 0x0F)
        self.bridge.write(b["wdog"], 0xFFFF)
        for k_idx, k_val in enumerate(self.cfg["auth_key_words"]):
            self.bridge.write(b[f"key_{k_idx}"], int(k_val, 16))
        ctrl_base = 0x77 if loopback else 0x75
        self.bridge.write(b["ctrl"], ctrl_base | 0x08)  # counter reset pulse
        self.bridge.write(b["ctrl"], ctrl_base)
        # Clear PID accumulators so pid_comp_fold == 0 during deterministic GEMM digest check
        kd_word = ((scale_shift & 0xF) << 18) | ((act_mode & 0x3) << 16) | 48
        self.hub.write(h["pid_kd_gemm"], kd_word)
        self.hub.write(h["pid_err_01"], 0)
        self.hub.write(h["pid_err_23"], 0)
        self.hub.write(h["ctrl"], 0x42)  # clear_accum + gemm_en
        self.hub.write(h["ctrl"], 0x02)  # gemm_en only (deterministic digest)

    def read_counters(self) -> dict:
        b = self.cfg["bridge_regs"]
        h = self.cfg["hub_regs"]
        return {
            "beats": int(self.bridge.read(b["beat_cnt"])) & 0xFFFFFFFF,
            "tx_crc": int(self.bridge.read(b["tx_crc"])) & 0xFFFFFFFF,
            "rx_crc": int(self.bridge.read(b["rx_crc"])) & 0xFFFFFFFF,
            "rows": int(self.hub.read(h["gemm_rows"])) & 0xFFFFFFFF,
            "macs": int(self.hub.read(h["gemm_macs"])) & 0xFFFFFFFF,
            "digest": int(self.hub.read(h["gemm_digest"])) & 0xFFFFFFFF,
        }

    def soft_reset_recovery(self) -> bool:
        try:
            rm = getattr(self.dma, "register_map", None)
            if rm is not None:
                rm.MM2S_DMACR.Reset = 1
                rm.S2MM_DMACR.Reset = 1
            b = self.cfg["bridge_regs"]
            self.bridge.write(b["ctrl"], 0x08)
            return True
        except Exception:
            return False

    def dma_transfer(self, tx_bytes: bytes, rx_len: int, timeout_ms: int) -> dict:
        tx_buf = self._allocate(shape=(len(tx_bytes),), dtype=self._np.uint8)
        rx_buf = self._allocate(shape=(rx_len,), dtype=self._np.uint8)
        tx_buf[:] = self._np.frombuffer(tx_bytes, dtype=self._np.uint8)
        rx_buf[:] = 0
        tx_buf.flush()
        rx_buf.invalidate()

        deadline = time.perf_counter() + (timeout_ms / 1000.0)
        t0 = time.perf_counter_ns()
        try:
            self.dma.recvchannel.transfer(rx_buf)
            self.dma.sendchannel.transfer(tx_buf)
            while True:
                s_idle = getattr(self.dma.sendchannel, "idle", None)
                r_idle = getattr(self.dma.recvchannel, "idle", None)
                if s_idle is True and r_idle is True:
                    break
                if time.perf_counter() >= deadline:
                    rec = self.soft_reset_recovery()
                    return {
                        "dma_ok": False,
                        "error": f"DMA_TIMEOUT_EXCEEDED_{timeout_ms}MS",
                        "recovery_reset_issued": rec,
                        "rx_bytes": b"",
                        "elapsed_ns": time.perf_counter_ns() - t0,
                    }
                if s_idle is None or r_idle is None:
                    self.dma.recvchannel.wait()
                    self.dma.sendchannel.wait()
                    if time.perf_counter() > deadline:
                        rec = self.soft_reset_recovery()
                        return {
                            "dma_ok": False,
                            "error": f"DMA_WAIT_EXCEEDED_{timeout_ms}MS",
                            "recovery_reset_issued": rec,
                            "rx_bytes": b"",
                            "elapsed_ns": time.perf_counter_ns() - t0,
                        }
                    break
                time.sleep(0.0002)
            rx_buf.invalidate()
            return {
                "dma_ok": True,
                "error": None,
                "recovery_reset_issued": False,
                "rx_bytes": bytes(rx_buf),
                "elapsed_ns": time.perf_counter_ns() - t0,
            }
        except Exception as exc:
            rec = self.soft_reset_recovery()
            return {
                "dma_ok": False,
                "error": f"DMA_EXCEPTION: {exc}",
                "recovery_reset_issued": rec,
                "rx_bytes": b"",
                "elapsed_ns": time.perf_counter_ns() - t0,
            }


def verify_stage2b_loopback_on_backend(backend, cfg: dict, timeout_ms: int = 500) -> dict:
    """Dedicated bus-transport loopback verification (uses fixed XOR pattern ONLY here)."""
    tx_bytes = build_loopback_xor_pattern(LOOPBACK_BEATS)
    backend.configure_bridge_and_hub(loopback=True)
    c_before = backend.read_counters()
    dma_res = backend.dma_transfer(tx_bytes, len(tx_bytes), timeout_ms)
    if not dma_res["dma_ok"]:
        return {
            "status": "FAIL_DMA_TIMEOUT_OR_FAULT",
            "dma_error": dma_res["error"],
            "recovery_reset_issued": dma_res["recovery_reset_issued"],
        }
    c_after = backend.read_counters()
    beats_delta = (c_after["beats"] - c_before["beats"]) & 0xFFFFFFFF
    rx_bytes = dma_res["rx_bytes"]

    mask_a = cfg.get("loopback_xor_mask_a_byte")
    mask_b = cfg.get("loopback_xor_mask_b_byte")
    if mask_a is not None and mask_b is not None:
        exp_rx = bytearray(len(tx_bytes))
        for b in range(LOOPBACK_BEATS):
            base = b * BYTES_PER_OPT_BEAT
            for i in range(18):
                exp_rx[base + i] = tx_bytes[base + i] ^ int(mask_a)
                exp_rx[base + 18 + i] = tx_bytes[base + 18 + i] ^ int(mask_b)
        payload_ok = (rx_bytes == bytes(exp_rx))
    else:
        payload_ok = (len(rx_bytes) == len(tx_bytes))

    crc_ok = (c_after["tx_crc"] != 0 and c_after["rx_crc"] != 0)
    beats_ok = (beats_delta == LOOPBACK_BEATS)
    ok = payload_ok and crc_ok and beats_ok
    return {
        "status": "PASS_LOOPBACK_TRANSPORT" if ok else "FAIL_LOOPBACK_TRANSPORT",
        "payload_bytes": len(tx_bytes),
        "beats_expected": LOOPBACK_BEATS,
        "beats_delta": beats_delta,
        "hw_tx_crc32_hex": f"0x{c_after['tx_crc']:08X}",
        "hw_rx_crc32_hex": f"0x{c_after['rx_crc']:08X}",
        "payload_verified": payload_ok,
        "crc_nonzero_verified": crc_ok,
    }


def verify_fpga_gemm_dim_on_backend(
    backend,
    cfg: dict,
    dim: int,
    timeout_ms: int = 500,
) -> dict:
    """
    Execute and verify real W, X GEMM for `dim x dim` on `backend`.
    Rejects echo-only mocks, counter/digest mismatches, and missing S2MM INT32 ports.
    """
    stim = build_gemm_wx_dma_stimulus(dim=dim, act_mode=2, scale_shift=2)
    tx_bytes = stim["tx_bytes"]
    protocol = cfg.get("s2mm_int32_matrix_protocol")
    rx_expected_len = (dim * dim * 4) if protocol == "PACKED_LE_INT32" else len(tx_bytes)

    backend.configure_bridge_and_hub(loopback=(protocol != "PACKED_LE_INT32"), act_mode=2, scale_shift=2)
    c_before = backend.read_counters()
    dma_res = backend.dma_transfer(tx_bytes, rx_expected_len, timeout_ms)
    if not dma_res["dma_ok"]:
        return {
            "dim": f"{dim}x{dim}",
            "status": "FAIL_DMA_TIMEOUT_OR_FAULT",
            "dma_error": dma_res["error"],
            "recovery_reset_issued": dma_res["recovery_reset_issued"],
        }

    c_after = backend.read_counters()
    rx_bytes = dma_res["rx_bytes"]
    rows_delta = (c_after["rows"] - c_before["rows"]) & 0xFFFFFFFF
    macs_delta = (c_after["macs"] - c_before["macs"]) & 0xFFFFFFFF
    digest_delta = (c_after["digest"] ^ c_before["digest"]) & 0xFFFFFFFF

    echo_detected = bool(
        rx_bytes
        and (
            rx_bytes == tx_bytes
            or (len(tx_bytes) >= len(rx_bytes) and rx_bytes == tx_bytes[: len(rx_bytes)])
        )
    )
    crc_nonzero = (c_after["tx_crc"] != 0 and c_after["rx_crc"] != 0)
    rows_ok = (rows_delta == stim["expected_rows_delta"])
    macs_ok = (macs_delta == stim["expected_macs_delta"])
    digest_ok = (digest_delta == stim["expected_gemm_digest"] and c_after["digest"] != 0)

    tiler_ok = (not echo_detected) and crc_nonzero and rows_ok and macs_ok and digest_ok

    if echo_detected or not crc_nonzero or not rows_ok or not macs_ok or not digest_ok:
        return {
            "dim": f"{dim}x{dim}",
            "status": "FAIL_ECHO_OR_COUNTER_DIGEST_MISMATCH",
            "dma_payload_bytes": stim["dma_payload_bytes"],
            "echo_detected": echo_detected,
            "crc_nonzero": crc_nonzero,
            "rows_expected": stim["expected_rows_delta"],
            "rows_delta": rows_delta,
            "macs_expected": stim["expected_macs_delta"],
            "macs_delta": macs_delta,
            "digest_expected_hex": f"0x{stim['expected_gemm_digest']:08X}",
            "digest_delta_hex": f"0x{digest_delta:08X}",
            "hw_tx_crc32_hex": f"0x{c_after['tx_crc']:08X}",
            "hw_rx_crc32_hex": f"0x{c_after['rx_crc']:08X}",
        }

    # Rule #12: Never invent unknown S2MM INT32 protocols; mark BLOCKED honestly if absent!
    if protocol != "PACKED_LE_INT32":
        return {
            "dim": f"{dim}x{dim}",
            "status": "BLOCKED_NO_S2MM_INT32_PORT_IN_V25_RTL",
            "tiler_counters_and_digest_status": "PASS_TILER_COUNTERS_AND_DIGEST" if tiler_ok else "FAIL",
            "int32_matrix_readback_status": "BLOCKED_NO_S2MM_INT32_PORT_IN_V25_RTL",
            "dma_payload_bytes": stim["dma_payload_bytes"],
            "rows_delta": rows_delta,
            "macs_delta": macs_delta,
            "digest_delta_hex": f"0x{digest_delta:08X}",
            "note": (
                "Current v2.5 RTL connects S2MM to 288-bit Dual-Rail bridge conduit and folds "
                "tiler INT8 rows into 32-bit HUB_REG_GEMM_DIGEST; element-wise INT32 W@X matrix "
                "readback requires either physical VIPPO photonic die readout or an S2MM INT32 port."
            ),
        }

    cmp_res = compare_int32_matrix_against_golden(rx_bytes, tx_bytes, stim["golden_int32_matrix"])
    full_ok = tiler_ok and (cmp_res["status"] == "PASS_INT32_EXACT_0_LSB")
    return {
        "dim": f"{dim}x{dim}",
        "status": "PASS_FPGA_GEMM_INT32_VERIFIED" if full_ok else cmp_res["status"],
        "dma_payload_bytes": stim["dma_payload_bytes"],
        "dma_roundtrip_ns": dma_res["elapsed_ns"],
        "rows_delta": rows_delta,
        "macs_delta": macs_delta,
        "digest_delta_hex": f"0x{digest_delta:08X}",
        "int32_matrix_comparison": cmp_res,
    }


def stage3_fpga_gemm_suite(
    dims: list[int],
    dry_run: bool,
    xsa_path: str | None,
    cfg: dict | None,
    timeout_ms: int,
) -> dict:
    prep_by_dim = {}
    for d in dims:
        st = build_gemm_wx_dma_stimulus(dim=d)
        prep_by_dim[f"{d}x{d}"] = {
            "golden_math_selftest": "PASS" if st["golden_max_slice_lsb_error"] == 0 else "FAIL",
            "dma_payload_bytes": st["dma_payload_bytes"],
            "optical_beats": st["optical_beats"],
            "host_tx_crc32_hex": f"0x{st['host_tx_crc32']:08X}",
            "expected_rows_delta": st["expected_rows_delta"],
            "expected_macs_delta": st["expected_macs_delta"],
            "expected_gemm_digest_hex": f"0x{st['expected_gemm_digest']:08X}",
            "golden_max_slice_lsb_error": st["golden_max_slice_lsb_error"],
        }

    if dry_run:
        return {
            "golden_reference_prep": prep_by_dim,
            "fpga_hardware_compute": {
                "fpga_compute_status": "DRYRUN_HOST_GOLDEN_ONLY_NOT_FPGA",
                "note": "Dry-run prepared real W,X DMA stimuli for all dims; zero FPGA hardware executed.",
            },
        }

    if not xsa_path or not os.path.isfile(xsa_path) or cfg is None:
        return {
            "golden_reference_prep": prep_by_dim,
            "fpga_hardware_compute": {
                "fpga_compute_status": "SKIPPED_NO_HARDWARE",
                "per_dim": {},
            },
        }

    try:
        backend = PynqHardwareBackend(xsa_path, cfg)
    except Exception as exc:
        return {
            "golden_reference_prep": prep_by_dim,
            "fpga_hardware_compute": {
                "fpga_compute_status": "FAIL_BACKEND_INIT",
                "error": str(exc),
            },
        }

    loop_res = verify_stage2b_loopback_on_backend(backend, cfg, timeout_ms=timeout_ms)
    per_dim = {}
    for d in dims:
        per_dim[f"{d}x{d}"] = verify_fpga_gemm_dim_on_backend(backend, cfg, dim=d, timeout_ms=timeout_ms)

    statuses = [r["status"] for r in per_dim.values()]
    if any(s.startswith("FAIL_") for s in statuses) or loop_res["status"] != "PASS_LOOPBACK_TRANSPORT":
        agg = "FAIL_FPGA_COMPUTE_MISMATCH"
    elif any(s.startswith("BLOCKED_") for s in statuses):
        agg = "BLOCKED_NO_S2MM_INT32_PORT_IN_V25_RTL"
    elif all(s == "PASS_FPGA_GEMM_INT32_VERIFIED" for s in statuses):
        agg = "PASS_FPGA_GEMM_INT32_VERIFIED"
    else:
        agg = "FAIL_INCOMPLETE_VERIFICATION"

    return {
        "golden_reference_prep": prep_by_dim,
        "stage2b_dma_loopback": loop_res,
        "fpga_hardware_compute": {
            "fpga_compute_status": agg,
            "per_dim": per_dim,
        },
    }


def stage4_helios_lazarus_probe(uio_dev: str, dry_run: bool, cfg: dict | None) -> dict:
    if dry_run or not os.path.exists(uio_dev):
        return {"status": "SKIPPED_NO_HARDWARE", "mod360_reg": None, "failover_mask_reg": None}
    pid_off = cfg["hub_regs"].get("pid_err_01", 0x10) if cfg else 0x10
    fo_off = cfg["hub_regs"].get("status", 0x04) if cfg else 0x04
    with open(uio_dev, "r+b", buffering=0) as f:
        mm = mmap.mmap(f.fileno(), 0x1000, mmap.MAP_SHARED, mmap.PROT_READ)
        pid_word = int.from_bytes(mm[pid_off:pid_off + 4], "little")
        fo_word = int.from_bytes(mm[fo_off:fo_off + 4], "little")
        mm.close()
    return {
        "status": "LIVE_READ_OK",
        "mod360_reg_hex": f"0x{pid_word:08X}",
        "failover_mask_reg_hex": f"0x{fo_word:08X}",
    }


def stage5_xadc_sysmon_thermal(dry_run: bool) -> dict:
    if dry_run:
        return {"status": "SKIPPED_NO_HARDWARE", "temp_c": None}
    raw_p = "/sys/bus/iio/devices/iio:device0/in_temp0_ps_temp_raw"
    off_p = "/sys/bus/iio/devices/iio:device0/in_temp0_ps_temp_offset"
    scl_p = "/sys/bus/iio/devices/iio:device0/in_temp0_ps_temp_scale"
    if all(os.path.isfile(p) for p in (raw_p, off_p, scl_p)):
        with open(raw_p, encoding="utf-8") as f: raw = float(f.read().strip())
        with open(off_p, encoding="utf-8") as f: off = float(f.read().strip())
        with open(scl_p, encoding="utf-8") as f: scl = float(f.read().strip())
        return {"status": "LIVE_IIO_OK", "temp_c": round((raw + off) * scl / 1000.0, 2)}
    return {"status": "SYSMON_NOT_EXPOSED", "temp_c": None}


def parse_dims(dims_str: str) -> list[int]:
    vals = [int(x.strip()) for x in dims_str.split(",") if x.strip()]
    if not vals:
        raise ValueError("At least one dimension required")
    for d in vals:
        if d <= 0 or (d % TILER_LANES) != 0:
            raise ValueError(f"Dimension {d} must be a positive multiple of {TILER_LANES}")
    return vals


def main():
    ap = argparse.ArgumentParser(description="HOCS KV260 Zero-False-Positive Hardware Qualification Runner")
    ap.add_argument("--app", default="hocs_lightforge_v25", help="xmutil firmware app directory")
    ap.add_argument("--bit-bin", default=None, help="Explicit .bit.bin path override for SHA-256 check")
    ap.add_argument("--uio", default="/dev/uio0", help="UIO device node for AXI control plane")
    ap.add_argument("--xsa", default=None, help="PYNQ Overlay .xsa path for live MM2S/S2MM DMA")
    ap.add_argument("--board-cfg", default="/etc/hocs/kv260_hw_profile.json",
                    help="Private NDA register/key profile JSON on KV260")
    ap.add_argument("--dims", default="16,144", help="Comma-separated GEMM dimensions (default: 16,144)")
    ap.add_argument("--dma-timeout-ms", type=int, default=500, help="DMA transfer timeout in ms")
    ap.add_argument("--out", default="kv260_live_bench_signoff.json", help="Output JSON report path")
    ap.add_argument("--dry-run", action="store_true", help="Host-only math/stimulus preflight (NOT FPGA)")
    args = ap.parse_args()

    dims = parse_dims(args.dims)
    cfg = load_board_cfg(args.board_cfg)
    mode = "HOST_PREFLIGHT_DRYRUN_NO_HARDWARE" if args.dry_run else (
        "LIVE_KV260_HARDWARE" if (os.path.exists(args.uio) or (args.xsa and os.path.isfile(args.xsa))) else "NO_HARDWARE_DETECTED"
    )

    s1 = stage1_fpga_attestation(args.app, args.dry_run, args.bit_bin)
    s2a = stage2a_mmio_latency_crc32(args.uio, args.dry_run)
    s3 = stage3_fpga_gemm_suite(dims, args.dry_run, args.xsa, cfg, args.dma_timeout_ms)
    s4 = stage4_helios_lazarus_probe(args.uio, args.dry_run, cfg)
    s5 = stage5_xadc_sysmon_thermal(args.dry_run)

    payload = {
        "schema": "hocs.kv260.qualification.v4",
        "execution_mode": mode,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "host": os.uname().nodename if hasattr(os, "uname") else os.environ.get("COMPUTERNAME", "unknown"),
        "dims_tested": [f"{d}x{d}" for d in dims],
        "stage1_fpga_attestation": s1,
        "stage2a_mmio_latency_crc32": s2a,
        "stage3_fpga_gemm_suite": s3,
        "stage4_helios_lazarus_probe": s4,
        "stage5_xadc_sysmon_thermal": s5,
    }

    math_ok = all(v["golden_math_selftest"] == "PASS" for v in s3["golden_reference_prep"].values())
    fpga_status = s3["fpga_hardware_compute"]["fpga_compute_status"]

    if args.dry_run:
        payload["overall_status"] = "DRYRUN_HOST_MATH_ONLY_NOT_HARDWARE" if math_ok else "FAIL_DRYRUN_MATH"
        exit_code = 0 if math_ok else 1
    elif fpga_status == "BLOCKED_NO_S2MM_INT32_PORT_IN_V25_RTL":
        payload["overall_status"] = "BLOCKED_INT32_MATRIX_READBACK_UNSUPPORTED_IN_V25_RTL"
        exit_code = 3
    else:
        hw_ok = (
            mode == "LIVE_KV260_HARDWARE"
            and s1["status"] == "OK"
            and s1["sha256_verified"] is True
            and fpga_status == "PASS_FPGA_GEMM_INT32_VERIFIED"
            and math_ok
        )
        payload["overall_status"] = "PASS_LIVE_HARDWARE" if hw_ok else (
            "FAIL_FPGA_COMPUTE_MISMATCH" if fpga_status.startswith("FAIL_") else "FAIL_NO_PHYSICAL_HARDWARE"
        )
        exit_code = 0 if hw_ok else 2

    payload["stage6_certificate_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode("utf-8")
    ).hexdigest()

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(json.dumps(payload, indent=2))
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
