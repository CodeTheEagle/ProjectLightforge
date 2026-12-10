# Verified Silicon, Gate-Level SDF, Firmware & SI Benchmarks

Metrics below were directly measured on **AMD Xilinx Vivado 2026.1** targeting **Kria K26 / KV260 (`xck26-sfvc784-2LV-c`)**, **Vivado XSim Post-Route SDF**, **QEMU 11.1.0 (`RV64IMAC`)**, and pre-assembly carrier SI/via checks. Raw sanitized tool outputs reside in [`../reports/`](../reports/).

---

<div align="center">
  <img src="../assets/vivado_xck26_v25_routed_die.png" alt="AMD Vivado v2026.1 Post-Route Device View - Full-SoC V2.5 on xck26 at 250 MHz" width="100%" />
  <p><sub><em>AMD Vivado v2026.1 post-route Device View of Full-SoC V2.5 (<code>xck26-sfvc784-2LV-c</code> at 250 MHz, <code>WNS +0.079 ns</code>, 12,714 LUTs / 10.86%). Standard AMD <code>X0Y0..X2Y3</code> clock regions and ~89% unused silicon remain visible; UI chrome, paths, and hierarchy labels are omitted.</em></sub></p>
</div>

## 1. Timing Closure Progression, Overclock & Subsystem Sign-Off

| Design / Flow Variant | Target Clock | Setup Slack (`WNS`) | Hold Slack (`WHS`) | Pulse Width (`WPWS`) | Failing Endpoints | On-Chip Power | Deliverable Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **KV260 Base 288b Dual-Rail SoC** | 250 MHz (`4.000 ns`) | `+0.170 ns` | `+0.010 ns` | `+0.500 ns` | `0 / 45,678` | 2.888 W | Routed `.bit` / `.xsa` ([`01`](../reports/01_kv260_signoff_report.txt)) |
| **288b Bridge (OOC Baseline)** | 250 MHz (`4.000 ns`) | `+0.412 ns` | `+0.062 ns` | N/A | `0 / 3,390` | N/A | Post-Security P&amp;R |
| **288b Bridge (Overclock Sweep)** | 300 MHz (`3.333 ns`) | `+0.017 ns` | `+0.062 ns` | N/A | `0 / 3,390` (`301.6 MHz` Fmax) | N/A | 86.4 Gbps ([`02`](../reports/02_fmax_overclock_scorecard.txt)) |
| **14-Bit `Mod-360` PID (OOC)** | 250 MHz (`4.000 ns`) | `+0.157 ns` | `+0.090 ns` | N/A | `0 / 1,656` | N/A | Pipelined Multi-Stage P&amp;R |
| **Full-SoC V2.5 *(Initial Unpatched)*** | 250 MHz | `-5.051 ns` | `+0.010 ns` | N/A | Violated | 2.958 W | Superseded by closure pass |
| **Full-SoC V2.5 *(Closure Final)*** | 250 MHz (`4.000 ns`) | `+0.079 ns` | `+0.010 ns` | `+0.500 ns` | `0 / 51,685` | 2.902 W | Closed `.bit` / `.bit.bin` / `.xsa` ([`04`](../reports/04_full_soc_v25_scorecard.txt)) |
| **Zero-Skip Optical Sparsity (`V2.6`)** | 250 MHz (`4.000 ns`) | `+0.329 ns` | `+0.112 ns` | N/A | `0` Fail / `0` DRC | `0.026-0.056 W` dyn | Closed + `30/30` SDF ([`08`](../reports/08_zero_skip_optical_sparsity_signoff.txt)) |
| **Self-Healing Optical Failover** | 250 MHz (`4.000 ns`) | `+1.475 ns` | `+0.114 ns` | N/A | `0` Fail / `0` DRC | 0.291 W total | Closed + `30/30` SDF ([`09`](../reports/09_self_healing_optical_failover_signoff.txt)) |
| **V3.0 TITAN (8-Cluster Full Die)** | 150 MHz (`6.667 ns`) | `-0.308 ns` (`143.37 MHz` Fmax) | `+0.055 ns` | N/A | `0` Hold / `0` DRC | 0.849 W (25 C) / 1.239 W (75 C) | Post-Route All 12 Regions + `8/8` XSim ([`10`](../reports/10_v30_titan_fulldie_postroute_signoff.txt)) |

---

## 2. Silicon Resource Utilization & Remaining Headroom (`xck26`)

| Design Variant | CLB LUTs | CLB Flip-Flops | BRAM36 | URAM288 | DSP48E2 | State |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **KV260 Base 288-Bit SoC** | 8,825 (7.54%) | 15,956 (6.81%) | 5 (3.47%) | 0 | 0 | Routed `.bit` / `.xsa` |
| **Full-SoC V2.5 (5 Integrated Cores)** | 12,714 (10.86%) | 18,084 (7.72%) | 5 (3.47%) | 0 | 12 (0.96%) | 250 MHz Closed + Bootgen `xmutil` |
| **V3.0 TITAN (8-Cluster Full Die)** | 22,494 (19.21%) | 25,133 (10.73%) | 32 (22.22%) | 32 (50.00%) | 352 (28.21%) | Post-Route All 12 Regions (`0` DRC errors, `80.79%` LUTs free) |
| **Zero-Skip Sparse GEMM (`V2.6`)** | 2,560 (2.19%) | 1,456 (0.62%) | 0 | 0 | 0 | Post-Route 250 MHz (`255` LUT / `263` FF gate overhead) |
| **Self-Healing Failover Controller** | 65 (0.06%) | 278 (0.12%) | 0 | 0 | 0 | Post-Route 250 MHz (`0.003 W` dynamic logic) |

<div align="center">
  <img src="../assets/vivado_xck26_titan_8cluster_die.png" alt="AMD Vivado v2026.1 Post-Route Device View - V3.0 TITAN 8-Cluster Full Die on xck26" width="100%" />
  <p><sub><em>AMD Vivado v2026.1 post-route Device View of V3.0 TITAN (8 Compute Clusters + 32 URAM288 + 32 BRAM36 across all 12 Clock Regions of <code>xck26-sfvc784-2LV-c</code>: 22,494 LUTs / 19.21%, 352 DSP48E2, 0 DRC errors, 143.37 MHz Fmax).</em></sub></p>
</div>

---

## 3. Post-Route Gate-Level SDF & Cross-ISA Verification (`80/80` + `44/44` + `30/30` + `30/30` + `12/12`)

### 3.1 7-Suite Hardware & Post-Route SDF Campaign ([`06`](../reports/06_gate_level_sdf_and_qemu_signoff.txt))

| Suite | Simulation Corner / Mode | Assertions | Verified Scope |
| :--- | :--- | :---: | :--- |
| **1/7. 8-Phase Mega Endurance** | 250 MHz Full-Stack RTL | `18 / 18 PASS` | 128 forged keys blocked, 2,048 LFSR-stalled beats, 134,161,920 optical MACs, 16,384 PRBS-31 PAM4 symbols |
| **2/7. V3.0 TITAN 8-Cluster** | System Full-Die Stress | `8 / 8 PASS` | 256-row 32-URAM + 32-BRAM burst, 32-district lock, 8 x 112G PAM4 (896 Gbps), 1-cycle global quench |
| **3/7. PS-PL `PhotonX-OS` Co-Sim** | Post-Route SDF Slow (`-sdfmax`) | `12 / 12 PASS` | Bounded DMA recovery + tamper quench + CRC32 burst |
| **4/7. PS-PL `PhotonX-OS` Co-Sim** | Post-Route SDF Fast (`-sdfmin`) | `12 / 12 PASS` | Hold/race immunity across routed 288b Dual-Rail datapath |
| **5/7. 288b Bridge + VIPPO Twin** | Post-Route SDF Slow (`-sdfmax`) | `22 / 22 PASS` | Zero-loss skid under heavy stall, Dead-Bus / Saturation / EMI Shield, Watchdog |
| **6/7. 14-Bit `Mod-360` PID (25->75 C)** | Post-Route SDF Slow (`-sdfmax`) | `4 / 4 PASS` | Locks `<= +/- 0.08 deg` across 40/55/65/75 C (> 2,590 deg drift, bit-exact 14b DAC parity) |
| **7/7. 14-Bit `Mod-360` PID (25->75 C)** | Post-Route SDF Fast (`-sdfmin`) | `4 / 4 PASS` | Pipelined PID free of fast-corner hold violations |
| **Total Campaign Result** | **7 / 7 Suites Complete** | **`80 / 80 PASS`** | **0 Failures** |

### 3.2 Subsystem SDF Campaigns & Bare-Metal `RV64` Emulation

- **Post-Closure 4-Suite Behavioral Regression (`44 / 44 PASS, 0 FAIL`):** Verified after final V2.5 timing closure across Mega Stress (`18/18`), Advanced Photonic (`9/9`, including Gemma SiLU & PAM4 Gray invariant), PS-PL Co-Sim (`12/12`), and 14-Bit `25 -> 75 C` Thermal PID (`5/5`).
- **Bare-Metal `PhotonX-OS` (`RV64IMAC`, QEMU `11.1.0`, GCC `13.4.0`):** `12 / 12 PASS (0 FAIL)` covering `64B`-aligned Zero-Copy DMA rings, forged-key quench recovery, and bit-exact firmware-vs-SDF 14-bit DAC parity across 40/55/65/75 C.
- **`HOCS-Boot` & `Ring -1` Silicon Supervisor (`RV64IMAC`, QEMU `11.1.0`):** `12 / 12 PASS (0 FAIL)` covering 4-stage boot drop (`Stage 0..3`), hardware PMP protection, and live `mcause=2` / `mcause=5` Ring 0/3 breach traps asserting 4.0 ns quench ([`07`](../reports/07_ring_m1_supervisor_signoff.txt)).
- **Zero-Skip Dynamic Optical Sparsity (250 MHz + Slow/Fast SDF):** `30 / 30 PASS (0 FAIL)` (`10/10` RTL + `10/10` `-sdfmax` + `10/10` `-sdfmin`, [`08`](../reports/08_zero_skip_optical_sparsity_signoff.txt)): `0 LSB` error (`0% / 50% / 62.5% / 100%` sparse), `21.23M` MAC endurance, `-42.9%` (`0.032 W`) to `-53.6%` (`0.026 W`) vs `0.056 W` dense dynamic power, and `50.0%-62.5%` VCSEL duty reduction.
- **Self-Healing Optical Failover (250 MHz + Slow/Fast SDF):** `30 / 30 PASS (0 FAIL)` (`10/10` RTL + `10/10` `-sdfmax` + `10/10` `-sdfmin`, [`09`](../reports/09_self_healing_optical_failover_signoff.txt)): 1-cycle (`4.0 ns`) district quarantine and zero-drop circular failover across 1/2/3-district faults + 4/4 dark fail-safe + Aegis override.

---

## 4. Multi-Corner Thermal, Power & Congestion Envelope

Evaluated post-route (`report_power` + `report_design_analysis`, `0` congestion windows above Level 5):

| Operating Corner | Ambient / Airflow | Toggle | KV260 Base Power / *T*<sub>j</sub> | Full-SoC V2.5 Power / *T*<sub>j</sub> | V3.0 TITAN (25% tog) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Lab Nominal** | 25.0 C / 250 LFM | 12.5% (25% TITAN) | 2.888 W / 31.7 C | 2.902-2.958 W / 31.9 C | **0.849 W / 27.0 C** |
| **Server Rack** | 55.0 C / 500 LFM | 20.0% | 3.023 W / 60.6 C | 3.094 W / 60.7 C | N/A |
| **Extreme Passive** | 75.0 C / 0 LFM | 35.0% (25% TITAN) | 3.562 W / 97.8 C | 3.645 W / 98.3 C | **1.239 W / 82.9 C** |

---

## 5. Rev 1 Carrier PCB Signal-Integrity & Via Compliance

- **Fabrication Status:** Unpopulated standard PCIe form-factor 4-layer FR-4 carrier fabricated with horizontal electroless copper plating (PTH) and epoxy-filled via-in-pad.
- **PCIe Differential Compliance:** TX and RX differential pairs validated inside PCI-SIG Gen2 `100 Ohm` (`87.5-112.5 Ohm`) target tolerance matching Kria K26 PS-GTR host lane specs.
- **IPC-2152 Via & Resonance Check:** Power/ground vias verified for thermal/ampacity margin (`< 20 C` rise) and first parasitic resonance `> 6.8 GHz`.
