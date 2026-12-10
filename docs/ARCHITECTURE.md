# LightForge Hardware Architecture

This specification covers the **HOCS Integrated OXPU (Optical Crossbar Processing Unit)** and **Project LightForge (`V2.0` / `V2.5` / `V3.0 TITAN`)** Rev 1 platform: **AMD Kria K26 SoM / KV260 (`xck26-sfvc784-2LV-c`)** control plane (`PhotonX-OS` + `LSS-6D`), **144 x 144 850 nm VCSEL Dual-Rail VIPPO** (*Vertically Integrated Packaging Photonic Optics*) on 200 mm Si3N4 photonics, **HOCS Vexis** enclave, and the fabricated 4-layer FR-4 PCIe carrier board.

> Related documents: [Scaling & Economics Architecture](SCALABILITY.md) and [5-Tier Verification Methodology](VERIFICATION_METHODOLOGY.md).

---

## 1. Physical Hardware Stack: Photonic Die, Kria K26 SoM & 4-Layer PCIe Carrier

### 1.1 HOCS Photonic Flip-Chip Die (VIPPO)
- **VIPPO Vertical Packaging:** Co-packages 850 nm VCSEL arrays directly onto a 200 mm CMOS-compatible Si3N4 modulation plane (proprietary electro-optic stack under NDA) via Flip-Chip bonding, replacing long horizontal electrical package runs with vertical electro-optical coupling.
- **Optical Waveguide Latency:** Engineered for 850 nm operation with picosecond-class optical flight latency across phase-matched channels.
- **Die Partitioning:** Custom Flip-Chip Silicon Photonics GDSII layout on a 200 mm CMOS-compatible wafer reticle, partitioned into 4 independent laser power districts (36 channels per district, 144 channels total) forming a 144 x 144 Dual-Rail optical crossbar.
- **Electro-Optical I/O:** Dual-bank TX/RX SerDes, DAC, and ADC perimeter rings paired with our cycle-accurate HDL **VIPPO Optical Twin** (`80/80` Gate-Level SDF PASS).

```mermaid
flowchart TB
    L1["Layer 1: 850 nm VCSEL Optical Excitation & Coupling<br/>4 Power Districts x 36 Ch = 144 Channels | Bias & High-Freq Modulation"]
    L2["Layer 2: Programmable Photonic Waveguide Plane<br/>200 mm CMOS-Compatible Si3N4 + Proprietary EO Stack | 144x144 Dual-Rail Crossbar"]
    L3["Layer 3: Flip-Chip Electro-Optical I/O & Thermo-Optic Trim<br/>Dual-Bank TX/RX SerDes, DAC & ADC Rings | 14-Bit Mod-360 Trim (<= +-0.08 deg)"]
    L4["Layer 4: Noise-Isolated 4-Layer FR-4 Carrier PCB & Kria K26 SoM (xck26)<br/>Digital vs Low-Noise Analog Power Domains | 288b Dual-Rail Bridge & HOCS Vexis"]
    L1 -->|"Vertical Optical Coupling"| L2
    L2 -->|"Flip-Chip Electro-Optical Bonds"| L3
    L3 -->|"Differential Signals & Heater SPI"| L4
```

### 1.2 AMD Kria K26 SoM (`xck26-sfvc784-2LV-c`)
- **Compute & Control Fabric:** Zynq UltraScale+ MPSoC combining quad ARM Cortex-A53 (`PS8`), 128-bit HP0 AXI DMA, and 12 Programmable Logic clock regions (`X0Y0..X2Y3`: 117,120 LUTs, 234,240 FFs, 1,248 DSP48E2, 64 URAM288, 144 BRAM36).
- **Linux & Bare-Metal Deployment:** **Full-SoC V2.5** (`WNS +0.079 ns`) and **KV260 Base** (`WNS +0.170 ns` / 300 MHz overclock `+0.017 ns`) ship with `Bootgen v2026.1` artifacts (`.bit`, byte-swapped `.bit.bin`, `.xsa`, `.hwh`, Device Tree Overlay, `shell.json`) for Kria Ubuntu `xmutil` or Vivado JTAG bring-up.

### 1.3 Custom 4-Layer FR-4 PCIe x4 Carrier Board (Bare PCB Fabricated)
- **Fabrication Status:** Standard PCIe form-factor 4-layer FR-4 carrier PCB is fabricated as a bare unpopulated board with horizontal electroless copper PTH plating and epoxy-filled via-in-pad.
- **SI & Power Isolation:** Differential PCIe lanes meet **PCI-SIG Gen2 (87.5-112.5 Ohm)** impedance targets; power/thermal vias satisfy **IPC-2152** ampacity and `> 6.8 GHz` resonance margin. Dedicated Digital System rails are physically separated from Low-Noise Photonic Analog / Optical RX rails.

```mermaid
flowchart TB
    HOST_SYS["Host Server Backplane<br/>PCIe x4 Differential Lanes + 12 V Power"] -->|"PCIe Gen2 x4 & 12 V"| PCB

    subgraph PCB["HOCS Rev 1 4-Layer FR-4 Carrier (Bare PCB Fabricated)"]
        direction LR
        subgraph PWR["Noise-Isolated Multi-Domain Power Tree"]
            direction TB
            DIG["Digital System Domain<br/>Core & I/O Rails"]
            ANA["Low-Noise Photonic Analog Domain<br/>Laser & RX TIA/ADC Rails"]
        end
        subgraph CTRL["Laser, Heater DAC & Debug Interfaces"]
            direction TB
            LSPI["Laser Bias & Modulation<br/>SPI + High-Freq Mod + Enable"]
            HSPI["Thermo-Optic Heater Bus<br/>14-Bit Mod-360 DAC SPI"]
            DBG["Bring-Up & Console<br/>JTAG | UART | Reset & Telemetry"]
        end
    end

    DIG -->|"Clean Core & I/O Power"| K26
    DBG -->|"Config & Telemetry"| K26

    subgraph K26["AMD Kria K26 SoM (xck26-sfvc784-2LV-c | 250 MHz WNS +0.079 ns)"]
        direction TB
        PS8["Zynq PS8 Cortex-A53 + HP0 DMA<br/>& PCIe Gen2 x4 Host Endpoint"]
        PL["PL Fabric: 288b Dual-Rail Bridge<br/>HOCS Vexis Enclave | 14b PID | Gemma GEMM | 112G PAM4"]
        PS8 <-->|"AXI4-Stream 250-300 MHz"| PL
    end

    K26 -->|"288b Dual-Rail TX/RX + Optical Quench"| DIE
    HSPI -->|"14-Bit Mod-360 Phase Trim"| DIE
    LSPI -->|"4-District Gate"| DIE
    ANA -->|"Low-Noise TIA/ADC Bias"| DIE

    subgraph DIE["HOCS Flip-Chip Photonic Die (200 mm Si3N4 Wafer)"]
        direction TB
        SERDES["Dual-Bank Optical I/O Perimeter<br/>TX/RX SerDes | DAC & ADC Rings"]
        VIPPO_D["CMOS-Compatible Si3N4 VIPPO Matrix<br/>144x144 Dual-Rail | Picosecond Optical Flight"]
        SERDES <-->|"4 Laser Districts x 36 Ch"| VIPPO_D
    end
```

---

## 2. `PhotonX-OS` Microkernel (ARM64 + RV64IMAC) & `LSS-6D` Runtime

**`PhotonX-OS`** is HOCS Integrated's deterministic bare-metal control microkernel paired with the **`LSS-6D`** tensor runtime (`CodeTheEagle/HocsIntegrated`). It runs across ARM Cortex-A53 (Kria K26) and 64-bit RISC-V (`RV64IMAC`, `12/12 PASS` on QEMU `11.1.0`), scheduling 288-bit Dual-Rail DMA frames across six coupled physical dimensions:

| Dimension | Physical Domain | Architecture & Parameterization |
| :---: | :--- | :--- |
| **`D1`** | **Spatial Channels** | 144 physical waveguides partitioned across 4 Districts x 36 Channels |
| **`D2`** | **Differential Phase** | Dual-Rail Bank A & Bank B differential optical encoding (`0` to `2pi`) |
| **`D3`** | **Optical Wavelength** | 850 nm VCSEL multi-laser districts on 200 mm CMOS-compatible Si3N4 platform |
| **`D4`** | **Phase Indexing** | Precomputed `O(1)` lookup tables eliminating runtime transcendental overhead |
| **`D5`** | **Amplitude Precision** | Multi-format AI tensor quantizer (INT4, INT8, FP8) & 112G PAM4 signaling |
| **`D6`** | **Temporal Burst** | Aligned 288-bit Dual-Rail streaming DMA time slices (Bank A + Bank B) |

- **64B-Aligned Zero-Copy DMA Ring:** Circular Dual-Rail DMA queues with bounded timeout recovery prevent host CPU lockups when physical optical safety interlocks stall a transfer.
- **Dynamic 4-District Power Gating:** Evaluates per-district signal energy to gate idle 36-channel laser districts off (`50%` dynamic lane gating verified).

---

## 3. 288-Bit Dual-Rail Bridge & Full-SoC V2.5 Timing-Closed Hub

**Full-SoC V2.5** integrates all five hardware subsystems inside a single `xck26` bitstream with 250 MHz timing closure (`WNS +0.079 ns`, `WHS +0.010 ns`, `0 / 51,685` failing paths):

1. **288-Bit Dual-Rail AXI4-Stream Bridge:** Adapts 128-bit HP0 DMA streams into synchronous 288-bit Dual-Rail frames (72.0 Gbps at 250 MHz, 86.4 Gbps at 300 MHz) with Zero-Loss Skid Buffering, Single-Cycle IEEE 802.3 CRC32, and a Dead-Bus / Saturation / Common-Mode EMI Shield.
2. **4-District 14-Bit `Mod-360` Thermo-Optic PID (12 DSP48E2):** Pipelined multi-stage controller with automatic 360-deg optical flyback holding `<= +/- 0.08 deg` lock across 25 to 75 C (`> 2,590 deg` cumulative shift).
3. **Gemma 1152 Optical Matrix Tiler (8 x 144 passes):** Accumulates 20,736 MACs per beat (165,888 per row) and applies pipelined bit-shift scaling + nonlinear activation (Linear, ReLU, Piecewise SiLU -> INT8).
4. **112G PAM4 Gray-Coded PRBS-31 Engine:** Generates standard `PRBS-31` telemetry mapped to Gray-coded `-3, -1, +1, +3` PAM4 levels with hardware symbol/bit error separation.

### Closed-Loop 25 to 75 C Thermo-Optic Phase Stabilization (`Mod-360` Auto-Flyback)

```mermaid
flowchart LR
    DRIFT["Rack Thermal Drift (25 to 75 C)<br/>> 2,590 deg Waveguide Phase Shift"] --> SENSE["Optical Phase Feedback<br/>4-District Telemetry"]
    SENSE --> PID["14-Bit Mod-360 Hardware PID<br/>Pipelined at 250 MHz (12 DSP48E2)"]
    PID -->|"Auto 360-Deg Modulo Wrap"| DAC["14-Bit Heater DAC Trim<br/>Prevents Actuator Saturation"]
    DAC -->|"Continuous Lock <= +-0.08 deg"| DRIFT
```

```mermaid
flowchart LR
    subgraph GEMM_PIPE["Pipelined Gemma 1152 Optical GEMM"]
        direction TB
        IN288["288b Cross-District Stage"] --> ACC["8x144 Dot-Product<br/>20,736 MACs / Beat"]
        ACC --> ACT["Pipelined Scale + Activation<br/>Linear / ReLU / Piecewise SiLU"]
        ACT --> INT8["Quantized INT8 Output"]
    end
    subgraph PAM4_LINK["112G PAM4 Integrity Engine"]
        direction TB
        PRBS["PRBS-31 Telemetry Generator"] --> GRAY["Gray-Coded PAM4 Mapper<br/>Levels -3, -1, +1, +3"]
        GRAY --> BER["Real-Time Symbol vs Bit<br/>Error Separator"]
    end
```

---

## 4. HOCS Vexis & Ring -1 Hardware Security + Sparsity + Failover

1. **Hardware Challenge-Response Lock:** Holds AXI4-Stream handshake disabled and gates optical TX/RX lanes until authenticated (`128/128` forged keys blocked; tamper quench verified in Post-Route SDF Slow/Fast corners).
2. **Physical Silicon Isolation (`AMD IDF`):** Separates the Red Enclave (4,129-4,207 leaf cells, isolated routing enforced) from Black AXI DMA (23,474 leaf cells) across an empty silicon isolation moat (`0` crossing cells post-route, `WNS +0.119/+0.135 ns`; [Vexis Die View](../assets/vivado_xck26_vexis_moat_die.png)).
3. **4.0 ns Optical Laser Quench:** Any tamper pulls the hardware quench line low and zeroes all district laser gates in 1 clock cycle (4.0 ns at 250 MHz), overriding both `Zero-Skip` and failover remapping.
4. **Inline Bus Integrity Shield:** Single-cycle IEEE 802.3 CRC32 + Dead-Bus / Saturation / EMI Shield + bounded DMA watchdog recovery.
5. **Hardware Over-Temperature Shutdown:** Bitstream-embedded silicon trip verified below 100 C even at 75 C still air.
6. **`Ring -1` Hardware Silicon Supervisor & `HOCS-Boot` (`12/12 PASS`):** 4-stage `HOCS-Boot` seals the PMP/EL3 key vault before dropping to `Ring 0` (`PhotonX-OS v2.0`) and `Ring 3` (`LSS-6D`), trapping privilege faults (`mcause=2/5`) into the 4.0 ns quench ([`07`](../reports/07_ring_m1_supervisor_signoff.txt)).

### 4.1 `Zero-Skip` Dynamic Optical Sparsity & VCSEL Power Gating
Front-ends the pipelined Gemma 1152 GEMM tiler with a 1-cycle hardware magnitude classifier across all 4 districts (`255` LUTs / `263` FFs overhead = `0.22%` of `xck26`): closes at `250 MHz` (`WNS +0.329 ns`, `WHS +0.112 ns`, `0` DRC), reduces dynamic logic power by `42.9%-53.6%` (`0.056 W` -> `0.026 W`) and VCSEL duty by `50.0%-62.5%`, and passes `30/30` RTL + SDF Slow/Fast assertions with `0 LSB` error ([`08`](../reports/08_zero_skip_optical_sparsity_signoff.txt)).

### 4.2 Self-Healing Optical District Failover & Quarantine
Monitors continuous BER and thermal health across all 4 laser districts (`65` LUTs, `278` FFs, `0` DSP, `0.055%` of `xck26`, `250 MHz` `WNS +1.475 ns`, `WHS +0.114 ns`): quarantines any faulted district within `1` clock cycle (`4.0 ns`) and remaps workloads circularly onto surviving healthy districts with zero payload drop across single, dual (`50%` degraded), and triple (`25%` survival) faults (`4/4` catastrophic faults force `0000` dark fail-safe + `Ring -1` interrupt; `30/30` RTL + SDF Slow/Fast PASS, [`09`](../reports/09_self_healing_optical_failover_signoff.txt)).

---

## 5. LightForge V3.0 TITAN (8-Cluster Full-Die Architecture)

Scales across all 12 Clock Regions (`X0Y0..X2Y3`) of `xck26`: **8 systolic photonic compute clusters** (`352 DSP48E2`, `8 x 112G PAM4 = 896 Gbps` optical capacity, `32`-district simultaneous phase lock) backed by a `32 x URAM288` (`50.00%` of K26) + `32 x BRAM36` on-die tensor vault. In **Vivado 2026.1 Post-Route P&R**, V3.0 TITAN routes cleanly with `22,494` LUTs (`19.21%`, `80.79%` LUTs free), `25,133` FFs (`10.73%`), `0` DRC errors, `WHS +0.055 ns` (`0` hold errors), `143.37 MHz` achieved PL Fmax (`WNS -0.308 ns` vs `150.0 MHz`, `513.8 Gbps` achieved PL throughput), `8/8` XSim stress PASS, and `0.849 W` (25 C) / `1.239 W` (75 C) thermal dissipation ([`10`](../reports/10_v30_titan_fulldie_postroute_signoff.txt)). A 1-stage broadcast pipeline slice in Rev-2 restores `250 MHz` full-die closure.
