# Project LightForge Roadmap

| Milestone | Silicon &amp; System Scope | Key Target / Observed Numbers | Status |
| :--- | :--- | :--- | :---: |
| **V2.0 Base Bridge** | 288-bit Dual-Rail AXI DMA Bridge + 144-bit Aegis Enclave + Trash/EMI Shield on Kria KV260 | `WNS +0.170 ns` @ `250 MHz`, `2.888 W`, `22 / 22` XSim assertions | **Verified (`PASS`)** |
| **V2.0 Overclock &amp; IDF** | `300 MHz` timing closure + Physical Red/Y2/Black Isolation Design Flow | `86.4 Gbps` (`WNS +0.017 ns`), **0 logic cells in Y2 moat** (`WNS +0.119 ns`) | **Verified (`PASS`)** |
| **V2.5 Full-SoC Hub** | Unified 5-core integration: 288b Bridge + 4-District PID + Gemma 1152 GEMM + 112G PAM4 + DMA | `12,129 LUTs`, `12 DSP48E2`, `2.958 W`, routed `.bit`/`.xsa`/`.hwh` | **Verified (`PASS`)** |
| **V3.0 TITAN Full-Die** | 8 Compute Clusters across all 12 K26 clock regions + 32 URAM288 Weight Vault + `8 × 112G PAM4` | `352 DSP48E2`, `32 URAM288`, `32 BRAM36`, **`896 Gbps`**, `8 / 8` XSim `PASS` | **Synth &amp; XSim Verified** |
| **V3.0 Full-Die Sign-Off** | Full-die 12-region Place &amp; Route + Slow/Fast SDF + SAIF thermal calibration | Multi-corner sign-off &amp; critical-path timing closure across all 12 regions | **In Progress** |
| **Multi-Node Telemetry** | Real-time edge telemetry &amp; Aegis security event streaming (`Kafka / ClickHouse / PostgreSQL`) | Multi-card optical cluster telemetry &amp; fleet observability pipeline | **Planned** |
