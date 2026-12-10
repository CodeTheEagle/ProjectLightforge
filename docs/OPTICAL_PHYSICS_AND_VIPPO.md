# Optical Interconnect Physics, VIPPO Packaging & Thermo-Optic Control

This reference details the black-box physical operating principles of HOCS Integrated's **OXPU (Optical Crossbar Processing Unit)** optical matrix engine, **VIPPO (Vertically Integrated Packaging Photonic Optics)** assembly model, and continuous 25 to 75 C thermo-optic stabilization loop.

> Related documents: [Hardware Architecture](ARCHITECTURE.md) | [Scaling & Economics](SCALABILITY.md) | [Security Threat Model](SECURITY_THREAT_MODEL.md)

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
