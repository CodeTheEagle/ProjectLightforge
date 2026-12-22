# Technical Glossary (OXPU & Project LightForge)

> **Nomenclature Notice:** All subsystem and architecture names defined below are representative working codenames used during R&D and are subject to trademark clearance and commercial renaming prior to final product release.

| Term / Acronym | Concise Technical Definition |
| :--- | :--- |
| **OXPU** | **Optical Crossbar Processing Unit:** HOCS Integrated's hybrid optical-electronic AI accelerator combining an 850 nm 144 x 144 Dual-Rail optical matrix core with a deterministic FPGA/ASIC control plane. |
| **VIPPO** | **Vertically Integrated Packaging Photonic Optics:** HOCS's vertical packaging architecture mating 850 nm VCSEL arrays and a 200 mm CMOS-compatible Si3N4 waveguide plane directly via Known-Good-Die (KGD) Flip-Chip bonding. |
| **Dual-Rail (288-Bit)** | Paired differential Bank A + Bank B signaling (`144` channels x `2` = `288 bits`) rejecting common-mode laser drift and baseline offset. |
| **`Mod-360` Optical Flyback** | Modulo-`2pi` thermo-optic heater wrapping inside HOCS's 14-bit hardware PID that holds `<= +/- 0.08 deg` phase lock across `> 2,590 deg` thermal drift (25 to 75 C) without actuator saturation. |
| **Gemma `1152` GEMM Tiler** | Deterministic `8 x 144` optical tiling pipeline accumulating `20,736` MACs/beat (`165,888`/row), followed by scaling and Linear / ReLU / Piecewise SiLU -> INT8 quantization. |
| **Zero-Skip Sparsity** | 1-cycle hardware magnitude classifier and per-district VCSEL power gate (`4.0 ns`) with all-zero row fast-path bypass, reducing logic power `-53.6%` and laser duty `-62.5%` (`30/30` SDF PASS). |
| **Self-Healing Failover** | 1-cycle (`4.0 ns`) autonomous optical district quarantine and circular healthy-neighbor payload remapper supporting `4/4 -> 3/4 -> 2/4 -> 1/4` graceful degradation and `0/4` dark fail-safe (`30/30` SDF PASS). |
| **HOCS Vexis** | **Vertical Axis:** 6-layer hardware/optical security subsystem spanning the vertical privilege axis (`Ring -1` to `Ring 3`) and VIPPO optical axis, combining challenge-response authentication (`128/128` blocked), AMD IDF physical isolation (`0` moat cells), `4.0 ns` laser quench, CRC32/EMI checks, thermal cutoff, and `Ring -1`. |
| **AMD IDF (Silicon Moat)** | Isolated Design Flow physical partitioning creating an unpopulated silicon gap (`0` crossing logic cells post-route) between the cryptographic Red Enclave and untrusted Black AXI DMA logic. |
| **`Ring -1` Silicon Supervisor** | Hardware privilege layer (`RV64 M-Mode PMP` / `ARM64 EL3`) initialized below OS kernel space (`Ring 0`), isolating hardware secrets and routing illegal traps (`mcause=2/5`) to `4.0 ns` optical quench. |
| **`HOCS-Boot`** | Deterministic 4-stage boot flow (`PMU -> FSBL -> Ring -1 -> Ring 0/3`) verifying hardware state and PMP locks prior to launching `PhotonX-OS`. |
| **`PhotonX-OS` & `LSS-6D`** | Deterministic bare-metal microkernel (`ARM64` + `RV64IMAC`) and 6-dimensional Zero-Copy `64B`-aligned Dual-Rail DMA tensor scheduler. |
| **V3.0 TITAN** | 8-cluster, 32-district full-die expansion across all 12 Kria K26 (`xck26`) clock regions (`352` DSP48E2, `32` URAM288, `32` BRAM36, `896 Gbps` optical capacity, `143.37 MHz` post-route Fmax, `0` DRC errors). |
| **Post-Route SDF (`-sdfmax` / `-sdfmin`)** | Gate-level timing simulation back-annotating routed physical wire and cell delays from Vivado (`write_sdf`) at both worst-case Slow (`-sdfmax`) and best-case Fast (`-sdfmin`) corners. |
| **WNS / WHS / WPWS** | Worst Negative Setup Slack, Worst Hold Slack, and Worst Pulse Width Slack reported by Vivado static timing analysis; values `>= 0.000 ns` indicate full timing closure at the target clock. |
| **KGD** | **Known-Good-Die:** Pre-bond component screening preventing faulty emitters from scrapping good photonic waveguide dies in Flip-Chip assembly. |
| **`PRBS-31` `112G PAM4`** | Standardized pseudo-random bit sequence stress engine mapped over Gray-coded `-3, -1, +1, +3` pulse-amplitude levels separating symbol vs bit errors in hardware telemetry. |
| **`xmutil` (`Bootgen v2026.1`)** | Standard AMD Kria Linux utility loading hardware bitstreams (`.bit.bin`), Device Tree Overlays (`.dtsi`), and `shell.json` accelerators dynamically without custom kernel forks. |
| **LSS-6D** | **Light Super Scaling 6-Dimensional:** Zero-Copy `64B`-aligned tensor scheduler and scaling framework operating across Spatial, Spectral, Phase (`Mod-360`), Bit-Sliced/RNS Precision, Sparsity (`Zero-Skip`), and Rack/Cluster Fabric (`TITAN`) dimensions. |
| **HOCS Modulo** | **Carry-Free `CRT/RRNS` Arithmetic & `Mod-360` Phase Unification:** Pairwise coprime `<= 5`-bit moduli `m = {13, 15, 16, 17}` (within the `5.27-bit` sub-bank ENOB) yielding `53,040` exact states (`15.69 bits`, `0 LSB` error) plus redundant `m_r = 19` (`10,000/10,000` single-channel optical glitch detection). |
| **HOCS FiBre** | **Field-Bridge Evanescent Heterostructure:** Proprietary BEOL PVD oxide cap coupled via a dielectric tunnel bridge forming 3 zones on one waveguide plane: `2.35x` `dn_eff/dT` phase-booster (`P_pi 64.14 -> 11.00 mW`, `5.83x` cut), zero-splitter inline tap, and non-volatile `0.00 W` static weight trim across `20,736` cells (`reports/16`). |
| **HOCS Phi-Wave** | **Golden-Ratio (`phi = 1.618034`, `F12 = 144`) Natural-Photonic Co-Design:** `F7 = 13` facet AR taper (`-55.57 dB` @ `850 nm`), Golden-Euler spiral routing (`51.1x` linear fractional loss cut, `0.6355 -> 0.0116 dB/turn`), and `137.508 deg` Vogel Golden-Angle actuator spacing (`-11.48 dB` Report `14` grid / `-11.83 dB` open `60x90` grid). |
| **HOCS Helios** | **Sub-Degree Thermo-Optic Phase Stabilization & Auto-Flyback Loop:** 14-bit hardware `Mod-360` PID maintaining `<= +/- 0.08 deg` lock across `> 2,590 deg` thermal swing (`25` to `75 C`). |
| **HOCS Aether-KCL** | **Kirchhoff Current-Domain Sub-Banked Photodiode Summing Fabric:** `16 x (36 x 36)` passive electrical current-summing matrix eliminating `1/N` optical combiner reciprocity loss. |
| **HOCS Chronos** | **`301.6 MHz` Zero-Loss Deterministic Skid-Buffered Optical Bus:** `288-bit` Dual-Rail pipelined bus preserving `100%` of stalled AXI beats. |
| **HOCS Lazarus** | **`4.0 ns` Self-Healing Optical District Quarantine & Circular Failover:** 1-cycle fault isolation and zero-drop healthy-neighbor payload remapping (`30/30` SDF PASS). |
| **HOCS Umbra** | **`Zero-Skip` Dynamic TX VCSEL + RX TIA Warm-Standby Bias-Gating:** Magnitude-triggered emitter and receiver gating (`14.40 -> 0.78 mW`, `0.88 ns` wake, `30.45 -> 12.72 W` @ `60%` sparse). |
| **HOCS Prism-4D** | **`4-Bit` Dual-Rail Optical DAC Symbol Modulation & Exact `INT8`:** `4x` throughput mode on the `21.29 GHz` RX (`1,192.32 TOPS` `INT4` / `298.08 TOPS` `INT8`) with `65,536/65,536` `0 LSB` accuracy. |
| **HOCS TITAN** | **Tera-Scale Integrated Tensor Acceleration Network:** 8-cluster, 32-district full-die expansion across all 12 `xck26` clock regions (`896.0 Gbps` PL-scaled optical capacity). |
