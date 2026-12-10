# High-Speed Signaling, `112G PAM4` Telemetry & Bus Integrity Engineering

At aggregate optical fabric speeds of `72.0 Gbps` (Full-SoC V2.5), `86.4 Gbps` (`300 MHz` bridge overclock), and `896.0 Gbps` (`8 x 112G` V3.0 TITAN capacity), corrupted bits or unguarded bus stalls corrupt downstream matrix accumulators within nanoseconds. This monograph details how HOCS Integrated achieves **zero-loss packet transport** and **hardware fault isolation** across the electrical-to-optical boundary.

---

## 1. `288-Bit` Dual-Rail AXI4-Stream & Zero-Loss Skid Buffering

Host DMA engines (`PS8 HP0`, `128-bit`) run on software-managed burst boundaries and experience backpressure whenever optical interlocks, `Zero-Skip` flushes, or thermal re-locking assert `TREADY` flow-control pauses.

- **Zero-Loss Skid Buffer Architecture:** Sits between the PS/DMA ingress port and high-speed optical datapath inside the `288-bit` Dual-Rail bridge, registering both data payload and valid/sideband control signals whenever downstream `ready` deasserts so zero beats overwrite or drop.
- **LFSR Stall Endurance (`2,048 / 2,048`):** Stress-tested under pseudo-random LFSR-driven valid/ready jitter pauses across `2,048` continuous transfers without dropping or duplicating a single beat (`06_gate_level_sdf_and_qemu_signoff.txt`).
- **Overclock Headroom (`301.6 MHz`):** While Full-SoC V2.5 targets `250.0 MHz` (`72.0 Gbps`), standalone Post-Route characterization confirms the `288-bit` bridge closes **`300.0 MHz` (`86.4 Gbps`, `WNS +0.017 ns`, `WHS +0.062 ns`, `0 / 3,390` failing endpoints)** ([`02`](../reports/02_fmax_overclock_scorecard.txt)).

---

## 2. Single-Cycle IEEE 802.3 CRC32 & 3-Layer Physical Fault Shield

Before any electrical burst modulates VIPPO VCSEL lanes (and immediately upon RX capture), frames pass inline hardware verification:

| Integrity Mechanism | Detection Timing | Fault Mode Guarded | Verification Result |
| :--- | :---: | :--- | :--- |
| **Single-Cycle TX & RX IEEE 802.3 CRC32** | `1` clock cycle (`4.0 ns`) | Bit flips across SerDes / DMA fabric | `589,824` continuous transmitted bits verified with `0` undetected errors |
| **Dead-Bus Watchdog Screen** | `1` clock cycle | Stuck-at-zero / disconnected link driving stale frames | Screened across `1,024`-beat mixed fault barrage (`06`) |
| **Photodiode Saturation Clipper Screen** | `1` clock cycle | Over-driven optical power clamping ADC full-scale | Blocked from corrupting GEMM partial-sum accumulators |
| **Common-Mode EMI Noise Shield** | `1` clock cycle | Asymmetric electrical ground bounce exceeding differential bounds | Flags hardware tamper/noise interrupt and drops faulted frame |
| **Bounded DMA Timeout Watchdog** | Deterministic hardware ceiling | Hung AXI/optical link threatening ARM64 / RV64 host hang | `4 / 4` freeze-recovery tests PASS with zero CPU lockup (`06`) |

---

## 3. `112G PAM4` Gray-Coded Signaling & `PRBS-31` BER Telemetry

To pack high throughput per SerDes pin without doubling baud-rate Nyquist losses on carrier interconnects, Project LightForge pairs four-level Pulse Amplitude Modulation (**PAM4**, amplitude levels `-3, -1, +1, +3`) with hardware **Gray-coded symbol mapping** and **`PRBS-31`** built-in self-test (BIST) hardware:

```mermaid
flowchart LR
    GEN["PRBS-31 Pattern Engine<br/>2^31 - 1 Linear Feedback Stream"] --> MAP["Gray-Coded PAM4 Mapper<br/>Levels -3, -1, +1, +3"]
    MAP --> CHAN["Optical / Electrical Lane<br/>(8 x 112G = 896 Gbps in V3.0 TITAN)"]
    CHAN --> DEMAP["PAM4 Slicer & Gray Demapper"]
    DEMAP --> SEP["Hardware Error Counter<br/>Separates Symbol Errors (SER) vs Bit Errors (BER)"]
    SEP --> HEAL["Self-Healing Quarantine Controller<br/>Isolates Faulted District in 4.0 ns"]
```

### Why Gray Coding Matters for `112G PAM4`
Under Gaussian or additive optical noise, a slicer error predominantly confuses two adjacent voltage/intensity levels (for example, `+1` misread as `+3`).
- Under standard binary weighting (`00, 01, 10, 11`), crossing the center threshold (`01 <-> 10`) flips **2 bits** for a single-symbol error, doubling raw BER.
- Under **Gray coding (`00, 01, 11, 10`)**, any adjacent level slip flips **strictly 1 bit per symbol**, cutting effective raw bit error magnification in half and allowing HOCS's hardware checker (`9/9` Advanced Photonic suite + `512` injected adjacent Gray-slip faults verified) to distinguish single-level SNR margin shrinkage from burst synchronization failures.

### Built-In `PRBS-31` Telemetry Without External BERT Equipment
Across all **8 clusters (`8 x 112G PAM4 = 896.0 Gbps`) in V3.0 TITAN**, on-chip `PRBS-31` engines run `16,384`-symbol clean sweeps alongside concurrent 4-channel fault injection (`0xFF` lock verified; `10_v30_titan_fulldie_postroute_signoff.txt`). During Rev-1 carrier bring-up and volume manufacturing screening, the host accesses these exact hardware SER/BER counters directly over PCIe without external multi-hundred-thousand-dollar optical sampling oscilloscopes.

---

**Chapter Navigation:** Previous: [Transformer Mapping & Tiling](TRANSFORMER_MAPPING_AND_TILING.md) &middot; Next: [Thermo-Optic Physics & 24/7 Reliability](THERMAL_PHYSICS_AND_RELIABILITY.md) &middot; [Index](../README.md)
