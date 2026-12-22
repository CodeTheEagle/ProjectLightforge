# Physical Verification, Hardware Artifacts & Live KV260 Bring-Up Dossier

> **Strict Honesty & Scope Notice:** This dossier separates **(A) real compiled FPGA bitstreams, fabricated bare PCB, and manufacturing CAM/CAD files that physically exist today** (cryptographically attested by SHA-256 in [`reports/19_physical_artifacts_sha256_and_drc_attestation.txt`](../reports/19_physical_artifacts_sha256_and_drc_attestation.txt)) from **(B) pending live optical/board bench measurements**. Zero raw binaries, Gerbers, or GDSII layouts are exposed publicly.

---

## 1. Real Compiled & Fabricated Assets Existing Today (SHA-256 Attested)

Auditors reviewing under NDA can verify every binary bit-for-bit against [`reports/19_physical_artifacts_sha256_and_drc_attestation.txt`](../reports/19_physical_artifacts_sha256_and_drc_attestation.txt):

| Artifact Class | Deliverable Inventory (Private Data Room) | Size / Status |
| :--- | :--- | :--- |
| **Full-SoC V2.5 FPGA Overlay (`250 MHz`)** | `kv260_full_soc_v25.bit` / `.bit.bin` / `.xsa` / `.hwh` / `.dtsi` | `3.99 MB` `.bit`, `1.81 MB` `.xsa`, `WNS +0.079 ns`, `0 / 51,685` fail |
| **Base 288-Bit Optical Bridge Overlay** | `kv260_hocs_288.bit` / `.bit.bin` / `.xsa` | `3.52 MB` `.bit`, `WNS +0.170 ns` |
| **`HOCS Vexis` IDF Silicon Moat Overlay** | `kv260_vexis_idf_enclave.bit` / `.bit.bin` / `.xsa` | `3.62 MB` `.bit`, `0` cross-moat cells, `WNS +0.119 ns` |
| **Rev 1 4-Layer FR-4 Carrier PCB** | **16 Gerber/Excellon CAM layers + factory `FlyingProbeTesting.json`** | Bare Rev 1 PCB physically fabricated (`210 KB` Flying-Probe data) |
| **200 mm Photonic GDSII & 3D Co-Package** | Single-die (`8.29 MB`), `126`-die full-wafer (`8.34 MB`), 3D VIPPO `.STEP` (`131 KB`) | **`9/10` KLayout DRC rule decks clean (`0` errors)**; localized `x=6132 um` stitch-corridor slivers queued pre-MPW |

---

## 2. Transparent Physical Verification Boundary

| Layer | Status Today | Remaining Milestone |
| :--- | :---: | :--- |
| **Digital Control Plane (`xck26` FPGA)** | **Routed & Bitstream-Compiled** (`250 MHz` V2.5 + TITAN Rev-2 + `140/140` SDF Slow/Fast) | Live KV260 power-on & `kv260_live_bench_runner.py` signed JSON archive |
| **Rev 1 4-Layer FR-4 Carrier PCB** | **Bare Board Fabricated + Flying-Probe CAM** | SMT component population & oscilloscope power-rail captures |
| **Photonic Die & Thin-Film Stack** | **GDSII + 3D STEP + 2D/3D Multiphysics** (`CalculiX`, `Ngspice`, `Helmholtz`, `Poisson`) | Coupon ellipsometry (`n, k, dn/dT`), final `x=6132 um` DRC cleanup & `200 mm` MPW run |
| **End-to-End Optical Compute** | **Pre-Tapeout `16/16` Open Proofs** ([`reproduce_oxpu_verification.py`](../benchmarks/reproduce_oxpu_verification.py)) | Physical optical matrix bench measurement with live `850 nm` laser + PD |

---

## 3. Reproducible 5-Minute Live KV260 Qualification Protocol

Our pure-stdlib runner [`benchmarks/kv260_live_bench_runner.py`](../benchmarks/kv260_live_bench_runner.py) runs **6 end-to-end qualification stages** on any stock Ubuntu/PetaLinux AMD Kria KV260 board (no custom kernel forks, no extra pip installs):

1. **Copy overlay & verify SHA-256 against Report `19`:**
   ```bash
   sudo cp kv260_full_soc_v25.bit.bin hocs_lightforge_v25.dtsi shell.json /lib/firmware/xilinx/hocs_lightforge_v25/
   sha256sum /lib/firmware/xilinx/hocs_lightforge_v25/kv260_full_soc_v25.bit.bin
   ```
2. **Load hardware overlay via standard AMD `xmutil`:**
   ```bash
   sudo xmutil unloadapp
   sudo xmutil loadapp hocs_lightforge_v25
   ```
3. **Run the 6-stage hardware qualification script:**
   ```bash
   sudo python3 benchmarks/kv260_live_bench_runner.py --app hocs_lightforge_v25 --out kv260_live_bench_signoff.json
   ```
   Stages executed:
   - **Stage 1 (`fpga_attestation`):** Confirms `/sys/class/fpga_manager/fpga0/state == operating` and hashes loaded `.bit.bin`.
   - **Stage 2 (`mmio_latency_crc32`):** Times `1,000` live UIO/AXI reads (`p50 / p99 / p99.9` ns) and verifies `288-bit` IEEE 802.3 `CRC32` (`0x8B77FFAA`).
   - **Stage 3 (`fpga_gemm_dispatch`):** Strictly separates `golden_reference_prep` (builds `2,304`-byte `144B`-aligned `64 x 288-bit` Dual-Rail stimulus + signed `INT8` `+8*sum(X)` golden reference) from `fpga_hardware_compute` (transfers stimulus into PL via `PYNQ` `MM2S/S2MM` AXI DMA, reads back returned Dual-Rail beats plus HW `tx_crc`, `rx_crc`, `gemm_rows`, `gemm_macs`, and `gemm_digest` using the private runtime `--board-cfg` profile, and compares against the Python golden reference). Sets `PASS_FPGA_SILICON_VERIFIED` **only** when real FPGA hardware executes with `0` mismatches.
   - **Stage 4 (`helios_lazarus_probe`):** Reads live `Mod-360` PID residual and `4-district` failover mask registers.
   - **Stage 5 (`xadc_sysmon_thermal`):** Reads live Linux `IIO` junction temperature (`in_temp0_ps_temp_*`).
   - **Stage 6 (`signed_certificate`):** Emits a timestamped JSON certificate carrying a SHA-256 payload digest.

4. **Host preflight self-test (no hardware required):**
   ```bash
   python benchmarks/kv260_live_bench_runner.py --dry-run
   ```
   Verified locally (`exit code 0`, `overall_status: DRYRUN_HOST_MATH_ONLY_NOT_HARDWARE`, `fpga_compute_status: DRYRUN_LOOPBACK_NOT_PHYSICAL_FPGA`, `golden_math_selftest: PASS`). When invoked without `--dry-run` in an environment lacking physical KV260 hardware, the runner strictly enforces **`exit code 2`** (`overall_status: FAIL_NO_PHYSICAL_HARDWARE`, `fpga_compute_status: SKIPPED_NO_HARDWARE`).
