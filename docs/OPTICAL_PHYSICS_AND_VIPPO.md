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
3. **First-Principles Link Budget From `4.14 Tb/s` Floor to `16.13 Tb/s` Ceiling:** At the `28.75 Gbps/lane` (`CEI-28G-VSR` NRZ) baseline floor (`144 x 28.75 Gbps = 4,140.0 Gbps = 4.14 Tb/s` = `517.5 GB/s`). The `1,192 TOPS` figure is the peak binary-input MAC rate (one NRZ symbol = one MAC). INT4 activations sent bit-serially give `298 TOPS`, and sliced INT8 gives `74.5 TOPS`), the `20.125 GHz` receiver noise bandwidth fits the `Ngspice 45.2` TIA passband only while input capacitance stays at or below `60 fF` (`21.21 GHz`; the same sweep gives `20.46 GHz` at `72 fF` and fails at `100 fF` with `18.45 GHz`), so each column uses two 18-diode half-bank TIAs (`36 fF` of diodes plus a `24 fF` wiring budget that layout extraction must still confirm), yielding `17.87 dB` cell optical loss, `1.765 mW` aggregate column optical power, `3.22 uA_rms` integrated shot + TIA + residual RIN noise, `33.51 dB` SNR, and **`5.27 bits` physical column sub-bank ENOB** (`4.79 bits` at the `112.0 Gbps` PAM4 / `16.13 Tb/s` ceiling; [`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).

Limit of this budget: the `112G PAM4` ceiling (`56 Gbaud`) needs roughly `39 GHz` of receiver bandwidth, while the simulated TIA reaches about `21 GHz`. The `16.13 Tb/s` tier is therefore a next-generation target that needs a different receiver, not a result of the current design.

<div align="center">
  <img src="../assets/subbanked_sm_vcsel_and_mimo_pid.png" alt="4.14 Tb/s to 16.13 Tb/s KCL Sub-Banked Column ENOB and 144-Loop MIMO PID Eigenvalue Locus" width="100%" />
  <p><sub><em>Left: Physical column sub-bank ENOB across 144 lanes from the 4.14 Tb/s (28.75G NRZ) baseline floor (5.27 bits) to 16.13 Tb/s (112G PAM4, 4.79 bits) vs naive passive combiner reciprocity collapse. Right: 144-loop coupled Mod-360 thermal-PID Z-plane eigenvalue locus (max|z| = 0.94851 &lt; 1.000).</em></sub></p>
</div>

---

## 6. 144-Loop Coupled Thermo-Optic MIMO PID Stability & Active Trim Power

1. **Unconditional Multi-Loop (`144`-Channel) Z-Plane Stability (`|z|_max < 1.000`):** Independent single-input single-output (SISO) heater loops can oscillate if inter-channel thermal coupling shifts closed-loop poles outside the discrete unit circle. Importing the `CalculiX 2.21` 3D steady-state `*HEAT TRANSFER` coupling ratio at `20 um` waveguide pitch (`0.60%` without trench; `0.45%` with a deep air isolation trench; [`12`](../reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)) into the full `288`-state (`144`-loop) discrete state-space plant matrix confirms a maximum spectral radius of **`|z|_max = 0.94851 < 1.00000`** (`0.94864` without trench; `0.96213 < 1.00000` even under an extreme `20.0%` thermal crosstalk stress sweep), guaranteeing asymptotic MIMO convergence without oscillation ([`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).
2. **Decoupling High-Speed Operand Modulation From Quasi-Static `Si3N4` Thermal Trim:** Because `Si3N4` has a lower thermo-optic coefficient (*dn/dT* `~ 2.45 x 10^-5 / K`) than crystalline silicon, OXPU never uses thermal heaters to switch high-speed tensor activations. Fast `28.75 - 112 Gbps` operand modulation executes on the low-capacitance active EO stack (under NDA) and VCSEL TX drivers (`24.07 mW/lane`, `73.26 GHz` `-3 dB` BW), whereas air-trench-isolated micro-heaters (`~3.0 mW` nominal per active trim zone) handle only slow ambient `Mod-360` bias stabilization.

---

## 7. Hardware-Software Co-Design: 1,000-Die Wafer Monte Carlo & `2 x 4-Bit` Bit-Sliced `INT8`

To bridge analog photonic physics (`~5-bit` physical sub-bank ENOB and wafer-level lithography dispersion) to production Transformer accuracy without overclaiming raw `8-bit+` single-shot analog linearity, OXPU combines **`Ring -1` sealed factory/ATE calibration (`G_cal`)** with **`2 x 4-bit` bit-sliced digital reconstruction**:

| Operating Mode (`N = 1,000` Simulated Dies, `144 x 144` GEMM) | Throughput Tier | Mean Tensor Cosine Similarity | Tensor NRMSE | Top-1 Argmax Match | Simulated Die Pass Rate (`>= 99.5%` Cosine) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Uncalibrated Raw Wafer** (`+/- 85 deg` phase, `+/- 0.85 dB` IL, `20 dB` OPSR) | `4.14 Tb/s` (`28.75G`) | `88.53%` | `47.70%` | `31.4%` | `0.0%` |
| **Single-Pass ATE `G_cal` Trim** (`Ring -1` gain + `+/- 0.08 deg` PID lock) | `4.14 Tb/s` (`28.75G`) | `99.58%` | `9.17%` | `87.9%` | `100.0%` |
| **HOCS `G_cal` + `2 x 4-Bit` Bit-Sliced `INT8` Reconstruction** | **`4.14 Tb/s` Floor** | **`99.764%`** (`99.741%` min) | **`6.88%`** | **`90.31%`** | **`100.0%`** |
| **HOCS `G_cal` + `2 x 4-Bit` Bit-Sliced `INT8` Reconstruction** | **`16.13 Tb/s` (`112G` PAM4)** | **`99.601%`** (`99.566%` min) | **`8.96%`** | **`87.46%`** | **`100.0%`** |

- **Why `2 x 4-Bit` Bit-Slicing Eliminates the Analog ENOB Bottleneck:** Decomposing signed `INT8` weights (`W = 16*W_hi + W_lo`) and activations (`X = 16*X_hi + X_lo`) into a signed upper nibble (`[-8..+7]`) and an unsigned lower nibble (`[0..15]`), which covers exactly `-128..127` (two signed nibbles would cover only `-136..119` and miss 8 values), keeps every optical sub-bank pass well inside the verified `5.27-bit` (`4.14 Tb/s`) to `4.79-bit` (`16.13 Tb/s`) physical ENOB envelope, while digital shift-and-add recombination (`256*P_HH + 16*(P_HL + P_LH) + P_LL`) executes deterministically inside the `250.0 MHz` timing-closed `xck26` DSP48E2/URAM fabric ([`11`](../reports/11_v30_titan_rev2_250mhz_signoff.txt), [`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).

<div align="center">
  <img src="../assets/montecarlo_1000die_bitsliced_int8.png" alt="1,000-Die Wafer Monte Carlo Calibration and 2x4-Bit Bit-Sliced INT8 Accuracy" width="100%" />
  <p><sub><em>1,000-die wafer Monte Carlo under +/-85 deg uncalibrated phase spread, +/-0.85 dB insertion-loss variation, and 20 dB VCSEL OPSR: Ring -1 G_cal calibration + 2x4-bit bit-sliced INT8 reaches 99.764% mean tensor cosine similarity (top-1 match 90.31%); all 1,000 virtual dies exceed 99.5% cosine at the 4.14 Tb/s baseline floor. This is simulation, not measured yield.</em></sub></p>
</div>

---

## 8. Evidence Status and Known Limits

- **What the numbers are:** Sections 5 to 7 come from `NumPy` / `SciPy` models and `Ngspice 45.2` / `CalculiX 2.21` runs. They are simulations. No photonic die has been measured on a bench yet.
- **Cosine similarity is not task accuracy:** `99.764%` is tensor cosine similarity against an exact reference. The top-1 match in the same run is `90.31%`, and end-to-end model accuracy has not been measured.
- **Die pass rate is simulated:** `100.0%` means all 1,000 virtual dies exceeded `99.5%` cosine under the stated variation model, not measured wafer yield.
- **Open assumptions:** the `24 fF` wiring budget, the `+/- 85 deg` phase spread and the `+/- 0.85 dB` insertion-loss spread must be checked against layout extraction and the first wafer data.
- **Throughput labels:** `4.14 Tb/s` is raw optical symbol capacity (`144 x 28.75 Gbps`), not delivered application throughput.
