# `HOCS FiBre`: Field-Bridge Evanescent Heterostructure

> **Nomenclature & Verification Scope Notice:**
> - **`HOCS FiBre`** (*Field-Bridge Evanescent Heterostructure*) is a representative working codename subject to trademark clearance and commercial renaming prior to final product release.
> - **Pre-Tapeout Simulation Tier:** Results below are computed directly by a **2D Finite-Difference Scalar Helmholtz Eigenmode solver** and a **2D Steady-State Thermal Poisson PDE solver** (`reports/16_hocs_fibre_evanescent_heterostructure_signoff.txt`). Physical thin-film optical constants (`n, k, dn/dT`) and electro-thermal endurance require wafer-coupon ellipsometry and lab characterization prior to 200 mm MPW tape-out.
> - **IP Firewall:** Exact BEOL PVD oxide composition, deposition process, and spacer film thicknesses remain strictly confidential under NDA inside `CodeTheEagle/HocsIntegrated`.

<div align="center">
  <img src="../assets/hocs_fibre_evanescent_heterostructure.png" alt="HOCS FiBre 2D Helmholtz Mode Profile, Tunnel-Bridge Thermo-Optic Boost, 2D Thermal Poisson Field, and P_pi Comparison" width="100%" />
  <p><sub><em>Sanitized 4-panel multiphysics output for <code>HOCS FiBre</code> (normalized bridge coordinate <code>d / d_opt</code>): Zone 1 evanescent mode overlap (<code>9.24%</code>), continuous thermo-optic boost curve (<code>2.35x</code> at nominal bridge), 2D thermal Poisson field with side isolation trenches, and active <code>P_pi</code> plus <code>20,736</code>-cell static bias reduction (<code>665.04 W -> 0.00 W</code> via Zone 3 trim).</em></sub></p>
</div>

---

## 1. The Core Bottleneck in Dense Si3N4 Optical Compute

Passive Si3N4 waveguides offer low propagation loss and wide transparency windows, making them ideal for dense `144 x 144` (`20,736`-cell) matrix crossbars. However, their weak native thermo-optic coefficient (`dn_eff/dT = 2.454e-5 K^-1`) imposes three severe penalties when building compact accelerators:

1. **High Dynamic `P_pi` Power:** Achieving a `pi` phase shift on a buried clad waveguide over `160 um` requires **`64.14 mW`** per active phase shifter in our 2D thermal Poisson baseline.
2. **Prohibitive Static Weight-Holding Power:** Holding volatile weights across `20,736` (`144 x 144`) cells at an average `0.5 * P_pi` continuous heater bias demands **`665.04 W`** of static heat alone before any computation begins.
3. **Expensive Monitor Taps:** Conventional power-tap monitoring requires dedicated Y-splitters, directional couplers, or epitaxial photodetectors inside every optical cell, inflating routing loss and foundry cost.

---

## 2. Three-Zone `HOCS FiBre` Architecture

`HOCS FiBre` introduces a thin, tunable **low-temperature BEOL PVD oxide cap** decoupled from the passive waveguide core by a precision **dielectric tunnel-bridge** (`d / d_opt`). By patterning the local deposition regime and bridge spacing across the same wafer without III-V or epitaxial steps, a single heterostructure executes three distinct functions:

| Functional Zone | Coupling Regime (`d / d_opt`) | Engineering Role | Key 2D PDE Result (Report `16`) |
| :--- | :---: | :--- | :--- |
| **Zone 1: Active Phase-Booster** | Nominal bridge (`1.00`) | Low-extinction regime boosting effective `dn_eff/dT` for `HOCS Helios` phase shifters | `9.24%` overlap, **`2.35x`** `dn_eff/dT` (`5.761e-5 K^-1`), `1.655 dB` IL (`160 um`), **`P_pi = 11.00 mW` (`5.83x` cut, `-82.8%`)** |
| **Zone 2: Zero-Splitter Inline Tap** | Tight bridge (compact patch) | Absorptive conductive/bolometric patch sampling local optical intensity inline | `1.207 dB` IL, **`24.27%` tapped** (`L = 5.0 um`, **`0` splitters**, `0` epitaxy; scaling patch length toward `~1 um` lowers tap ratio for monitor-only lanes) |
| **Zone 3: Non-Volatile Local Trim** | Nominal bridge (`1.00`) | One-time localized electro-thermal trim fixing static phase offsets permanently | `delta_n_eff = +0.00636`, `L_2pi = 133.7 um`, **`0.00 W` static hold** across `20,736` cells (vs **`665.04 W`** volatile baseline) |

---

## 3. Normalized Bridge-Spacing Sweep (2D Helmholtz Solver)

| Normalized Bridge (`d / d_opt`) | Effective Index `n_eff` | Evanescent Cap Overlap | `dn_eff/dT` Boost vs Baseline |
| :---: | :---: | :---: | :---: |
| `0.00` | `1.91166` | `21.43%` | `4.13x` |
| `0.40` | `1.86264` | `15.42%` | `3.26x` |
| `0.80` | `1.83398` | `11.06%` | `2.62x` |
| **`1.00` (Nominal)** | **`1.82427`** | **`9.24%`** | **`2.35x`** |
| `1.20` | `1.81672` | `7.61%` | `2.11x` |
| `1.60` | `1.80640` | `4.93%` | `1.71x` |
| `2.00` | `1.80038` | `2.99%` | `1.43x` |
| `2.60` | `1.79592` | `1.28%` | `1.18x` |

---

## 4. End-to-End Crossbar Ray-Path Link-Budget Reconciliation

Standalone test-coupon values in Section 2 (`1.655 dB` full Zone 1 @ `d/d_opt = 1.00` and `1.207 dB` / `24.27%` `5.0 um` Zone 2 characterization patch) are **not** stacked blindly in series on top of Report `13`'s `1.450 dB` routing-plus-cell allowance. In the reconciled production ray path:

| Scenario | Routing + `FiBre` Loss | Sub-Bank ENOB | Status / Mitigation |
| :--- | :---: | :---: | :--- |
| Report `13` Baseline Allowance | `1.450 dB` | `5.27 bits` | Original pre-`FiBre` budget |
| **Reconciled `FiBre` Ray Path** (`0.420` route + `0.752` Z3 @ `1.60` + `0.186` pre-split Z1 @ `2.00` + `0.079` `1.80%` Z2 micro-tap) | **`1.437 dB`** | **`5.28 bits`** | **PASS (`>= 5.00b` gate)** |
| Unoptimized Additive Stress (`+1.207 dB` Z2) | `2.657 dB` | `4.99 bits` | Rescued by [`HOCS Phystal`](PHYSTAL_PHYSICAL_DIGITAL_ORCHESTRATION.md) |
| Unoptimized Additive Stress (`+1.655 dB` Z1) | `3.105 dB` | `4.88 bits` | Rescued by [`HOCS Phystal`](PHYSTAL_PHYSICAL_DIGITAL_ORCHESTRATION.md) |
| Unoptimized Additive Stress (`+2.862 dB` Z1+Z2) | `4.312 dB` | `4.57 bits` | Rescued by [`HOCS Phystal`](PHYSTAL_PHYSICAL_DIGITAL_ORCHESTRATION.md) |

See [`reports/17_hocs_phystal_orchestration_and_fibre_budget_signoff.txt`](../reports/17_hocs_phystal_orchestration_and_fibre_budget_signoff.txt) and Gate `[10]`/`[11]` inside [`benchmarks/reproduce_oxpu_verification.py`](../benchmarks/reproduce_oxpu_verification.py).

## 5. Honest Engineering Boundaries & Next Characterization Gate

- **Propagation Loss Trade-Off:** The `1.655 dB` insertion loss over `160 um` in Zone 1 depends directly on the deposited cap's real extinction coefficient `k` at `850 nm`. Lowering `k` through deposition oxygen tuning reduces insertion loss proportionally while preserving the `2.35x` thermo-optic boost.
- **Physical Verification Gate:** Spectroscopic ellipsometry (`n, k`), temperature-stage prism/ring `dn/dT` extraction, and reversible vs non-volatile endurance sweeps on test coupons are required before locking final MPW mask dimensions.
- **Report Link:** [`reports/16_hocs_fibre_evanescent_heterostructure_signoff.txt`](../reports/16_hocs_fibre_evanescent_heterostructure_signoff.txt).
