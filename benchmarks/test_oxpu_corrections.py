"""Synthetic inputs only. No board files, private mappings or credentials."""
from pathlib import Path
import hashlib
import json
import random
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

import kv260_live_bench_runner as r
import oxpu_model as m
import oxpu_guard as g

SEEDS = (260, 20261222)


class Arithmetic(unittest.TestCase):
    def exact(self, w, x, expected):
        n = len(w)
        tx = m.encode(n, w, x)
        raw, *_ = m.simulate(n, tx, 0, 0)
        self.assertEqual(struct.unpack(f"<{n*n}i", raw), tuple(v for row in expected for v in row))
        res = r.verify_fpga_gemm_dim_on_backend(m.MockBackend(n), r.MOCK_PROFILE, n, W=w, X=x)
        self.assertEqual(res["status"], "PASS_MOCK_INT32_EXACT")
        self.assertEqual(res["int32_matrix_comparison"]["elements_compared"], n*n)

    def test_min_16(self):
        a = [[-128]*16]*16
        self.exact(a, a, [[262144]*16]*16)

    def test_min_144(self):
        a = [[-128]*144]*144
        self.exact(a, a, [[2359296]*144]*144)

    def test_max_and_opposite(self):
        a = [[127]*16]*16
        self.exact(a, a, [[258064]*16]*16)
        self.exact(a, [[-128]*16]*16, [[-260096]*16]*16)

    def test_zero(self):
        a = [[0]*16]*16
        self.exact(a, a, a)

    def test_identity_and_mixed(self):
        a = [[-128,127,0,-1]*4]*16
        self.exact(a, [[int(i == j) for i in range(16)] for j in range(16)], a)

    def test_seeds(self):
        for seed, n in zip(SEEDS, m.DIMS):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                a, b = [[[rng.randint(-128,127) for _ in range(n)] for _ in range(n)] for _ in range(2)]
                y = [[sum(u*v for u,v in zip(row,col)) for col in zip(*b)] for row in a]
                self.exact(a, b, y)

    def test_int8(self):
        for bad in (128, -129, 0.0, True, None):
            for k in (0,1):
                args = r.generate_deterministic_wx(16)
                args[k][0][0] = bad
                with self.assertRaises(ValueError):
                    r.build_gemm_wx_dma_stimulus(16, *args)

    def test_incomplete(self):
        a, b = r.generate_deterministic_wx(16)
        for w,x in ((None,b),(a,None),(a[:-1],b),(a,[[]]*16)):
            with self.assertRaises(ValueError):
                r.build_gemm_wx_dma_stimulus(16,w,x)

    def test_dimensions(self):
        for n in (17,0,-16,True,16.0,32):
            for f,args in ((m.encode,(n,[],[])), (m.decode,(n,b"")),
                           (r.build_gemm_wx_dma_stimulus,(n,)),
                           (r.verify_fpga_gemm_dim_on_backend,(None,{},n))):
                with self.assertRaises(ValueError):
                    f(*args)
        with self.assertRaises(ValueError):
            r.compare_int32_matrix_against_golden(b"", b"", [[1]*17]*17)

    def test_duplicates(self):
        for value in ("16,16", "16,,144", "", "144,16,144"):
            with self.assertRaises(ValueError):
                r.parse_dims(value)
        with self.assertRaises(ValueError):
            r.stage3_fpga_gemm_suite([16,16],True,None,None,500)

    def test_activation(self):
        for shift in range(16):
            for scaled in (-129,-128,-65,-64,-63,-1,0,1,127,128):
                val = scaled * 2**shift + 2**shift-1
                expected = [max(-128,min(127,scaled)), max(0,min(127,scaled)),
                            0 if scaled <= -64 else scaled//4 if scaled < 0 else min(127,scaled)]
                for mode, value in enumerate(expected):
                    self.assertEqual(m.quantize(val,mode,shift),value)
                    self.assertEqual(r.reference_activation(val,mode,shift),value)
        for pair in ((0,16),(0,-1),(3,2),(True,1)):
            with self.assertRaises(ValueError):
                m.quantize(1,*pair)

    def test_corrupted_input(self):
        tx = m.encode(16,*r.generate_deterministic_wx(16))
        backend = m.MockBackend(16)
        backend.configure_bridge_and_hub(False)
        for damaged in (tx[:-1],bytes([tx[0]^1])+tx[1:],tx[36:]+tx[:36],bytes(len(tx))):
            with self.assertRaises(ValueError):
                backend.dma_transfer(damaged,1024,500)

    def test_model_without_oracle(self):
        w, x = r.generate_deterministic_wx(16)
        tx = m.encode(16,w,x)
        with patch.object(r,"reference",side_effect=AssertionError):
            raw, rows, macs, digest = m.simulate(16,tx,0,1)
            self.assertEqual((rows,macs),(16,128*20736))
            self.assertEqual(struct.unpack_from("<i",raw)[0],sum(w[0][k]*x[k][0] for k in range(16)))


class Fault(m.MockBackend):
    def __init__(self, fault):
        super().__init__(16)
        self.fault = fault

    def dma_transfer(self,*args):
        old = self.read_counters()
        res = super().dma_transfer(*args)
        if self.fault in self.counters:
            self.counters[self.fault] ^= 1
        elif self.fault == "stale":
            for key in ("beats","rows","macs","digest"):
                self.counters[key] = old[key]
        elif self.fault == "zero":
            res["rx_bytes"] = bytes(res["transferred"])
            self.counters["rx_crc"] = zlib.crc32(res["rx_bytes"])
        elif self.fault == "short":
            res["transferred"] -= 1
        elif self.fault == "missing":
            del res["sent"]
        return res


class Transport(unittest.TestCase):
    def test_zero_loopback(self):
        res = r.verify_stage2b_loopback_on_backend(Fault("zero"),r.MOCK_PROFILE)
        self.assertTrue(res["rx_crc_ok"])
        self.assertFalse(res["payload_ok"])
        self.assertEqual(res["status"],"FAIL_LOOPBACK_TRANSPORT")

    def test_masks(self):
        for val in (None, True, -1, 256):
            cfg = dict(r.MOCK_PROFILE,loopback_xor_mask_a_byte=val)
            self.assertEqual(r.verify_stage2b_loopback_on_backend(None,cfg)["status"],
                             "FAIL_LOOPBACK_CONFIGURATION")

    def test_tx_crc(self):
        self.check_crc("tx_crc","rx_crc")

    def test_rx_crc(self):
        self.check_crc("rx_crc","tx_crc")

    def check_crc(self, key, other):
        for res in (r.verify_stage2b_loopback_on_backend(Fault(key),r.MOCK_PROFILE),
                    r.verify_fpga_gemm_dim_on_backend(Fault(key),r.MOCK_PROFILE,16)):
            self.assertTrue(res["status"].startswith("FAIL_"))
            self.assertFalse(res[key+"_ok"])
            self.assertTrue(res[other+"_ok"])

    def test_stale_output(self):
        res = r.verify_fpga_gemm_dim_on_backend(Fault("stale"),r.MOCK_PROFILE,16)
        self.assertFalse(res["beats_ok"])
        self.assertTrue(res["status"].startswith("FAIL_"))

    def test_short_dma(self):
        for fault in ("short","missing"):
            res = r.verify_stage2b_loopback_on_backend(Fault(fault),r.MOCK_PROFILE)
            self.assertEqual(res["status"],"FAIL_DMA_BYTE_COUNT")

    def test_unsupported_protocol(self):
        for cfg in ({},{"s2mm_int32_matrix_protocol":"unknown"}):
            self.assertEqual(r.verify_fpga_gemm_dim_on_backend(None,cfg,16)["status"],r.BLOCKED)
        self.assertEqual(r.verify_fpga_gemm_dim_on_backend(g.GuardedDMA(None,1),
                                                          r.MOCK_PROFILE,16)["status"],r.BLOCKED)

    def test_wraparound(self):
        dev = m.MockBackend(16)
        for key in ("rows","beats","macs"):
            dev.counters[key] = 0xffffffff
        self.assertEqual(r.verify_fpga_gemm_dim_on_backend(dev,r.MOCK_PROFILE,16)["status"],
                         "PASS_MOCK_INT32_EXACT")


class FakeDriver:
    def __init__(self, fail=""):
        self.fail = fail
        self.released = self.allocated = self.resets = 0

    def allocate(self,n):
        if self.allocated and self.fail == "allocate":
            raise MemoryError
        self.allocated += 1
        return bytearray(n)

    def prepare(self,tx,rx,data):
        tx[:] = data

    def start_rx(self,rx):
        self.rx = rx

    def start_tx(self,tx):
        if self.fail == "start":
            raise OSError
        self.tx = tx

    def both_completed_without_error(self):
        return self.fail not in ("timeout","reset","busy","exception")

    def actual_counts(self):
        return len(self.tx),len(self.rx)-int(self.fail=="short")

    def read_rx(self,rx):
        if self.fail == "read":
            raise OSError
        return bytes(rx)

    def reset_both(self):
        self.resets += 1
        if self.fail == "exception":
            raise OSError

    def reset_complete(self):
        return self.fail != "reset"

    def both_quiescent(self):
        return self.fail != "busy"

    def release(self,buf):
        self.released += 1


class Dma(unittest.TestCase):
    def test_capacity_before_allocation(self):
        driver = FakeDriver()
        with self.assertRaises(ValueError):
            g.GuardedDMA(driver,8192).dma_transfer(bytes(373248),82944,500)
        self.assertEqual(driver.allocated,0)

    def test_timeout_recovery(self):
        driver = FakeDriver("timeout")
        dma = g.GuardedDMA(driver,8192)
        res = dma.dma_transfer(b"x",8,10)
        self.assertTrue(res["recovered"])
        self.assertEqual((driver.resets,driver.released),(1,2))
        driver.fail = ""
        self.assertTrue(dma.dma_transfer(b"x",8,100)["dma_ok"])

    def test_failed_reset_or_still_busy(self):
        for fail in ("reset","busy","exception"):
            driver = FakeDriver(fail)
            dma = g.GuardedDMA(driver,8192)
            self.assertFalse(dma.dma_transfer(b"x",8,10)["recovered"])
            self.assertFalse(dma.dma_transfer(b"x",8,10)["dma_ok"])
            self.assertEqual((driver.allocated, driver.released, driver.resets),(2,0,1))

    def test_exception_cleanup(self):
        for fail in ("allocate","start","read","short"):
            driver = FakeDriver(fail)
            res = g.GuardedDMA(driver,8192).dma_transfer(b"x",8,100)
            self.assertFalse(res["dma_ok"])
            self.assertEqual(driver.released,driver.allocated)
            if fail == "short":
                self.assertEqual(res["error"],"FAIL_DMA_BYTE_COUNT")

    def test_deadline(self):
        for invalid in (0,-1,True,60001):
            with self.assertRaises(ValueError):
                g.GuardedDMA(None,1).dma_transfer(b"x",1,invalid)


class Config(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.cfg, self.hwh = root/"test.json",root/"test.xml"
        self.hwh.write_bytes(b'<ROOT><PARAMETER NAME="C_SG_LENGTH_WIDTH" VALUE="13"/></ROOT>')
        self.doc = dict(r.MOCK_PROFILE,version=1,device="synthetic",map_bytes=32,
                        offsets={"sample":0},max_transfer_bytes=8191,
                        s2mm_int32_matrix_protocol="UNSUPPORTED",
                        hwh_sha256=hashlib.sha256(self.hwh.read_bytes()).hexdigest())
        self.cfg.write_text(json.dumps(self.doc))
        self.bit = root/r.EXPECTED_V25_BIT_BIN_FILENAME

    def check(self,present=True,**kwargs):
        return g.preflight(self.cfg,lambda:dict(status="FILE_MATCH_ONLY"),
                           self.hwh,"synthetic",present=present,**kwargs)["status"]

    def test_bit_missing(self):
        self.assertEqual(r.stage1_fpga_attestation("",False,self.bit)["status"],
                         "FAIL_BITSTREAM_MISSING")

    def test_bit_wrong(self):
        self.bit.write_bytes(bytes(r.EXPECTED_V25_BIT_BIN_BYTES))
        self.assertEqual(r.stage1_fpga_attestation("",False,self.bit)["status"],
                         "FAIL_BITSTREAM_ATTESTATION_MISMATCH")
        self.assertEqual(r.approved_loopback(self.cfg,self.bit,self.hwh,None,None)["status"],
                         "FAIL_BITSTREAM_ATTESTATION_MISMATCH")

    def test_missing_config(self):
        self.assertEqual(r.approved_loopback(None,None,None,None,None)["status"],"FAIL_CONFIG_MISSING")

    def test_invalid_configuration(self):
        for change in (dict(offsets={"x":1}),dict(offsets={"a":32}),dict(offsets={"a":-4}),
                       dict(map_bytes=True),dict(extra=True),dict(loopback_xor_mask_a_byte=None),
                       dict(s2mm_int32_matrix_protocol=r.PACKED),dict(max_transfer_bytes=1)):
            self.cfg.write_text(json.dumps(dict(self.doc,**change)))
            self.assertEqual(self.check(),"FAIL_CONFIG_INVALID")
        for invalid in ('{"a":1,"a":2}',"[]","{"):
            self.cfg.write_text(invalid)
            self.assertEqual(self.check(),"FAIL_CONFIG_INVALID")

    def test_no_board(self):
        self.assertEqual(self.check(False),"NO_HARDWARE")

    def test_identity(self):
        self.assertEqual(self.check(),"BLOCKED_ACTIVE_DESIGN_UNVERIFIED")
        evidence = dict(approved_profile_hash=g.profile_hash(self.doc),
                        approved_hwh_hash=self.doc["hwh_sha256"],active_bit_hash="synthetic",
                        device="synthetic",map_bytes=32,capacity=8191)
        self.assertEqual(self.check(evidence=g.Evidence(**evidence)),"PREFLIGHT_MATCH_ONLY")
        for field in ("device","active_bit_hash","approved_profile_hash","approved_hwh_hash",
                      "map_bytes","capacity"):
            bad = dict(evidence)
            bad[field] = 1 if type(bad[field]) is int else "wrong"
            self.assertTrue(self.check(evidence=g.Evidence(**bad)).startswith("FAIL_"))

    def test_metadata(self):
        self.cfg.write_text(json.dumps(dict(self.doc,max_transfer_bytes=8192)))
        self.assertEqual(self.check(),"FAIL_METADATA_MISMATCH")
        self.hwh.write_bytes(b"wrong")
        self.assertEqual(self.check(),"FAIL_METADATA_MISMATCH")

    def test_codes_and_digest(self):
        for name, code in (("PASS_HOST",0),("FAIL_INT32_MATRIX_MISMATCH",1),(r.BLOCKED,3),
                           ("FAIL_CONFIG_INVALID",4),("FAIL_BITSTREAM_MISSING",5),
                           ("FAIL_DMA_RECOVERY",6),("NO_HARDWARE",7)):
            self.assertEqual(r.exit_code(name),code)
        out = self.cfg.parent/"report.json"
        self.assertEqual(r.main(["--mock","--dims","16","--out",str(out)]),0)
        report = json.loads(out.read_text())
        digest = report.pop("report_sha256")
        self.assertEqual(digest,hashlib.sha256(json.dumps(report,sort_keys=True,separators=(",",":")).encode()).hexdigest())
        self.assertFalse(report["fpga_verified"])
        self.assertFalse(report["optical_verified"])


    def test_quarantined_driver_stays_blocked(self):
        driver = FakeDriver("reset")
        g.GuardedDMA(driver,8192).dma_transfer(b"x",8,5)
        self.assertFalse(g.GuardedDMA(driver,8192).dma_transfer(b"x",8,5)["dma_ok"])
        self.assertEqual(driver.allocated,2)

    def test_no_generic_crc_on_board(self):
        backend = g.GuardedDMA(None,8192)
        self.assertEqual(r.verify_stage2b_loopback_on_backend(backend,r.MOCK_PROFILE)["status"],
                         "BLOCKED_CRC_UNAVAILABLE")

    def test_profile_gates_driver(self):
        driver = FakeDriver()
        with patch.object(r,"preflight",return_value=dict(status="FAIL_DEVICE_MISMATCH")):
            self.assertEqual(r.approved_loopback(None,None,None,None,driver)["status"],"FAIL_DEVICE_MISMATCH")
        self.assertEqual(driver.allocated,0)

    def test_transport_hook(self):
        class Synthetic(FakeDriver):
            def configure_bridge_and_hub(self,**options):
                self.done = False

            @staticmethod
            def bridge_crc(payload):
                # Synthetic convention, only for the callback boundary.
                return zlib.crc32(payload,123)

            def start_tx(self,tx):
                self.tx = tx
                self.rx[:] = bytes(v ^ (165 if i%36 < 18 else 90) for i,v in enumerate(tx))
                self.done = True

            def read_counters(self):
                if not self.done:
                    return dict(beats=0,tx_crc=0,rx_crc=0)
                return dict(beats=64, tx_crc=self.bridge_crc(self.tx), rx_crc=self.bridge_crc(self.rx))

        ok = dict(status="PREFLIGHT_MATCH_ONLY",masks=(165,90),capacity=8191)
        with patch.object(r,"preflight",return_value=ok):
            self.assertEqual(r.approved_loopback(None,None,None,None,Synthetic())["status"],
                             "PASS_LOOPBACK_TRANSPORT")

