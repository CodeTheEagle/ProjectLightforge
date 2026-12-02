<div align="center">

<img src="assets/hocs-integrated-logo.jpg" alt="HOCS Integrated" width="220" />

### HOCS Integrated — *Beyond Silicon*

**Heterogeneous Optical Compute & Switching** · Interconnect-first silicon-photonics architecture for post-Moore AI & datacenter fabrics

<br />

<img src="assets/lightforge-logo.png" alt="Project LightForge" width="380" />

# Project LightForge

**Hardware-Verified 288-Bit Dual-Rail Photonic Fabric, IDF-Isolated Crypto Enclave & Heterogeneous Optical Compute SoC**

[![Release](https://img.shields.io/badge/Release-v2.6.1-0F172A?style=flat-square&labelColor=0F172A&color=FF6A00)](https://github.com/CodeTheEagle/ProjectLightforge/releases)
[![Signoff](https://img.shields.io/badge/Zynq_US+-WNS_%2B0.170_ns-0F172A?style=flat-square&labelColor=0F172A&color=1E293B)](reports/01_kv260_signoff_report.txt)
[![Overclock](https://img.shields.io/badge/Fabric-301.6_MHz_%7C_86.4_Gbps-0F172A?style=flat-square&labelColor=0F172A&color=FF6A00)](reports/02_fmax_overclock_scorecard.txt)
[![Security](https://img.shields.io/badge/Aegis_IDF-0_Fence_Crossings-0F172A?style=flat-square&labelColor=0F172A&color=1E293B)](reports/03_aegis_isolation_scorecard.txt)
[![V3.0 TITAN](https://img.shields.io/badge/TITAN_V3.0-896_Gbps_OOC-0F172A?style=flat-square&labelColor=0F172A&color=FF6A00)](docs/BENCHMARKS.md)
[![License](https://img.shields.io/badge/License-Apache_2.0-0F172A?style=flat-square&labelColor=0F172A&color=1E293B)](LICENSE)

[HOCS Vision](#1-hocs-integrated-vision--beyond-silicon) · [Investor Brief](docs/INVESTOR_BRIEF.md) · [Architecture](docs/ARCHITECTURE.md) · [Benchmarks](docs/BENCHMARKS.md) · [Roadmap](docs/ROADMAP.md) · [Security](SECURITY.md)

</div>

---

> **IP Disclosure Policy:** This repository is the public architectural showcase, signed Vivado/XSim benchmark archive, and documentation portal for **Project LightForge** under **HOCS Integrated**. Proprietary Verilog/SystemVerilog RTL, physical GDSII/DEF layouts, Vivado XDC floorplan constraints, and PCB fabrication files reside strictly in private internal repositories (`HocsIntegrated`).

---

## 1. HOCS Integrated Vision — *Beyond Silicon*

Modern hyperscale compute clusters are no longer limited by raw ALU FLOPs — they are throttled by **copper interconnect energy, pin-density saturation, and memory-wall latency**. Moving a bit millimeters across electrical packages consumes orders of magnitude more energy than performing the arithmetic itself.

**HOCS Integrated** builds *Heterogeneous Optical Compute & Switching* fabrics designed from first principles to collapse the boundary between optical transport, linear-algebra acceleration, and hardware-enforced security:

| Architectural Pillar | Conventional Electrical Stack | HOCS Integrated Approach | Verified Result |
| :--- | :--- | :--- | :--- |
| **Interconnect Physics** | Copper SerDes bottlenecked by skin-effect loss & thermal walls | **288-bit Dual-Rail Photonic Fabric** coupled directly to co-packaged WDM optical lanes | **86.4 Gbps** closed timing @ `301.6 MHz` (`0` failing endpoints) |
| **Compute-in-Transport** | Separate host DMA, switch ASIC, and tensor accelerator hops | **Optical GEMM + VIPPO Photonic Twin** operating directly on streamed Dual-Rail frames | **134,161,920 MACs** (`808` rows) verified in stress simulation |
| **Zero-Trust Physical Boundary** | Logical/software isolation vulnerable to routing crosstalk & side channels | **Aegis Isolation Design Flow (IDF)** physical floorplan enclave with dedicated fence moat | **0 crossing logic cells** across `Y2` fence (`+0.119 ns` WNS) |
| **Silicon-to-Tapeout Rigor** | Unverified theoretical throughput claims | Post-route Xilinx Zynq UltraScale+ (`xczu5ev`) signoff & 3-corner thermal analysis | **2.888 W** nominal (`31.7 C`), `2.2 C` headroom at `75 C / 0 LFM` |

---

## 2. Executive & Investor Track

For venture partners, strategic semiconductor allies, and datacenter OEMs evaluating technical de-risking, market timing, and capital efficiency. See the full [Investor Brief](docs/INVESTOR_BRIEF.md) and [Roadmap](docs/ROADMAP.md).

### Key Technical De-Risking Milestones

- **Closed Silicon Timing (Zero Failing Endpoints):** Production DMA-to-Photonic Bridge closed post-route at **250 MHz (`WNS +0.170 ns`, `TNS 0.000 ns`, `0 / 45,678` endpoints)** and overclocked core fabric closed at **301.6 MHz (`86.4 Gbps`, `0 / 3,390` failing endpoints)**.
- **Physical Crypto Enclave Verified at Place & Route:** Aegis Security Enclave enforces physical `CONTAIN_ROUTING=1` containment on Zynq UltraScale+ fabric (**4,129** Red Zone cells, **23,474** Black Zone cells, **0** fence-crossing cells across `X0Y2:X2Y2`).
- **Extreme Thermal Envelope Stability:** 3-corner Vivado thermal characterization remains below the `100 C` thermal limit even under severe stress (**75 C ambient, 0 LFM still-air, 35% toggle**: `3.562 W` total power, `Tj = 97.8 C`, zero congestion windows above Level 5).
- **Clear Scaling Path from Edge SoC to Co-Packaged Silicon:** Proven progression from **V2.5 Full SoC** (`2.958 W`, closed PID thermal loop + optical GEMM + PAM4 equalizer) to **V3.0 TITAN** out-of-context synthesis (**352 DSP48E2**, **32 URAM288**, **896 Gbps** aggregate fabric bandwidth).

---

## 3. System Architecture (Hardware & Photonics Track)

Project LightForge bridges hardened ARM/AXI DMA infrastructure (`Zynq PS8`) into deterministic, wide-bus optical compute and switching primitives on Xilinx Zynq UltraScale+ (`xczu5ev-sfvc784-1-i`). Full subsystem details are documented in [ARCHITECTURE.md](docs/ARCHITECTURE.md).

```mermaid
flowchart LR
    PS["Zynq UltraScale+ PS8<br/>AXI DMA Master"] -->|AXI4-Stream 250 MHz| BR["288-Bit Dual-Rail Bridge<br/>WNS +0.170 ns | 72.0 Gbps"]
    AE["Aegis Crypto Enclave<br/>Red Zone X1Y3:X2Y3<br/>CONTAIN_ROUTING=1"] -->|Moat-Validated Keys<br/>128/128 Forged Blocked| BR
    BR -->|72.0 - 86.4 Gbps| SOC["Full-SoC V2.5 Photonic Hub<br/>VIPPO 144x144 Twin | PID Laser Loop<br/>Optical GEMM | PAM4 DFE"]
    SOC -->|WDM Co-Packaged Lanes<br/>PRBS-31 Clean Lock| OPT["Optical Fabric Output<br/>896 Gbps TITAN Scale"]
    SOC -->|Loopback / Status| PS
```

### Physical Aegis Isolation Design Flow (IDF)

Security keys and cryptographic authentication logic are physically quarantined from untrusted datapath routing on the silicon die rather than relying purely on logical access checks:

```mermaid
flowchart TB
    RED["RED ZONE (X1Y3:X2Y3)<br/>4,129 Leaf Cells | CONTAIN_ROUTING=1<br/>Key Storage & Cryptographic Core"]
    MOAT["ISOLATION FENCE MOAT (X0Y2:X2Y2)<br/>0 Crossing Logic Cells | Verified IDF Boundary<br/>Post-Route WNS +0.119 ns | WHS +0.010 ns"]
    BLK["BLACK ZONE (X0Y0:X2Y1)<br/>23,474 Leaf Cells<br/>AXI DMA, Photonic Datapath & Telemetry"]
    RED <-->|Authorized Boundary Crossing Only| MOAT
    MOAT <--> BLK
```

---

## 4. V3.0 TITAN Scale & Resource Envelope

Out-of-context (OOC) Vivado synthesis scales the V2.5 photonic compute core into a multi-bank **V3.0 TITAN** tensor-photonic architecture targeting **896 Gbps** aggregate fabric throughput while leaving ample headroom on `xczu5ev`:

| Resource / Metric | V2.5 Full SoC (Post-Route) | V3.0 TITAN (Vivado OOC Synth) | `xczu5ev` Utilization (V3.0) |
| :--- | :--- | :--- | :--- |
| **CLB LUTs** | `12,129` | `21,359` | `18.24%` |
| **Flip-Flops (Registers)** | `17,126` | `23,043` | `9.84%` |
| **DSP48E2 Slices** | `12` | `352` | `28.21%` |
| **UltraRAM (URAM288)** | — | `32` | `50.00%` |
| **Block RAM (BRAM36)** | `5` | `32` | `22.22%` |
| **Aggregate Fabric BW** | `72.0 - 86.4 Gbps` | `896 Gbps` | `8 / 8` XSim PASS (`11,786 ns`) |

---

## 5. Silicon Verification & Thermal Datasheet

All metrics below are directly reproducible from the signed Vivado implementation and XSim logs archived in [`reports/`](reports/).

### Timing Closure & Overclock Headroom

| Benchmark Profile | Target Clock | Measured Fmax | Setup Slack (WNS) | Hold Slack (WHS) | Bandwidth / Status | Report |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **KV260 AXI Bridge Signoff** | `250.0 MHz` | `261.1 MHz` | `+0.170 ns` (`0 / 45,678` fail) | `+0.010 ns` | `2.888 W` @ `31.7 C` **PASS** | [01_kv260_signoff_report.txt](reports/01_kv260_signoff_report.txt) |
| **Fabric Nominal Sweep** | `250.0 MHz` | `277.6 MHz` | `+0.398 ns` | `+0.058 ns` | `72.0 Gbps` **PASS** | [02_fmax_overclock_scorecard.txt](reports/02_fmax_overclock_scorecard.txt) |
| **Fabric Overclock Signoff** | `300.0 MHz` | `301.6 MHz` | `+0.017 ns` (`0 / 3,390` fail) | `+0.062 ns` | `86.4 Gbps` **PASS** | [02_fmax_overclock_scorecard.txt](reports/02_fmax_overclock_scorecard.txt) |
| **Aegis IDF Enclave Route** | `250.0 MHz` | Closed | `+0.119 ns` | `+0.010 ns` | `0` Y2 fence crossings **PASS** | [03_aegis_isolation_scorecard.txt](reports/03_aegis_isolation_scorecard.txt) |
| **Full-SoC V2.5 Characterization** | Multi-clock | `45m:15s` PAR | `-5.051 ns` *(unconstrained async path)* | `+0.010 ns` | `2.958 W` \| `12,129` LUTs | [04_full_soc_v25_scorecard.txt](reports/04_full_soc_v25_scorecard.txt) |

### 3-Corner Thermal & Routing Congestion Characterization

| Ambient / Airflow / Activity | Total Power | Dynamic / Static Split | Junction Temp (`Tj`) | Routing Congestion (> Lvl 5) | Report |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `25 C` · `250 LFM` (Nominal) | `2.888 W` | `2.587 W` / `0.301 W` | `31.7 C` | `0` windows | [05_thermal_congestion_scorecard.txt](reports/05_thermal_congestion_scorecard.txt) |
| `55 C` · `500 LFM` · `20%` Toggle | `3.023 W` | Elevated thermal corner | `60.6 C` | `0` windows | [05_thermal_congestion_scorecard.txt](reports/05_thermal_congestion_scorecard.txt) |
| `75 C` · `0 LFM` (Still Air) · `35%` Toggle | `3.562 W` | `2.601 W` / `0.961 W` | `97.8 C` (`2.2 C` headroom < `100 C`) | `0` windows | [05_thermal_congestion_scorecard.txt](reports/05_thermal_congestion_scorecard.txt) |

### XSim Functional & Stress Suite Summary

| Verification Suite | Horizon / Scope | Key Verified Coverage | Result |
| :--- | :--- | :--- | :--- |
| **Bridge + VIPPO Photonic Twin** | Dual-rail AXI DMA + `144x144` crossbar | Determinism, frame integrity, latency closure | `22 / 22 PASS` |
| **Advanced Photonic Suite** | `3,982 ns` multi-domain simulation | Thermal PID drift lock, optical GEMM, PAM4 link | `9 / 9 PASS` |
| **8-Phase Mega Stress Suite** | `100,258 ns` continuous stress | `128` forged keys blocked, `2,048/2,048` LFSR-stalled beats, `808` GEMM rows (`134,161,920` MACs), `16,384` PRBS-31 PAM4 symbols + `512` slips | `18 / 18 PASS` |
| **V3.0 TITAN Supercomputer** | `11,786 ns` multi-bank array | `896 Gbps` aggregate fabric, URAM/DSP tile coherence | `8 / 8 PASS` |

---

## 6. Repository Index

| Document / Path | Audience | Description |
| :--- | :--- | :--- |
| [docs/INVESTOR_BRIEF.md](docs/INVESTOR_BRIEF.md) | Investors & Strategic Partners | Commercial thesis, optical compute moat, capital milestones, and hardware de-risking summary |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Silicon & Photonics Engineers | Dual-Rail 288-bit fabric, Aegis IDF floorplan rules, VIPPO Twin, PID/GEMM/PAM4 & TITAN subsystems |
| [docs/BENCHMARKS.md](docs/BENCHMARKS.md) | Hardware Verification & Systems | Consolidated Vivado PAR, overclock, IDF isolation, thermal corners, and XSim stress results |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Partners & Technical Leads | Phased execution from KV260/Zynq validation through co-packaged photonic ASIC milestones |
| [SECURITY.md](SECURITY.md) | Security & Compliance | Responsible disclosure policy, IP compartmentalization model, and Aegis containment guarantees |
| [reports/](reports/) | Auditors & Due Diligence | Raw signed Vivado implementation and characterization scorecards (`01` through `05`) |

---

<div align="center">

**HOCS Integrated** · *Heterogeneous Optical Compute & Switching* · Principal Architect: **Muhammed Yusuf Cobanoglu** (`CodeTheEagle`)

*Hardware-verified photonics architecture. Built for post-Moore optical compute.*

</div>
