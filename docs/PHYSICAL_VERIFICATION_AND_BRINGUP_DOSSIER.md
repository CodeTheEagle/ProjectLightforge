# Physical Verification, Hardware Artifacts & Live KV260 Bring-Up Dossier

> **Strict Honesty & Scope Notice:** This dossier separates **(A) real compiled FPGA bitstreams, fabricated bare PCB, and manufacturing CAM/CAD files that physically exist today** (cryptographically attested by SHA-256 in [`reports/19_physical_artifacts_sha256_and_drc_attestation.txt`](../reports/19_physical_artifacts_sha256_and_drc_attestation.txt)) from **(B) pending live optical/board bench measurements**. Zero raw binaries, Gerbers, or GDSII layouts are exposed publicly.

---

## 1. Real Compiled & Fabricated Assets Existing Today (SHA-256 Attested)

Auditors reviewing under NDA can verify every binary bit-for-bit against [`reports/19_physical_artifacts_sha256_and_drc_attestation.txt`](../reports/19_physical_artifacts_sha256_and_drc_attestation.txt):

| Artifact Class | Deliverable Inventory (Private Data Room) | Size / Status |
| :--- | :--- | :--- |
| **Full-SoC V2.5 FPGA Overlay (`250 MHz`, Historical Baseline)** | `kv260_full_soc_v25.bit` / `.bit.bin` / `.xsa` / `.hwh` / `.dtsi` | `3.99 MB` `.bit`, `1.81 MB` `.xsa`, `WNS +0.079 ns`, `0 / 51,685` fail ([`reports/04`](../reports/04_full_soc_v25_scorecard.txt), [`reports/19`](../reports/19_physical_artifacts_sha256_and_drc_attestation.txt)) |
| **Full-SoC V2.5 (`B251223A`) Exact-INT32 Qualification Build (`250 MHz`)** | Sealed `.bit` / `.bit.bin` / `.xsa` / `.hwh` + `manifest.json` (Private NDA) | `WNS +0.017 ns`, `WHS +0.011 ns`, `0 / 74,401` fail, `37,261 / 37,261` routed nets, `0` DRC errors, Slow `54/54` & Fast `54/54` post-route SDF ([`reports/20`](../reports/20_v25_b251223a_vivado_and_postroute_sdf_signoff.txt)) |
| **Base 288-Bit Optical Bridge Overlay** | `kv260_hocs_288.bit` / `.bit.bin` / `.xsa` | `3.52 MB` `.bit`, `WNS +0.170 ns` |
| **`HOCS Vexis` IDF Silicon Moat Overlay** | `kv260_vexis_idf_enclave.bit` / `.bit.bin` / `.xsa` | `3.62 MB` `.bit`, `0` cross-moat cells, `WNS +0.119 ns` |
| **Rev 1 4-Layer FR-4 Carrier PCB** | **16 Gerber/Excellon CAM layers + factory `FlyingProbeTesting.json`** | Bare Rev 1 PCB physically fabricated (`210 KB` Flying-Probe data) |
| **200 mm Photonic GDSII & 3D Co-Package** | Single-die (`8.29 MB`), `126`-die full-wafer (`8.34 MB`), 3D VIPPO `.STEP` (`131 KB`) | **`9/10` KLayout DRC rule decks clean (`0` errors)**; localized `x=6132 um` stitch-corridor slivers queued pre-MPW |

---

## 2. Transparent Physical Verification Boundary

| Layer | Status Today | Remaining Milestone |
| :--- | :---: | :--- |
| **Digital Control Plane (`xck26` FPGA)** | **Routed & Bitstream-Compiled** (`250 MHz` V2.5 `B251223A` `WNS +0.017 ns` / `WHS +0.011 ns` / `0` DRC + Slow/Fast `54/54` SDF; `51/51` tests & `20,992` INT32 cells in simulated-driver) | **PENDING:** Live KV260 power-on, active build-ID verification & hardware DMA JSON report (`fpga_verified` remains `false`) |
| **Rev 1 4-Layer FR-4 Carrier PCB** | **Bare Board Fabricated + Flying-Probe CAM** | SMT component population & oscilloscope power-rail captures |
| **Photonic Die & Thin-Film Stack** | **GDSII + 3D STEP + 2D/3D Multiphysics** (`CalculiX`, `Ngspice`, `Helmholtz`, `Poisson`) | Coupon ellipsometry (`n, k, dn/dT`), final `x=6132 um` DRC cleanup & `200 mm` MPW run |
| **End-to-End Optical Compute** | **Pre-Tapeout `16/16` Open Proofs** ([`reproduce_oxpu_verification.py`](../benchmarks/reproduce_oxpu_verification.py)) | Physical optical matrix bench measurement with live `850 nm` laser + PD |

---

## 3. OXPU v2.5 verification

Python 3.10+ and its standard library suffice. The public commands never load an overlay or write registers. Use a new JSON output path for each run. Host checks and simulation are documented in the [README](../README.md).

```text
python benchmarks/kv260_live_bench_runner.py --board-cfg PROFILE.json --bit-bin APPROVED.bit.bin --hwh DESIGN.hwh --out preflight.json
```

Supply the actual approved filename from report 19 for the original image. Without an override the runner searches under the selected firmware app. This check applies to the original image only. A separately identified build requires its own approved artifact set and a trusted active-design observation. Never use mock packets on a board.

The legacy read-only profile requires version 1, device name, map_bytes, a dictionary of unique aligned offsets, hwh_sha256, max_transfer_bytes, s2mm_int32_matrix_protocol set to UNSUPPORTED and both loopback_xor_mask_a_byte and loopback_xor_mask_b_byte. Missing, duplicate and unknown fields fail validation. Keep profile values private. A separate authorized adapter must check the actual device, overlay and platform dependencies before live use.

Reports contain schema, mode (HOST, MOCK or READ_ONLY), dims, fpga_verified, optical_verified, overall_status, result and report_sha256. Both physical flags remain false. The digest covers sorted compact JSON without the digest field and provides no signature. Host and mock results use per_dim. Read-only preflight includes matrix_readback. No physical stage is implied by a host pass.

| Exit | Meaning |
|---:|---|
| 0 | PASS_HOST or PASS_MOCK |
| 1 | Numerical or host comparison failure |
| 2 | Invalid arguments or occupied output file |
| 3 | BLOCKED_ACTIVE_DESIGN_UNVERIFIED or unsupported feature |
| 4 | FAIL_CONFIG_MISSING or FAIL_CONFIG_INVALID |
| 5 | Bitstream, metadata or identity mismatch |
| 6 | Transport, DMA or counter failure |
| 7 | NO_HARDWARE |

The public test suite includes the eight original scenarios and 38 additional cases (`46/46` public tests), complemented by `5/5` private v2.5 qualification tests (`51/51` total) and `20,992` exact INT32 cells (`256` for `16×16` + `20,736` for `144×144`) verified in a boardless `SIMULATED_DRIVER` environment (documented in [`reports/20_v25_b251223a_vivado_and_postroute_sdf_signoff.txt`](../reports/20_v25_b251223a_vivado_and_postroute_sdf_signoff.txt)). Saturated CPU partial products or simulated-driver passes never count as physical FPGA (`fpga_verified = false`) or optical (`optical_verified = false`) evidence; both remain `PENDING` live hardware and optical bench testing.
