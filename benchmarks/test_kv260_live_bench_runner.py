"""Eight original regression cases adapted to the offline status and DMA counters."""
import struct
import tempfile
import unittest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv260_live_bench_runner as runner


class EchoZeroComputeMockBackend:
    """Adversarial mock that echoes TX unchanged with rows=0, macs=1, digest=0, crc=0."""

    def configure_bridge_and_hub(self, loopback: bool, act_mode: int = 2, scale_shift: int = 2) -> None:
        pass

    def read_counters(self) -> dict:
        return {"beats": 0, "tx_crc": 0, "rx_crc": 0, "rows": 0, "macs": 1, "digest": 0}

    def dma_transfer(self, tx_bytes: bytes, rx_len: int, timeout_ms: int) -> dict:
        return {
            "dma_ok": True,
            "error": None,
            "recovery_reset_issued": False,
            "rx_bytes": tx_bytes[:rx_len],
            "elapsed_ns": 1000,
        }


class HungDmaMockBackend:
    """Simulates a hung AXI DMA channel triggering timeout and soft-reset recovery."""

    def __init__(self):
        self.reset_called = False

    def configure_bridge_and_hub(self, loopback: bool, act_mode: int = 2, scale_shift: int = 2) -> None:
        pass

    def read_counters(self) -> dict:
        return {"beats": 0, "tx_crc": 0x1234, "rx_crc": 0x1234, "rows": 0, "macs": 0, "digest": 0}

    def dma_transfer(self, tx_bytes: bytes, rx_len: int, timeout_ms: int) -> dict:
        self.reset_called = True
        return {
            "dma_ok": False,
            "error": f"DMA_TIMEOUT_EXCEEDED_{timeout_ms}MS",
            "recovery_reset_issued": True,
            "rx_bytes": b"",
            "elapsed_ns": timeout_ms * 1_000_000,
        }


class BitTrueHardwareMockBackend(runner.MockBackend):
    """Inject a single fault after independent operand-frame execution."""
    def __init__(self, dim, corrupt_int32_cell=None, corrupt_rows=False,
                 corrupt_macs=False, corrupt_digest=False):
        super().__init__(dim)
        self.cell = corrupt_int32_cell
        self.faults = dict(rows=corrupt_rows, macs=corrupt_macs, digest=corrupt_digest)

    def dma_transfer(self, tx_bytes, rx_len, timeout_ms):
        result = super().dma_transfer(tx_bytes, rx_len, timeout_ms)
        if not self.loopback:
            for key, enabled in self.faults.items():
                if enabled:
                    self.counters[key] ^= 1
            if self.cell:
                row, col = self.cell
                off = (row * self.dim + col) * 4
                data = bytearray(result["rx_bytes"])
                value, = struct.unpack_from("<i", data, off)
                struct.pack_into("<i", data, off, value + 1)
                result["rx_bytes"] = bytes(data)
                self.counters["rx_crc"] = runner.zlib.crc32(data)
        return result


class TestKv260ZeroFalsePositive(unittest.TestCase):

    def test_01_wx_stimulus_scales_with_dim_and_matrix_values(self):
        s16 = runner.build_gemm_wx_dma_stimulus(16)
        s144 = runner.build_gemm_wx_dma_stimulus(144)
        self.assertEqual(s16["dma_payload_bytes"], 4608)
        self.assertEqual(s144["dma_payload_bytes"], 373248)
        self.assertNotEqual(s16["dma_payload_bytes"], s144["dma_payload_bytes"])
        self.assertEqual(s16["golden_max_slice_lsb_error"], 0)
        self.assertEqual(s144["golden_max_slice_lsb_error"], 0)

        W2, X2 = runner.generate_deterministic_wx(16, seed_offset=3)
        s16_alt = runner.build_gemm_wx_dma_stimulus(16, W=W2, X=X2)
        self.assertNotEqual(s16["tx_bytes"], s16_alt["tx_bytes"])

    def test_02_xor_pattern_isolated_to_loopback(self):
        loop_tx = runner.build_loopback_xor_pattern()
        gemm_tx = runner.build_gemm_wx_dma_stimulus(16)["tx_bytes"]
        self.assertEqual(len(loop_tx), 2304)
        self.assertNotEqual(len(loop_tx), len(gemm_tx))
        self.assertNotEqual(loop_tx, gemm_tx[:2304])

    def test_03_echo_zero_compute_mock_strictly_rejected(self):
        mock = EchoZeroComputeMockBackend()
        for cfg in (
            {"s2mm_int32_matrix_protocol": "PACKED_LE_INT32"},
            {"s2mm_int32_matrix_protocol": "BLOCKED_NO_S2MM_INT32_PORT_IN_V25_RTL"},
        ):
            res16 = runner.verify_fpga_gemm_dim_on_backend(mock, cfg, dim=16)
            self.assertTrue(res16["status"].startswith("FAIL_"), f"Unexpected pass: {res16}")
            self.assertTrue(res16["echo_detected"])
        loop_res = runner.verify_stage2b_loopback_on_backend(mock, {})
        self.assertTrue(loop_res["status"].startswith("FAIL_"), f"Unexpected loopback pass: {loop_res}")

    def test_04_corrupted_int32_output_element_rejected(self):
        mock = BitTrueHardwareMockBackend(dim=16, corrupt_int32_cell=(5, 7))
        cfg = {"s2mm_int32_matrix_protocol": "PACKED_LE_INT32"}
        res = runner.verify_fpga_gemm_dim_on_backend(mock, cfg, dim=16)
        self.assertEqual(res["status"], "FAIL_INT32_MATRIX_MISMATCH")
        self.assertEqual(res["int32_matrix_comparison"]["mismatches"], 1)
        self.assertEqual(res["int32_matrix_comparison"]["max_lsb_error"], 1)

    def test_05_wrong_digest_rows_or_macs_rejected(self):
        cfg = {"s2mm_int32_matrix_protocol": "PACKED_LE_INT32"}
        for kw in ({"corrupt_digest": True}, {"corrupt_macs": True}, {"corrupt_rows": True}):
            mock = BitTrueHardwareMockBackend(dim=16, **kw)
            res = runner.verify_fpga_gemm_dim_on_backend(mock, cfg, dim=16)
            self.assertEqual(res["status"], "FAIL_ECHO_OR_COUNTER_DIGEST_MISMATCH", f"Failed on {kw}: {res}")

    def test_06_dma_timeout_triggers_reset_recovery(self):
        mock = HungDmaMockBackend()
        cfg = {"s2mm_int32_matrix_protocol": "PACKED_LE_INT32"}
        res = runner.verify_fpga_gemm_dim_on_backend(mock, cfg, dim=16, timeout_ms=25)
        self.assertEqual(res["status"], "FAIL_DMA_TIMEOUT_OR_FAULT")
        self.assertTrue(res["recovery_reset_issued"])

    def test_07_report19_bitstream_filename_and_sha256_enforced(self):
        with tempfile.TemporaryDirectory() as td:
            bad_file = os.path.join(td, "wrong_name.bit.bin")
            with open(bad_file, "wb") as f:
                f.write(b"not_the_real_bitstream")
            att = runner.stage1_fpga_attestation("hocs_lightforge_v25", dry_run=False, bit_bin_override=bad_file)
            self.assertEqual(att["status"], "FAIL_BITSTREAM_ATTESTATION_MISMATCH")
            self.assertFalse(att["filename_verified"])
            self.assertFalse(att["sha256_verified"])

    def test_08_v25_blocked_honesty_and_full_16_144_int32_pass(self):
        # 1) Honest BLOCKED status when S2MM INT32 port is absent (current v2.5 RTL)
        mock_v25 = BitTrueHardwareMockBackend(dim=16)
        cfg_v25 = {"s2mm_int32_matrix_protocol": "BLOCKED_NO_S2MM_INT32_PORT_IN_V25_RTL"}
        res_blk = runner.verify_fpga_gemm_dim_on_backend(mock_v25, cfg_v25, dim=16)
        self.assertEqual(res_blk["status"], "BLOCKED_NO_S2MM_INT32_PORT_IN_V25_RTL")
        self.assertEqual(res_blk["tiler_counters_and_digest_status"], "PASS_TILER_COUNTERS_AND_DIGEST")

        # 2) Full 16x16 & 144x144 pass when S2MM INT32 matrix port + Loopback both match 0 LSB
        cfg_full = {
            "s2mm_int32_matrix_protocol": "PACKED_LE_INT32",
            "loopback_xor_mask_a_byte": 0xA5,
            "loopback_xor_mask_b_byte": 0x5A,
        }
        for d in (16, 144):
            mock_ok = BitTrueHardwareMockBackend(dim=d)
            lb = runner.verify_stage2b_loopback_on_backend(mock_ok, cfg_full)
            self.assertEqual(lb["status"], "PASS_LOOPBACK_TRANSPORT")
            res_ok = runner.verify_fpga_gemm_dim_on_backend(mock_ok, cfg_full, dim=d)
            self.assertEqual(res_ok["status"], "PASS_MOCK_INT32_EXACT")
            self.assertEqual(res_ok["execution"], "MOCK")
            self.assertEqual(res_ok["int32_matrix_comparison"]["mismatches"], 0)
            self.assertEqual(res_ok["int32_matrix_comparison"]["max_lsb_error"], 0)


if __name__ == "__main__":
    unittest.main()
