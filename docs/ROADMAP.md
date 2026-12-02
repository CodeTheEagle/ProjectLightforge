# HOCS Integrated OXPU & Project LightForge Roadmap

| Milestone | Silicon &amp; Program Scope | Key Target / Observed Numbers | Status |
| :--- | :--- | :--- | :---: |
| **FPGA Timing Closure (`V2.0`)** | 288-bit Dual-Rail AXI DMA Bridge + HOCS Aegis Enclave + Trash/EMI Shield on Kria K26 (`xck26`) @ `250 MHz` | **`WNS +0.170 ns`**, **`WHS +0.010 ns`**, **`WPWS +0.500 ns`**, `0 / 45,678` failing, `2.888 W`, `22 / 22` XSim | **Completed** |
| **Overclock &amp; Physical IDF** | `300 MHz` bridge closure + Physical Red/Y2/Black Isolation Design Flow (`CONTAIN_ROUTING=1`) | `86.4 Gbps` (`WNS +0.017 ns`), **0 logic cells in `Y2` moat** (`WNS +0.119 ns`) | **Completed** |
| **Full-SoC V2.5 Hub** | Unified 5-core integration: 288b Bridge + 4-District PID + Gemma 1152 GEMM + 112G PAM4 + DMA | `12,129 LUTs`, `17,126 FFs`, `12 DSP48E2`, `2.958 W`, routed `.bit`/`.xsa`/`.hwh` | **Completed** |
| **Intellectual Property** | National patent application covering the `144 × 144` `850 nm` OXPU optical crossbar &amp; architecture | Official national patent filed (**`App. No: 2026/021307`**); international PCT filing planned | **Filed** |
| **Academic &amp; Institutional** | Institutional R&amp;D sponsorship and analog/photonic technical advisory | **TÜBİTAK fellowship** + academic validation &amp; consultation from **Dr. Bertan Bakkaloğlu (Arizona State University)** | **Active** |
| **LightForge Physical Prototype** | First physical benchtop hardware unit uniting KV260 / K26 SoM (`PhotonX-OS`), custom `200.6 × 111.0 mm` 4-layer PCIe carrier PCB &amp; `850 nm` VCSEL optical integration | Transitioning directly from verified RTL &amp; simulation into physical KV260 benchtop hardware bring-up | **In Bring-Up** |
| **V3.0 TITAN Full-Die** | 8 Compute Clusters across all 12 K26 clock regions + 32 URAM288 Weight Vault + `8 × 112G PAM4` | `352 DSP48E2`, `32 URAM288`, `32 BRAM36`, **`896 Gbps`**, `8 / 8` XSim `PASS` | **Synth &amp; XSim Verified** |
| **V3.0 Sign-Off &amp; PCT** | Multi-corner 12-region P&amp;R timing closure + International PCT patent filing | Full-die sign-off &amp; international IP protection expansion | **In Progress / Planned** |
| **Benchtop Telemetry Pipeline** | Real-time closed-loop thermal drift, laser safety log, hardware-vs-sim benchmark &amp; bitstream metadata ingestion | Single-node KV260 benchtop telemetry scaling to multi-channel OXPU calibration datasets | **Planned** |
