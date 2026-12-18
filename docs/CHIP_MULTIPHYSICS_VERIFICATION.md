# Chip Co-Package Multiphysics Verification & V3.0 TITAN 250 MHz Sign-Off

This document summarizes independent physical, thermal, mechanical, and analog electro-optical verification runs executed beyond the Vivado RTL/SDF digital flow, alongside the full-die **V3.0 TITAN Rev-2 (`250.0 MHz` / `896 Gbps`)** closure update on `xck26-sfvc784-2LV-c`.

All raw geometry files (`.step`, `.inp`, `.cir`, `.gds`), foundry layer definitions, and proprietary thin-film process parameters remain strictly protected inside the private engineering repository. Only solver-measured results and sanitized plots are published here.

---

## 1. 3D VIPPO Co-Package Envelope (`Build123d` STEP Assembly)

<div align="center">
  <img src="../assets/vippo_3d_package_assembly.png" alt="HOCS OXPU V2 3D VIPPO Co-Package Assembly and X-Z Stack Cross-Section" width="100%" />
  <p><sub><em>Parametric 3D VIPPO package compound (26 x 26 mm carrier, 9.98 x 19.57 mm photonic PIC, 25 um edge-coupler gap to 850 nm GaAs VCSEL array, flanking control EIC chiplets, TIM, and 1.20 mm copper spreader lid).</em></sub></p>
</div>

---

## 2. 3D Thermo-Mechanical CTE Misalignment FEA (`CalculiX CrunchiX 2.21`)

Edge-coupled photonics operating across `25.0 C` to `75.0 C` (`+50.0 C` thermal swing) must constrain thermal expansion mismatch between the `GaAs` laser array (`5.73 ppm/C`) and the `Si3N4/Si` photonic die (`2.60 ppm/C`). We solved a 3D multi-material `C3D8` hexahedral thermo-mechanical deck directly in **CalculiX 2.21**.

<div align="center">
  <img src="../assets/calculix_vippo_cte_fea.png" alt="CalculiX 3D FEA 25 C to 75 C Edge-Coupler Misalignment and von Mises Stress" width="100%" />
</div>

| Packaging Architecture (`25 C -> 75 C`) | Max Total Facet Slip | Lateral Y Slip | Gap Delta X | GaAs Peak von Mises | GaAs Safety Factor (vs 65 MPa) | Si/Si3N4 Peak Stress |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline Organic Carrier (`16 ppm/C`) + Polymer Epoxy** | `0.226 um` | `0.160 um` | `0.177 um` | `25.57 MPa` | `2.54x` | `63.94 MPa` |
| **Matched Si Submount (`3.2 ppm/C`) + Passive V-Groove Stop** | **`0.015 um`** | **`0.006 um`** | **`0.007 um`** | **`13.83 MPa`** | **`4.70x`** | **`35.97 MPa`** |

Matching the carrier CTE to silicon (`3.2 ppm/C`) and locking the interface with a silicon V-groove stop holds thermally induced facet slip to `15 nm` across the full `18 mm` optical array while keeping GaAs stress at `13.83 MPa` (`4.70x` safety factor).

---

## 3. 3D Thermal Crosstalk FEA Between Adjacent Phase Shifters (`CalculiX 2.21`)

Thermo-optic heaters on dense pitch require verification that active phase tuning does not perturb neighboring optical lanes. Using steady-state 3D `*HEAT TRANSFER` (`DC3D8`) with a `3.0 mW` heater at `X = 0`, an adjacent waveguide core at `X = +20 um`, and a `25.0 C` bottom silicon sink:

<div align="center">
  <img src="../assets/calculix_thermal_crosstalk_trench.png" alt="CalculiX 3D Thermal Crosstalk FEA with and without Deep Air Isolation Trench" width="100%" />
</div>

- **Without Isolation Trench:** Active core `66.15 C`, neighbor core (`+20 um`) `25.25 C` (`+0.25 C` rise = `0.60%` crosstalk; vertical conduction into the `148 W/(m*K)` Si substrate dominates over lateral oxide spreading).
- **With `6 um` Deep Air Trench (`X = 7..13 um`):** Active core `66.49 C`, neighbor core `25.19 C` (`+0.19 C` rise = `0.45%` crosstalk, `1.34x` further isolation).

---

## 4. Analog Electro-Optical Lane & PRBS-7 Eye Diagrams (`Ngspice 45.2`)

To disclose external analog power separately from the FPGA digital control core and check high-speed flip-chip bump bandwidth, we simulated the `1.8 V` VCSEL TX path (`L_vippo = 150 pH`) and `1.2 V` inverting shunt-feedback TIA RX path in **Ngspice 45.2**.

<div align="center">
  <img src="../assets/ngspice_eo_ac_transient.png" alt="Ngspice 45.2 AC Bandwidth and Transient Step Response of Flip-Chip VIPPO VCSEL and TIA" width="100%" />
</div>

<div align="center">
  <img src="../assets/ngspice_nrz_pam4_eye_diagram.png" alt="Ngspice 45.2 PRBS-7 30 Gbps NRZ and 56 Gbaud PAM4 RX Eye Diagrams" width="100%" />
</div>

- **Measured Analog Power Split (`100%` Active Duty):**
  - TX VCSEL driver (`1.8 V`, `13.37 mA`): `24.07 mW / lane` (`-3 dB` BW `73.26 GHz`, `tr = 3.58 ps`)
  - RX photodiode + shunt-feedback TIA (`1.2 V`, `12.00 mA`): `14.40 mW / lane` (`-3 dB` BW `21.21 GHz`, `tr = 9.36 ps`)
  - Combined analog front-end: `38.47 mW / lane` (`5.54 W` across all 144 lanes at 100% duty, separate from the `1.046 W - 1.457 W` TITAN Rev-2 FPGA digital core and scaled down by `Zero-Skip` sparsity gating).
- **Eye Diagram Findings (`PRBS-7`):**
  - **`30 Gbps NRZ` (`UI = 33.33 ps`, baseline TIA):** Clean open eye with `53.8 mV` minimum vertical opening.
  - **`56 Gbaud PAM4 / 112 Gbps` (`UI = 17.86 ps`):** Requires shunt inductive peaking (`L_peak = 0.85 nH`) and reduced photodiode capacitance (`35 fF`), opening all three PAM4 eyes to `10.5 mV / 10.3 mV / 10.4 mV` (`10.3 mV` worst eye).

---

## 5. V3.0 TITAN Rev-2 Full-Die `250.0 MHz` Timing Closure (`Vivado 2026.1`)

Building on the Rev-1 `143.37 MHz` 12-region P&R baseline, **V3.0 TITAN Rev-2** closed full-die `250.0 MHz` (`4.000 ns`) timing across all 8 compute clusters and 32 URAM288 blocks in `31m:01s` ([`11`](../reports/11_v30_titan_rev2_250mhz_signoff.txt)):

- **Post-Route Timing (`xck26-sfvc784-2LV-c`):** `WNS = +0.252 ns` (`0` failing setup paths), `WHS = +0.055 ns` (`0` failing hold paths), `WPWS = +1.200 ns`, **Achieved Fmax = `266.81 MHz`** (`CLOSED_250MHZ`), delivering **`896.0 Gbps`** full PL-scaled bandwidth (`8 x 112G PAM4`).
- **Utilization & DRC:** `23,156` LUTs (`19.77%`), `33,232` FFs (`14.19%`), `352` DSP48E2 (`28.21%`), `32` URAM288 (`50.00%`), `32` BRAM36 (`22.22%`), **`0` DRC errors**, **`0` critical warnings**.
- **Verification & 2-Corner Power:** `8/8` XSim stress PASS (`0` fail, `0xFFFFFFFF` 32-district lock, `0xFF` 8-lane PAM4 Zero-BER); `1.046 W` (`25 C`, `Tj = 27.4 C`) / `1.457 W` (`75 C`, `Tj = 84.3 C`).
