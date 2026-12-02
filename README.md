<div align="center">

<img src="assets/lightforge-logo.png" alt="Project LightForge" width="540" />

<h3>Optical-Electronic AI Acceleration, Photonic Telemetry &amp; Defense-Grade Silicon Isolation</h3>

<p>
  <img src="https://img.shields.io/badge/Target_Silicon-AMD_Kria_KV260_(xck26)-ED1C24?style=for-the-badge&logo=amd&logoColor=white" alt="AMD Kria KV260" />
  <img src="https://img.shields.io/badge/Peak_Bridge_Clock-300_MHz_%7C_86.4_Gbps-FF6A00?style=for-the-badge" alt="300 MHz 86.4 Gbps" />
  <img src="https://img.shields.io/badge/Thermal_Envelope-2.888_W_%40_25%C2%B0C-008080?style=for-the-badge" alt="2.888 W" />
  <img src="https://img.shields.io/badge/Aegis_IDF_Fence-ZERO_LEAKAGE_(Y2_Moat)-B22222?style=for-the-badge" alt="Aegis IDF" />
  <img src="https://img.shields.io/badge/V3.0_TITAN_Fabric-352_DSP_%7C_32_URAM_%7C_896_Gbps-0F172A?style=for-the-badge" alt="TITAN V3.0" />
  <img src="https://img.shields.io/badge/Toolchain-Vivado_2026.1_Verified-2E7D32?style=for-the-badge" alt="Vivado 2026.1" />
</p>

<p>
  <a href="docs/ARCHITECTURE.md"><strong>Architecture</strong></a> &bull;
  <a href="docs/BENCHMARKS.md"><strong>Verified Benchmarks</strong></a> &bull;
  <a href="docs/ROADMAP.md"><strong>Roadmap</strong></a> &bull;
  <a href="SECURITY.md"><strong>Hardware Security Model</strong></a> &bull;
  <a href="reports/"><strong>Raw Sign-Off Scorecards</strong></a>
</p>

</div>

---

**Project LightForge** (by **HOCS Integrated**) is a production-targeted **288-bit Dual-Rail optical-electronic interconnect, thermo-optic stabilization, and hardware security architecture** engineered for **AMD Xilinx Kria KV260 (`xck26-sfvc784-2LV-c`)** and custom Si₃N₄ + CuO VIPPO photonic dies.

> **Proprietary IP Notice:** This public showcase repository contains verified **Vivado 2026.1** hardware sign-off scorecards, architectural specifications, and simulation benchmarks for evaluation by **competition juries, technology partners, and investors**. Proprietary Verilog RTL, XDC floorplans, Flip-Chip GDSII layouts, 4-layer PCB Gerber files, and microkernel sources reside in a separate **private repository** (`HocsIntegrated`). Temporary **read-only access** is available to judges and due-diligence reviewers upon request.

---

## Executive Hardware Highlights

| Peak Single-Bridge Throughput | Active On-Chip Power | Aegis Physical Isolation | V3.0 TITAN Full-Die Scale |
| :---: | :---: | :---: | :---: |
| **`86.4 Gbps`** | **`2.888 W`** | **`0` Cross-Fence Cells** | **`896 Gbps`** |
| `300 MHz` (`WNS +0.017 ns`) | `Tj = 31.7 °C` @ `25 °C` Ambient | Red `4,129` \| Y2 Moat `0` \| Black `23,474` | `8` Clusters \| `352` DSP48E2 \| `32` URAM288 |

---

## End-to-End System Architecture

```mermaid
flowchart LR
    PS["Zynq UltraScale+ PS8<br/>& AXI DMA (128-bit HP0)"] -->|"AXI4-Stream 128b -> 288b Dual-Rail"| BR["288-Bit Dual-Rail Bridge<br/>& 144-Bit Aegis Enclave"]
    BR -->|"Zero-Loss Skid + Trash Shield + IEEE 802.3 CRC32"| DIE["144x144 VIPPO<br/>Photonic Crossbar"]
    BR -->|"Live Optical Telemetry & 4.0 ns Quench"| HUB["Full-SoC V2.5<br/>Photonic Coprocessor Hub"]
    HUB --> PID["4-District Thermo-Optic PID<br/>(Locked <= 0.08 deg)"]
    HUB --> GEMM["Gemma 1152 Optical GEMM<br/>& Piecewise SiLU Tiler"]
    HUB --> PAM4["112G PAM4 Gray-Coded<br/>PRBS-31 BER Engine"]
    PS -->|"Real-Time Telemetry & Security Events"| CLOUD["Cloud Streaming Backbone<br/>(Kafka / ClickHouse / PostgreSQL)"]
```

---

## Verified Silicon Implementation Matrix (Vivado 2026.1, `xck26-sfvc784-2LV-c`)

| Build / Verification Flow | Observed Hardware Metrics | Deliverable & Status | Scorecard |
| :--- | :--- | :--- | :--- |
| **KV260 Turnkey 288-Bit SoC (@ 250 MHz)** | `WNS +0.170 ns` (`0 / 45,678` failing), `WHS +0.010 ns`, `8,825 LUTs (7.54%)`, `15,956 FFs (6.81%)`, `2.888 W`, `Tj 31.7 °C` | Routed `.bit` / `.xsa` / `.hwh` + 9 Reports | [01_kv260_signoff_report.txt](reports/01_kv260_signoff_report.txt) |
| **Fmax Overclock Sweep (288b Dual-Rail)** | **`300 MHz` (`86.4 Gbps`) PASS** — `WNS +0.017 ns`, `WHS +0.062 ns`, Measured Fmax `301.6 MHz` (`0 / 3,390` failing) | Routed `300 MHz` Silicon Checkpoint | [02_fmax_overclock_scorecard.txt](reports/02_fmax_overclock_scorecard.txt) |
| **Aegis Physical Silicon Isolation (IDF)** | **RED Zone (`X1Y3:X2Y3`):** `4,129` cells (`CONTAIN_ROUTING=1`) \| **Y2 Moat (`X0Y2:X2Y2`):** `0` logic crossing \| **BLACK Zone:** `23,474` cells \| `WNS +0.119 ns` | Routed `.bit` / `.xsa` + Fence Audit PASS | [03_aegis_isolation_scorecard.txt](reports/03_aegis_isolation_scorecard.txt) |
| **Full-SoC V2.5 (5 Integrated Cores)** | 288b Bridge + 4-District PID + Gemma 1152 GEMM + 112G PAM4 + AXI DMA: `12,129 LUTs`, `17,126 FFs`, `5 BRAM`, `12 DSP48E2`, `2.958 W` | Routed `.bit` / `.xsa` / `.hwh` | [04_full_soc_v25_scorecard.txt](reports/04_full_soc_v25_scorecard.txt) |
| **3-Corner Thermal & Congestion Audit** | `25°C`: `2.888 W` (`Tj 31.7°C`) \| `55°C Rack`: `3.023 W` (`Tj 60.6°C`) \| `75°C Passive`: `3.562 W` (`Tj 97.8°C`), **0 congestion > Level 5** | Post-Route Power & Congestion Sign-Off | [05_thermal_congestion_scorecard.txt](reports/05_thermal_congestion_scorecard.txt) |

---

## Multi-Core Endurance & V3.0 TITAN Scale-Out

- **8-Phase Full-Stack Hardware Stress Suite (`Vivado XSim`, `100,258 ns`):** **`18 / 18 PASS`** (`0` failed):
  - **Aegis Brute-Force Defense:** `128 / 128` forged 144-bit keys rejected with zero laser leakage; immediate sub-cycle (`4.0 ns`) optical quench upon runtime tamper.
  - **Zero-Loss Skid Buffer:** `2,048 / 2,048` 288-bit Dual-Rail beats (`589,824` bits) delivered intact under LFSR backpressure stalls with streaming IEEE 802.3 CRC32 verification.
  - **Hardware Trash & EMI Shield:** Purged `256` Dead-Bus (`0x000`), `256` Saturation (`0xFFF`), and `256` Common-Mode EMI beats directly in hardware.
  - **Photonic Coprocessors:** `4 / 4` optical districts thermal-locked within `+-0.08 deg`, `808` Gemma 1152 GEMM rows (`134,161,920` optical MACs), and `16,384` clean 112G PAM4 PRBS-31 symbols + `512` Gray-coding single-bit slip proofs.
- **Project LightForge V3.0 TITAN (`8-Cluster Full-Die Supercomputer`):**
  - Maps across **all 12 Clock Regions** of `xck26-sfvc784-2LV-c` with **8 × 112G PAM4 (`896 Gbps` aggregate)** and a dedicated **32-URAM288 Weight Vault**.
  - Verified Vivado 2026.1 Synthesis: **`21,359 LUTs (18.24%)`**, **`23,043 FFs (9.84%)`**, **`352 DSP48E2 (28.21%)`**, **`32 URAM288 (50.00%)`**, **`32 BRAM36 (22.22%)`**, and **`8 / 8 PASS`** in multi-threaded XSim (`11,786 ns`).

---

## Aegis Physical Silicon Isolation (`Red / Y2 Moat / Black`)

```mermaid
flowchart TB
    RED["RED ZONE — X1Y3:X2Y3<br/>Aegis 144-Bit Enclave + 4.0 ns Laser Quench + CRC32<br/>4,129 Leaf Cells | CONTAIN_ROUTING = 1"]
    MOAT["ISOLATION MOAT — X0Y2:X2Y2<br/>0 Crossing Logic Cells Verified Post-Route | WNS = +0.119 ns"]
    BLACK["BLACK ZONE — X0Y0:X2Y1<br/>Public Zynq AXI DMA + Width Converters + SmartConnect<br/>23,474 Leaf Cells"]
    RED ---|"Zero Logic Leakage"| MOAT
    MOAT ---|"Hard Pblock Fence"| BLACK
```

---

## V3.0 TITAN 12-Clock-Region Die Map (`xck26-sfvc784-2LV-c`)

| Row | Column `X0` (Compute + PID + GEMM + PAM4) | Column `X1` (Compute + Local 4x BRAM36) | Column `X2` (Memory &amp; I/O Vault) |
| :---: | :--- | :--- | :--- |
| **`Y3`** | `Cluster 6` (`44 DSP48E2`, `112G PAM4`) | `Cluster 7` (`44 DSP48E2`, `4 BRAM36`, `112G PAM4`) | **`32 × URAM288`** (`50%` K26 UltraRAM) |
| **`Y2`** | `Cluster 4` (`44 DSP48E2`, `112G PAM4`) | `Cluster 5` (`44 DSP48E2`, `4 BRAM36`, `112G PAM4`) | **`+ 16 × BRAM36`** Activation Vault |
| **`Y1`** | `Cluster 2` (`44 DSP48E2`, `112G PAM4`) | `Cluster 3` (`44 DSP48E2`, `4 BRAM36`, `112G PAM4`) | **`+ Master 288b`** Dual-Rail Bridge |
| **`Y0`** | `Cluster 0` (`44 DSP48E2`, `112G PAM4`) | `Cluster 1` (`44 DSP48E2`, `4 BRAM36`, `112G PAM4`) | **`& 144-Bit Aegis`** Enclave |

---

## Documentation Index

| Document | Description |
| :--- | :--- |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Dual-Rail 288-bit data path, Aegis Red/Black isolation, PID, GEMM, PAM4 &amp; V3.0 TITAN topology |
| [docs/BENCHMARKS.md](docs/BENCHMARKS.md) | Full timing, resource utilization, 3-corner thermal envelope, and XSim endurance tables |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Verified engineering milestones (`V2.0` -> `V2.5` -> `V3.0 TITAN`) and next-stage cluster roadmap |
| [SECURITY.md](SECURITY.md) | Hardware interlock architecture, 1-cycle optical quench, and due-diligence access policy |
| [reports/](reports/) | Direct sanitized Vivado 2026.1 sign-off and scorecard outputs |

---

<details>
<summary><strong>🇹🇷 Türkçe Yönetici Özeti (TEKNOFEST / TÜBİTAK / Partner Vitrini)</strong></summary>

<br/>

**Project LightForge**, **HOCS Integrated** tarafından **AMD Xilinx Kria KV260 (`xck26-sfvc784-2LV-c`)** ve 144×144 Si₃N₄+CuO VIPPO fotonik çip mimarisi için geliştirilmiş yüksek hızlı opto-elektronik yapay zeka hızlandırma ve donanım güvenliği platformudur.

- **Doğrulanmış Hız (`Fmax`):** 288-Bit Dual-Rail köprü gerçek yerleştirilmiş silikonda **300 MHz (`86.4 Gbps`)** hızında zamanlama kapatmıştır (`WNS = +0.017 ns`, `WHS = +0.062 ns`, `0 / 3,390` ihlal).
- **Fiziksel Güvenlik Duvarı (Aegis IDF):** Aegis 144-bit kripto enclave (`4,129` hücre) ile dış AXI DMA (`23,474` hücre) arasında **tamamen boş `Y2` güvenlik hendeği** (sıfır lojik sızıntısı) ile `WNS = +0.119 ns` kapanışı kanıtlanmıştır.
- **Full-SoC V2.5 &amp; Güç Verimliliği:** 5 çekirdek tek bitstream'de entegre edilmiş, `25°C` ortamda toplam **`2.888 W` (`Tj = 31.7°C`)** ve `55°C` kabin yükünde **`3.023 W` (`Tj = 60.6°C`)** ölçülmüştür.
- **V3.0 TITAN Ölçeği:** `8` hesaplama kümesi, **`352 DSP48E2`**, **`32 URAM288`**, **`32 BRAM36`** ve **`896 Gbps`** (`8 × 112G PAM4`) sentezi ve çok-işlemcili XSim doğrulaması (`8 / 8 PASS`) tamamlanmıştır.
- **Fikri Mülkiyet Notu:** Çekirdek RTL (`.v`), `.xdc`, Flip-Chip GDSII ve 4-katmanlı PCB Gerber dosyaları `CodeTheEagle/HocsIntegrated` **özel (Private)** deposunda korunmaktadır; değerlendirme/jüri taleplerinde geçici salt okunur erişim sağlanır.

</details>

---

<div align="center">

<img src="assets/hocs-integrated-logo.jpg" alt="HOCS Integrated — BEYOND SILICON." width="420" />

<sub>&copy; 2026 HOCS Integrated. Project LightForge V2.0 / V2.5 / V3.0 TITAN. All Rights Reserved.</sub>

</div>
