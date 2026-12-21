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

## 4. 2D Laplace Parasitic Extraction & Distributed Sub-Bank SPICE (`Ngspice 45.2`)

To eliminate lumped-capacitance guesswork between `36`-photodiode KCL columns and receiver TIA bandwidth, we solved the 2D electrostatic Laplace field equation (`div(eps * grad(V)) = 0`) across the `14.7493 um` column pitch (`W = 2.00 um` top metal over `4.50 um` `SiO2` + silica-filled flip-chip underfill, grounded Si substrate and neighbor column traces) and drove the resulting multi-segment distributed `R-C` photodiode ladder directly in **Ngspice 45.2** ([`12`](../reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)).

<div align="center">
  <img src="../assets/ngspice_eo_ac_transient.png" alt="2D Laplace Parasitic Potential Field and Ngspice 45.2 Distributed Sub-Bank AC Bandwidth" width="100%" />
</div>

<div align="center">
  <img src="../assets/ngspice_nrz_pam4_eye_diagram.png" alt="Ngspice 45.2 Distributed-RC 28.75 Gbps NRZ Half-Bank and Gen-3 56 Gbaud PAM4 Quarter-Bank RX Eyes" width="100%" />
</div>

- **2D Laplace Extracted Interconnect Parasitics (`14.7493 um` Pitch):**
  - Line capacitance (substrate + both adjacent columns): `78.85 aF/um` (`1.163 fF / pitch`, `R_seg = 0.166 Ohm / pitch`), plus `0.88 fF` for a `10.0 um` octagonal micro-bump UBM pad.
  - **18-PD Half-Bank (`4.14 Tb/s` / `28.75 Gbps NRZ` Floor, `2` TIAs/col = `288` RX TIAs):** `36.00 fF` (`18 x 2.0 fF` PDs) + `20.93 fF` (`250.7 um` center-tapped wire) + `0.88 fF` (bump pad) = **`57.81 fF` total load** (`<= 60 fF` budget; an unsplit `36`-PD column would exceed `100 fF` and drop to `18.45 GHz`).
  - **9-PD Quarter-Bank (`Gen-3` `16.13 Tb/s` / `56 Gbaud PAM4` Target, `4` TIAs/col = `576` RX TIAs):** `18.00 fF` PDs + `10.47 fF` wire + `0.88 fF` pad = **`29.34 fF` total load**.
- **Simulated Analog Front-End Power & Bandwidth (`100%` Dense Active Duty, Separate From FPGA Core):**
  - TX VCSEL driver (`1.8 V`, `13.37 mA`, `L_vippo = 150 pH`): `24.07 mW / emitter` (`-3 dB` BW `73.27 GHz`, `tr = 3.67 ps`).
  - `18`-PD Half-Bank RX TIA (`1.2 V`, `12.00 mA`, `57.81 fF` extracted load): `14.40 mW / TIA` (`-3 dB` BW **`21.29 GHz` > `20.13 GHz` needed**, `tr = 11.94 ps`, **`88.8 mV` PRBS-7 `28.75 Gbps NRZ` vertical eye opening**).
  - **Mode A - Full-Parallel `16 x (36 x 36)` Execution (`4.14 Tb/s`, `298.08 TOPS` `INT4` / `74.52 TOPS` `INT8`):** Activating all `16` quadrant sub-crossbars simultaneously drives `16 x 36 = 576` sub-columns x `2` half-banks = **`1,152` RX TIAs (`16.59 W` RX)** + **`576` quadrant `3.0 mW` SM-VCSEL TX drivers (`13.86 W` TX)** = **`30.45 W` combined external E-O analog TDP at 100% dense duty** (`~14.2 W` typical under `Zero-Skip` sparsity; fits comfortably inside a standard `< 75 W` slot-powered PCIe card).
  - **Mode B - `4:1` Column-Multiplexed Edge Mode (`74.52 TOPS` `INT4` / `18.63 TOPS` `INT8`):** Time-sharing `288` half-bank RX TIAs (`4.15 W` RX) and `144` TX drivers (`3.47 W` TX) across the `4` vertical quadrants cuts external E-O analog TDP `4x` to **`7.61 W` at 100% duty**.
  - **`16.13 Tb/s` Gen-3 Target (`9`-PD Quarter-Bank Peaked RX, `29.34 fF`, `L_peak = 0.42 nH`):** `0.0 dB` peaking overshoot, **`25.7 / 25.5 / 25.6 mV` stacked PRBS-7 `56 Gbaud PAM4` eyes** (`25.5 mV` worst eye); requires `2,304` quarter-bank RX TIAs (`33.18 W` RX + `13.86 W` TX = `47.04 W` E-O) in full-parallel mode or `576` TIAs (`11.76 W` E-O) in `4:1` mux mode.

---

## 5. V3.0 TITAN Rev-2 Full-Die `250.0 MHz` Timing Closure (`Vivado 2026.1`)

Building on the Rev-1 `143.37 MHz` 12-region P&R baseline, **V3.0 TITAN Rev-2** closed full-die `250.0 MHz` (`4.000 ns`) timing across all 8 compute clusters and 32 URAM288 blocks in `31m:01s` ([`11`](../reports/11_v30_titan_rev2_250mhz_signoff.txt)):

- **Post-Route Timing (`xck26-sfvc784-2LV-c`):** `WNS = +0.252 ns` (`0` failing setup paths), `WHS = +0.055 ns` (`0` failing hold paths), `WPWS = +1.200 ns`, **Achieved Fmax = `266.81 MHz`** (`CLOSED_250MHZ`), delivering **`896.0 Gbps`** full PL-scaled bandwidth (`8 x 112G PAM4`).
- **Utilization & DRC:** `23,156` LUTs (`19.77%`), `33,232` FFs (`14.19%`), `352` DSP48E2 (`28.21%`), `32` URAM288 (`50.00%`), `32` BRAM36 (`22.22%`), **`0` DRC errors**, **`0` critical warnings**.
- **Verification & 2-Corner Power:** `8/8` XSim stress PASS (`0` fail, `0xFFFFFFFF` 32-district lock, `0xFF` 8-lane simulated XSim PAM4 error-free stress window); `1.046 W` (`25 C`, `Tj = 27.4 C`) / `1.457 W` (`75 C`, `Tj = 84.3 C`).
