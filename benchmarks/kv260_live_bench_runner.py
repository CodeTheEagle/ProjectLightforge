"""
HOCS Integrated - Kria KV260 Live Hardware Bring-Up & Telemetry Runner
======================================================================
Run directly on an AMD Xilinx Kria KV260 board running Ubuntu/PetaLinux
with the signed `kv260_full_soc_v25.bit.bin` overlay loaded via `xmutil`.

Produces a timestamped JSON + text hardware verification log for live bench sign-off.
Note: Requires physical KV260 hardware (not a simulator).
"""

import argparse
import json
import mmap
import os
import subprocess
import time
from datetime import datetime, timezone


def run_cmd(cmd: list[str]) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        return r.returncode, (r.stdout + r.stderr).strip()
    except Exception as exc:
        return -1, str(exc)


def probe_uio_window(uio_dev: str, map_size: int = 0x1000) -> dict:
    if not os.path.exists(uio_dev):
        return {"status": "SKIPPED_NO_HARDWARE", "device": uio_dev}
    with open(uio_dev, "r+b", buffering=0) as f:
        mm = mmap.mmap(f.fileno(), map_size, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE)
        t0 = time.perf_counter_ns()
        w0 = int.from_bytes(mm[0:4], "little")
        w1 = int.from_bytes(mm[4:8], "little")
        t1 = time.perf_counter_ns()
        mm.close()
    return {
        "status": "READ_OK",
        "device": uio_dev,
        "word0_hex": f"0x{w0:08X}",
        "word1_hex": f"0x{w1:08X}",
        "mmio_read_ns": t1 - t0,
    }


def main():
    ap = argparse.ArgumentParser(description="HOCS KV260 Live Hardware Bench Verification Runner")
    ap.add_argument("--app", default="hocs_lightforge_v25", help="xmutil firmware app name")
    ap.add_argument("--uio", default="/dev/uio0", help="UIO device node for AXI control plane")
    ap.add_argument("--out", default="kv260_live_bench_signoff.json", help="Output JSON report path")
    args = ap.parse_args()

    rc_list, out_list = run_cmd(["xmutil", "listapps"])
    uio_info = probe_uio_window(args.uio)
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "host_uname": os.uname().nodename if hasattr(os, "uname") else os.environ.get("COMPUTERNAME", "unknown"),
        "xmutil_rc": rc_list,
        "xmutil_listapps": out_list[:500],
        "uio_probe": uio_info,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
