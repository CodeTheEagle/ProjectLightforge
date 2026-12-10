# Thermo-Optic Physics, `Mod-360` Control & Fleet Reliability

Thermal drift is the single biggest gap between a working optics-lab bench demonstration and a server accelerator operating reliably inside a 55-75 C enterprise rack. This chapter analyzes refractive-index phase physics, HOCS Integrated's **`Mod-360` optical flyback architecture**, multi-corner silicon thermal envelopes, and 1-cycle hardware district healing.

---

## 1. The `dn/dT` Drift Problem: Why Finite-Range Heaters Fail

Optical matrix weights in silicon-nitride and programmable photonic crossbars depend on constructive and destructive phase interference (`0` to `2pi` radians). However, waveguide effective refractive index changes continuously with temperature (*dn/dT*):

- A realistic **50 C ambient-to-hotspot excursion** (`25 C` idle bench to `75 C` dense workload) induces over **2,590 deg (`7.2` full `2pi` cycles)** of cumulative optical phase rotation across the array.
- If a digital-to-analog converter (`DAC`) driving micro-heaters or modulation bias tracks linearly without modulo wrapping, it hits either its zero floor or full-scale rail saturation within the first 7 C of heating, forcing an expensive offline re-calibration halt.

---

## 2. 14-Bit `Mod-360` PID & Automatic `360-Deg` Optical Flyback

Because optical interference is strictly periodic modulo `360 deg` (`2pi` radians), phase angle `Theta` and `Theta +/- N x 360 deg` produce identical optical transfer characteristics across active waveguides.

```mermaid
flowchart LR
    LOAD["Workload Heat Spike<br/>25 C -> 40 -> 55 -> 65 -> 75 C (+2,590 deg)"] --> ERR["Measured Phase Error vs Target Setpoint"]
    ERR --> PID["Pipelined 14-Bit Hardware PID (250 MHz)<br/>WNS +0.157 ns OOC | +0.079 ns Full-SoC V2.5"]
    PID --> CHECK{"Approaching Actuator<br/>DAC Travel Limit?"}
    CHECK -->|"No"| TRIM["Apply Precision Trim Step (<= +-0.08 deg)"]
    CHECK -->|"Yes"| FLY["Deterministic Auto 360-Deg Optical Flyback<br/>Wraps Phase Mod 2pi & Recovers Headroom"]
    FLY --> TRIM
    TRIM --> LOAD
```

### Verified Steady-State & Transient Shock Performance
All internal PID gain terms, fractional bit-widths, and calibrated DAC lookup curves remain proprietary IP inside `CodeTheEagle/HocsIntegrated`. External hardware proofs across **Vivado Post-Route Gate-Level SDF Slow (`-sdfmax`) & Fast (`-sdfmin`)** and **bare-metal `RV64IMAC` (`QEMU 11.1.0`)** verify:

| Thermal Verification Regime | Condition / Stress Applied | Observed Phase Lock / Parity | Artifact |
| :--- | :--- | :--- | :--- |
| **4-Corner Rack Drift (`25 -> 75 C`)** | `40 C`, `55 C`, `65 C`, `75 C` (`> 2,590 deg` total shift) | **`<= +/- 0.08 deg` lock**, bit-exact 14-bit DAC trims (`4/4` `-sdfmax`, `4/4` `-sdfmin`) | [`06`](../reports/06_gate_level_sdf_and_qemu_signoff.txt) |
| **Transient `+24 deg` Shock & Polarity Reversal** | Instantaneous step thermal impulse + inverse sign disturbance | Settled back inside sub-degree tolerance without rail wind-up (`9/9` PASS) | `Tier 1` Behavioral Suite |
| **`32`-District Multi-Cluster Lock** | All `8` clusters (`32` optical districts) active concurrently | `0xFFFFFFFF` (`32/32` districts locked simultaneously; `8/8` TITAN PASS) | [`10`](../reports/10_v30_titan_fulldie_postroute_signoff.txt) |
| **Cross-ISA Firmware vs. Gate-Level SDF** | Bare-metal `PhotonX-OS` (`RV64IMAC`, GCC `13.4.0`, QEMU `11.1.0`) | **`12 / 12 PASS`** bit-exact firmware vs Post-Route SDF DAC parity | [`06`](../reports/06_gate_level_sdf_and_qemu_signoff.txt) |

---

## 3. Multi-Corner Power & Silicon Junction Temperature Envelope

Air-cooled data-center servers cannot tolerate bespoke liquid loops for add-in accelerators at pre-volume deployment stages. Vivado `2026.1` post-route power and thermal extraction across **KV260 Base**, **Full-SoC V2.5**, and **8-Cluster V3.0 TITAN** confirms wide thermal margin below the `100 C` silicon trip ceiling:

| Operating Corner | Airflow / Cooling | Toggle | KV260 Base | Full-SoC V2.5 | V3.0 TITAN (12 Regions) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Lab Nominal (`25.0 C`)** | `250 LFM` | `12.5%` (`25%` TITAN) | `2.888 W` / `Tj 31.7 C` | `2.902-2.958 W` / `Tj 31.9 C` | **`0.849 W` / `Tj 27.0 C`** |
| **Enterprise Rack (`55.0 C`)** | `500 LFM` | `20.0%` | `3.023 W` / `Tj 60.6 C` | `3.094 W` / `Tj 60.7 C` | Interpolated within envelope |
| **Zero-Airflow Stress (`75.0 C`)** | `0 LFM` (Still Air) | `35.0%` (`25%` TITAN) | `3.562 W` / `Tj 97.8 C` | `3.645 W` / `Tj 98.3 C` | **`1.239 W` / `Tj 82.9 C`** |

On top of passive margin, an **on-chip silicon over-temperature cutoff** asserts hardware optical quench before any board or Kria junction excursion crosses safe operating limits.

---

## 4. Fleet Uptime via `1`-Cycle Self-Healing Quarantine

In 24/7 operation, VCSEL emitter aging or isolated hot-spots first degrade BER inside a single `36`-channel district before impacting neighboring districts. Rather than halting the entire card, OXPU's **Self-Healing Failover Controller** (`65` LUTs, `278` FFs, `WNS +1.475 ns` at `250 MHz`, `30/30` SDF PASS) isolates any faulted district in `4.0 ns`, zeros its bias driver, circularly redistributes workloads across surviving healthy districts (`3/4`, `2/4`, `1/4` modes), locks unprivileged clears until physical health returns, and transitions to `0000` dark fail-safe if all `4` districts fault concurrently ([`09`](../reports/09_self_healing_optical_failover_signoff.txt)).

---

**Chapter Navigation:** Previous: [High-Speed Signaling & PAM4](HIGH_SPEED_SIGNALING_AND_PAM4.md) &middot; Next: [Timing Closure Engineering Case Study](TIMING_CLOSURE_CASE_STUDY.md) &middot; [Index](../README.md)
