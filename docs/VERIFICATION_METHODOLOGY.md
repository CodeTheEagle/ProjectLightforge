# 5-Tier Verification & Hardware Sign-Off Methodology

Every hardware subsystem in **Project LightForge** passes closed-loop RTL endurance, Place & Route timing closure, Post-Route Gate-Level SDF Slow/Fast simulation, bare-metal firmware cross-ISA verification, and carrier PCB SI/via compliance prior to physical optical integration.

Telemetry below comes from **AMD Xilinx Vivado 2026.1**, **Vivado XSim**, and **QEMU 11.1.0**, separated cleanly from active hardware bring-up.

---

## 5-Tier Silicon-to-Board Verification Pipeline

```mermaid
flowchart TD
    T1["Tier 1: Behavioral RTL & VIPPO Optical Twin Endurance<br/>44/44 Post-Closure Regression | 134.16M Optical MACs | 128/128 Forged Keys Blocked"]
    T2["Tier 2: Physical Synthesis, P&R & Multi-Corner Thermal/IDF Sign-Off<br/>250 MHz V2.5 WNS +0.079 ns | 300 MHz Bridge +0.017 ns | V3.0 TITAN 12-Region P&R | Moat 0 Cells"]
    T3["Tier 3: Post-Route Gate-Level SDF Timing Simulation<br/>80/80 7-Suite + 30/30 Zero-Skip + 30/30 Self-Healing Across Slow (-sdfmax) & Fast (-sdfmin)"]
    T4["Tier 4: Bare-Metal Firmware & Cross-ISA Verification<br/>PhotonX-OS RV64IMAC (QEMU 11.1.0) 12/12 Parity + 12/12 Ring -1 | Bootgen v2026.1 xmutil"]
    T5["Tier 5: Carrier PCB SI/Via Compliance & Staged Bring-Up<br/>Rev 1 Bare 4-Layer FR-4 Fabricated | PCI-SIG Gen2 & IPC-2152 Compliant | Bring-Up Active"]

    T1 --> T2 --> T3 --> T4 --> T5
```

---

## Tier-by-Tier Verification Breakdown

### Tier 1: Behavioral RTL & VIPPO Optical Twin (`44 / 44 PASS` Post-Closure)
- **8-Phase Full-Stack Mega Stress (`18 / 18 PASS`):** Cold-boot identity checks, `128/128` forged brute-force keys rejected, `2,048/2,048` LFSR-stalled beats across zero-loss skid buffers, IEEE 802.3 CRC32 over 589,824 bits, 1,024-beat Dead-Bus/Saturation/EMI fault injection, closed-loop 4-district PID thermal lock, 807-808 Gemma 1152 GEMM rows (134,141,184-134,161,920 MACs), 16,384 PRBS-31 PAM4 symbols + 512 Gray-slip faults, 50% dynamic gating, 4/4 watchdog recoveries, and sub-cycle tamper quench.
- **Advanced Photonic Coprocessor (`9 / 9 PASS`):** Isolated PID +24 deg shock & polarity reversal recovery, Gemma ReLU & Piecewise SiLU quantization accuracy, and PRBS-31 PAM4 1-bit/symbol Gray invariant.
- **PS-PL `PhotonX-OS` Co-Sim (`12 / 12 PASS`):** Negative security check (unauthenticated state triggers quench + bounded DMA recovery) and live 64-beat Dual-Rail burst with CRC32 match.
- **14-Bit `Mod-360` 25 to 75 C Thermal PID (`5 / 5 PASS`):** Phase lock `<= +/- 0.08 deg` verified from 25 C through 40, 55, 65, and 75 C across > 2,590 deg (`7.2 x 2pi`) cumulative drift.

### Tier 2: Physical Synthesis, Place & Route & Isolation Sign-Off
- **Full-SoC V2.5 250 MHz Closure:** 5 subsystems closed inside `xck26-sfvc784-2LV-c` with `WNS +0.079 ns`, `WHS +0.010 ns`, `WPWS +0.500 ns`, and `0 / 51,685` failing endpoints (`12,714` LUTs, `18,084` FFs, 5 BRAM, 12 DSP48E2, 2.902 W).
- **Overclock & Silicon Moat (`AMD IDF`):** 288b bridge closes 300 MHz (86.4 Gbps, `301.6 MHz` Fmax, `WNS +0.017 ns`); IDF isolation separates Red Enclave from Black AXI DMA with `0` crossing logic cells (`WNS +0.119/+0.135 ns`, [Aegis Die View](../assets/vivado_xck26_aegis_moat_die.png)).
- **Zero-Skip Sparsity & Self-Healing Failover:** Zero-Skip closes 250 MHz (`WNS +0.329 ns`, `WHS +0.112 ns`, `-53.6%` logic power, [`08`](../reports/08_zero_skip_optical_sparsity_signoff.txt)); Self-Healing closes 250 MHz (`WNS +1.475 ns`, `WHS +0.114 ns`, `65` LUTs, 1-cycle quarantine, [`09`](../reports/09_self_healing_optical_failover_signoff.txt)).
- **V3.0 TITAN 8-Cluster Full-Die Post-Route P&R:** Routes all 12 clock regions (`22,494` LUTs / 19.21%, `25,133` FFs, `352` DSP48E2, `32` URAM288, `32` BRAM36) with `0` DRC errors, `WHS +0.055 ns`, `143.37 MHz` Fmax (`WNS -0.308 ns` vs 150 MHz), and `0.849 W` (25 C) / `1.239 W` (75 C) ([`10`](../reports/10_v30_titan_fulldie_postroute_signoff.txt)).

### Tier 3: Post-Route Gate-Level SDF Timing Simulation (`80/80` + `30/30` + `30/30`)
HOCS runs `write_verilog -mode timesim` + `write_sdf` post-route verification across both **Slow (`-sdfmax`)** and **Fast (`-sdfmin`)** corners with `128 ns > 100 ns` GSR initialization:

| SDF / Hardware Suite | Corner Mode | Assertions | Verified Scope |
| :--- | :---: | :---: | :--- |
| **Suite 1: Mega 8-Phase Endurance** | Behavioral (OOC/SoC) | `18 / 18 PASS` | 134.16M MACs, 128 forged keys blocked |
| **Suite 2: V3.0 TITAN 8-Cluster 896G** | Full-Die XSim Stress | `8 / 8 PASS` | 32 districts locked, 32 URAM + 32 BRAM, 8 x 112G PAM4 ([`10`](../reports/10_v30_titan_fulldie_postroute_signoff.txt)) |
| **Suite 3: PS-PL `PhotonX-OS` Co-Sim** | Post-Route SDF Slow (`-sdfmax`) | `12 / 12 PASS` | Bounded timeout + tamper quench |
| **Suite 4: PS-PL `PhotonX-OS` Co-Sim** | Post-Route SDF Fast (`-sdfmin`) | `12 / 12 PASS` | Hold/race immunity across routed 288b datapath |
| **Suite 5: 288b Bridge + VIPPO Twin** | Post-Route SDF Slow (`-sdfmax`) | `22 / 22 PASS` | Zero-loss skid, EMI Shield, Watchdog |
| **Suite 6: 14-Bit `Mod-360` PID (25->75 C)** | Post-Route SDF Slow (`-sdfmax`) | `4 / 4 PASS` | Locks `<= +/- 0.08 deg` across 40/55/65/75 C (bit-exact DAC) |
| **Suite 7: 14-Bit `Mod-360` PID (25->75 C)** | Post-Route SDF Fast (`-sdfmin`) | `4 / 4 PASS` | Fast-corner hold-safe PID execution |
| **Supreme 7-Suite Total** | **7 / 7 Suites** | **`80 / 80 PASS`** | **0 Failures** ([`06`](../reports/06_gate_level_sdf_and_qemu_signoff.txt)) |
| **Zero-Skip Sparsity Suite** | RTL + **SDF Slow & Fast** | **`30 / 30 PASS`** | `0 LSB` error, `-62.5%` laser saving, 4.0 ns Aegis override ([`08`](../reports/08_zero_skip_optical_sparsity_signoff.txt)) |
| **Self-Healing Failover Suite** | RTL + **SDF Slow & Fast** | **`30 / 30 PASS`** | 1-cycle quarantine, zero-drop 1/2/3-fault failover + 4/4 dark fail-safe ([`09`](../reports/09_self_healing_optical_failover_signoff.txt)) |

### Tier 4: Bare-Metal Firmware & Cross-ISA Parity (`12 / 12` + `12 / 12 PASS`)
- **Cross-ISA `RV64IMAC` (AMD Vitis GCC `13.4.0`, QEMU `11.1.0`):** `12 / 12 PASS` confirming `64B`-aligned Zero-Copy DMA rings, quench recovery, and bit-exact 14-bit DAC calibration parity vs Post-Route SDF.
- **4-Stage `HOCS-Boot` & `Ring -1` Silicon Supervisor (`12 / 12 PASS`):** Enforces hardware PMP lock beneath `Ring 0` (`PhotonX-OS`) and `Ring 3` (`LSS-6D`) with live `mcause=2` / `mcause=5` breach traps asserting 4.0 ns quench ([`07`](../reports/07_ring_m1_supervisor_signoff.txt)).
- **Kria Deployment Package (`Bootgen v2026.1`):** Ships `.bit`, byte-swapped `.bit.bin`, `.xsa`, `.hwh`, `.dtsi`, and `shell.json` (`xmutil`).

### Tier 5: Carrier PCB SI Compliance & Staged Bring-Up
- **PCB Status:** Rev 1 4-layer FR-4 carrier PCB fabricated as an unpopulated bare board with epoxy-filled via-in-pad and PTH plating.
- **SI & Via Checks:** Differential TX/RX lanes verified inside PCI-SIG Gen2 `100 Ohm` (`87.5-112.5 Ohm`); power/ground vias verified under IPC-2152 (`< 20 C` rise, first resonance `> 6.8 GHz`).

---

## Verified Today vs. Physical Benchtop Boundary

| Domain | Verified Today (Signed Off) | Active Next Step (Physical Hardware) |
| :--- | :--- | :--- |
| **FPGA Silicon (`xck26`)** | 250 MHz Full-SoC V2.5 (`+0.079 ns`), 300 MHz bridge, `80/80` + `30/30` + `30/30` SDF, V3.0 TITAN 12-region P&R (`143.37 MHz`, `0` DRC) | Load onto physical Kria KV260 via JTAG / `xmutil` & capture live telemetry |
| **14-Bit Thermal PID** | Closed-loop digital & Gate-Level SDF lock (40-75 C, `<= +/- 0.08 deg`), bit-exact `RV64` firmware | Drive physical heater DACs & measure real micro-heater settling |
| **Carrier PCB (`Rev 1`)** | Bare 4-layer FR-4 fabricated; PCIe Gen2 impedance & IPC-2152 via checks passed | Bare-board continuity check, staged power-first SMT, scope bring-up |
| **850 nm Photonic Die** | Flip-Chip GDSII (`200 mm` Si3N4) & cycle-accurate VIPPO Optical Twin (`80/80`) | Flip-Chip optical coupling, TIA characterization & bench AI inference |
