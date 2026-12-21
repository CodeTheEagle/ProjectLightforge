# Optical Interconnect Physics, VIPPO Packaging & Thermo-Optic Control

This reference details the black-box physical operating principles of HOCS Integrated's **OXPU (Optical Crossbar Processing Unit)** optical matrix engine, **VIPPO (Vertically Integrated Packaging Photonic Optics)** assembly model, and continuous 25 to 75 C thermo-optic stabilization loop.

> Related documents: [Hardware Architecture](ARCHITECTURE.md) | [3D FEA & SPICE Verification](CHIP_MULTIPHYSICS_VERIFICATION.md) | [Scaling & Economics](SCALABILITY.md) | [Security Threat Model](SECURITY_THREAT_MODEL.md)

---

## 1. Copper Interconnect Energy Wall vs. Optical Matrix Multiplication

In electronic GPUs and CMOS AI ASICs, arithmetic logic cells scale faster than metallic board and package wiring. Moving operands across copper traces incurs capacitive charging energy (`E = C x V^2`), skin-effect attenuation, and multi-stage SerDes retimer losses:

- **Electronic Copper Limitation:** As lane rates rise toward 112G PAM4 per pair over longer trace spans, electrical equalizers and retimers consume a growing fraction of total package TDP before any tensor multiply-accumulate (`MAC`) finishes.
- **Optical Spatial Parallelism:** Once operands modulate coherent or modulated optical intensity inside an optical crossbar, linear weighted summation occurs at picosecond-class propagation velocity across phase-matched waveguides without charging long metallic capacitive buses during matrix dot products.
- **Hybrid Role Partitioning:** OXPU avoids forcing photonics into control tasks where digital CMOS excels. Optical paths execute dense linear algebra (`144 x 144` passes), while deterministic digital silicon (`xck26`) handles SRAM tiling, quantization (`INT4 / INT8 / FP8`), nonlinear activations (Linear, ReLU, Piecewise SiLU), and safety interlocks.

---

## 2. VIPPO Vertical Packaging & 4-District Spatial Partitioning

Conventional integrated silicon photonics often attempts monolithic III-V laser bonding directly onto logic wafers, introducing high process complexity and compound yield risk. **VIPPO** decouples fabrication across three independent industrial lanes:

| Layer | Technology Plane | Role in VIPPO Stack | Supply-Chain Advantage |
| :---: | :--- | :--- | :--- |
| **Layer 1** | **850 nm VCSEL Arrays** | Multi-channel vertical optical excitation (4 districts x 36 ch = 144 channels) | Uses high-volume datacom optoelectronics |
| **Layer 2** | **200 mm CMOS-Compatible Si3N4 Plane** | Passive waveguide matrix and proprietary electro-optic modulation stack (under NDA) | Compatible with commercial 200 mm MPW and pilot foundries |
| **Layer 3** | **Flip-Chip Electro-Optical Ring** | Dual-bank TX/RX SerDes, DAC, and ADC perimeter interfaces over 4-layer FR-4 PCB | Supports Known-Good-Die (KGD) screening prior to bonding |

### Known-Good-Die (KGD) Yield Decoupling
Monolithic co-fabrication suffers multiplicative defect compounding:

- `Yield_monolithic = Yield_CMOS x Yield_Laser x Yield_Waveguide x Yield_Assembly`
- Under **VIPPO KGD screening**, optical emitters (`850 nm` VCSEL arrays), passive `200 mm` Si3N4 photonic dies, and digital control boards (`xck26` + FR-4 carrier) are verified independently before vertical Flip-Chip mating, isolating faulty dies before final packaging.

```mermaid
flowchart TB
    KGD1["Known-Good 850 nm VCSEL Array<br/>Pre-Screened Optical Sources (4 x 36 Ch)"] --> MATE["Precision Vertical Flip-Chip Mating"]
    KGD2["Known-Good 200 mm Si3N4 Matrix<br/>144 x 144 Dual-Rail Waveguide Plane"] --> MATE
    KGD3["Known-Good Kria K26 + FR-4 Carrier<br/>250 MHz Control Plane & Isolated Rails"] --> MATE
    MATE --> TEST["Post-Bond Self-Test over PCIe<br/>112G PAM4 PRBS-31 BER & IEEE 802.3 CRC32"]
```

---

## 3. Differential Dual-Rail Signaling & Common-Mode Noise Rejection

Optical analog channels are vulnerable to slow laser power drift, ambient thermal bias offsets, and shared supply noise. OXPU routes operands differentially across paired **Bank A** and **Bank B** rails (`288-bit` aggregate control bus = `144` paired channels):

1. **Common-Mode Rejection:** Uniform intensity fluctuations affecting both paired paths cancel when differential optical energy is sampled and converted into digital accumulators.
2. **Baseline Stabilization:** Paired encoding reduces zero-point offset sensitivity compared to single-ended unipolar optical thresholding.
3. **Inline Bus Integrity Screening:** Paired frames pass single-cycle IEEE 802.3 CRC32 verification alongside Dead-Bus, Photodiode Saturation, and Common-Mode EMI hardware checks (`2,048 / 2,048` LFSR-stalled beats preserved with zero loss; [`06`](../reports/06_gate_level_sdf_and_qemu_signoff.txt)).

---

## 4. Thermo-Optic Phase Drift (`dn/dT`) & `Mod-360` Optical Flyback

Refractive-index temperature sensitivity (*dn/dT*) is a primary operational hazard in integrated photonics. Across a 50 C data-center rack swing (25 C lab baseline to 75 C ambient stress), cumulative waveguide phase shift exceeds **2,590 deg (`7.2 x 2pi` radians)**, overflowing fixed linear micro-heater DAC ranges.

**How `Mod-360` Solves Infinite Drift With Bounded Hardware:**
- Because coherent optical interference repeats every full `2pi` (`360 deg`) period, tracking only requires locking modulo `360 deg` inside a deterministic 14-bit fixed-point hardware control loop closed at 250 MHz (`WNS +0.157 ns` OOC; `+0.079 ns` Full-SoC V2.5).
- Whenever continuous heating drives a district actuator near its travel boundary, hardware executes an automatic **360-deg optical flyback**, wrapping phase headroom cleanly without dropping pipeline lock.
- Internal PID coefficients, gain tables, and DAC calibration curves remain private IP inside `CodeTheEagle/HocsIntegrated`, while external post-route verification proves **`<= +/- 0.08 deg` steady-state phase lock across 40, 55, 65, and 75 C** in both Vivado Post-Route Gate-Level SDF Slow (`-sdfmax`) and Fast (`-sdfmin`) corners plus bit-exact `RV64` firmware parity (`06`).

---

## 5. Sub-Banked KCL Optical Link Budget, Single-Mode Polarization Lock & `4.14 Tb/s` Floor

A common critique of large-radix (`144 x 144`) `850 nm` photonic crossbars involves three physical constraints: (a) multi-mode `850 nm` VCSELs suffer modal speckle noise when coupled into single-mode `Si3N4` waveguides, (b) single-mode `850 nm` VCSELs bound per-emitter optical launch power to `~2-3 mW`, and (c) passively splitting `1:144` (`21.58 dB`) and passively recombining `144:1` in single-mode waveguides incurs a second `21.58 dB` Liouville optical reciprocity penalty (`45.47 dB` total cell loss, collapsing receiver SNR to `0.00 bits` ENOB).

OXPU eliminates both modal speckle and single-mode combiner reciprocity loss while locking aggregate optical throughput at or above the **`4.14 Tb/s` (`144 x 28.75 Gbps` CEI-28G-VSR NRZ)** minimum baseline floor:

1. **`16 x (36 x 36)` Quadrant Sub-Crossbars + Photocurrent-Domain KCL Column Summing:** Each `144`-channel matrix axis is partitioned into `4 x 4` (`16`) optical sub-crossbars of `36 x 36` (`20,736` total crosspoints; `41,472` Dual-Rail cells). Optical fan-out per emitter is capped at `1:36` (`15.56 dB`). Crucially, column summation is performed in the **electrical photocurrent domain via Kirchhoff's Current Law (KCL)** across `36` miniature low-capacitance (`~2 fF`) crosspoint PIN photodiodes split into two 18-diode half-banks, each feeding its own shunt-feedback TIA and summed digitally (`0 dB` optical combiner reciprocity loss), while paired Bank A / Bank B balanced detection suppresses common-mode VCSEL Relative Intensity Noise (RIN) by `22 dB`.
2. **Polarization-Locked (`OPSR >= 20 dB`) Single-Mode `850 nm` VCSELs (`3.0 mW`) + On-Chip `TE-Pass` Filter:** Oxide-relief / surface-grating single-mode `850 nm` VCSELs (`3.0 mW` launch, `>= 20 dB` Orthogonal Polarization Suppression Ratio) feed an adiabatic spot-size converter (`0.81 dB` coupling loss) and on-chip `TE-pass` polarizer (`0.04 dB` penalty). Any residual polarization fluctuation converts into common-mode amplitude ripple cancelled across the Dual-Rail balanced column bus rather than differential phase error.
3. **First-Principles Link Budget From `4.14 Tb/s` Floor to Gen-3 Target:** At the `28.75 Gbps/lane` (`CEI-28G-VSR` NRZ) baseline floor (`144 x 28.75 Gbps = 4,140.0 Gbps = 4.14 Tb/s` = `517.5 GB/s`; `1,192.32 TOPS` peak binary-input MAC rate where 1 NRZ symbol = 1 MAC, `298.08 TOPS` for bit-serial `INT4` activations, and `74.52 TOPS` for bit-sliced `INT8`), a 2D electrostatic Laplace solve across the `14.7493 um` column pitch (`78.85 aF/um`) extracts **`57.81 fF` total load per 18-diode half-bank** (`36.00 fF` diodes + `20.93 fF` wire + `0.88 fF` micro-bump pad, `<= 60 fF`). Driven as a distributed `R-C` ladder in `Ngspice 45.2`, each half-bank TIA reaches **`21.29 GHz` `-3 dB` bandwidth** (`> 20.125 GHz` noise BW; `88.8 mV` PRBS-7 `28.75G NRZ` vertical eye opening; `7.61 W` total external E-O power across `144` TX + `288` RX TIAs at 100% duty, [`12`](../reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)), yielding `17.87 dB` cell optical loss, `1.765 mW` aggregate column optical power, `3.22 uA_rms` integrated shot + dual-TIA + residual RIN noise, `33.51 dB` SNR, and **`5.27 bits` simulated column sub-bank ENOB** ([`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).

Gen-3 `16.13 Tb/s` (`112G PAM4` / `56 Gbaud`) target boundary: reaching `56 Gbaud` requires splitting each `36`-PD sub-bank into **four `9`-diode quarter-banks** (`29.34 fF` 2D-Laplace load, shunt-peaked `L_peak = 0.42 nH`, `25.5 mV` min stacked PAM4 eye, `576` RX TIAs = `11.76 W` external E-O power), where `4x` TIA noise summation lowers sub-bank ENOB to **`4.55 bits`** (`2,322.43 TOPS` 2-bit symbol rate / `1,161.22 TOPS` `INT4` / `290.30 TOPS` sliced `INT8`).

<div align="center">
  <img src="../assets/subbanked_sm_vcsel_and_mimo_pid.png" alt="4.14 Tb/s Floor to Gen-3 Target KCL Sub-Banked Column ENOB and 144-Loop MIMO PID Eigenvalue Locus" width="100%" />
  <p><sub><em>Left: Simulated column sub-bank ENOB across 144 lanes from the 4.14 Tb/s (28.75G NRZ, 2 half-bank TIAs/sub-bank = 57.81 fF) baseline floor (5.27 bits) to the Gen-3 16.13 Tb/s (112G PAM4, 4 quarter-bank TIAs/sub-bank = 29.34 fF, 4.55 bits) target. Right: 144-loop coupled Mod-360 thermal-PID Z-plane eigenvalue locus (max|z| = 0.94851 &lt; 1.000).</em></sub></p>
</div>

---

## 6. 144-Loop Coupled Thermo-Optic MIMO PID Stability & Active Trim Power

1. **Unconditional Multi-Loop (`144`-Channel) Z-Plane Stability (`|z|_max < 1.000`):** Independent single-input single-output (SISO) heater loops can oscillate if inter-channel thermal coupling shifts closed-loop poles outside the discrete unit circle. Importing the `CalculiX 2.21` 3D steady-state `*HEAT TRANSFER` coupling ratio at `20 um` waveguide pitch (`0.60%` without trench; `0.45%` with a deep air isolation trench; [`12`](../reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)) into the full `288`-state (`144`-loop) discrete state-space plant matrix confirms a maximum spectral radius of **`|z|_max = 0.94851 < 1.00000`** (`0.94864` without trench; `0.96213 < 1.00000` even under an extreme `20.0%` thermal crosstalk stress sweep), guaranteeing asymptotic MIMO convergence without oscillation ([`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).
2. **Decoupling High-Speed Operand Modulation From Quasi-Static `Si3N4` Thermal Trim:** Because `Si3N4` has a lower thermo-optic coefficient (*dn/dT* `~ 2.45 x 10^-5 / K`) than crystalline silicon, OXPU never uses thermal heaters to switch high-speed tensor activations. Fast `28.75 - 112 Gbps` operand modulation executes on the low-capacitance active EO stack (under NDA) and VCSEL TX drivers (`24.07 mW/lane`, `73.26 GHz` `-3 dB` BW), whereas air-trench-isolated micro-heaters (`~3.0 mW` nominal per active trim zone) handle only slow ambient `Mod-360` bias stabilization.

---

## 7. Hardware-Software Co-Design: Exact `[-128..+127]` `INT8` Monte Carlo & Trained MLP Task Accuracy

To bridge `5.27-bit` simulated sub-bank ENOB and wafer lithography dispersion to neural network inference without overclaiming single-shot `8-bit+` analog linearity, OXPU combines **`Ring -1` sealed factory/ATE calibration (`G_cal`)** with **exact `256`-code `[-128..+127]` bit-sliced digital reconstruction** (`W = 16*W_hi + W_lo` with signed `W_hi in [-8..+7]` and unsigned `W_lo in [0..+15]`):

| Operating Mode (`1,000` Virtual Dies Tensor MC + `200` Dies x `600` Held-Out OCR Test Images) | Tier | Random Tensor Cosine | Tensor NRMSE | Trained `144->144->10` MLP Task Accuracy (`99.00%` Digital `INT8` Ref) | Virtual Die Pass Rate (`>= 99.5%` Cosine) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Uncalibrated Virtual Wafer** (`+/- 85 deg` phase, `+/- 0.85 dB` IL, `20 dB` OPSR) | `4.14 Tb/s` (`28.75G`) | `88.35%` | `47.98%` | `74.58%` | `0.0%` |
| **Single-Pass ATE `G_cal` Trim** (`Ring -1` gain + `+/- 0.08 deg` PID lock) | `4.14 Tb/s` (`28.75G`) | `99.57%` | `9.33%` | `96.43%` | `100.0%` |
| **HOCS `G_cal` + Exact `INT8` (`[-8..7]` Hi + `[0..15]` Lo)** | **`4.14 Tb/s` Floor** | **`99.760%`** (`99.736%` min) | **`6.94%`** | **`97.80%`** (`96.50%` worst die, `-1.20%` vs digital) | **`100.0%`** |
| **Gen-3 Target `G_cal` + Exact `INT8` (`4`-TIA Quarter-Bank, `4.55b` ENOB)** | `16.13 Tb/s` (`112G` Target) | `99.460%` (`99.404%` min) | `10.43%` | `95.05%` (`92.83%` worst die, `-3.95%` vs digital) | `0.5%` |

- **Exact `256`-Code Coverage & Dark-Zero `ReLU` Preservation:** Decomposing signed `INT8` operands into a signed upper nibble (`[-8..+7]`) and an unsigned lower nibble (`[0..+15]`) covers all `256` `INT8` integers `[-128..+127]` with zero missing codes (whereas two signed nibbles cover `-136..+119` and miss 8 codes). Centering only the stationary weight lower nibble (`W_lo_s = W_lo - 8 in [-8..+7]`) on Dual-Rail Bank A / Bank B while keeping activation lower nibbles unsigned (`[0..+15]`) guarantees zero DC TIA saturation AND ensures `ReLU` zeros (`X == 0 -> (0, 0)`) emit zero optical power ([`11`](../reports/11_v30_titan_rev2_250mhz_signoff.txt), [`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).

<div align="center">
  <img src="../assets/montecarlo_1000die_bitsliced_int8.png" alt="1,000-Virtual-Die Monte Carlo and Trained 2-Layer MLP Classification Accuracy" width="100%" />
  <p><sub><em>Left: 1,000-virtual-die random INT8 [-128..127] tensor cosine similarity at the 4.14 Tb/s floor (99.760% mean; 144-way random-logit Top-1 = 84.15%). Right: End-to-end trained 2-layer (144->144 ReLU->10) multi-font digit classifier accuracy across 120,000 noisy virtual-die inferences (97.80% vs 99.00% exact digital INT8 at 4.14 Tb/s) alongside simulated virtual-die pass rate.</em></sub></p>
</div>

---

## 8. Evidence Status and Known Limits

- **Pre-tapeout simulation status:** Sections 5 to 7 come from `SciPy` 2D Laplace, `Ngspice 45.2`, `CalculiX 2.21`, and `NumPy` system models. No physical photonic wafer has been fabricated or measured on an optical bench yet.
- **Tensor similarity vs end-to-end task accuracy:** Both metrics are reported separately (`99.760%` random-tensor cosine / `84.15%` unmargin-separated 144-way random Top-1 vs `97.80%` trained 2-layer MLP classification accuracy against a `99.00%` digital `INT8` baseline). Full billion-parameter LLM perplexity under measured wafer noise remains an open post-silicon milestone.
- **Virtual die pass rate is not foundry yield:** `100.0%` at `4.14 Tb/s` (and `0.5%` at the `4.55-bit` `16.13 Tb/s` Gen-3 target) denotes the fraction of `1,000` simulated dies exceeding `99.5%` tensor cosine under the stated variation model, not physical wafer defect yield.
- **Parasitics and process assumptions:** The `57.81 fF` 18-PD half-bank load comes from a 2D electrostatic cross-section solve (`78.85 aF/um`); full 3D EM extraction against commercial foundry PDK stackups and empirical wafer `+/- 0.85 dB` insertion-loss distributions must still be confirmed during MPW tape-out.
- **Throughput & precision labels:** `4.14 Tb/s` is raw optical symbol capacity (`144 x 28.75 Gbps`); operand-level compute scales from `1,192.32 TOPS` (binary-input MAC peak) to `298.08 TOPS` (`INT4` bit-serial) and `74.52 TOPS` (exact sliced `INT8`).
