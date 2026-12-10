# Dynamic Optical Sparsity (`Zero-Skip`) & Self-Healing Failover

Power efficiency and 24/7 fault tolerance in optical accelerators depend on fast deterministic hardware response rather than host software interrupts. Project LightForge pairs two closed-loop `250 MHz` silicon subsystems verified across **Vivado 2026.1 Post-Route P&R** and **Post-Route Gate-Level SDF Slow (`-sdfmax`) & Fast (`-sdfmin`)** corners (`30 / 30 PASS` each).

> Raw sanitized scorecards: [`08_zero_skip_optical_sparsity_signoff.txt`](../reports/08_zero_skip_optical_sparsity_signoff.txt) | [`09_self_healing_optical_failover_signoff.txt`](../reports/09_self_healing_optical_failover_signoff.txt)

---

## 1. Zero-Skip Dynamic Optical Sparsity & VCSEL Power Gating (`08`)

Deep neural networks after ReLU activation or magnitude pruning contain 50% to 62.5%+ zero or near-zero activations. Firing all 4 optical laser districts (144 VCSELs) on zero operands wastes both laser bias power and digital accumulation energy.

### Hardware Mechanism
1. **1-Cycle District Magnitude Classifier:** Before each GEMM tile enters the optical modulator bank, hardware inspects all 4 optical districts (`36` channels/district) simultaneously against zero and a programmable near-zero deadband threshold.
2. **Per-District Laser Power Gating (`4.0 ns` response):** Idle or sub-threshold districts pull their VCSEL enable bits low within 1 clock cycle (`0001`, `0011`, `0101`, `1010` dynamic bitmasks transitioning back to `0000` dark idle state).
3. **All-Zero Row Fast-Path Bypass:** When an entire tensor row passes classification as zero/deadband, GEMM accumulation logic is bypassed completely while output accumulators emit deterministic exact zero results.
4. **Hard Vexis Override Priority:** Whenever `Ring -1` or **HOCS Vexis** asserts the optical quench line, all 4 district laser gates force `4'b0000` within `4.0 ns` regardless of incoming tensor magnitude.

### Measured Post-Route & SDF Sign-Off Results (`xck26`, 250 MHz)

| Metric / Assertion | Measured Value | Verification Context |
| :--- | :--- | :--- |
| **Post-Route Timing (`4.000 ns`)** | `WNS +0.329 ns`, `WHS +0.112 ns`, `0` fail, `0` DRC | `xck26-sfvc784-2LV-c` Post-Route P&R |
| **Silicon Overhead of Gate Logic** | `255` CLB LUTs, `263` FFs (`0.22%` of K26 LUTs), `0` DSP | Combined sparse subsystem: `2,560` LUTs, `1,456` FFs |
| **Dynamic Power (0% Dense)** | `0.056 W` dynamic | Baseline dense vectored switching |
| **Dynamic Power (50.0% Sparse)** | `0.032 W` dynamic (**-42.9%**), VCSEL duty `50%` | Bit-exact across `32` rows (`128/256` tiles skipped) |
| **Dynamic Power (62.5% Sparse)** | `0.026 W` dynamic (**-53.6%**), VCSEL duty `37%` (`-62.5%`) | Representative LLM sparsity (`160/256` tiles skipped) |
| **Numerical Parity & Endurance** | `0 LSB` error across Linear, ReLU, Piecewise SiLU; `21,233,664` MACs (`1,024` tiles) | **`30 / 30 PASS`** (`10/10` RTL + `10/10` `-sdfmax` + `10/10` `-sdfmin`) |

---

## 2. Self-Healing Optical District Quarantine & Circular Failover (`09`)

Multi-channel VCSEL arrays or Flip-Chip photonic paths can suffer gradual aging, localized hot spots, or sudden high-BER optical degradation. Without hardware failover, a single noisy channel forces an entire accelerator card offline.

### Hardware Quarantine & Remapping Architecture
- **Autonomous Fault Evaluation:** Continuous per-district `PRBS-31` BER and thermal monitors evaluate health flags across all 4 laser districts.
- **1-Cycle (`4.0 ns`) Quarantine & Circular Remap:** Upon detecting a fault in any active district, hardware zeroes the faulted optical bias driver inside 1 clock cycle and circularly remaps its payload stream onto the nearest surviving healthy district without dropping in-flight packets.
- **Graceful Degradation Ladder:** Supports **4/4** nominal (1:1 mapping), **3/4** single-fault degraded, **2/4** (`50%` capacity) cascading dual-fault, **1/4** (`25%` survival) triple-fault, and **0/4** catastrophic total-failure dark fail-safe (`0000` laser blank + `Ring -1` critical interrupt).
- **Sticky Safety Clear-Lock:** Unprivileged software clears are rejected while any physical thermal or optical fault remains asserted; only authorized `Ring -1` recovery commands restore full 4/4 mapping after fault clearance.

```mermaid
stateDiagram-v2
    [*] --> Healthy_4of4: Reset Clear / Init
    Healthy_4of4 --> Degraded_3of4: 1 District BER/Thermal Fault (4.0 ns Quarantine)
    Degraded_3of4 --> Degraded_2of4: 2nd Fault -> Circular Remap (50% Survival)
    Degraded_2of4 --> Survival_1of4: 3rd Fault -> Map to Sole Healthy District (25%)
    Survival_1of4 --> Dark_Failsafe_0000: 4th Fault -> Zero All Lasers + Ring -1 IRQ
    Degraded_3of4 --> Healthy_4of4: Fault Cleared + Authorized Ring -1 Recovery
    Degraded_2of4 --> Healthy_4of4: Faults Cleared + Authorized Ring -1 Recovery
    Survival_1of4 --> Healthy_4of4: Faults Cleared + Authorized Ring -1 Recovery
    Dark_Failsafe_0000 --> Healthy_4of4: Faults Cleared + Authorized Ring -1 Recovery
```

### Measured Post-Route & SDF Sign-Off Results (`xck26`, 250 MHz)

| Metric / Assertion | Measured Value | Verification Context |
| :--- | :--- | :--- |
| **Post-Route Timing (`4.000 ns`)** | `WNS +1.475 ns`, `WHS +0.114 ns`, `0` fail, `0` DRC | `xck26-sfvc784-2LV-c` Post-Route P&R |
| **Silicon Resource Footprint** | `65` CLB LUTs, `278` FFs, `0` DSP (`0.055%` of K26 LUT fabric) | Ultra-compact dedicated state + circular mux fabric |
| **Post-Route On-Chip Power** | `0.291 W` total (`0.003 W` dynamic logic) | Negligible static/dynamic controller overhead |
| **Quarantine & Failover Speed** | `1` clock cycle (`4.0 ns`) | Zero payload loss across `64`-beat transition & `1,024`-beat endurance |
| **Verification Campaign** | **`30 / 30 PASS` (`0 FAIL`)** | `10/10` Behavioral RTL + `10/10` `-sdfmax` + `10/10` `-sdfmin` |
