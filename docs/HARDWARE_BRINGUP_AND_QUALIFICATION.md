# Hardware Bring-Up, Carrier PCB Compliance & Qualification Protocol

This document summarizes physical board compliance on the fabricated **Rev 1 4-layer FR-4 PCIe carrier**, power-domain isolation principles, **AMD Kria KV260 `Bootgen v2026.1`** image deployment, and the staged hardware bring-up sequence transitioning from RTL/SDF sign-off into live optical bench characterization.

*(Note: Board schematics, Gerber/drill files, exact discrete component BOMs, and raw regulator rail schedules reside strictly under mutual NDA in `CodeTheEagle/HocsIntegrated`.)*

---

## 1. Rev 1 Carrier PCB Fabrication & Signal-Integrity Compliance

- **Form Factor & Construction:** Standard PCIe x4 add-in card profile manufactured on a **4-layer FR-4** stackup with horizontal electroless copper plating (`PTH`) and epoxy-filled via-in-pad structures supporting high-speed differential Fan-Out and thermal relief.
- **Fabrication Status:** **Bare unpopulated carrier PCB is already physically fabricated** and cleared for staged electrical inspection and power-first SMT assembly.
- **PCIe Gen2 Differential Compliance:** TX and RX host interface traces satisfy **PCI-SIG Gen2 `100 Ohm` (`87.5-112.5 Ohm`)** differential impedance tolerances matching the Kria K26 PS-GTR SerDes interface (`5.0 GT/s`).
- **IPC-2152 Via & Resonance Sign-Off:** High-current power and ground stitch vias pass **IPC-2152** steady-state ampacity limits (`< 20 C` temperature rise) and keep the first parasitic parallel-plate/via cavity resonance **`> 6.8 GHz`**, providing wide margin above both the `250 MHz` PL fabric clock and `2.5 GHz` PCIe Gen2 Nyquist.

---

## 2. Noise-Isolated Multi-Domain Power & Debug Architecture

To protect picosecond optical modulation fidelity and sensitive photodiode TIA front ends from high-frequency digital switching noise (`dI/dt`), Rev 1 partitions board power into physically separated return and supply domains:

```mermaid
flowchart LR
    EXT12["12 V PCIe / Bench Input"] --> D_DOM["Isolated Digital Power Domain<br/>Kria K26 Core, PS8, HP0 DMA & PL Clock Fabric"]
    EXT12 --> A_DOM["Isolated Low-Noise Analog / Optical Domain<br/>850 nm VCSEL Bias Driver & Photodiode TIA/ADC Rails"]
    D_DOM --> K26["AMD Kria K26 SoM (xck26)"]
    A_DOM --> OPTO["VIPPO Flip-Chip Photonic Socket"]
    K26 <-->|"Differential Signals + SPI + Hardware Quench"| OPTO
```

- **Dedicated Hardware Debug & Telemetry Plane:** Rev 1 exposes isolated JTAG, UART console, hardware reset, and SPI control headers for optical heater DAC and laser bias verification prior to mounting the Flip-Chip optical interposer.

---

## 3. Staged Power-First Bring-Up & Exit Gates

Bring-up intentionally separates **electrical safety**, **digital SoM boot**, **closed-loop DAC/ADC hardware handshake**, and **850 nm optical alignment** so no optical silicon is powered on an unverified carrier rail:

| Stage | Bring-Up Gate | Concrete Pass Criteria | Risk Retired |
| :---: | :--- | :--- | :--- |
| **Gate 1** | **Bare-Board Electrical Screening** | Continuity/short audit (`GND-to-rail > 10 kOhm`), isolated return verification across Digital vs Analog planes | Prevents short circuits prior to SMT population |
| **Gate 2** | **Power-First Staged SMT & Ripple Audit** | Populate power conversion stages first; verify DC accuracy and `< 1%` peak-to-peak switching ripple on oscilloscope | Protects Kria K26 SoM and VCSEL arrays from transients |
| **Gate 3** | **KV260 `Bootgen v2026.1` & SPI Loopback** | Load `.bit` / `.bit.bin` via `xmutil` / JTAG (`xck26`); confirm `PhotonX-OS` UART boot, Aegis key challenge, and SPI heater DAC waveforms | Proves physical FPGA-to-PCB control integrity |
| **Gate 4** | **850 nm VIPPO Optical Coupling & BER Bench** | Align Flip-Chip 850 nm VCSEL + Si3N4 optics; run `112G PAM4 PRBS-31` BER telemetry and 25->75 C heater lock check | Validates closed-loop electro-optical AI execution |

---

## 4. Standard Linux `xmutil` & `Bootgen` Artifact Bundle

Full-SoC V2.5 (`250 MHz`, `WNS +0.079 ns`) ships an immediately deployable AMD Kria KV260 firmware bundle:

- **`Bootgen v2026.1` Bitstream Conversion:** Standard Vivado `.bit` converted cleanly into byte-swapped FPGA Manager `.bit.bin`.
- **Platform Descriptions & Devicetree:** Exported `.xsa` hardware handoff, `.hwh`, compiled Device Tree Overlay (`.dtsi`), and `shell.json` (`kria-apps` / `xmutil` compatible) enabling non-invasive Linux user-space loading alongside UIO memory buffers.
- **3-Corner Air-Cooled Envelope:** Qualified in Vivado post-route power/thermal sweeps from `25 C / 250 LFM` (`2.902-2.958 W`, `Tj 31.9 C`), through `55 C / 500 LFM` rack conditions (`3.094 W`, `Tj 60.7 C`), to `75 C / 0 LFM` passive still air (`3.645 W`, `Tj 98.3 C` < `100 C` silicon trip).
