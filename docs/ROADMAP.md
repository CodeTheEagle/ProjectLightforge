# HOCS Integrated OXPU & Project LightForge Execution Roadmap

## 5-Phase Execution & Commercialization Plan

```mermaid
flowchart LR
    P1["Phase 1: Silicon, SDF & ISA Sign-Off<br/>250 MHz Full-SoC Closed (+0.079 ns)<br/>80/80 + 30/30 SDF | 12/12 RV64 | V3.0 TITAN P&R<br/>STATUS: COMPLETED"]
    P2["Phase 2: Rev 1 PCB & KV260 Bring-Up<br/>Bare 4-Layer FR-4 Fabricated (SI Pass)<br/>Power-First SMT + Bootgen xmutil Load<br/>STATUS: ACTIVE"]
    P3["Phase 3: 850 nm Optical Integration<br/>VCSEL + Si3N4 Flip-Chip Coupling<br/>Closed-Loop AI Inference + PCT Patent<br/>STATUS: NEXT"]
    P4["Phase 4: Gen-2 PCIe Gen4/5 & TITAN Scale-Out<br/>250 MHz Pipeline Slice + Gen4/5 Host<br/>Data-Center Accelerator Sample<br/>STATUS: PLANNED"]
    P5["Phase 5: Multi-Card Rack Fabric<br/>Optical Card-to-Card 4U Node Mesh<br/>Enterprise Pilot & Volume Wafer Runs<br/>STATUS: HORIZON"]
    P1 --> P2 --> P3 --> P4 --> P5
```

---

## Detailed Milestone & Exit-Gate Matrix

| Phase | Program Scope & Deliverables | Technical & Commercial Exit Gates | Status |
| :---: | :--- | :--- | :---: |
| **1A** | **V2.0 Base Bridge, 300 MHz Overclock & HOCS Aegis IDF** | `WNS +0.170 ns` (250 MHz), 86.4 Gbps (300 MHz), `0` cells in silicon isolation moat (`4.0 ns` quench) | **Completed** |
| **1B** | **Full-SoC V2.5 250 MHz Closure & `Bootgen v2026.1`** | 5-Core SoC closed (`WNS +0.079 ns`, `0/51,685` fail), 14b `Mod-360` PID + pipelined Gemma GEMM, `.bit`/`.bit.bin`/`.xsa` | **Completed** |
| **1C** | **Gate-Level SDF (`-sdfmax`/`-sdfmin`) & Cross-ISA Firmware** | `80/80` 7-suite SDF, `30/30` Zero-Skip SDF (`-53.6%` power), `30/30` Self-Healing SDF, `12/12` `RV64` `Ring -1` QEMU | **Completed** |
| **1D** | **V3.0 TITAN 8-Cluster Full-Die Post-Route P&R & Bare Rev 1 PCB** | 12/12 clock regions routed (`22,494` LUTs, `352` DSP48E2, `32` URAM288, `0` DRC errors, `8/8` XSim); bare 4-layer FR-4 PCB fabricated | **Completed** |
| **2** | **Rev 1 Power-First SMT Assembly & KV260 Hardware Bring-Up** | Staged bare-board power-rail smoke test, JTAG/`xmutil` live load, SPI DAC/ADC & logic-analyzer capture | **Active** |
| **3** | **850 nm Optical Coupling, Closed-Loop AI Bench & PCT Filing** | End-to-end photonic matrix execution on physical `Si3N4` + VCSEL, `<= +/- 0.08 deg` lock, international PCT filing | **Next** |
| **4** | **Rev-2 Pipelined TITAN (250 MHz) & Gen-2 PCIe Gen4/Gen5 Card** | Add 1-stage broadcast slice to close 8-cluster `896 Gbps` PL at 250 MHz; migrate host link to PCIe Gen4/Gen5 | **Planned** |
| **5** | **Multi-Card 4U Node Mesh & Enterprise Pilot Deployments** | Optical card-to-card collective tiling across `112G PAM4` links; `200 mm` pilot wafer lots with OEM partners | **Horizon** |
