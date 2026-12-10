# Product Datasheet: OXPU / Project LightForge (Rev 1)

**HOCS Integrated: Beyond Silicon.**  
Hybrid Optical-Electronic AI Accelerator Platform (144 x 144 Dual-Rail VIPPO + Kria K26 SoM)  
*Document Revision: `v2.5.0` | Target Controller: `xck26-sfvc784-2LV-c` | Public Summary*

---

## 1. Product Overview

**Project LightForge (V2.5 Closed Bitstream & V3.0 TITAN Post-Route)** is HOCS Integrated's first **OXPU (Optical Crossbar Processing Unit)** platform, pairing an 850 nm VCSEL + 200 mm CMOS-compatible Si3N4 (`VIPPO`) optical matrix core with a deterministic 250 MHz AMD Xilinx Kria K26 digital control plane running `PhotonX-OS`, `LSS-6D`, and the 6-layer **HOCS Aegis** + **Ring -1** security architecture.

<div align="center">
  <img src="../assets/vivado_xck26_v25_routed_die.png" alt="AMD Vivado v2026.1 Post-Route Device View - Full-SoC V2.5 on xck26 at 250 MHz" width="100%" />
  <p><sub><em>AMD Vivado v2026.1 post-route Device View of Full-SoC V2.5 on <code>xck26-sfvc784-2LV-c</code> at 250 MHz (10.86% LUT utilization; 89.1% die headroom available for scale-out).</em></sub></p>
</div>

---

## 2. Architectural & Performance Specifications

| Parameter | Specification / Measured Value | Verification Basis |
| :--- | :--- | :--- |
| **Optical Crossbar Matrix** | 144 x 144 Dual-Rail programmable optical array (4 laser districts x 36 ch) | Flip-Chip Silicon Photonics GDSII (200 mm CMOS-compatible reticle) |
| **Optical Waveguide Stack** | 850 nm VCSEL + CMOS-compatible Si3N4 + proprietary EO stack (NDA) | Picosecond-class optical flight; phase-matched 144-ch waveguides |
| **Electronic Control SoM** | AMD Xilinx Kria K26 (`xck26-sfvc784-2LV-c`, 12 Clock Regions) | Quad Cortex-A53 PS8 + 128-bit HP0 AXI DMA |
| **Full-SoC V2.5 Clock Closure** | 250.0 MHz (`WNS +0.079 ns`, `WHS +0.010 ns`, `WPWS +0.500 ns`) | Vivado `2026.1` Post-Route (`0 / 51,685` failing paths; `0` DRC errors) |
| **Peak Bridge Overclock** | 300.0 MHz (`WNS +0.017 ns`, `301.6 MHz` Fmax, 86.4 Gbps) | Post-Route Overclock Sweep (`0 / 3,390` failing) |
| **Internal Datapath & Tiling** | 288-bit Dual-Rail AXI4-Stream; Gemma 1152 (8 x 144) GEMM Tiler | 20,736 MACs/beat; 165,888/row; 134.16M MACs verified (`ReLU`/`SiLU` -> INT8) |
| **V3.0 TITAN Full-Die Scale-Out** | 8 Clusters, 352 DSP48E2, 32 URAM288, 32 BRAM36, 896 Gbps optical cap | Post-Route P&R across all 12 regions (`22,494` LUTs / 19.21%, `143.37 MHz` PL Fmax, `513.8 Gbps` achieved, `0` DRC errors, `8/8` XSim) |
| **Thermo-Optic Phase Control** | 14-bit `Mod-360` PID w/ automatic 360-deg optical flyback (25 to 75 C) | `<= +/- 0.08 deg` lock across > 2,590 deg drift (`8/8` SDF Slow/Fast + `RV64` parity) |
| **Full-SoC V2.5 Utilization** | 12,714 LUT (10.86%), 18,084 FF (7.72%), 5 BRAM (3.47%), 12 DSP (0.96%) | 89.14% LUT headroom remaining in Full-SoC V2.5 |
| **Zero-Skip Sparsity (`V2.6`)** | 250 MHz (`WNS +0.329 ns`, `WHS +0.112 ns`); `-42.9%` to `-53.6%` dynamic logic power; `-50%` to `-62.5%` VCSEL duty | `255` LUT / `263` FF overhead (0.22%); `30/30` RTL + SDF Slow/Fast (`0 LSB` err) |
| **Self-Healing Failover** | 250 MHz (`WNS +1.475 ns`, `WHS +0.114 ns`), `65` LUTs / `278` FFs (`0.055%` of die), 1-cycle (4.0 ns) district quarantine | Circular zero-drop failover across 1/2/3 district faults + dark fail-safe (`30/30` SDF PASS) |

---

## 3. Power, Thermal & Reliability Ratings (`xck26`)

| Operating Condition | Ambient / Cooling | Total SoC Power | Junction Temp (*T*<sub>j</sub>) | Margin Below 100 C Trip |
| :--- | :---: | :---: | :---: | :---: |
| **Full-SoC V2.5 Nominal Lab** | 25.0 C / 250 LFM | 2.902 W (`2.958 W` peak toggle) | 31.9 C | 68.1 C |
| **Full-SoC V2.5 Enterprise Rack** | 55.0 C / 500 LFM | 3.094 W | 60.7 C | 39.3 C |
| **Full-SoC V2.5 Passive Stress** | 75.0 C / 0 LFM (35% tog) | 3.645 W | 98.3 C | 1.7 C (Thermal shutdown active) |
| **V3.0 TITAN 8-Cluster (25% tog)** | 25.0 C (250 LFM) / 75.0 C (0 LFM) | 0.849 W / 1.239 W | 27.0 C / 82.9 C | 73.0 C / 17.1 C |

---

## 4. Security & Integrity Subsystem (`HOCS Aegis` & `Ring -1`)

| Security Mechanism | Hardware Behavior | Verified Standard / Evidence |
| :--- | :--- | :--- |
| **Challenge-Response Gate** | Hardware token gate; unauthenticated transforms blocked | `128 / 128` forged keys blocked; tamper quench verified in SDF Slow/Fast |
| **Physical Isolation (`AMD IDF`)** | Empty silicon isolation moat separating Red Enclave (4,129-4,207 cells) from AXI DMA (23,474) | `0` crossing logic cells post-route (`WNS +0.119/+0.135 ns`; [Aegis Die View](../assets/vivado_xck26_aegis_moat_die.png)) |
| **`Ring -1` Silicon Supervisor** | 4-stage `HOCS-Boot` locks PMP/EL3 key vault below `PhotonX-OS` (`Ring 0`) & `LSS-6D` (`Ring 3`) | `12 / 12 PASS` `RV64IMAC` QEMU (`mcause=2/5` breaches trigger 4.0 ns quench) |
| **Optical Laser Quench & Failover** | 1-cycle (4.0 ns at 250 MHz) hardware quench + circular district failover quarantine | Quench overrides Zero-Skip & failover; `30/30` Self-Healing SDF PASS |
| **Inline Integrity Shield** | Single-cycle IEEE 802.3 CRC32 (TX/RX) + Dead-Bus / Saturation / EMI shield | `2,048 / 2,048` LFSR-stalled beats zero-loss; bounded DMA timeout recovery |

---

## 5. Carrier PCB, Deployment & Firmware Interfaces

- **Rev 1 Carrier Board:** Fabricated bare standard PCIe form-factor 4-layer FR-4 PCB (epoxy-filled via-in-pad + horizontal electroless copper PTH), compliant with **PCI-SIG Gen2 (87.5-112.5 Ohm)** impedance and **IPC-2152** via thermal / `> 6.8 GHz` resonance rules.
- **Isolated Power Domains:** 12 V server supply separated into physically isolated Digital System and Low-Noise Analog / Optical RX power rails.
- **Firmware & Host Package:** `PhotonX-OS` (`ARM Cortex-A53` + `RV64IMAC` verified `12/12 PASS` on QEMU `11.1.0`) + `Bootgen v2026.1` (`.bit`, `.bit.bin`, `.xsa`, `.hwh`, `.dtsi`, `shell.json`) `xmutil` bundle for Kria Ubuntu and JTAG bring-up.

---

## 6. Verification Sign-Off Summary

| Suite / Audit | Scope | Result |
| :--- | :--- | :---: |
| **Supreme 7-Suite Gate-Level SDF** | Mega (`18/18`), TITAN (`8/8`), PS-PL Slow/Fast (`24/24`), Bridge Twin (`22/22`), 14b PID Slow/Fast (`8/8`) | `80 / 80 PASS` |
| **Post-Closure Behavioral Regression** | Mega (`18/18`), Advanced Photonic (`9/9`), PS-PL Co-Sim (`12/12`), PID 25->75 C (`5/5`) | `44 / 44 PASS` |
| **Bare-Metal `RV64IMAC` Cross-ISA** | `QEMU 11.1.0` Zero-Copy DMA, Quench Recovery & Bit-Exact SDF Thermal Parity | `12 / 12 PASS` |
| **`Ring -1` Privilege Supervisor** | 4-stage `HOCS-Boot`, Hardware PMP Lock & Live Ring 0/3 Breach Traps (`07`) | `12 / 12 PASS` |
| **Zero-Skip Dynamic Sparsity** | 250 MHz Post-Route (`WNS +0.329 ns`), 3-Regime Power & SDF Slow/Fast (`08`) | `30 / 30 PASS` |
| **Self-Healing Optical Failover** | 250 MHz Post-Route (`WNS +1.475 ns`), 1-Cycle Quarantine & SDF Slow/Fast (`09`) | `30 / 30 PASS` |
| **V3.0 TITAN 8-Cluster Full Die** | All 12 clock regions post-route (`22,494` LUTs, `0` DRC, `143.37 MHz` Fmax, `8/8` XSim) (`10`) | `8 / 8 PASS` |

**NDA Technical Data Room & OEM Contact:** Muhammed Yusuf Çobanoğlu ([yusuf@hocsintegrated.com](mailto:yusuf@hocsintegrated.com)) &middot; [hocsintegrated.com](https://hocsintegrated.com)
