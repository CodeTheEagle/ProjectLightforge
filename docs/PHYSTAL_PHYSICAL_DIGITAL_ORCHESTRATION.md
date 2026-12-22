# `HOCS Phystal`: Physical-Digital Symbiotic Tensor Allocation & Thermodynamic Dispatch Plane

> **Nomenclature & Verification Scope Notice:**
> - **`HOCS Phystal`** (*Physical-Digital Symbiotic Tensor Allocation & Thermodynamic Dispatch Plane*) is a representative working codename subject to trademark clearance and commercial renaming prior to final product release.
> - **Evidence Tier:** `[Pre-Tapeout Control-Plane Co-Design / Open Python Proof]`. All quantitative results below are directly reproducible in [`benchmarks/reproduce_oxpu_verification.py`](../benchmarks/reproduce_oxpu_verification.py) (Gates `[10]` and `[11]`) and archived in [`reports/17_hocs_phystal_orchestration_and_fibre_budget_signoff.txt`](../reports/17_hocs_phystal_orchestration_and_fibre_budget_signoff.txt). No physical photonic wafer has been fabricated yet.

<div align="center">
  <img src="../assets/hocs_phystal_orchestration_plane.png" alt="HOCS Phystal 4-Panel Link Budget Reconciliation, Hungarian Placement, Lyapunov Thermal Governor, and MLP Accuracy Recovery" width="100%" />
  <p><sub><em>4-panel simulation output for <code>HOCS Phystal</code> (reconciled in Reports <code>17</code> &amp; <code>18</code>): reconciled <code>FiBre</code> link budget (<code>5.28 bits</code> nominal vs additive stress cases <code>4.99 / 4.88 / 4.57 bits</code>), Hungarian precision-to-physics assignment across 16 sub-banks (<code>M = 256x MSB</code>, <code>m = 16x Mid</code>, <code>L = 1x LSB</code>), Lyapunov hotspot reduction (<code>7.02 C -> 5.43 C</code>, <code>-22.6%</code>; healthy wear skew <code>5.57x -> 1.10x</code>), and stressed 2-layer MLP accuracy recovery under fair identical glitch injection.</em></sub></p>
</div>

---

## 1. Why Classical Schedulers Fail on Analog Photonics

Conventional GPU and TPU schedulers assume every compute tile is bit-exact and thermally interchangeable. On analog optical accelerators, that assumption breaks under real wafer variation, aging, and localized heating:

- A blind static scheduler can accidentally assign high-significance `256x` MSB tensor slices onto a lossy or drifted sub-bank, amplifying analog noise by `256x`.
- Hotspots stay pinned to static bank coordinates, accelerating emitter wear skew across the die.
- Unflagged single-lane optical glitches propagate straight into accumulated matrix outputs.

**`HOCS Phystal`** replaces static virtual-tile scheduling with a **live closed-loop physical-digital allocation plane** sitting between `LSS-6D` and the `16` (`36 x 36`) optical sub-banks, driven exclusively by read-only `Ring 2` telemetry:

`s_b(t) = [IL_b(t), sigma_phi,b(t), S_19,b(t), T_b(t), A_b(t)]`

where `IL_b(t)` comes from `FiBre` Zone 2 `1.80%` micro-taps, `sigma_phi,b(t)` from `HOCS Helios` `Mod-360` residuals, `S_19,b(t)` from `HOCS Modulo` `mod 19` RRNS syndromes, `T_b(t)` from thermal monitors, and `A_b(t)` from cumulative VCSEL stress counters.

---

## 2. Three Coupled Optimization Mechanisms

1. **Hungarian Bipartite Precision-to-Physics Matching (`linear_sum_assignment`):**
   - Minimizes `C(k, b) = (scale_k)^2 * 2^(-2 * ENOB_b)` across `INT8` bit-sliced passes (`256x` `W_hi*X_hi` MSB, `16x` `W_hi*X_lo` & `W_lo*X_hi` Mid, `1x` `W_lo*X_lo` LSB).
   - Healthy cool sub-banks (`>= 5.20 bits`) always receive `256x` MSB passes.
   - Degraded sub-banks (`4.42 - 4.65 bits`) automatically absorb `1x` LSB passes, where `1 LSB` analog noise is attenuated `256x` relative to MSB.
2. **Adaptive `HOCS Modulo-ECC` (`{19, 23}` Dual-Parity `d_min = 3` `RRNS-FEC`) Auto-Promotion:**
   - Whenever any sub-bank drops below `4.80 bits` ENOB or reports non-zero syndrome faults, `Phystal` encodes promoted slices across `6` coprime `<= 5-bit` moduli `(13, 15, 16, 17; 19, 23)`.
   - Because `19 x 23 = 437 > 16 x 17 = 272`, the algebraic `rrns_fec_decode` function locates and corrects **any single-channel optical glitch in 1 pass with `0 LSB` error and zero replay stall** (`5,000/5,000` in Gate `[2]`, `61/61 -> 0/61` in Gate `[11]`, and `38,537 -> 0` in Gate `[12]`).
3. **Lyapunov Thermodynamic & Emitter-Wear Governor:**
   - Adds a bounded thermal and aging penalty (`lambda = 0.45`) to the healthy sub-bank assignment cost while keeping a hard guard against placing `MSB/Mid` slices on degraded banks.
   - Rotates heavy switching loads dynamically across cool healthy `HOCS Umbra` standby banks, flattening hotspots and equalizing VCSEL aging.

---

## 3. Controlled Head-to-Head Results (Reports `17` &amp; `18`, Identical `r6` Corruptions on Both)

Both schedulers receive **identical random analog noise and identical `r6` single-residue corruptions** across `4/16` degraded sub-banks (`+2.55..+2.85 dB` excess loss, `~4.42-4.65 bits` ENOB) and `+12 C` initial hotspot skew over `200` scheduling epochs. Blind reconstructs unprotected `CRT-4` (`r6[:4]`), while `HOCS Phystal` decodes all 6 moduli via `rrns_fec_decode(r6)`. Zero glitch counters are hardcoded.

| Metric | Static Blind (`CRT-4`) | `HOCS Phystal` (`RRNS-FEC-6`) | Improvement |
| :--- | :---: | :---: | :---: |
| **Pure Hungarian `INT8` RMSE (no glitch)** | Baseline | Lower error | **`1.33x` lower error** |
| **Controlled `INT8` RMSE (identical `r6` faults)** | Uncoded `CRT-4` wrap | Zero-error `RRNS-FEC` | **`596.17x` lower error** |
| **Dynamically Decoded Glitches (Gate `[11]`)** | `47` escaped (`/69` hits) | **`0` escaped (`/69` hits)** | **`100%` corrected (`d_min = 3` FEC)** |
| **Steady-State Hotspot `dT_peak`** | `7.02 C` | **`5.43 C`** | **`-22.6%` peak rise** |
| **Healthy-Bank Wear Skew (Max/Min)** | `5.57x` | **`1.10x`** | **Balanced emitter aging** |
| **Stressed 2-Layer MLP OCR (Gate `[12]`)** | `91.56%` (`25,864` escapes) | **`100.00%` (`0` escapes)** | **`+8.44` pp full recovery** |

---

## 4. End-to-End `HOCS FiBre` Link-Budget Reconciliation

Report `16` published standalone test-coupon figures for Zone 1 (`1.655 dB` @ `d/d_opt = 1.00`, `160 um`) and Zone 2 (`1.207 dB` = `24.27%` tap @ `5.0 um`). On a production crossbar ray path, those elements are **not** blindly stacked in series on top of Report `13`'s `1.450 dB` allowance:

| Ray-Path Component | Loss (`dB`) | Resulting Sub-Bank ENOB | Role / Notes |
| :--- | :---: | :---: | :--- |
| Report `13` Baseline Allowance | `1.450` | `5.27 bits` | Original routing + cell excess allocation |
| Reconciled `Phi-Wave` Sub-Bank Route | `0.420` | | Passive waveguide & split excess |
| Reconciled `Zone 3` Non-Volatile Cell | `0.752` | | `d/d_opt = 1.60`, `L = 135 um`, `0.00 W` hold |
| Shared `Zone 1` Pre-Split Fine Trim | `0.186` | | `d/d_opt = 2.00`, `L = 55 um`, shared pre-split |
| `Zone 2` Monitor Micro-Tap (`1.80%`) | `0.079` | | Closed-loop monitor (not `5 um` `24.3%` coupon) |
| **Total Reconciled Waveguide + `FiBre`** | **`1.437`** | **`5.28 bits`** | **PASS (`>= 5.00 bits` gate)** |
| *Additive Stress: Blind `+Z2` (`+1.207 dB`)* | *`2.657`* | *`4.99 bits`* | *Not nominal path; rescued by `Phystal`* |
| *Additive Stress: Blind `+Z1` (`+1.655 dB`)* | *`3.105`* | *`4.88 bits`* | *Not nominal path; rescued by `Phystal`* |
| *Additive Stress: Blind `+Z1+Z2` (`+2.862 dB`)* | *`4.312`* | *`4.57 bits`* | *Not nominal path; rescued by `Phystal`* |

---

## 5. Independent Reproduction

```bash
python benchmarks/reproduce_oxpu_verification.py
```

Gates **`[10]`** (`FiBre` reconciled link budget), **`[11]`** (fair `HOCS Phystal` Hungarian + Lyapunov + live `RRNS-FEC` proof), and **`[12]`** (independent stressed-wafer MLP OCR recovery) enforce strict quantitative `PASS/FAIL` exit codes alongside Gates `[1]..[9]` and `[13]..[16]`.
