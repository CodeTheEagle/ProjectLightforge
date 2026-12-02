# LightForge Hardware Architecture

This document summarizes the **HOCS Integrated OXPU (Optical Crossbar Processing Unit)** and **Project LightForge (`V2.0` / `V2.5` / `V3.0 TITAN`)** first physical prototype — uniting the **AMD Kria K26 SoM / KV260 (`xck26-sfvc784-2LV-c`)** electronic control plane (`PhotonX-OS` + LSS-6D), HOCS Integrated's patent-pending **`144 × 144` `850 nm` VCSEL Dual-Rail VIPPO (*Vertically Integrated Packaging Photonic Optics*)** (Si<sub>3</sub>N<sub>4</sub> + CuO) optical crossbar die, **HOCS Aegis** enclave, and **custom 4-layer PCIe x4 carrier board**.

---

## 1. Physical Hardware Stack: Photonic Die, Kria K26 SOM & 4-Layer PCIe Carrier

### 1.1 HOCS Photonic Flip-Chip Die (`HOCS_LIGHTFORGE_V2_SIPH` — VIPPO)
- **VIPPO Vertical Packaging Concept (*Vertically Integrated Packaging Photonic Optics*):** Vertically co-packages patent-pending **`850 nm` VCSEL arrays** directly onto the **`450 nm` Si<sub>3</sub>N<sub>4</sub> + `50 nm` ALD CuO** programmable modulation waveguide plane via Flip-Chip bonding (`ALIGN_MARK_XBOX` optical fiducials), replacing lossy horizontal electrical package traces with short vertical electro-optical links.
- **Optical Material & Group Velocity:** Silicon Nitride (**Si<sub>3</sub>N<sub>4</sub>**, `450 nm` core width) + **`50 nm` ALD CuO** waveguides engineered for **`850 nm`** optical operation (<i>n</i><sub>g</sub> = 2.05, <i>v</i><sub>g</sub> = 146.3 µm/ps, **≈ `34.2 ps`** flight time across a `5 mm` spiral path; ≈ `204.84 ps` full spiral reference).
- **Physical Die Footprint:** **`9.93 mm × 18.87 mm`** (`9,929.9 µm × 18,867.0 µm`) Flip-Chip layout (`156` GDSII hierarchy cells, `14.7493 µm` lane pitch).
- **Dual-Rail Crossbar Matrix:** **`144 × 144 × 2 = 41,472`** optical multiplier cells (`20,736` per bank across Bank A and Bank B), partitioned into **`4` independent laser power districts** (`36` channels per district, `144` channels total).
- **Fibonacci Permutation & Electro-Optical I/O:** `144` **Golden-Angle (`137.508°`) Fibonacci spiral** waveguides (coprime stride-89 modular permutation across all `144` waveguides) paired with dual-bank TX/RX SerDes, DAC, and ADC rings totaling **`1,152` SerDes lanes** (`8` lanes/channel, `288` lanes/district) and verified end-to-end against our cycle-accurate HDL **VIPPO Optical Twin** (`22/22`, `9/9`, and `18/18` XSim `PASS`).

```mermaid
flowchart TB
    L1["Layer 1: 850 nm VCSEL Optical Excitation & Coupling<br/>4 Power Districts x 36 Ch = 144 Channels | LASER_EN1..3 & HFM"]
    L2["Layer 2: Programmable Photonic Waveguide Plane (HOCS_LIGHTFORGE_V2_SIPH)<br/>450 nm Si₃N₄ + 50 nm ALD CuO | 41,472 Dual-Rail Cells | 144 Fibonacci Spirals (≈ 34.2 ps)"]
    L3["Layer 3: Flip-Chip Electro-Optical I/O & Thermo-Optic Trim (9.93 x 18.87 mm)<br/>1,152 SerDes Lanes (TX/RX) | DAC/ADC Rings | 12-Bit Heater Trim (≤ 0.08°)"]
    L4["Layer 4: Noise-Isolated 4-Layer Carrier PCB & Kria K26 SoM (xck26)<br/>Digital (SYS) vs Low-Noise Analog (ANA/RX_ANA) Rails | 288b Dual-Rail Bridge & HOCS Aegis"]
    L1 -->|"Vertical Optical Coupling"| L2
    L2 -->|"Flip-Chip Electro-Optical Bonds"| L3
    L3 -->|"Differential Signals & Heater SPI"| L4
```

### 1.2 AMD Kria K26 SOM (`xck26-sfvc784-2LV-c`)
- **Compute & Control Fabric:** Zynq UltraScale+ MPSoC integrating quad-core ARM Cortex-A53 (`PS8`) with `128-bit` HP0 AXI DMA and **`12` Programmable Logic clock regions (`X0Y0..X2Y3`)** (`117,120` LUTs, `234,240` FFs, `1,248` DSP48E2, `64` URAM288, `144` BRAM36).
- **Dual Carrier Compatibility:** Validated both on the **AMD Kria KV260** starter carrier (`250 MHz` turnkey and `300 MHz / 86.4 Gbps` overclock sign-off) and mounted onto the **HOCS Custom 4-Layer PCIe Carrier** via dedicated `VCC_SOM`, `PS_POR_L`, JTAG, UART, and `HOCS_IO` interfaces.

### 1.3 Custom 4-Layer PCIe x4 Carrier Board
- **Mechanical & Manufacturing Envelope:** Full-height **`200.63 mm × 111.00 mm`** 4-layer PCB (`TopLayer`, `InnerLayer1`, `InnerLayer2`, `BottomLayer`, PTH/NPTH/Via stack) spanning **`231` components** and **`2,047` flying-probe test pins**.
- **Host Interface:** **PCIe x4** high-speed differential lanes (`PCIE_TX[0..3]_P/N`, `PCIE_RX[0..3]_P/N`) with `12V_IN` server backplane power input.
- **Noise-Isolated Multi-Domain Power Tree:** Dedicated `VCC_SOM` and `0V85_CORE` supplies alongside physically separated **Digital Rails** (`3V3_SYS`, `1V8_SYS`, `1V2_SYS`) and **Low-Noise Photonic Analog / RX Rails** (`3V3_ANA`, `1V8_ANA`, `3V3_RX_ANA`, `1V8_RX_ANA`) to isolate sensitive photodiode TIA/ADC receivers from high-frequency digital switching noise.
- **Photonic & Debug Buses:** Dedicated Laser SPI + high-frequency modulation & enables (`LASER_SCLK`, `LASER_SDIO`, `LASER_SEN`, `LASER_HFM`, `LASER_EN1..3`), Thermo-Optic Heater DAC SPI (`DAC_SCLK`, `DAC_DIN`, `DAC_SYNC`), `JTAG` (`TCK/TDI/TDO/TMS`), `UART` (`TX/RX`), and `PS_POR_L`.

```mermaid
flowchart TB
    HOST_SYS["Host Server Backplane<br/>PCIe x4 Lanes + 12V_IN Power"] -->|PCIE_TX/RX 0..3 & 12V_IN| PCB

    subgraph PCB["HOCS Custom 4-Layer PCIe Carrier (200.6 x 111.0 mm | 231 Parts | 2,047 Pins)"]
        direction LR
        subgraph PWR["Noise-Isolated Multi-Domain Power Tree"]
            direction TB
            DIG["Digital System Rails<br/>VCC_SOM | 0V85_CORE | 3V3_SYS | 1V8_SYS | 1V2_SYS"]
            ANA["Low-Noise Photonic Analog Rails<br/>3V3_ANA | 1V8_ANA | 3V3_RX_ANA | 1V8_RX_ANA"]
        end
        subgraph CTRL["Laser, Heater DAC & Debug Interfaces"]
            direction TB
            LSPI["Laser Bias & Modulation<br/>LASER_SCLK/SDIO/SEN/HFM + EN1..3"]
            HSPI["Thermo-Optic Heater Bus<br/>DAC_SCLK | DAC_DIN | DAC_SYNC"]
            DBG["Bring-Up & Console<br/>JTAG | UART | PS_POR_L | HOCS_IO"]
        end
    end

    DIG -->|Clean Core & I/O Power| K26
    DBG -->|Config & Telemetry| K26

    subgraph K26["AMD Kria K26 SOM (xck26-sfvc784-2LV-c | 12 Clock Regions)"]
        direction TB
        PS8["Zynq PS8 Cortex-A53 + HP0 DMA<br/>& PCIe x4 Endpoint"]
        PL["PL Fabric: 288b Dual-Rail Bridge<br/>HOCS Aegis Enclave | V2.5 PID/GEMM/PAM4"]
        PS8 <-->|AXI4-Stream 250-300 MHz| PL
    end

    K26 -->|288b Dual-Rail TX/RX + laser_quench_n| DIE
    HSPI -->|12-Bit Phase-Lock Trim| DIE
    LSPI -->|4-District Gate| DIE
    ANA -->|Low-Noise TIA/ADC Bias| DIE

    subgraph DIE["HOCS Flip-Chip Photonic Die (9.93 x 18.87 mm | 156 GDS Cells)"]
        direction TB
        SERDES["Dual-Bank Optical I/O Perimeter<br/>1,152 SerDes Lanes | TX/RX DAC & ADC"]
        VIPPO_D["Si₃N₄ + 50 nm CuO VIPPO Matrix<br/>41,472 Cells | 144 Fibonacci Spirals | ≈ 34.2 ps Flight"]
        SERDES <-->|4 Laser Districts x 36 Ch| VIPPO_D
    end
```

---

## 2. PhotonX-OS Bare-Metal Microkernel &amp; LSS-6D 6-Dimensional Tensor Runtime

Project LightForge integrates **`PhotonX-OS`** — our bare-metal microkernel OS for deterministic hardware scheduling and real-time laser safety interlocks — paired with the **HOCS LSS-6D** C++ / Python enterprise tensor runtime (private source in `CodeTheEagle/HocsIntegrated`) to map host AI workloads directly onto physical `36-byte` (`288-bit`) Dual-Rail DMA frames across six coupled physical dimensions:

| Dimension | Physical Domain | Architecture & Parameterization |
| :---: | :--- | :--- |
| **`D1`** | **Spatial Channels** | `144` physical waveguides partitioned across `4` Districts × `36` Channels |
| **`D2`** | **Differential Phase** | Dual-Rail Bank A &amp; Bank B differential optical encoding (0 to 2π) |
| **`D3`** | **Optical Wavelength** | `850 nm` VCSEL multi-laser districts (`450 nm` Si<sub>3</sub>N<sub>4</sub> core + `50 nm` ALD CuO, <i>n</i><sub>g</sub> = 2.05, <i>v</i><sub>g</sub> ≈ `146.2 µm/ps`) |
| **`D4`** | **Fibonacci Spiral** | Golden-Angle (`137.508°`) phase indexing precomputed into `O(1)` trigonometric lookup tables (zero runtime `sin`/`cos` overhead) |
| **`D5`** | **Amplitude Precision** | Multi-format AI tensor quantizer (`INT4`, `INT8`, `FP8`) &amp; `112G PAM4` signaling |
| **`D6`** | **Temporal Burst** | Aligned `36-byte` (`288-bit`) streaming DMA time slices (`18B` Bank A + `18B` Bank B) |

- **Lock-Free Zero-Copy DMA Ring Buffer:** `64-byte` cache-line aligned circular queues (`128`–`256` packet depth) using lock-free atomic acquire/release handoff between host AI threads, `PhotonX-OS` deterministic schedulers, and Zynq HP0 DMA engines.
- **Dynamic 4-District Optical Power Gating:** Evaluates per-district signal energy continuously to gate idle `36`-channel laser districts off (`chip_laser_gate`), reducing active optical power draw dynamically.
- **Differential Trash Harmonic Purge & Common-Mode Noise Cancellation:** Purges dead/saturated frames and common-mode EMI artifacts across Bank A / Bank B before committing outputs.

```mermaid
flowchart LR
    AI["AI Tensor Workload<br/>INT4 / INT8 / FP8"] --> LSS["PhotonX-OS + LSS-6D<br/>Deterministic Scheduler & O(1) LUTs"]
    LSS --> RING["Lock-Free Zero-Copy DMA Ring<br/>64B Cache-Line Aligned"]
    RING --> AEGIS_G["HOCS Aegis Auth &<br/>4-District Power Gate"]
    AEGIS_G --> BR288["288-Bit Dual-Rail Bridge<br/>36B Frames | 1-Cycle CRC32"]
    BR288 --> OPT41["850 nm 41,472-Cell Crossbar<br/>Si₃N₄ + CuO VIPPO"]
    OPT41 --> PURGE["Trash / EMI Purge &<br/>Closed-Loop Calibration Telemetry"]
```

---

## 3. 288-Bit Dual-Rail AXI4-Stream Bridge (`V2.0`)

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

## 4. HOCS Aegis — 5-Layer Hardware & Optical Security Architecture

Project LightForge enforces physical, cryptographic, bus-level, and thermal security directly in silicon across five coupled defense layers:

1. **144-Bit Challenge-Response Hardware Lock:** Holds `s_axis_tready = 0` and disables all `1,152` SerDes enables until authenticated (`128 / 128` forged brute-force keys blocked in XSim Mega Stress); unauthenticated runtime transforms apply deterministic phase scrambling.
2. **Physical Silicon Isolation (`AMD IDF`):** Places the Red Enclave (`CLOCKREGION_X1Y3:X2Y3`, `4,129` leaf cells, `CONTAIN_ROUTING=1`) and Black AXI DMA / SmartConnect fabric (`CLOCKREGION_X0Y0:X2Y1`, `23,474` leaf cells) across an empty `Y2` isolation moat (`CLOCKREGION_X0Y2:X2Y2`, **`0` crossing logic cells verified post-route**, `WNS = +0.119 ns`).
3. **`4.0 ns` Optical Laser Quench Interlock:** Any tamper or integrity violation pulls `laser_quench_n = 0` and zeroes `chip_laser_gate = 4'b0000` in **1 clock cycle (`4.0 ns` @ `250 MHz`)**, including global 1-cycle quench across all 8 TITAN clusters.
4. **Inline Bus & Optical Signal Integrity:** Combines 1-cycle folded IEEE 802.3 CRC32 (TX/RX), hardware Dead-Bus / Photodiode Saturation / Common-Mode EMI Trash Shielding, and deterministic DMA watchdog recovery.
5. **Hardware Over-Temperature Cutoff:** Embeds `BITSTREAM.CONFIG.OVERTEMPSHUTDOWN ENABLE` directly in generated FPGA bitstreams (`97.8°C` verified max junction at `75°C` passive air, maintaining `2.2°C` headroom below `100°C` shutdown).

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

## 5. Full-SoC V2.5 Unified Photonic Coprocessor Hub

Integrates three hardware coprocessors alongside the 288-bit bridge inside a single routed Zynq UltraScale+ bitstream:

1. **4-District Thermo-Optic Phase-Lock PID (`12 DSP48E2`):** Continuously drives 12-bit micro-heater DAC trims with anti-windup clamping to stabilize waveguide refractive-index drift (*dn/dT*) within **`±0.08°`**.
2. **Gemma 1152 Optical Matrix Tiler (`8 × 144` passes):** Accumulates partial optical dot-products (`20,736` MACs per tile pass), applies bit-shift scaling + nonlinear activation (Linear, ReLU, or Gemma Piecewise SiLU), and emits quantized `INT8` output rows.
3. **112G PAM4 Gray-Coded PRBS-31 Engine:** Generates *x*<sup>31</sup> + *x*<sup>28</sup> + 1 streams mapped onto Gray-coded `−3, −1, +1, +3` PAM4 levels with hardware symbol/bit error counting.

```mermaid
flowchart LR
    subgraph PID_LOOP["Thermo-Optic Stabilization Loop"]
        direction TB
        WG["Waveguide Thermal Drift (dn/dT)"] --> PIDC["4-District PID (12 DSP48E2)<br/>Anti-Windup Clamp"]
        PIDC --> DAC["12-Bit Micro-Heater DAC Trim"]
        DAC --> LOCK["Phase Lock (≤ 0.08°)"]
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
        PRBS["PRBS-31 Generator<br/>x³¹ + x²⁸ + 1"] --> GRAY["Gray-Coded PAM4 Mapper<br/>Levels −3, −1, +1, +3"]
        GRAY --> BER["Real-Time Symbol & Bit<br/>Error Separator"]
    end
```

---

## 6. LightForge V3.0 TITAN (`8-Cluster Full-Die Supercomputer`)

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

## 7. Benchtop Telemetry & Closed-Loop Calibration Architecture

Hybrid optical hardware requires continuous closed-loop calibration to monitor thermal drift, optical alignment, and laser safety states in real time. Hardware counters (CRC32 integrity, trash/EMI shields, thermal PID locks, PRBS-31 BER, and HOCS Aegis quench events) stream deterministically from Zynq PS8 / `PhotonX-OS` over standard host DMA interfaces — starting with lightweight single-node KV260 benchtop validation streams and scaling toward high-frequency multi-channel calibration datasets, hardware-versus-simulation benchmarking, and structured device/bitstream versioning.
