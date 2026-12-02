# LightForge Hardware Architecture

This document summarizes the **Project LightForge (V2.0 / V2.5 / V3.0 TITAN)** hardware architecture targeting the **AMD Xilinx Kria KV260 (`xck26-sfvc784-2LV-c`)** coupled with HOCS Integrated's **144 × 144 Dual-Rail VIPPO (Si₃N₄ + CuO)** photonic crossbar die.

---

## 1. 288-Bit Dual-Rail AXI4-Stream Bridge (`V2.0`)

- **Native Dual-Rail Framing:** Adapts 128-bit Zynq UltraScale+ PS8 HP0 AXI DMA streams into synchronous **288-bit Dual-Rail optical vectors** (`144-bit Bank A` + `144-bit Bank B`) at `250 MHz` (`72.0 Gbps` nominal, verified up to **`300 MHz` / `86.4 Gbps`**).
- **Zero-Loss Skid Buffer:** Absorbs arbitrary downstream `m_axis_tready` backpressure stalls without dropping or overwriting a single 288-bit beat.
- **Hardware Trash & Common-Mode EMI Shield:** Inspects optical RX lanes in hardware to reject Dead-Bus (`all-0`), Photodiode Saturation (`all-1`), and Common-Mode EMI spikes before DMA writeback.
- **1-Cycle Folded IEEE 802.3 CRC32:** Computes streaming 288-bit TX and RX checksums in a single clock cycle.
- **Dynamic 4-District Power Gating & Watchdog:** Independently gates the 4 × 36-channel laser districts (1,152 total SerDes lane enables) and recovers stuck DMA streams deterministically.

```mermaid
flowchart LR
    DMA["Zynq PS8 HP0<br/>128-bit AXI4-Stream"] --> ADAPT["Width Adapter<br/>128b to 288b Dual-Rail<br/>144b Bank A + 144b Bank B"]
    ADAPT --> SKID["Zero-Loss Skid Buffer<br/>Stall-Safe Backpressure"]
    SKID --> CRCTX["1-Cycle Folded<br/>IEEE 802.3 CRC32 TX"]
    CRCTX --> PG["4-District Power Gate<br/>1,152 SerDes Enables"]
    PG --> VIPPO["144x144 VIPPO<br/>Photonic Crossbar"]
    VIPPO --> TRASH["RX Trash & EMI Shield<br/>Dead-Bus / Saturation Reject"]
    TRASH --> CRCRX["1-Cycle CRC32 RX<br/>& Watchdog Recovery"]
    CRCRX --> WB["AXI DMA Writeback<br/>& Telemetry Counters"]
```

---

## 2. Aegis Physical Silicon Isolation (`Red / Fence / Black`)

Using AMD Isolation Design Flow (IDF) Pblock floorplanning on `xck26-sfvc784-2LV-c`:

- **RED Zone (`CLOCKREGION_X1Y3:X2Y3`):** Houses the HOCS Aegis 144-bit Enclave, `laser_quench_n` interlock, and CRC32 security fabric (`4,129` leaf cells, `CONTAIN_ROUTING=1`).
- **Physical Moat (`CLOCKREGION_X0Y2:X2Y2`):** Entire middle clock-region row enforced clear of non-clock logic (**`0` crossing logic cells verified post-route**).
- **BLACK Zone (`CLOCKREGION_X0Y0:X2Y1`):** Houses the public AXI DMA, width converters, and SmartConnect fabric (`23,474` leaf cells).

```mermaid
flowchart TB
    RED["RED ZONE — X1Y3:X2Y3<br/>HOCS Aegis 144-Bit Enclave + 4.0 ns Laser Quench + CRC32<br/>4,129 Leaf Cells | CONTAIN_ROUTING = 1"]
    MOAT["ISOLATION MOAT — X0Y2:X2Y2<br/>0 Crossing Logic Cells Verified Post-Route | WNS = +0.119 ns"]
    BLACK["BLACK ZONE — X0Y0:X2Y1<br/>Public Zynq AXI DMA + Width Converters + SmartConnect<br/>23,474 Leaf Cells"]
    RED ---|"Zero Logic Leakage"| MOAT
    MOAT ---|"Hard Pblock Fence"| BLACK
```

```mermaid
sequenceDiagram
    participant Host as Host / AXI Bus
    participant Aegis as HOCS Aegis Enclave (Red Zone)
    participant Laser as Optical Laser Bias Driver

    alt Authorized 144-Bit Challenge-Response
        Host->>Aegis: Submit 144-bit Challenge Token
        Aegis->>Laser: Enable Optical Bias & Gate
        Aegis-->>Host: Forward 288b Dual-Rail Frames
    else Forged Key or Bus Tamper (128/128 Blocked)
        Host->>Aegis: Invalid Key / Malformed Beat
        Aegis->>Laser: Assert laser_quench_n = 0 (1 cycle / 4.0 ns)
        Aegis-->>Host: Raise Hardware Tamper Interrupt & Counter
    end
```

---

## 3. Full-SoC V2.5 Unified Photonic Coprocessor Hub

Integrates three hardware coprocessors alongside the 288-bit bridge inside a single routed Zynq UltraScale+ bitstream:

1. **4-District Thermo-Optic Phase-Lock PID (`12 DSP48E2`):** Continuously drives 12-bit micro-heater DAC trims with anti-windup clamping to stabilize waveguide refractive-index drift (`dn/dT`) within **`±0.08°`**.
2. **Gemma 1152 Optical Matrix Tiler (`8 × 144` passes):** Accumulates partial optical dot-products (`20,736` MACs per tile pass), applies bit-shift scaling + nonlinear activation (Linear, ReLU, or Gemma Piecewise SiLU), and emits quantized `INT8` output rows.
3. **112G PAM4 Gray-Coded PRBS-31 Engine:** Generates `x^31 + x^28 + 1` streams mapped onto Gray-coded `{-3, -1, +1, +3}` PAM4 levels with hardware symbol/bit error counting.

```mermaid
flowchart LR
    subgraph PID_LOOP["Thermo-Optic Stabilization Loop"]
        direction TB
        WG["Waveguide Thermal Drift (dn/dT)"] --> PIDC["4-District PID (12 DSP48E2)<br/>Anti-Windup Clamp"]
        PIDC --> DAC["12-Bit Micro-Heater DAC Trim"]
        DAC --> LOCK["Phase Lock (<= 0.08 deg)"]
        LOCK --> WG
    end
    subgraph GEMM_PIPE["Gemma 1152 Optical GEMM Pipeline"]
        direction TB
        IN288["288b Dual-Rail Vectors"] --> ACC["8x144 Optical Dot-Product<br/>20,736 MACs / Tile Pass"]
        ACC --> ACT["Bit-Shift Scale + Activation<br/>Linear / ReLU / Gemma SiLU"]
        ACT --> INT8["Quantized INT8 Output"]
    end
    subgraph PAM4_LINK["112G PAM4 Integrity Engine"]
        direction TB
        PRBS["PRBS-31 Generator<br/>x^31 + x^28 + 1"] --> GRAY["Gray-Coded PAM4 Mapper<br/>Levels -3, -1, +1, +3"]
        GRAY --> BER["Real-Time Symbol & Bit<br/>Error Separator"]
    end
```

---

## 4. LightForge V3.0 TITAN (`8-Cluster Full-Die Supercomputer`)

Scales LightForge across **all 12 Clock Regions (`X0Y0..X2Y3`)** of the `xck26` silicon:

- **Compute Grid (`X0Y0..X1Y3`):** 8 systolic photonic compute clusters (`44 DSP48E2` + Gemma GEMM + 112G PAM4 per cluster = **`352 DSP48E2`** and **`896 Gbps`** aggregate SerDes).
- **Tensor Vault (`X2Y0:X2Y3`):** **`32 × URAM288` (`50.00%` of K26 UltraRAM)** + **`16 × BRAM36`** weight/activation vault paired with `16 × BRAM36` distributed across the `X1` compute column (**`32 BRAM36` total**).

```mermaid
flowchart LR
    subgraph COL_X2["Column X2: Tensor Vault & Control"]
        direction TB
        URAM["32x URAM288 (50% K26)"]
        BRAMV["16x BRAM36 Activation Vault"]
        MSTR["Master 288b Bridge + HOCS Aegis Enclave"]
    end
    subgraph COL_X1["Column X1: Clusters 1, 3, 5, 7"]
        C1357["4 Clusters | 176 DSP48E2<br/>16x Local BRAM36 | 4x 112G PAM4"]
    end
    subgraph COL_X0["Column X0: Clusters 0, 2, 4, 6"]
        C0246["4 Clusters | 176 DSP48E2<br/>PID + GEMM | 4x 112G PAM4"]
    end
    FABRIC["896 Gbps Aggregate Optical Fabric<br/>8 x 112G PAM4 | 32-District Phase Lock"]

    COL_X2 -->|"Weights & Control"| COL_X1
    COL_X2 -->|"Weights & Control"| COL_X0
    COL_X1 -->|"448 Gbps"| FABRIC
    COL_X0 -->|"448 Gbps"| FABRIC
```

---

## 5. Edge Telemetry & Observability Architecture

Real-time hardware counters (CRC32 integrity, trash/EMI shields, thermal PID locks, PRBS-31 BER, and Aegis quench events) stream deterministically from Zynq PS8 over standard host DMA and management interfaces into modular streaming telemetry and fleet observability backends.
