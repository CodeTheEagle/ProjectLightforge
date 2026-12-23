<div align="center">

<img src="assets/hocs-integrated-logo.jpg" alt="HOCS Integrated - BEYOND SILICON." width="340" />

<h2>OXPU: Hybrid Optical-Electronic AI Compute Architecture</h2>

<p>
  <strong>Pre-Seed Deep-Tech Silicon &middot; Full-SoC V2.5 &amp; V3.0 TITAN Post-Route</strong><br/>
  <strong>Release:</strong> <code>v2.5.0</code> &middot;
  <strong>Founders:</strong> Muhammed Yusuf Çobanoğlu (CEO), Sinan Taşdelen (COO), Mikail Yusuf Urğun (CSO), Mert Poyraz Akcan (CTO)<br/>
  <a href="mailto:yusuf@hocsintegrated.com"><strong>yusuf@hocsintegrated.com</strong></a> &bull;
  <a href="https://hocsintegrated.com"><strong>hocsintegrated.com</strong></a>
</p>

<p>
  <a href="docs/WHITEPAPER_OXPU_OVERVIEW.md"><strong>Whitepaper</strong></a> &middot;
  <a href="docs/DATASHEET.md"><strong>Datasheet</strong></a> &middot;
  <a href="docs/ARCHITECTURE.md"><strong>Architecture</strong></a> &middot;
  <a href="docs/TITAN_V3_SCALE_OUT.md"><strong>V3.0 TITAN</strong></a> &middot;
  <a href="docs/PHYSICAL_VERIFICATION_AND_BRINGUP_DOSSIER.md"><strong>Physical Attestation</strong></a> &middot;
  <a href="docs/PHYSTAL_PHYSICAL_DIGITAL_ORCHESTRATION.md"><strong>HOCS Phystal</strong></a> &middot;
  <a href="docs/FIBRE_EVANESCENT_HETEROSTRUCTURE.md"><strong>HOCS FiBre</strong></a> &middot;
  <a href="docs/GOLDEN_RATIO_PHOTONIC_ARCHITECTURE.md"><strong>Phi-Wave</strong></a> &middot;
  <a href="docs/MODULO_RNS_ARCHITECTURE.md"><strong>HOCS Modulo</strong></a> &middot;
  <a href="docs/FIFTY_FIVE_ARCHITECTURAL_INNOVATIONS.md"><strong>55 Innovations</strong></a> &middot;
  <a href="docs/CHIP_MULTIPHYSICS_VERIFICATION.md"><strong>3D FEA &amp; SPICE</strong></a> &middot;
  <a href="benchmarks/reproduce_oxpu_verification.py"><strong>16-Suite Script</strong></a> &middot;
  <a href="docs/BENCHMARKS.md"><strong>Benchmarks</strong></a> &middot;
  <a href="docs/VERIFICATION_METHODOLOGY.md"><strong>Verification</strong></a> &middot;
  <a href="docs/FAQ_INVESTORS.md"><strong>Investor FAQ</strong></a> &middot;
  <a href="SECURITY.md"><strong>Security</strong></a>
</p>

</div>

---

> **Verification Scope &amp; Physical Hardware Status:**
> - **FPGA Digital Control Plane (`Vivado 2026.1` + `XSim SDF` + `QEMU RV64`):** Synthesized, placed, routed, and timing-closed at `250.0 MHz` for `xck26-sfvc784-2LV-c` (`Full-SoC V2.5` and 12-region `V3.0 TITAN Rev-2`).
> - **Carrier PCB &amp; KV260 Verification:** Bare Rev 1 4-layer FR-4 PCIe carrier board fabricated (`PCI-SIG Gen2` / `IPC-2152` compliant); the public runner supports host checks, software simulation and read-only preflight. Physical measurements remain pending.
> - **Photonic Die &amp; Co-Package (`CalculiX 2.21`, `Ngspice 45.2`, `SciPy` 2D Laplace &amp; `1,000`-Die Monte Carlo):** Pre-tapeout multiphysics, parasitic, and circuit simulations; no physical photonic wafer has been fabricated or optically measured on a bench yet.

### Why Project LightForge Ships in Staged, Solver-Gated Increments

Rather than publishing an unauditable monolithic drop, HOCS Integrated commits every technical milestone in verifiable stages (`RTL -> Post-Route P&amp;R -> Gate-Level SDF -> Cross-ISA QEMU -> 3D FEA/SPICE -> Open Math Harness -> Physical Bring-Up -> 200 mm MPW Tape-Out`). Each increment stays pinned to concrete solver reports (`reports/01..15`) and explicit verification tags inside the [50-Innovation Master Ledger](docs/FIFTY_ARCHITECTURAL_INNOVATIONS.md).

### Post-Route FPGA Implementation Results (AMD Vivado 2026.1 Device View; no photonic silicon measured yet)

<div align="center">
  <img src="assets/vivado_xck26_v25_routed_die.png" alt="AMD Vivado v2026.1 Post-Route Device View - Full-SoC V2.5 on xck26 at 250 MHz" width="100%" />
  <p><sub><em>Historical Full-SoC V2.5 optical-bridge baseline on <code>xck26-sfvc784-2LV-c</code> at 250 MHz (<code>WNS +0.079 ns</code>, 12,714 LUTs / 10.86%, 5 BRAM, 2.902 W; <a href="reports/04_full_soc_v25_scorecard.txt">Report 04</a>). Latest <code>B251223A</code> build with the added signed INT32 qualification lane closes at 250 MHz with <code>WNS +0.017 ns</code>, <code>WHS +0.011 ns</code>, 18,593 LUTs / 15.88%, 10 BRAM, 0 DRC errors, and 2.966 W (<a href="reports/20_v25_b251223a_vivado_and_postroute_sdf_signoff.txt">Report 20</a>). UI chrome, paths, and hierarchy labels are omitted.</em></sub></p>
</div>

<div align="center">
  <img src="assets/vivado_xck26_titan_8cluster_die.png" alt="AMD Vivado v2026.1 Post-Route Device View - V3.0 TITAN 8-Cluster Full Die across 12 Clock Regions" width="100%" />
  <p><sub><em>V3.0 TITAN 8-Cluster Full-Die Post-Route P&amp;R across all 12 Clock Regions of <code>xck26-sfvc784-2LV-c</code> (22,494 LUTs / 19.21%, 352 DSP48E2, 32 URAM288, 32 BRAM36, 0 DRC errors, 143.37 MHz Fmax). UI chrome and hierarchy labels are omitted.</em></sub></p>
</div>

| Full-SoC V2.5 Closure (250 MHz) | Gate-Level SDF &amp; Cross-ISA | Physical Security &amp; Failover | V3.0 TITAN Full-Die Post-Route |
| :---: | :---: | :---: | :---: |
| **Closed (`0 / 74,401` Fail · `B251223A`)** | **Slow `54/54` &amp; Fast `54/54` + `80/80` SDF** | **0 Cross-Moat Cells** | **12/12 Regions (`250 MHz` CLOSED)** |
| `WNS +0.017 ns` \| `WHS +0.011 ns` \| `2.966 W` *(Hist. [`04`](reports/04_full_soc_v25_scorecard.txt): `+0.079 ns`, `2.902 W`)* | Slow (`-sdfmax`) &amp; Fast (`-sdfmin`) + `RV64` 12/12 | Red 4,129 \| Moat 0 \| 4.0 ns Quench &amp; Failover | Rev-2 `WNS +0.252 ns` (266.8 MHz Fmax) \| 896 Gbps \| 0 DRC |

### Co-Package Multiphysics Simulations (`CalculiX 2.21` 3D FEA + 2D Laplace + `Ngspice 45.2` + `Build123d`)

<div align="center">
  <img src="assets/vippo_3d_package_assembly.png" alt="HOCS OXPU V2 3D VIPPO Co-Package Assembly" width="100%" />
  <p><sub><em>Parametric 3D VIPPO co-package assembly (26 x 26 mm carrier, 9.98 x 19.57 mm photonic PIC, 25 um edge-coupler gap to 850 nm GaAs VCSEL array, control EIC chiplets, TIM, and Cu heat spreader).</em></sub></p>
</div>

<div align="center">
  <img src="assets/ngspice_nrz_pam4_eye_diagram.png" alt="Ngspice 45.2 Distributed Sub-Bank 28.75 Gbps NRZ and Gen-3 56 Gbaud PAM4 RX Eye Diagrams" width="100%" />
  <p><sub><em>Ngspice 45.2 PRBS-7 distributed-RC sub-bank receiver eyes using 2D-Laplace-extracted wiring parasitics (78.85 aF/um): 28.75 Gbps NRZ (4.14 Tb/s floor) on 18-PD half-bank (57.81 fF total load, 21.29 GHz -3 dB BW, 88.8 mV vertical eye) and Gen-3 target 56 Gbaud PAM4 (16.13 Tb/s) on 9-PD quarter-bank peaked TIA (29.34 fF load, L=0.42 nH, 25.5 mV min stacked eye). See <a href="docs/CHIP_MULTIPHYSICS_VERIFICATION.md">CHIP_MULTIPHYSICS_VERIFICATION.md</a>.</em></sub></p>
</div>

<div align="center">
  <img src="assets/golden_ratio_phi_photonic_harmony.png" alt="HOCS Phi-Wave Golden-Ratio Maxwell TMM, Adiabatic Spiral Bend, and F12=144 Phyllotaxis Poisson Thermal Proofs" width="100%" />
  <p><sub><em>HOCS Phi-Wave Golden-Ratio (<code>phi = 1.618034</code>, <code>F12 = 144</code>) photonic physics simulations: Maxwell 2x2 TMM <code>F7 = 13</code> facet anti-reflection (<code>-55.57 dB</code> at 850 nm), Golden-Euler spiral (<code>b = ln(phi)/(pi/2)</code>) <code>51.1x</code> linear fractional bend-loss cut (<code>0.6355 -> 0.0116 dB/turn</code>), and 2D Poisson <code>137.508 deg</code> Vogel Golden-Angle spatial Bragg resonance suppression (<code>-11.48 dB</code> Report 14 grid / <code>-11.83 dB</code> open 60x90 grid). Independently reproducible via <a href="benchmarks/reproduce_oxpu_verification.py">benchmarks/reproduce_oxpu_verification.py</a>; details in <a href="docs/GOLDEN_RATIO_PHOTONIC_ARCHITECTURE.md">GOLDEN_RATIO_PHOTONIC_ARCHITECTURE.md</a>.</em></sub></p>
</div>

---

## 1. Engineering Thesis &amp; `Project LightForge`

<div align="center">
  <img src="assets/lightforge-logo.png" alt="Project LightForge" width="260" />
</div>

**HOCS Integrated** (*Beyond Silicon.*) builds **OXPU (Optical Crossbar Processing Unit)** to resolve three structural bottlenecks in high-density AI compute:

1. **Copper Interconnect Power:** Moving tensor operands over electrical traces consumes more switching energy and heat than matrix arithmetic.
2. **Thermo-Optic Phase Drift:** A 50 C rack swing induces > 2,590 deg of waveguide phase drift (*dn/dT*), requiring continuous sub-degree hardware tracking.
3. **Physical Security &amp; Fault Resilience:** Host software cannot catch sub-microsecond probing, fault injection, or optical emitter degradation in real time.

**Project LightForge (V2.0 / V2.5 / V3.0 TITAN)** couples an 850 nm VCSEL + 200 mm CMOS-compatible Si3N4 **VIPPO** (*Vertically Integrated Packaging Photonic Optics*) 144 x 144 Dual-Rail crossbar with a deterministic AMD Xilinx Kria K26 (`xck26-sfvc784-2LV-c`) digital control plane running `PhotonX-OS` (`ARM64` + `RV64IMAC`) and **`LSS-6D`** (*Light Super Scaling 6-Dimensional*) over a fabricated Rev 1 4-layer FR-4 PCIe carrier board.

> **IP Firewall &amp; NDA Access:** This public repository (`CodeTheEagle/ProjectLightforge`, `v2.5.0`) publishes sanitized Vivado 2026.1, Post-Route Gate-Level SDF, and QEMU `RV64` reports plus black-box architectural monographs. Core Verilog RTL, `.xdc` constraints, Flip-Chip GDSII layouts, 4-layer PCB Gerbers/BOM, register maps, keys, and `PhotonX-OS` / `LSS-6D` sources remain protected inside **`CodeTheEagle/HocsIntegrated`**. Read-only NDA access: [yusuf@hocsintegrated.com](mailto:yusuf@hocsintegrated.com).
>
> **Nomenclature Notice:** Subsystem, architecture, and project codenames used in this repository (`LSS-6D`, `Phystal`, `FiBre`, `Athermal-MZI`, `Modulo-ECC`, `Acoustic-Null`, `Stream-Reflex`, `Entropy-Lock`, `Phi-Wave`, `Modulo`, `Helios`, `Aether-KCL`, `Chronos`, `Lazarus`, `Umbra`, `Prism-4D`, `TITAN`, `Vexis`, `PhotonX-OS`) are representative working names subject to trademark clearance and commercial renaming prior to final release.

---

## 2. Due-Diligence Highlights

- **Full-SoC V2.5 250 MHz Timing Closure (`B251223A` Current &amp; Historical Baseline):** Latest `B251223A` qualification build (optical bridge + signed INT32 digital lane) closes in Vivado 2026.1 at `250.0 MHz` with `WNS +0.017 ns`, `WHS +0.011 ns`, `WPWS +0.500 ns`, `0 / 74,401` failing endpoints, `37,261 / 37,261` routed nets, `0` DRC errors, `18,593` LUTs (`15.88%`), `24,830` FFs, `10` BRAM, `12` DSP, `2.966 W`, Slow `54/54` &amp; Fast `54/54` post-route SDF, and `51/51` software/simulated-driver tests (`20,992` INT32 cells; [`20`](reports/20_v25_b251223a_vivado_and_postroute_sdf_signoff.txt)). Historical 5-core optical-bridge baseline (`WNS +0.079 ns`, `WHS +0.010 ns`, `0 / 51,685` failing endpoints, `12,714` LUTs / `10.86%`, `5` BRAM, `2.902 W`) is preserved in [`04`](reports/04_full_soc_v25_scorecard.txt).
- **80/80 Gate-Level SDF + 12/12 `RV64` Parity:** Passed 7 hardware suites across Slow (`-sdfmax`) and Fast (`-sdfmin`) netlists (tamper quench, 134.16M Gemma optical MACs, 25 to 75 C 14-bit `Mod-360` PID) plus 44/44 post-closure regression and 12/12 `PhotonX-OS RV64IMAC` QEMU parity ([`06`](reports/06_gate_level_sdf_and_qemu_signoff.txt)).
- **6-Layer `HOCS Vexis` (*Vertical Axis*) + `Ring -1` Silicon Supervisor:** 4-stage `HOCS-Boot` locks PMP/EL3 key protection beneath `PhotonX-OS` (`Ring 0`), trapping `mcause=2` / `mcause=5` privilege breaches into the 4.0 ns laser quench (`12/12 PASS`, [`07`](reports/07_ring_m1_supervisor_signoff.txt); physical silicon moat `0` crossing cells, [SECURITY.md](SECURITY.md)).
- **`Zero-Skip` Dynamic Optical Sparsity (250 MHz Closed, 30/30 SDF):** 1-cycle per-district VCSEL laser gate and zero-row fast-path close at 250 MHz (`WNS +0.329 ns`, `WHS +0.112 ns`, `255` LUT / `263` FF overhead = 0.22% of die), cutting dynamic logic power 42.9%-53.6% (0.056 W -> 0.026 W) and VCSEL duty 50.0%-62.5% with `0 LSB` error ([`08`](reports/08_zero_skip_optical_sparsity_signoff.txt)).
- **Self-Healing Optical Failover (250 MHz Closed, 30/30 SDF):** 1-cycle (4.0 ns) channel quarantine and zero-drop circular failover across 1/2/3-district faults + 4/4 dark fail-safe (`WNS +1.475 ns`, `WHS +0.114 ns`, `65` LUTs, `278` FFs, 0.291 W, [`09`](reports/09_self_healing_optical_failover_signoff.txt)).
- **V3.0 TITAN 8-Cluster Full-Die Post-Route (All 12 Clock Regions):** Rev-1 routed across `X0Y0..X2Y3` at `143.37 MHz` (`10`), and **V3.0 TITAN Rev-2 closed full `250.0 MHz` (`4.000 ns`) timing** using 23,156 LUTs (19.77%, 80.23% free), 33,232 FFs, 352 DSP48E2, 32 URAM288, 32 BRAM36, `0` DRC errors, `WNS +0.252 ns`, `WHS +0.055 ns`, `266.81 MHz` Fmax, `896.0 Gbps` PL-scaled BW, `8/8` XSim PASS, and 1.046 W (25 C) / 1.457 W (75 C) ([`11`](reports/11_v30_titan_rev2_250mhz_signoff.txt)).
- **3D VIPPO Multiphysics (`CalculiX 2.21` FEA + 2D Laplace + `Ngspice 45.2`):** `25 C -> 75 C` facet slip drops from `0.226 um` (organic carrier) to `0.015 um` (`13.83 MPa` GaAs stress, `4.70x` FoS) with matched Si submount + V-groove; adjacent heater thermal crosstalk is `0.60%` (`0.45%` w/ air trench); 2D-Laplace-extracted `18`-PD half-bank RX load is **`57.81 fF`** (`21.29 GHz` `-3 dB` BW, **`88.8 mV`** `28.75G NRZ` eye; **`30.45 W` E-O analog TDP across `1,152` RX TIAs + `576` TX drivers in Full-Parallel Mode**, or **`7.61 W` across `288` TIAs + `144` TX in `4:1` Edge Mux Mode**, [`12`](reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)).
- **`4.14 Tb/s` Floor KCL Budget, Exact `65,536/65,536` `INT8` (`+8*sum(X)`), `144`-Loop MIMO PID &amp; Open Reproducibility:** `16 x (36 x 36)` dual-half-bank KCL summing achieves **`5.27 bits` simulated ENOB** at **`4.14 Tb/s`** (`298.08 TOPS` `INT4` / `74.52 TOPS` `INT8` full-parallel), MIMO PID `|z|_max = 0.94851 < 1.000`, `65,536/65,536` exact `INT8` products (`0 LSB` error w/ `+8*(1_W @ X)` restoration), **`99.760%` tensor cosine**, and **`97.80%` trained 2-layer MLP task accuracy** (`99.00%` digital `INT8` ref, [`13`](reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt); standalone verification: [`benchmarks/reproduce_oxpu_verification.py`](benchmarks/reproduce_oxpu_verification.py)).
- **55-Innovation Capstone Suite &amp; Fair `16`-Gate Open Verification (`ALL 16 GATES PASS`):** Expands the ledger to **55 concrete innovations** (`5 Pillars x 11`) adding **`HOCS Modulo-ECC`** (`d_min = 3` dual-parity `{19, 23}`, **`5,000/5,000`** single-pass `0 LSB` glitch repair), **`HOCS Athermal-MZI`** (`49.1 -> 3.7 deg`, **`13.1x`** passive `50 K` drift cut @ `0.00 mW`), **`HOCS Acoustic-Null`** (`-43.3 dB` `2.0 g` fan-vibration jitter cut), **`HOCS Stream-Reflex`** (**`136.0 ns`**, `0.0 ns` jitter, `140.0 ns` failover), and **`HOCS Entropy-Lock`** (**`346.3x`** lower CPA side-channel leakage, `|r| 0.999 -> 0.0029`; [`18`](reports/18_fifty_five_innovations_and_16gate_signoff.txt), [FIFTY_FIVE_ARCHITECTURAL_INNOVATIONS.md](docs/FIFTY_FIVE_ARCHITECTURAL_INNOVATIONS.md)).
- **`HOCS Phystal` Controlled Symbiotic Dispatch &amp; Reconciled `FiBre` Budget (`16`-Gate Proof):** Reconciles `FiBre` ray-path loss at **`1.437 dB` (`5.28 bits` ENOB PASS)** while publishing blind stress cases (`4.99 / 4.88 / 4.57 bits`). With **identical `r6` corruptions** on unprotected `CRT-4` (Blind) vs `RRNS-FEC-6` (`Phystal`), `Phystal` delivers **`1.33x`** pure Hungarian / **`596.17x`** controlled `RRNS-FEC` RMSE gain, **`47 -> 0 / 69`** dynamically decoded glitches, **`-22.6%`** hotspot (`7.02 -> 5.43 C`), **`5.57x -> 1.10x`** healthy wear skew, and **`91.56% -> 100.00%`** stressed MLP OCR (`25,864 -> 0` live decoded glitches; [`17`](reports/17_hocs_phystal_orchestration_and_fibre_budget_signoff.txt), [PHYSTAL_PHYSICAL_DIGITAL_ORCHESTRATION.md](docs/PHYSTAL_PHYSICAL_DIGITAL_ORCHESTRATION.md)).
- **SHA-256 Physical &amp; Compiled Artifact Attestation (`Report 19`):** Cryptographically attests `3` compiled `xck26` FPGA overlays (`.bit`, `.bit.bin`, `.xsa`, `.hwh`, `.dtsi`), `17` Rev 1 4-layer FR-4 PCB CAM &amp; factory `FlyingProbeTesting.json` files, `200 mm` single-die/`126`-die GDSII reticles (`9/10` DRC decks clean), and 3D VIPPO `.STEP` assembly ([`19`](reports/19_physical_artifacts_sha256_and_drc_attestation.txt), [PHYSICAL_VERIFICATION_AND_BRINGUP_DOSSIER.md](docs/PHYSICAL_VERIFICATION_AND_BRINGUP_DOSSIER.md)).
- **`HOCS FiBre` Evanescent-Bridge Heterostructure (2D Helmholtz + 2D Thermal Poisson PDE):** Couples a proprietary BEOL PVD oxide cap (recipe withheld under NDA) via a dielectric bridge for a **`2.35x`** thermo-optic boost (`5.761e-5 K^-1`), **`5.83x` lower `P_pi`** (`64.14 -> 11.00 mW`, `-82.8%`), zero-splitter inline tap monitoring, and non-volatile **`0.00 W`** static holding power across `20,736` weight cells (vs `665.04 W` volatile baseline; [`16`](reports/16_hocs_fibre_evanescent_heterostructure_signoff.txt), [FIBRE_EVANESCENT_HETEROSTRUCTURE.md](docs/FIBRE_EVANESCENT_HETEROSTRUCTURE.md)).
- **`HOCS Phi-Wave` Golden-Ratio (`phi = 1.618034`, `F12 = 144`) Photonic Co-Design:** Maxwell `2x2` TMM `F7 = 13` `phi`-apodized facet suppresses `850 nm` Fresnel back-reflection to **`-55.57 dB`** (`<= -53.03 dB` across `25..75 C`), Golden-Euler spirals (`b = ln(phi)/(pi/2)`) deliver a **`51.1x` linear fractional bend-loss cut** (`0.6355 -> 0.0116 dB/turn` @ `25 um`), and `137.508 deg` Vogel Golden-Angle actuator topology suppresses periodic spatial Bragg resonance by **`-11.48 dB`** (Report `14` grid; `-11.83 dB` open `60x90` grid, [`14`](reports/14_golden_ratio_phi_photonics_signoff.txt), [GOLDEN_RATIO_PHOTONIC_ARCHITECTURE.md](docs/GOLDEN_RATIO_PHOTONIC_ARCHITECTURE.md)).
- **`HOCS Modulo` (`CRT/RRNS`), `Zero-Skip` RX TIA Bias-Gating &amp; `4x` Product Scaling:** Pairwise coprime `<= 5`-bit moduli `m = {13, 15, 16, 17}` (within the `5.27-bit` sub-bank ENOB) execute carry-free exact `15.69-bit` integer arithmetic (`53,040/53,040 -> 0 LSB` error) with `mod 19` RRNS `10,000/10,000` single-channel optical glitch detection; `Ngspice 45.2` proves `Zero-Skip` RX TIA warm-standby bias-gating (`14.40 -> 0.78 mW`, `0.88 ns` wake `< 4.0 ns`) cuts `1,152`-TIA full-parallel E-O power from **`30.45 W` (`100%` dense) to `12.72 W` (`60%` sparse)** ([`15`](reports/15_modulo_rns_and_rx_tia_gating_signoff.txt), [MODULO_RNS_ARCHITECTURE.md](docs/MODULO_RNS_ARCHITECTURE.md)). Three-tier family separates `OXPU-Edge` `4:1` Mux (`7.61 W`, `74.52 / 18.63 TOPS`) from `OXPU-Edge` Full-Parallel (`4.14 Tb/s` NRZ, `298.08 / 74.52 TOPS`), scales `OXPU-Core` `4x` via `4-bit` Dual-Rail optical DAC symbols on the same `21.29 GHz` RX (`1,192.32 TOPS` dense `INT4` / `298.08 TOPS` exact `INT8`), and targets `16.13+ Tb/s` on `OXPU-Ultra` (`56 Gbaud`, `9-PD` RX). See the complete [50-Innovation Master Ledger](docs/FIFTY_ARCHITECTURAL_INNOVATIONS.md) (`LSS-6D`, `Phi-Wave`, `Modulo`, `Helios`, `Aether-KCL`, `Chronos`, `Lazarus`, `Umbra`, `Prism-4D`, `TITAN`, `Vexis`).
- **Rev 1 Carrier PCB & Patent Filing:** Bare 4-layer FR-4 PCIe carrier fabricated (PCI-SIG Gen2 & IPC-2152 SI/via pass); National patent application filed with international PCT planned.

| Scaling Dimension | Verified Today (Rev 1 / V2.5) | Scale-Out (V3.0 TITAN &amp; Gen-2) | Architecture Basis |
| :--- | :--- | :--- | :--- |
| **AI Model Width (`d_model`)** | 144 native; 1,152 (`8 x 144`, 134.16M MACs) | 2,048 / 4,096 / 8,192+ streaming tiles | `32` URAM288 + `32` BRAM36 on-die accumulation |
| **Compute &amp; Memory Fabric** | `18,593` LUT (`15.88%`), `10` BRAM, `12` DSP (`B251223A`; hist. `12,714` LUT / `5` BRAM) | 22,494 LUT (19.21%), 352 DSP, 896 Gbps optical cap | > 80% of K26 LUTs remain free across 12 regions |
| **Host Interface** | Kria K26 SoM (PCIe Gen2 x4 bring-up) | PCIe Gen4/Gen5 x8-x16 FPGA/ASIC + 4U mesh | Unchanged 288b AXI &amp; `LSS-6D` DMA ring ABI |
| **Thermal Operating Swing** | 25 to 75 C (> 2,590 deg locked `<= +/- 0.08 deg`) | Rack 55-75 C (< 4 W V2.5 / 1.24 W TITAN) | 14-bit `Mod-360` PID + automatic 360-deg flyback |
| **Wafer &amp; Packaging** | Flip-Chip GDSII (200 mm Si3N4) + Bare FR-4 PCB | 200 mm MPW -> pilot wafer lots + Gen-2 PMICs | Decoupled passive Si3N4 + commodity 850 nm VCSELs |

---

## 3. Architecture &amp; Hardware Stack

### 3.1 End-to-End Hybrid Compute Pipeline

```mermaid
flowchart LR
    PS["Kria K26 PS8 + PhotonX-OS<br/>ARM64 / RV64 Microkernel & AXI DMA"] -->|"AXI4-Stream 128b to 288b Dual-Rail"| BR["288-Bit Dual-Rail Bridge<br/>HOCS Vexis & Integrity Shield"]
    BR -->|"Zero-Loss Skid + CRC32 + Failover"| DIE["850 nm VCSEL 144x144 VIPPO<br/>Optical Crossbar (Patent-Pending)"]
    BR -->|"Isolated Pipeline + 4.0 ns Quench"| HUB["Full-SoC V2.5 Hub (Closed at 250 MHz)<br/>14-Bit Mod-360 PID + Gemma GEMM + 112G PAM4"]
    HUB --> PID["14-Bit Mod-360 PID<br/>25 to 75 C Lock (<= +-0.08 deg)"]
    HUB --> GEMM["Zero-Skip + Gemma 1152 GEMM<br/>& Piecewise SiLU INT8 Tiler"]
    HUB --> PAM4["112G PAM4 Gray-Coded<br/>PRBS-31 BER Engine"]
```

### 3.2 Silicon-to-Board Stack

| Hardware Layer | Physical Identity &amp; Envelope | Key Interfaces &amp; Design |
| :--- | :--- | :--- |
| **Photonic Flip-Chip Die** *(Private IP)* | 200 mm CMOS-compatible Si3N4 reticle | 850 nm VCSEL arrays vertically coupled onto Si3N4 (proprietary EO stack under NDA), 144 x 144 Dual-Rail crossbar (4 districts x 36 ch), TX/RX SerDes, DAC/ADC rings |
| **Compute &amp; Control SoM** | AMD Xilinx Kria K26 (`xck26-sfvc784-2LV-c`, 12 Clock Regions) | Quad Cortex-A53 PS8 + 128-bit HP0 AXI DMA, 117,120 LUTs, 234,240 FFs, 1,248 DSP48E2, 64 URAM288, 144 BRAM36, `Bootgen v2026.1` `xmutil` bundle |
| **Carrier PCIe PCB** *(Bare PCB Built)* | Standard PCIe 4-layer FR-4 (epoxy-filled via-in-pad + PTH) | PCIe Gen2 x4 (PCI-SIG impedance pass) + IPC-2152 via resonance `> 6.8 GHz`; physically separated Digital System vs Low-Noise Analog/RX rails |

```mermaid
flowchart TB
    L1["Layer 1: 850 nm VCSEL Optical Excitation & Coupling<br/>4 Power Districts x 36 Ch = 144 Channels | High-Freq Modulation & Bias"]
    L2["Layer 2: Programmable Photonic Waveguide Plane<br/>200 mm CMOS-Compatible Si3N4 + Proprietary EO Stack | 144x144 Dual-Rail Crossbar"]
    L3["Layer 3: Flip-Chip Electro-Optical I/O & Thermo-Optic Trim<br/>Dual-Bank TX/RX SerDes | DAC/ADC Rings | 14-Bit Mod-360 Trim (<= +-0.08 deg)"]
    L4["Layer 4: Fabricated Rev 1 4-Layer FR-4 Carrier & Kria K26 SoM (xck26)<br/>Noise-Isolated Analog/Digital Domains | Full-SoC V2.5 Closed at 250 MHz | HOCS Vexis"]
    L1 -->|"Vertical Optical Coupling"| L2
    L2 -->|"Flip-Chip Electro-Optical Bonds"| L3
    L3 -->|"Differential Signals & Heater SPI"| L4
```

---

## 4. Post-Route FPGA, Gate-Level SDF &amp; Pre-Tapeout Multiphysics Matrix

| Build / Verification Flow | Observed Metrics | Deliverable &amp; Status | Raw Report |
| :--- | :--- | :--- | :--- |
| **Full-SoC V2.5 (`B251223A` Current, 250 MHz)** | `WNS +0.017 ns`, `WHS +0.011 ns`, `WPWS +0.500 ns` (`0 / 74,401` fail), `37,261 / 37,261` routed nets, `0` DRC, `18,593` LUTs (`15.88%`), `24,830` FFs, `10` BRAM, `12` DSP, `2.966 W`; Slow `54/54` &amp; Fast `54/54` SDF | Sealed bundle + `51/51` tests (`20,992` INT32 cells sim; HW `PENDING`) | [`20`](reports/20_v25_b251223a_vivado_and_postroute_sdf_signoff.txt) |
| **Full-SoC V2.5 (Historical Baseline, 250 MHz)** | `WNS +0.079 ns`, `WHS +0.010 ns`, `WPWS +0.500 ns` (`0 / 51,685` fail), 12,714 LUTs (10.86%), 18,084 FFs, 5 BRAM, 12 DSP, 2.902 W | Historical 5-core optical-bridge baseline (preserved) | [`04`](reports/04_full_soc_v25_scorecard.txt) |
| **KV260 Base 288b SoC (250 MHz)** | `WNS +0.170 ns`, `WHS +0.010 ns`, `WPWS +0.500 ns` (`0 / 45,678` fail), 8,825 LUTs (7.54%), 2.888 W (*T*<sub>j</sub> = 31.7 C) | Routed `.bit` / `.xsa` / `.hwh` | [`01`](reports/01_kv260_signoff_report.txt) |
| **Fmax Overclock Sweep (300 MHz)** | 300 MHz (86.4 Gbps) PASS (`WNS +0.017 ns`, `WHS +0.062 ns`, Fmax 301.6 MHz, `0 / 3,390` fail) | Routed 300 MHz Checkpoint | [`02`](reports/02_fmax_overclock_scorecard.txt) |
| **HOCS Vexis Physical Isolation (`IDF`)** | Red Enclave: 4,129 cells \| Silicon Moat: 0 crossing cells \| Black Fabric: 23,474 \| `WNS +0.119 ns`, `WHS +0.010 ns` | Routed `.bit` + Moat Audit PASS | [`03`](reports/03_vexis_isolation_scorecard.txt) |
| **3-Corner Thermal &amp; Congestion** | 25 C: 2.958 W (31.9 C) \| 55 C: 3.094 W (60.7 C) \| 75 C: 3.645 W (98.3 C < 100 C trip) | Post-Route Power &amp; Congestion | [`05`](reports/05_thermal_congestion_scorecard.txt) |
| **7-Suite Gate-Level SDF &amp; `RV64` QEMU** | `80 / 80 PASS` SDF Slow/Fast (tamper quench, 134.16M MACs, 896G TITAN, 25->75 C PID) + `44/44` RTL + `12/12` `RV64` | Full Hardware Sign-Off | [`06`](reports/06_gate_level_sdf_and_qemu_signoff.txt) |
| **Ring -1 Supervisor (`HOCS-Boot`)** | `12 / 12 PASS` (`RV64IMAC` QEMU): 4-stage boot, PMP lock, live `mcause=2/5` trap -> 4.0 ns quench | Hardware Privilege Isolation | [`07`](reports/07_ring_m1_supervisor_signoff.txt) |
| **Zero-Skip Optical Sparsity (250 MHz)** | `WNS +0.329 ns`, `WHS +0.112 ns`, `30 / 30` RTL &amp; SDF Slow/Fast, -53.6% logic power, -62.5% VCSEL duty (`0 LSB` err) | Closed Subsystem &amp; Power Audit | [`08`](reports/08_zero_skip_optical_sparsity_signoff.txt) |
| **Self-Healing Optical Failover (250 MHz)** | `WNS +1.475 ns`, `WHS +0.114 ns`, `30 / 30` RTL &amp; SDF Slow/Fast, 65 LUTs / 278 FFs, 1-cycle (4.0 ns) zero-drop quarantine | Closed Subsystem &amp; Failover SDF | [`09`](reports/09_self_healing_optical_failover_signoff.txt) |
| **V3.0 TITAN Full-Die Post-Route (12/12 Regions)** | 22,494 LUTs (19.21%), 25,133 FFs, 352 DSP, 32 URAM, 32 BRAM, `0` DRC errors, `WHS +0.055 ns`, 143.37 MHz Fmax (`8/8` XSim) | Routed 12-Region Checkpoint &amp; Die | [`10`](reports/10_v30_titan_fulldie_postroute_signoff.txt) |

| **V3.0 TITAN Rev-2 Full-Die (250 MHz)** | `WNS +0.252 ns`, `WHS +0.055 ns` (`266.81 MHz` Fmax), `23,156` LUTs, `352` DSP, `32` URAM, `0` DRC, `896 Gbps`, `1.046/1.457 W` | Closed 12-Region 250 MHz Sign-Off | [`11`](reports/11_v30_titan_rev2_250mhz_signoff.txt) |
| **3D VIPPO CTE, 2D Laplace &amp; Sub-Bank `Ngspice`** | `0.015 um` CTE slip (`4.70x` FoS), `0.45%` xtalk, `57.81 fF` 18-PD RX (`21.29 GHz`, `88.8 mV` eye, `30.45 W` 1,152-TIA / `7.61 W` 288-TIA) | Pre-Tapeout FEA + SPICE Sim | [`12`](reports/12_vippo_multiphysics_fea_and_spice_signoff.txt) |
| **`4.14 Tb/s` KCL, `65,536` `INT8` &amp; MLP Task Sim** | `5.27b` ENOB @ `4.14 Tb/s` (`298.1/74.5 TOPS`), `65,536/65,536` `+8*sum(X)` `0 LSB`, `\|z\|_max = 0.94851`, `97.80%` MLP acc | Pre-Tapeout Co-Design + [`.py`](benchmarks/reproduce_oxpu_verification.py) | [`13`](reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt) |
| **`Phi-Wave` Golden-Ratio (`phi`) Photonic Sim** | Maxwell `2x2` TMM `-55.57 dB` facet AR, `b=ln(phi)/(pi/2)` `51.1x` linear bend-loss cut, `F12=144` `137.508 deg` `-11.48/-11.83 dB` Bragg cut | Pre-Tapeout Maxwell/Poisson Sim | [`14`](reports/14_golden_ratio_phi_photonics_signoff.txt) |
| **`HOCS Modulo` (`CRT/RRNS`) &amp; RX TIA Bias-Gating** | `<=5b` `{13,15,16,17}` `53,040/53,040` (`0 LSB`), `mod 19` `10k/10k` det, `14.4 -> 0.78 mW` TIA (`0.88 ns`, `12.72 W` sparse) | `Ngspice 45.2` + Exact Proof | [`15`](reports/15_modulo_rns_and_rx_tia_gating_signoff.txt) |
| **`HOCS FiBre` Evanescent-Bridge Heterostructure** | `9.24%` overlap, `2.35x` `dn_eff/dT`, `P_pi 64.14 -> 11.00 mW` (`5.83x`), `0`-splitter tap, `0.00 W` static hold (`20,736` cells) | 2D Helmholtz + Poisson PDE | [`16`](reports/16_hocs_fibre_evanescent_heterostructure_signoff.txt) |
| **`HOCS Phystal` &amp; Reconciled `FiBre` Budget** | `1.437 dB -> 5.28b` ENOB; `1.33x/596.2x` RMSE, `-22.6%` hotspot, `5.57x -> 1.10x` wear, `47 -> 0` live FEC, `100%` MLP | Controlled `16`-Gate Proof | [`17`](reports/17_hocs_phystal_orchestration_and_fibre_budget_signoff.txt) |
| **55-Innovation Capstone (`16`-Gate Sign-Off)** | `RRNS-FEC 5k/5k`, `Athermal 13.1x`, `Acoustic -43.3 dB`, `Reflex 136 ns / 0 ns jit`, `CPA 346.3x cut` | `ALL 16 GATES PASS` | [`18`](reports/18_fifty_five_innovations_and_16gate_signoff.txt) |
| **Physical &amp; Compiled Artifact SHA-256 Ledger** | `3` `xck26` overlays, `17` Rev 1 PCB/Flying-Probe files, `200 mm` GDSII (`9/10` DRC clean) &amp; 3D `.STEP` | Cryptographic Attestation | [`19`](reports/19_physical_artifacts_sha256_and_drc_attestation.txt) |

---

## 5. Curated Reading Tracks &amp; Technical Library (`35` References + `19` Sign-Off Reports)

### Recommended Reading Paths by Role
- **Investors, Incubator Screening Committees &amp; VC Partners:** Start with the [16-Pillar Institutional Diligence Dossier](docs/INSTITUTIONAL_DILIGENCE_DOSSIER.md) and flagship [OXPU Whitepaper](docs/WHITEPAPER_OXPU_OVERVIEW.md), review the [Executive Investor Brief](docs/INVESTOR_BRIEF.md), [55 Engineering Innovations](docs/FIFTY_FIVE_ARCHITECTURAL_INNOVATIONS.md), and [Semiconductor Datasheet](docs/DATASHEET.md), then inspect [Scaling &amp; Economics](docs/SCALABILITY.md), [Deployment Profiles](docs/TCO_AND_DEPLOYMENT_PROFILES.md), and the [65-Question Diligence FAQ](docs/FAQ_INVESTORS.md).
- **Silicon, FPGA &amp; Photonic Architects:** Read [Hardware Architecture](docs/ARCHITECTURE.md), [Optical Physics &amp; VIPPO](docs/OPTICAL_PHYSICS_AND_VIPPO.md), [Vivado Timing Closure Case Study](docs/TIMING_CLOSURE_CASE_STUDY.md), [Thermo-Optic Physics &amp; Reliability](docs/THERMAL_PHYSICS_AND_RELIABILITY.md), [High-Speed Signaling &amp; 112G PAM4](docs/HIGH_SPEED_SIGNALING_AND_PAM4.md), and [V3.0 TITAN Scale-Out](docs/TITAN_V3_SCALE_OUT.md).
- **Security Auditors &amp; ML Infrastructure Engineers:** Review [Security Policy &amp; Vexis](SECURITY.md), [Security Threat Model](docs/SECURITY_THREAT_MODEL.md), [PhotonX-OS &amp; LSS-6D](docs/PHOTONX_OS_AND_LSS6D.md), [Transformer Mapping &amp; Optical Tiling](docs/TRANSFORMER_MAPPING_AND_TILING.md), [Fault Tolerance &amp; Zero-Skip Sparsity](docs/FAULT_TOLERANCE_AND_SPARSITY.md), and [Host Developer &amp; Linux Integration](docs/DEVELOPER_AND_INTEGRATION_GUIDE.md).

### Core Architecture, Physics &amp; Hardware Monographs
| Document | Audience | Contents |
| :--- | :---: | :--- |
| [docs/WHITEPAPER_OXPU_OVERVIEW.md](docs/WHITEPAPER_OXPU_OVERVIEW.md) | **All Technical Readers** | System-level OXPU whitepaper: copper energy asymmetry, hybrid execution model, `VIPPO`, `Mod-360`, `Vexis` &amp; Gen-1 to Gen-3 scale |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | **Hardware &amp; Systems Engineers** | Vertical stack: 850 nm VIPPO die, K26 SoM, fabricated Rev 1 FR-4 carrier, `PhotonX-OS`, `LSS-6D`, `Mod-360`, Sparsity, Failover &amp; TITAN |
| [docs/MODULO_RNS_ARCHITECTURE.md](docs/MODULO_RNS_ARCHITECTURE.md) | **Arithmetic &amp; Mixed-Signal Engineers** | `HOCS Modulo`: carry-free `CRT mod {13,15,16,17}` (`15.69b`, `0 LSB`), `mod 19` RRNS glitch detection &amp; `Ngspice` RX TIA warm-standby bias-gating |
| [docs/FIFTY_FIVE_ARCHITECTURAL_INNOVATIONS.md](docs/FIFTY_FIVE_ARCHITECTURAL_INNOVATIONS.md) | **EDA, Foundry &amp; Diligence Engineers** | Master ledger of **55 OXPU innovations (`#01..#55`, `5 Pillars x 11`)**, 1-by-1 breakdown, `16`-gate proofs (`Athermal-MZI`, `Modulo-ECC`, `Acoustic-Null`, `Stream-Reflex`, `Entropy-Lock`) &amp; staged roadmap |
| [docs/FIFTY_ARCHITECTURAL_INNOVATIONS.md](docs/FIFTY_ARCHITECTURAL_INNOVATIONS.md) | **Archive / Link Stability** | Previous 50-innovation edition retained for cross-reference continuity |
| [docs/THIRTY_ARCHITECTURAL_INNOVATIONS.md](docs/THIRTY_ARCHITECTURAL_INNOVATIONS.md) | **Archive / Link Stability** | Original 30-innovation baseline retained for cross-reference continuity |
| [docs/PHYSTAL_PHYSICAL_DIGITAL_ORCHESTRATION.md](docs/PHYSTAL_PHYSICAL_DIGITAL_ORCHESTRATION.md) | **Systems, ML &amp; Control Architects** | `HOCS Phystal`: Hungarian precision-to-physics placement, `mod 19` RRNS auto-promotion, Lyapunov thermal governor &amp; reconciled `FiBre` `5.28b` link budget |
| [docs/FIBRE_EVANESCENT_HETEROSTRUCTURE.md](docs/FIBRE_EVANESCENT_HETEROSTRUCTURE.md) | **Photonic Device &amp; Process Engineers** | `HOCS FiBre`: 3-zone evanescent-bridge heterostructure (`2.35x` `dn_eff/dT`, `5.83x` `P_pi` cut, zero-splitter inline tap &amp; `0.00 W` non-volatile trim; NDA-safe) |
| [docs/GOLDEN_RATIO_PHOTONIC_ARCHITECTURE.md](docs/GOLDEN_RATIO_PHOTONIC_ARCHITECTURE.md) | **Photonic Physicists &amp; Architects** | `HOCS Phi-Wave` (`phi = 1.618034`, `F12 = 144`): `-55.57 dB` Maxwell TMM facet AR, `54.8x` spiral bend loss cut &amp; `-11.48 dB` Vogel Bragg suppression |
| [docs/CHIP_MULTIPHYSICS_VERIFICATION.md](docs/CHIP_MULTIPHYSICS_VERIFICATION.md) | **Packaging, Thermal &amp; SI Engineers** | `Build123d` 3D VIPPO STEP, `CalculiX 2.21` CTE &amp; xtalk FEA, 2D Laplace `57.81 fF` `Ngspice 45.2` eyes (`1,152`/`288` TIAs) &amp; TITAN Rev-2 250 MHz |
| [docs/OPTICAL_PHYSICS_AND_VIPPO.md](docs/OPTICAL_PHYSICS_AND_VIPPO.md) | **Photonic &amp; Packaging Architects** | `4.14 Tb/s` KCL sub-banked SM-VCSEL budget (`5.27b` ENOB), `144`-loop MIMO PID (`\|z\|_max = 0.94851`), `1,000`-die `2x4-bit INT8` MC &amp; `Mod-360` |
| [docs/TRANSFORMER_MAPPING_AND_TILING.md](docs/TRANSFORMER_MAPPING_AND_TILING.md) | **ML Systems Architects** | Mapping Transformers (`144` to `8,192`-dim) onto `144 x 144` passes, Piecewise SiLU/`INT8`, prefill vs decode SRAM caching &amp; `Zero-Skip` savings |
| [docs/HIGH_SPEED_SIGNALING_AND_PAM4.md](docs/HIGH_SPEED_SIGNALING_AND_PAM4.md) | **High-Speed SerDes Engineers** | `288-bit` zero-loss skid buffering (`301.6 MHz`), single-cycle CRC32, Dead-Bus/Sat/EMI shield, Gray-coded `112G PAM4` &amp; `PRBS-31` telemetry |
| [docs/THERMAL_PHYSICS_AND_RELIABILITY.md](docs/THERMAL_PHYSICS_AND_RELIABILITY.md) | **Thermal &amp; Fleet Engineers** | *dn/dT* phase physics (`> 2,590 deg` drift), `Mod-360` auto flyback (`<= +/- 0.08 deg`), 3-corner air-cooled thermal budgets &amp; 1-cycle failover uptime |
| [docs/TIMING_CLOSURE_CASE_STUDY.md](docs/TIMING_CLOSURE_CASE_STUDY.md) | **FPGA Implementation Engineers** | Historical Vivado 2026.1 closure log (`-5.051 -> +0.079 ns` baseline; current `B251223A` `+0.017 ns` in [`Report 20`](reports/20_v25_b251223a_vivado_and_postroute_sdf_signoff.txt)), pipeline cuts &amp; TITAN routing |
| [docs/FAULT_TOLERANCE_AND_SPARSITY.md](docs/FAULT_TOLERANCE_AND_SPARSITY.md) | **Silicon &amp; Reliability Engineers** | `Zero-Skip` dynamic VCSEL gating (`-53.6%` logic power, `-62.5%` laser duty) and `Self-Healing` 1-cycle (`4.0 ns`) district quarantine &amp; failover |
| [docs/TITAN_V3_SCALE_OUT.md](docs/TITAN_V3_SCALE_OUT.md) | **Scale-Out &amp; SoC Architects** | 8-cluster, 12-region post-route die map (`19.21%` LUTs, `352` DSP, `32` URAM, `0` DRC, `143.37 MHz` Fmax), Rev-2 pipeline path &amp; Gen-2/Gen-3 rack scaling |
| [docs/HARDWARE_BRINGUP_AND_QUALIFICATION.md](docs/HARDWARE_BRINGUP_AND_QUALIFICATION.md) | **Board &amp; Test Engineers** | Rev 1 4-layer FR-4 PCB compliance (`PCI-SIG Gen2`, `IPC-2152 > 6.8 GHz`), isolated power domains, 4-gate bench bring-up &amp; `Bootgen` bundle |

### System Software, Security, Verification &amp; Reports
| Document | Audience | Contents |
| :--- | :---: | :--- |
| [docs/PHOTONX_OS_AND_LSS6D.md](docs/PHOTONX_OS_AND_LSS6D.md) | **Kernel &amp; Compiler Engineers** | 4-stage `HOCS-Boot`, 5-level (`Ring -1` to `Ring 3` incl. RO `Ring 2` telemetry) hierarchy, `LSS-6D`, `64B` DMA &amp; `RV64`/`ARM64` parity |
| [docs/DEVELOPER_AND_INTEGRATION_GUIDE.md](docs/DEVELOPER_AND_INTEGRATION_GUIDE.md) | **ML Infrastructure Engineers** | Standard Linux `xmutil` &amp; UIO zero-copy memory mapping, PyTorch/ONNX graph partitioner, bounded watchdog recovery &amp; cross-ISA portability |
| [SECURITY.md](SECURITY.md) | **Security &amp; Audit** | 6-layer `HOCS Vexis` + `Ring -1` security architecture, Silicon Moat Device View (`0` crossing cells), `4.0 ns` quench &amp; NDA policy |
| [docs/SECURITY_THREAT_MODEL.md](docs/SECURITY_THREAT_MODEL.md) | **Security Architects &amp; Auditors** | 6-vector threat matrix (Ring 3 escape, Ring 0 tamper, DMA probing, fault injection, bypass, thermal) mapped to verified SDF/QEMU evidence |
| [docs/BENCHMARKS.md](docs/BENCHMARKS.md) | **Hardware Engineers** | Vivado 2026.1 timing progression, resource utilization, multi-corner power/thermal, SDF Slow/Fast, `RV64` &amp; carrier SI tables |
| [docs/VERIFICATION_METHODOLOGY.md](docs/VERIFICATION_METHODOLOGY.md) | **Principal Engineers &amp; Auditors** | 5-tier verification pyramid: RTL, P&amp;R (`B251223A` `+0.017 ns` / hist. `+0.079 ns`), SDF Slow/Fast (`54/54` + `80/80` + `30/30` + `30/30`), `RV64` (`12/12`) &amp; PCB SI |
| [docs/PHYSICAL_VERIFICATION_AND_BRINGUP_DOSSIER.md](docs/PHYSICAL_VERIFICATION_AND_BRINGUP_DOSSIER.md) | **Auditors, Siemens &amp; Bring-Up** | SHA-256 attestation of real `.bit`/`.xsa`, `17` PCB/Flying-Probe files, `200 mm` GDSII, honest status boundary &amp; 5-min KV260 protocol |
| [benchmarks/reproduce_oxpu_verification.py](benchmarks/reproduce_oxpu_verification.py) | **Independent Auditors** | Complete 16-suite standalone `NumPy`/`SciPy` verification script enforcing strict quantitative `PASS/FAIL` exit codes (`ALL 16 GATES PASS`) |
| [benchmarks/kv260_live_bench_runner.py](benchmarks/kv260_live_bench_runner.py) | **Bring-Up Engineers** | Read-only KV260 preflight, host verification and independent simulation. [Usage and exit codes](docs/PHYSICAL_VERIFICATION_AND_BRINGUP_DOSSIER.md) |
| [reports/](reports/) | **Auditors &amp; Juries** | Sanitized Vivado 2026.1, Post-Route Gate-Level SDF (`B251223A` Slow/Fast `54/54`), `RV64` QEMU, `CalculiX 2.21` FEA, `Ngspice 45.2`, `1,000`-die MC, `Phi-Wave` &amp; `HOCS Modulo` scorecards (`01..20`) |

### Strategy, Foundry Supply Chain, Economics &amp; Reference
| Document | Audience | Contents |
| :--- | :---: | :--- |
| [docs/INSTITUTIONAL_DILIGENCE_DOSSIER.md](docs/INSTITUTIONAL_DILIGENCE_DOSSIER.md) | **Screening Committees &amp; VCs** | Structured 16-pillar institutional overview: silicon strategy, IP protection, 24-month milestones, partnerships, exit paths &amp; honest risk/gap disclosure |
| [docs/DATASHEET.md](docs/DATASHEET.md) | **Investors, OEMs &amp; Engineers** | Single-page semiconductor datasheet: optical/electrical specs, multi-corner power, `HOCS Vexis` &amp; sign-off summary |
| [docs/INVESTOR_BRIEF.md](docs/INVESTOR_BRIEF.md) | **Investors &amp; Partners** | Executive Brief, OXPU thesis, scalability summary, IP governance &amp; NDA Data Room index |
| [docs/FAQ_INVESTORS.md](docs/FAQ_INVESTORS.md) | **VC Partners &amp; Juries** | 65 institutional due-diligence Q&amp;As across physics, `1,152`/`288`-TIA KCL budget, `HOCS Modulo`, `Phi-Wave`, MIMO PID, `1,000`-die MC &amp; governance |
| [docs/SCALABILITY.md](docs/SCALABILITY.md) | **Investors &amp; Principal Architects** | Multi-axis scaling: optical tiling, `80.79%` K26 LUT headroom, PCIe Gen4/5 host path, `Mod-360` thermal lock &amp; 200 mm Si3N4 foundry model |
| [docs/FOUNDRY_AND_PACKAGING_ECOSYSTEM.md](docs/FOUNDRY_AND_PACKAGING_ECOSYSTEM.md) | **Foundry &amp; OSAT Partners** | 3-lane VIPPO decoupling, KGD yield protection, CPO ecosystem tailwinds &amp; PCIe `PRBS-31` production screening |
| [docs/COMPETITIVE_POSITIONING.md](docs/COMPETITIVE_POSITIONING.md) | **Investors &amp; Architects** | 8-axis engineering comparison across Copper GPUs, Monolithic 1550 nm Photonics &amp; Hybrid VIPPO OXPU |
| [docs/TCO_AND_DEPLOYMENT_PROFILES.md](docs/TCO_AND_DEPLOYMENT_PROFILES.md) | **Infra Buyers &amp; Investors** | Air-cooled rack thermal profiles, workload arithmetic intensity (dense prefill, sparse LLM, decode) &amp; Rev 1 -&gt; pilot -&gt; Gen-2 wafer path |
| [docs/ROADMAP.md](docs/ROADMAP.md) | **Program &amp; Strategy** | 5-phase commercialization roadmap with technical &amp; commercial exit gates |
| [docs/GLOSSARY.md](docs/GLOSSARY.md) | **All Readers** | Standardized definitions for OXPU, VIPPO, `Mod-360`, `HOCS Vexis`, `Ring -1`, `LSS-6D`, `Zero-Skip`, `Self-Healing`, `TITAN` &amp; SDF timing terms |

---

<div align="center">

<sub>&copy; 2026 <strong>HOCS Integrated</strong> (<em>Beyond Silicon.</em>) | OXPU &amp; Project LightForge (V2.0 / V2.5 / V3.0 TITAN &middot; v2.5.0)<br/>Co-Founders: Muhammed Yusuf Çobanoğlu (CEO), Sinan Taşdelen (COO), Mikail Yusuf Urğun (CSO), Mert Poyraz Akcan (CTO) &bull; <a href="mailto:yusuf@hocsintegrated.com">yusuf@hocsintegrated.com</a> &bull; <a href="https://hocsintegrated.com/ekip.html">hocsintegrated.com/ekip.html</a></sub>

</div>

### OXPU v2.5 verification

Use Python 3.10+ with the standard library. Run from the project root with fresh output names.

```text
python -B -m unittest discover -s benchmarks
python -B benchmarks/kv260_live_bench_runner.py --dry-run --out host.json
python -B benchmarks/kv260_live_bench_runner.py --mock --dims 16,144 --out mock.json
```

Loopback checks 2,304 bytes each way. The offline operand model sends 4,608 or 373,248 bytes and checks 1,024 or 82,944 returned bytes for 16×16 or 144×144 respectively. These are software frames.

#### Latest v2.5 (`B251223A`) pre-board digital &amp; driver-simulation sign-off ([`reports/20_v25_b251223a_vivado_and_postroute_sdf_signoff.txt`](reports/20_v25_b251223a_vivado_and_postroute_sdf_signoff.txt))

Historical v2.5 scorecards (`reports/04` and `reports/19`) remain preserved unchanged. The updated `B251223A` build adds an isolated signed INT32 digital qualification lane alongside the 288-bit optical bridge without altering the v2.5 product baseline:

- **250.0 MHz Vivado 2026.1 Closure &amp; DRC (`xck26-sfvc784-2LV-c`):** `WNS = +0.017 ns` (`TNS = 0.000 ns`, `0 / 74,401` failing endpoints), `WHS = +0.011 ns` (`THS = 0.000 ns`, `0 / 74,401` failing endpoints), `WPWS = +0.500 ns` (`TPWS = 0.000 ns`), **`37,261 / 37,261` routable nets fully routed (`0` routing errors)**, and **`0` DRC Errors / `0` Critical Warnings** (`18,593` CLB LUTs / `15.88%`, `24,830` FFs / `10.60%`, `10` BRAM, `12` DSP48E2).
- **RTL Behavioral vs. Post-Route Gate-Level SDF (`250.0 MHz`):** Behavioral RTL XSim verifies all **`2,630 / 2,630` frames** (exhaustive `16×16` and `144×144` `-128` boundary and mixed-signed matrices, `5` malformed frames, `1` recovery frame, mid-frame reset, and backpressure). Post-route gate-level SDF (`WNS +0.716 ns`, `WHS +0.089 ns` OOC routed netlist with `100%` XSim `43-3452` annotation) verifies **`54 / 54` frames in Slow (`-sdfmax`)** and **`54 / 54` frames in Fast (`-sdfmin`)** corners (`0` LSB error, `0` `$setup`/`$hold` violations; transient mid-cycle combinational `$width` glitches `< 275 ps` on synchronous `FDSE.S`/`FDRE.R` pins settle prior to `posedge clk` without affecting clocked capture).
- **Regression &amp; Simulated-Driver Cell Coverage (`51 / 51` PASS):** **`46 / 46` public unit tests** in `benchmarks/` plus **`5 / 5` private v2.5 qualification tests** (independent 288-bit parallel bridge CRC32, segmentation/reassembly, boardless PS-DDR + AXI DMA system model, fault injection with buffer quarantine, and manifest/build-ID gating). Across `16×16` (`256` cells) and `144×144` (`20,736` cells), all **`20,992` signed INT32 cells** match with `0` LSB error in the **boardless `SIMULATED_DRIVER` environment**.
- **Physical Hardware &amp; Optical Status:** **Physical KV260 FPGA execution (`fpga_verified = false`) and physical optical bench measurements (`optical_verified = false`) remain `PENDING`.** Private RTL, register maps, framing rules, and compiled binaries remain withheld under NDA.
