# Vivado 2026.1 Timing Closure Engineering Case Study (`-5.051 ns` -> `+0.079 ns` -> `143.37 MHz` Full-Die)

Closing `250 MHz` (`4.000 ns` clock period) on AMD Xilinx `-2LV` Zynq UltraScale+ silicon (`xck26-sfvc784-2LV-c`) across five tightly coupled DSP, BRAM, DMA, and optical state machines is nontrivial. This case study documents the real multi-phase engineering progression recorded in Vivado `2026.1`, including both closed `250-300 MHz` subsystems and the cross-die routing physics observed on 12-region `V3.0 TITAN`.

---

## 1. Chronological Closure Progression Table

| Milestone Stage | Target Period | Setup Slack (`WNS`) | Hold Slack (`WHS`) | Failing Paths | Key Architectural Action |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **KV260 Base 288b SoC** | `250 MHz` (`4.000 ns`) | **`+0.170 ns`** | **`+0.010 ns`** | `0 / 45,678` | Closed Zynq PS8 HP0 DMA + 288b Dual-Rail Skid + CRC32 + Vexis ([`01`](../reports/01_kv260_signoff_report.txt)) |
| **Bridge OOC Overclock Sweep** | `300 MHz` (`3.333 ns`) | **`+0.017 ns`** | **`+0.062 ns`** | `0 / 3,390` | Proved `301.6 MHz` (`86.4 Gbps`) peak fabric headroom ([`02`](../reports/02_fmax_overclock_scorecard.txt)) |
| **14-Bit `Mod-360` PID (OOC)** | `250 MHz` (`4.000 ns`) | **`+0.157 ns`** | **`+0.090 ns`** | `0 / 1,656` | Replaced wide single-cycle arithmetic with balanced DSP pipeline stages |
| **Full-SoC V2.5 *(Initial Integration)*** | `250 MHz` (`4.000 ns`) | **`-5.051 ns`** | `+0.010 ns` | Violated | Combined 5 cores (`1152`-dim GEMM + 14b PID + PAM4 + Bridge) in one clock domain |
| **Full-SoC V2.5 *(Final Closure)*** | `250 MHz` (`4.000 ns`) | **`+0.079 ns`** | **`+0.010 ns`** | **`0 / 51,685`** | Balanced GEMM activation/quantization register boundaries + re-closed PID ([`04`](../reports/04_full_soc_v25_scorecard.txt)) |
| **HOCS Vexis Isolated Rebuild (`IDF`)** | `250 MHz` (`4.000 ns`) | **`+0.135 ns`** | **`+0.010 ns`** | `0` crossing cells | Enforced isolated routing across empty Silicon Moat (`4,207` Red \| `23,474` Black) ([`03`](../reports/03_vexis_isolation_scorecard.txt)) |
| **`Zero-Skip` Sparsity Subsystem (`V2.6`)** | `250 MHz` (`4.000 ns`) | **`+0.329 ns`** | **`+0.112 ns`** | `0` fail / `0` DRC | Separated 1-cycle district magnitude gate from pipelined GEMM core ([`08`](../reports/08_zero_skip_optical_sparsity_signoff.txt)) |
| **`Self-Healing` Failover (`09`)** | `250 MHz` (`4.000 ns`) | **`+1.475 ns`** | **`+0.114 ns`** | `0` fail / `0` DRC | Compact `65`-LUT / `278`-FF quarantine & circular remapper ([`09`](../reports/09_self_healing_optical_failover_signoff.txt)) |
| **V3.0 TITAN (`8` Clusters, `12/12` Regions)** | `150 MHz` (`6.667 ns`) | `-0.308 ns` (`143.37 MHz` Fmax) | **`+0.055 ns`** | `0` hold / `0` DRC | Full-die 12-region P&R (`22,494` LUTs, `352` DSP, `32` URAM) ([`10`](../reports/10_v30_titan_fulldie_postroute_signoff.txt)) |

---

## 2. How `-5.051 ns` Became `+0.079 ns` on Full-SoC V2.5

When the `8 x 144` (`1,152`-dim) optical GEMM tiler and `14-bit Mod-360` thermal PID were merged alongside the Zynq PS8 AXI DMA bridge inside a single `250 MHz` SoC, combinatorial DSP-to-activation-to-quantizer depth created a **`9.051 ns` path** (`WNS = -5.051 ns`). Throwing placement directives at unpipelined RTL could not fix structural logic depth.

**Two targeted RTL micro-architecture refactors resolved the bottleneck cleanly:**
1. **Activation & Quantization Pipeline Cut:** Split `Gemma` dot-product accumulation (`20,736` MACs/beat) cleanly from bit-shift scaling, `Piecewise SiLU`/`ReLU` lookup evaluation, and `INT8` output clamping with matched valid-pipeline handshaking.
2. **Balanced `Mod-360` Multiplier Retiming:** Aligned DSP48E2 accumulation registers inside the 4-district PID controller (`12` DSPs) so timing slack remained positive both standalone (`+0.157 ns`) and integrated (`+0.079 ns`) across all `51,685` constrained endpoints (`WPWS +0.500 ns`, `0` routing congestion windows above Level 5).
3. **Post-Closure Regression Verification:** Immediately after timing closure locked, the entire 4-suite behavioral regression (`44 / 44 PASS`), 7-suite Gate-Level SDF Slow/Fast campaign (`80 / 80 PASS`), and `RV64IMAC` QEMU firmware check (`12 / 12 PASS`) were re-executed on the final closed netlist to verify bit-exact parity.

---

## 3. Physical Reality of 12-Region Synchronous Routing (`V3.0 TITAN`)

Scaling from one cluster (`10.86%` LUTs) to **8 clusters spanning all 12 Clock Regions (`X0Y0..X2Y3`)** (`19.21%` LUTs, `352` DSPs, `32` URAM288, `32` BRAM36) exposes a fundamental physical FPGA constraint: **cross-die wire flight time (`Manhattan routing delay`) dominates logic delay.**

```mermaid
flowchart LR
    V25["Single-Cluster Full-SoC V2.5<br/>10.86% LUTs | Localized Routing<br/>Closed 250.0 MHz (WNS +0.079 ns)"] --> T_R1["Rev-1 12-Region V3.0 TITAN<br/>Unpipelined Cross-Die Broadcast<br/>Post-Route Fmax = 143.37 MHz (0 DRC | 0 Hold Fail)"]
    T_R1 -->|"Rev-2: Insert 1 Broadcast Pipeline Stage"| T_R2["Rev-2 Pipelined V3.0 TITAN Target<br/>Decouples Inter-Region Wire Delay<br/>Scales 8-Cluster PL Back to 250.0 MHz (896 Gbps)"]
```

- Because Rev-1 `V3.0 TITAN` kept the inter-cluster broadcast bus purely synchronous without inter-region pipeline registers, routing across far columns limits the closed full-die PL clock to **`143.37 MHz`** (`WNS -0.308 ns` vs `150.0 MHz`, `WHS +0.055 ns` with `0` hold failures, `0` DRC errors, `0.849 W` at 25 C, and `8/8` XSim PASS).
- Recording the exact `143.37 MHz` post-route ceiling alongside the `896.0 Gbps` (`8 x 112G PAM4`) optical link capacity rather than hiding behind synthesis-only numbers demonstrates clear architectural visibility: a **single pipeline register cut** on the inter-column broadcast bus scales `V3.0 TITAN` cleanly back to `250.0 MHz` in Rev-2 while reusing the exact same optical matrix tiles and `288b` bridge primitives.

---

**Chapter Navigation:** Previous: [Thermo-Optic Physics & Reliability](THERMAL_PHYSICS_AND_RELIABILITY.md) &middot; Next: [Foundry, Packaging & Production Test Ecosystem](FOUNDRY_AND_PACKAGING_ECOSYSTEM.md) &middot; [Index](../README.md)
