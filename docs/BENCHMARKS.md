# Verified Vivado 2026.1 Silicon Benchmarks

All metrics reported below were directly measured on **AMD Xilinx Vivado 2026.1** targeting **Kria K26 / KV260 (`xck26-sfvc784-2LV-c`)** and **Vivado XSim**. Sanitized raw tool reports reside in [`../reports/`](../reports/).

---

## 1. Timing Closure & Fmax Overclock Sweep (`288-Bit Dual-Rail Bridge`)

| Target Clock | Period | Setup Slack (WNS) | Hold Slack (WHS) | Pulse Width (WPWS) | Failing Endpoints | Measured Fmax | Peak 288b Bandwidth | Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **250 MHz** (Full SoC w/ DMA) | `4.000 ns` | `+0.170 ns` | `+0.010 ns` | **`+0.500 ns`** | `0 / 45,678` | `261.1 MHz` | `72.0 Gbps` | **PASS** |
| **250 MHz** (OOC Bridge) | `4.000 ns` | `+0.398 ns` | `+0.058 ns` | — | `0 / 3,390` | `277.6 MHz` | `72.0 Gbps` | **PASS** |
| **300 MHz** (Overclock P&R) | `3.333 ns` | **`+0.017 ns`** | **`+0.062 ns`** | — | **`0 / 3,390`** | **`301.6 MHz`** | **`86.4 Gbps`** | **PASS** |

---

## 2. Silicon Resource Utilization Comparison

| Design Variant | CLB LUTs | CLB Flip-Flops | BRAM36 | URAM288 | DSP48E2 | State |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **KV260 Base 288-Bit SoC** | `8,825` (`7.54%`) | `15,956` (`6.81%`) | `5` (`3.47%`) | `0` | `0` | Routed `.bit` / `.xsa` (Ready for Bring-Up) |
| **Full-SoC V2.5 (5 Integrated Cores)** | `12,129` (`10.36%`) | `17,126` (`7.31%`) | `5` (`3.47%`) | `0` | `12` (`0.96%`) | Routed `.bit` / `.xsa` (Ready for Bring-Up) |
| **V3.0 TITAN (8-Cluster Full Die)** | **`21,359` (`18.24%`)** | **`23,043` (`9.84%`)** | **`32` (`22.22%`)** | **`32` (`50.00%`)** | **`352` (`28.21%`)** | OOC Synthesized (`0` errors) |

---

## 3. 3-Corner Thermal, Power & Congestion Envelope

Evaluated post-route on KV260 Base 288-Bit Dual-Rail SoC (`xck26-sfvc784-2LV-c`, `report_power` + `report_design_analysis`):

| Operating Corner | Ambient Temp | Airflow | Toggle Activity | Total Power | Dynamic | Static | Junction Temp (<i>T</i><sub>j</sub>) | Headroom (`100 °C` Trip) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Lab Nominal** | `25.0 °C` | `250 LFM` | Default (`12.5%`) | **`2.888 W`** | `2.587 W` | `0.301 W` | **`31.7 °C`** | `68.3 °C` |
| **Server Rack** | `55.0 °C` | `500 LFM` | `20.0%` | **`3.023 W`** | — | — | **`60.6 °C`** | `39.4 °C` |
| **Extreme Passive** | `75.0 °C` | `0 LFM` (Still Air) | `35.0%` | **`3.562 W`** | `2.601 W` | `0.961 W` | **`97.8 °C`** | `2.2 °C` |

- **Routing Congestion:** No congestion windows found above Level 5.

---

## 4. Hardware Verification Suites (Vivado XSim)

| Verification Suite | Simulation Horizon | Assertions | Key Verified Milestones |
| :--- | :---: | :---: | :--- |
| **Bridge + VIPPO Twin Suite** | `250 MHz` | **`22 / 22 PASS`** | Aegis unlock, IEEE 802.3 CRC32, Zero-Loss Skid under stall, Trash Shield, Watchdog |
| **Photonic Coprocessor Suite** | `3,982 ns` | **`9 / 9 PASS`** | 4-District PID lock (≤ 0.08°), Gemma SiLU GEMM tiling, PAM4 Gray-slip 1-bit invariant |
| **8-Phase Mega Stress Suite** | `100,258 ns` | **`18 / 18 PASS`** | `128` forged keys rejected, `2,048` LFSR-stalled beats, `134.16M` optical MACs (`808` rows), `16,384` PRBS-31 symbols |
| **V3.0 TITAN Supercomputer** | `11,786 ns` | **`8 / 8 PASS`** | 256-row 32-URAM + 32-BRAM burst, 2,048-cycle 8-cluster fire, 32-district lock, `8 × 112G PAM4` (`896 Gbps`) |
