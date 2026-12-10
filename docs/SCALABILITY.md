# Scaling & Economics Architecture (OXPU & Project LightForge)

**HOCS Integrated's OXPU** separates a reusable 144 x 144 850 nm VIPPO optical compute tile from a modular electronic control and tiling plane. This separation lets model width, host controller bandwidth, thermal operating range, and 200 mm CMOS-compatible wafer capacity scale without redesigning the optical core.

Each metric below separates **Verified Today** (Vivado 2026.1, XSim Post-Route SDF, or QEMU 11.1.0) from **Rev-2 / Gen-2 Engineering Targets**.

---

## 1. AI Model & Workload Scaling via Optical Matrix Tiling

Transformer and vision layers exceed fixed array dimensions (`d_model` = 1152, 2048, 4096, 8192). Instead of fabricating custom dies per model, **OXPU** tiles large GEMM workloads across its 144 x 144 Dual-Rail crossbar using on-die SRAM (`URAM288` + `BRAM36`) and the deterministic **Gemma Optical Matrix Tiler**:

- **Zero-Redesign Model Growth:** Each optical pass evaluates a 144 x 144 sub-matrix (20,736 MAC operations per beat across paired differential channels). Larger layers stream sequentially through the crossbar, accumulate in digital registers, apply bit-shift scaling and nonlinear activation (Linear, ReLU, or Piecewise SiLU), and emit quantized INT4 / INT8 / FP8 outputs.
- **Verified Workload (`Gemma 1152`):** Hidden dimension 1,152 maps onto 8 x 144 tile passes (165,888 optical MACs per output vector), verified across 808 completed rows (134,161,920 optical MACs) in Gate-Level SDF and closed in **Full-SoC V2.5** at 250 MHz (`WNS +0.079 ns`).
- **On-Die Weight Vault Scaling (`V3.0 TITAN`):** Expanding on-die storage from 5 BRAM36 (V2.5) to 32 URAM288 (50.00% of K26 UltraRAM) + 32 BRAM36 enables persistent multi-layer weight residency during autoregressive decode.

| Model Hidden Dimension (`d_model`) | Optical Tile Passes (144 x 144 Basis) | Optical MACs per Row | Accumulation & Activation Path | Verification Status |
| :---: | :---: | :---: | :--- | :--- |
| **144** (Native Core) | 1 pass | 20,736 | Direct ADC readout to Host / DMA | **Verified** (V2.0 / V2.5) |
| **1,152** (Gemma-Class) | 8 passes (8 x 144) | 165,888 | On-die accumulator + Piecewise SiLU / ReLU | **Verified** (134.16M MACs, Full-SoC V2.5 `+0.079 ns`) |
| **2,048 / 4,096 / 8,192** | 15 / 29 / 57 passes | 311K - 1.18M | Multi-cluster V3.0 TITAN (32 URAM288 + 32 BRAM36) | **On-Die Storage Routed** (0 RTL crossbar changes needed) |

---

## 2. On-Die Silicon Scaling: V2.0 -> V2.5 -> V3.0 TITAN

Measured **Vivado 2026.1** post-route reports on **AMD Kria K26 (`xck26-sfvc784-2LV-c`)** confirm that scaling to 8 clusters across all 12 clock regions still leaves over 80% of LUT fabric free:

| Architecture Tier | Post-Route Timing & Sign-Off | CLB LUTs | CLB FFs | BRAM36 | URAM288 | DSP48E2 | Fabric Throughput |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **V2.0 Base 288b SoC** | 250 MHz Closed (`WNS +0.170 ns`) | 8,825 (7.54%) | 15,956 (6.81%) | 5 (3.47%) | 0 | 0 | 72.0 Gbps (86.4 Gbps at 300 MHz) |
| **V2.5 Full-SoC Hub (5 Cores)** | 250 MHz Closed (`WNS +0.079 ns`) | 12,714 (10.86%) | 18,084 (7.72%) | 5 (3.47%) | 0 | 12 (0.96%) | 72.0 Gbps (GEMM + 14b PID + PAM4) |
| **V3.0 TITAN (8 Clusters, 12/12 Regions)** | **Post-Route Fmax 143.37 MHz** (`WNS -0.308 ns` vs 150 MHz, `WHS +0.055 ns`), `0` DRC errors, `8/8` XSim | **22,494 (19.21%)** | **25,133 (10.73%)** | **32 (22.22%)** | **32 (50.00%)** | **352 (28.21%)** | **896 Gbps** optical capacity (`513.8 Gbps` achieved at 143.37 MHz) |
| **Remaining Unused K26 Silicon (V3.0)** | N/A | **80.79% Free** | **89.27% Free** | **77.78% Free** | **50.00% Free** | **71.79% Free** | Headroom for PCIe Gen4/5 & ECC / pipeline slicing |

```mermaid
flowchart LR
    V25["Full-SoC V2.5 (5 Cores On-Die)<br/>250 MHz Closed (WNS +0.079 ns)<br/>10.86% LUTs | 72-86.4 Gbps"] -->|"Same 288b Dual-Rail & LSS-6D ABI"| V30["V3.0 TITAN Post-Route (8 Clusters)<br/>352 DSP48E2 | 32 URAM288 | 0 DRC<br/>19.21% LUTs (80.8% Free) | 143.37 MHz Fmax"]
    V30 -->|"Rev-2 Broadcast Pipeline Slice"| GEN2["Gen-2 PCIe Gen4/Gen5 Card<br/>250 MHz 896 Gbps Closure | x8-x16 Host<br/>Zero Optical Crossbar Redesign"]
```

Without modifying the Rev-1 unpipelined cross-die broadcast bus, the 12-region synchronous TITAN design closes up to **143.37 MHz** post-route (`0` hold errors, `0` DRC errors, `0.849 W` at 25 C, `1.239 W` at 75 C). Adding a 1-stage register cut on the inter-cluster broadcast path in Rev-2 restores full 250 MHz closure across all 8 clusters.

---

## 3. System, Board & Rack-Scale Evolution

**Rev 1** pairs the Kria K26 SoM with a fabricated 4-layer FR-4 PCIe carrier board to validate electro-optical physics on a physical benchtop at low NRE. Because the 288-bit Dual-Rail AXI4-Stream & `LSS-6D` zero-copy DMA ring contract is decoupled from the physical host bus, scaling progresses across three hardware generations:

```mermaid
flowchart LR
    G1["Gen-1: LightForge Rev 1 Bring-Up<br/>Kria K26 SoM + 4-Layer FR-4 Carrier<br/>PCIe Gen2 x4 Host | 250-300 MHz Core<br/>Bare PCB Fabricated | Bitstream Closed"]
    G2["Gen-2: Enterprise PCIe Accelerator Card<br/>High-Transceiver FPGA / ASIC Controller<br/>PCIe Gen4/Gen5 x8-x16 | 8-Cluster TITAN<br/>Reuses 288b Dual-Rail & Aegis IP"]
    G3["Gen-3: Multi-Card 4U Node & Rack Fabric<br/>Optical Card-to-Card 850 nm / 112G PAM4<br/>Bypasses Long Copper Backplane Retimers<br/>Multi-Chip Collective Tiling"]
    G1 -->|"Same 288b AXI & LSS-6D ABI"| G2
    G2 -->|"Optical Inter-Node Links"| G3
```

### Host Bandwidth vs. PL Compute Density
Kria K26's PS-GTR host interface runs at PCIe Gen2 x4 (`~1.6-1.8 GB/s`), whereas the PL optical fabric scales to 72-896 Gbps.
- **Rev 1 Rationale:** On-die weight residency (`URAM288`/`BRAM36`), multi-pass optical tiling (`134.16M` MACs per sequence), and local `Mod-360` thermal stabilization keep arithmetic intensity high while validating sub-`4 W` operation without ASIC mask cost.
- **Gen-2 Expansion:** Swapping the host endpoint to a PCIe Gen4/Gen5 x8-x16 FPGA or structured ASIC raises host ingress/egress `8x-16x` without changing the photonic crossbar or `PhotonX-OS` tensor ABI.

---

## 4. Thermal, Power-Density & Fault-Resilience Scaling

A 50 C rack-to-hotspot swing induces > 2,590 deg (`7.2 x 2pi`) of waveguide phase shift (*dn/dT*), exceeding the range of linear finite-travel heater DACs.

1. **14-Bit Continuous `Mod-360` Thermal Tracking:** Pipelined 14-bit controller closed at 250 MHz (`WNS +0.157 ns` OOC; `+0.079 ns` Full-SoC V2.5).
2. **Automatic 360-Deg Optical Flyback:** Deterministic modulo-`2pi` wrap-back resets actuator headroom cleanly, holding `<= +/- 0.08 deg` phase lock continuously from 25 to 75 C across Gate-Level SDF Slow/Fast corners and bare-metal `RV64` firmware.
3. **Sub-4 W Envelope + Dynamic Sparsity & Self-Healing:**
   - **Full-SoC V2.5:** `2.902-2.958 W` at 25 C (*T*<sub>j</sub> = 31.9 C), `3.094 W` at 55 C rack (*T*<sub>j</sub> = 60.7 C), and `3.645 W` at 75 C still air (`0 LFM`, `35%` toggle, *T*<sub>j</sub> = 98.3 C < 100 C trip).
   - **V3.0 TITAN Full-Die:** `0.849 W` (`0.556 W` dynamic, *T*<sub>j</sub> = 27.0 C) at 25 C / `250 LFM` and `1.239 W` (*T*<sub>j</sub> = 82.9 C) at 75 C / `0 LFM` (`25%` toggle).
   - **Zero-Skip Sparsity & Self-Healing:** Dynamic district power gating cuts logic power `42.9%-53.6%` (`62.5%` VCSEL duty reduction), while 1-cycle (`4.0 ns`) district quarantine & circular failover (`65` LUTs, `30/30` SDF PASS) preserves zero-drop operation under partial emitter degradation.

---

## 5. Foundry, Packaging & Manufacturing Scalability (200 mm Si3N4 + VIPPO)

**VIPPO** avoids monolithic III-V laser wafer bonding bottlenecks by separating fabrication across standard supply chains:
- **Waveguide Wafer (`200 mm` CMOS-Compatible):** Standard 200 mm Si3N4 photonics with our proprietary modulation stack (NDA) fits commercial silicon photonics MPW and pilot wafer lines.
- **Optical Emitters (850 nm VCSEL):** Commodity multi-mode datacom VCSEL/photodiode arrays mate vertically via Known-Good-Die (KGD) Flip-Chip assembly.
- **Carrier PCB:** Rev 1 4-layer FR-4 carrier is already fabricated with epoxy-filled via-in-pad and horizontal electroless copper plating (PCI-SIG Gen2 & IPC-2152 compliant), avoiding exotic RF substrates.

---

## 6. Software & Multi-ISA Portability (`PhotonX-OS` + `LSS-6D`)

- **Cross-ISA Firmware:** Identical zero-copy DMA and thermal control run on ARM Cortex-A53 and 64-bit RISC-V `RV64IMAC` (`12/12` QEMU `11.1.0` pass with bit-exact DAC parity vs SDF).
- **Standard Linux Stack:** Kria `xmutil` bundle ships `.dtsi` Device Tree Overlay, `.bit.bin`, and `shell.json` for user-space tensor offload (`LSS-6D`) without custom kernel forks.

---

## 7. Engineering Risk & Mitigation Matrix

| Technical Risk Area | Physical Reality | Verified Mitigation & Status |
| :--- | :--- | :--- |
| **1. Fixed Crossbar vs. Large LLMs** | Digital SRAM accumulation (`URAM288`/`BRAM36`) streams multi-pass `144 x 144` tiles. | 8 x 144 (1,152-dim) closed & verified at 134.16M MACs; V3.0 TITAN routes 32 URAM288 + 32 BRAM36 (`50%` URAM). |
| **2. Rev-1 Host Link (`Gen2 x4` vs PL)** | `1.6-1.8 GB/s` PS-GTR host link is narrower than internal `72-896 Gbps` PL fabric. | On-die SRAM reuse maximizes ops/byte on Rev 1; unchanged `288b` AXI & `LSS-6D` ABI ports directly to Gen-2 PCIe Gen4/5. |
| **3. Thermo-Optic Drift (25 to 75 C)** | Uncompensated *dn/dT* breaks optical interference within a few degrees. | 14-bit `Mod-360` PID + automatic `360-deg` flyback holds `<= +/- 0.08 deg` lock across SDF Slow/Fast & `RV64`. |
| **4. DAC/ADC & Laser Power Overhead** | E/O/E efficiency requires weight reuse, quantization, and sparse gating. | Supports INT4/INT8/FP8, `Zero-Skip` district gating (`-53.6%` logic power, `-62.5%` laser duty), and 1-cycle failover. |
| **5. Hardware Execution Readiness** | Silicon & SDF sign-off (`80/80` + `30/30` + `30/30`) + V3.0 TITAN P&R + bare Rev 1 PCB done. | Staged power-first SMT assembly, KV260 `xmutil` bring-up, and `850 nm` benchtop coupling active next. |
| **6. Physical Bus Tampering / Probing** | Software firewalls cannot stop sub-microsecond fault injection. | **HOCS Aegis** (`0` moat crossing cells, `4.0 ns` quench) + **Ring -1** PMP isolation (`12/12` trap pass). |
