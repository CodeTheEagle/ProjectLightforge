# Security & IP Protection Policy

## 1. HOCS Aegis — 5-Layer Hardware & Optical Security Architecture

**Project LightForge** enforces physical, cryptographic, bus-level, and thermal security directly inside silicon through the **HOCS Aegis** security subsystem rather than relying solely on host software controls:

| Defense Layer | Mechanism | Verified Quantitative Evidence |
| :--- | :--- | :--- |
| **1. 144-Bit Challenge-Response Lock** | Holds `s_axis_tready = 0` and disables all `1,152` SerDes lane enables until hardware authentication succeeds; unauthenticated runtime transforms apply deterministic phase scrambling | **`128 / 128`** forged brute-force keys blocked in 8-phase XSim stress suite |
| **2. Physical Silicon Isolation (`AMD IDF`)** | Dedicated Pblock floorplan partitioning separating the Red Enclave (`X1Y3:X2Y3`, `CONTAIN_ROUTING=1`) from untrusted AXI DMA logic (`X0Y0:X2Y1`) across an empty `Y2` row | Red `4,129` cells \| `Y2` Fence **`0` crossing cells** \| Black `23,474` cells \| `WNS +0.119 ns` |
| **3. `4.0 ns` Optical Laser Quench Interlock** | Runtime key tamper, lockout, or integrity fault pulls `laser_quench_n = 0` and zeroes `chip_laser_gate = 4'b0000` in one clock cycle | **`1` clock cycle (`4.0 ns` @ `250 MHz`)** quench; global 1-cycle quench across 8 TITAN clusters |
| **4. Inline Bus & Signal Integrity Shield** | 1-cycle folded IEEE 802.3 CRC32 (TX &amp; RX), Dead-Bus (`all-0`), Photodiode Saturation (`all-1`), and Common-Mode EMI Trash Shield + DMA watchdog | **`2,048 / 2,048`** LFSR-stalled beats preserved with zero loss; deterministic fault purge |
| **5. Hardware Over-Temperature Cutoff** | Embedded silicon thermal trip policy (`BITSTREAM.CONFIG.OVERTEMPSHUTDOWN ENABLE`) paired with 3-corner thermal characterization | Verified below `100 °C` shutdown ceiling even at `75 °C` passive air (<i>T</i><sub>j</sub> = 97.8 °C, `2.2 °C` headroom) |

### 4.0 ns Optical Laser Quench & Authentication Flow

```mermaid
sequenceDiagram
    participant Host as Host / AXI Bus
    participant Aegis as HOCS Aegis Enclave (Red Zone)
    participant Laser as Optical Laser Bias Driver

    alt Authorized 144-Bit Challenge-Response
        Host->>Aegis: Submit 144-bit Challenge Token
        Aegis->>Laser: Enable Optical Bias & 4-District Gate
        Aegis-->>Host: Unlock 288b Dual-Rail & 1,152 SerDes
    else Forged Key or Bus Tamper (128/128 Blocked)
        Host->>Aegis: Invalid Key / Malformed Beat
        Aegis->>Laser: Assert laser_quench_n = 0 (1 cycle / 4.0 ns)
        Aegis-->>Host: Raise Tamper Interrupt & Fault Counter
    end
```

---

## 2. Proprietary Source Access Policy

This public repository contains **verified documentation and sanitized benchmark reports only**. Core RTL (`.v`), physical constraints (`.xdc`), Flip-Chip GDSII layouts (`FlipChip_Design.gds`), 4-layer PCB Gerber files, and C++/Python microkernel implementations remain private under **HOCS Integrated** copyright (`CodeTheEagle/HocsIntegrated`).

Competition judges, technical auditors, or strategic partners requiring code-level due diligence may request temporary **read-only repository access**.

---

## 3. Reporting Security Issues

If you identify a discrepancy in our published benchmark reports or require a security review under NDA, please contact **HOCS Integrated** directly through your official competition/partner channel rather than opening a public issue containing sensitive disclosures.
