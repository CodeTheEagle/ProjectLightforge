<div align="center">

<img src="assets/hocs-integrated-logo.jpg" alt="HOCS Integrated — BEYOND SILICON." width="540" />

<h2>Breaking the Copper, Bandwidth, Thermal &amp; Hardware-Trust Walls of AI Compute</h2>

<p>
  <a href="#for-investors"><strong>For Investors &amp; Partners</strong></a> &bull;
  <a href="#for-engineers"><strong>For Silicon &amp; Photonics Engineers</strong></a> &bull;
  <a href="docs/INVESTOR_BRIEF.md"><strong>Investor Brief</strong></a> &bull;
  <a href="docs/ARCHITECTURE.md"><strong>Architecture</strong></a> &bull;
  <a href="docs/BENCHMARKS.md"><strong>Benchmarks</strong></a> &bull;
  <a href="docs/ROADMAP.md"><strong>Roadmap</strong></a> &bull;
  <a href="SECURITY.md"><strong>Security Policy</strong></a>
</p>

</div>

---

## Part I &mdash; HOCS Integrated Vision: *Beyond Silicon.*

Modern AI infrastructure is no longer constrained solely by transistor logic &mdash; it is colliding with **four physical bottlenecks** at the interconnect and control boundary:

1. **The Copper &amp; Energy Wall:** Driving multi-terabit off-die tensor traffic across electrical copper traces incurs steep insertion loss and exponential SerDes power draw, starving compute units of energy headroom.
2. **The Memory Bandwidth Wall:** Large language and multimodal models stall waiting on off-chip weight transfers rather than raw ALU/MAC throughput.
3. **The Thermo-Optic Drift Wall:** Integrated silicon-nitride (`Si₃N₄`) and oxide photonic waveguides deliver orders-of-magnitude spatial density, yet ambient rack heat shifts waveguide refractive index (`dn/dT`) unless corrected deterministically inside the hardware loop.
4. **The Software-Only Trust Fallacy:** Software hypervisors and OS firewalls cannot intercept sub-microsecond fault injection, runtime key tampering, or malformed optical bursts inside the hardware fabric.

**HOCS Integrated** builds *Beyond Silicon* by uniting **144 &times; 144 Dual-Rail VIPPO photonic crossbar dies**, **deterministic Zynq UltraScale+ FPGA control fabrics**, **physical on-die silicon isolation moats**, and **standard high-rate edge telemetry** into one vertically co-designed platform.

| Target Market | Structural Pain Solved by HOCS Integrated | Core LightForge Advantage |
| :--- | :--- | :--- |
| **AI Data Center Interconnects** | Copper trace heat, SerDes power burn, memory stalls | Dual-Rail `288-bit` optical framing (`86.4 Gbps/bridge` &rarr; `896 Gbps` multi-cluster) |
| **Edge Photonic Inference** | Strict rack power envelopes &amp; thermal waveguide drift | **`2.888 W @ 25°C`** (`3.023 W @ 55°C`), `4-District` PID lock `&le; 0.08°` |
| **Defense &amp; Sovereign AI** | Side-channel probing &amp; unauthorized tensor tampering | Physical `Y2` isolation moat (**`0` crossing logic**) + **`4.0 ns` optical laser quench** |
| **Instrumentation &amp; Fleet Telemetry** | Undetected signal degradation &amp; blind drop-outs | Zero-Loss Skid Buffer, Hardware Trash/EMI Shield, `112G PAM4` live BER counters |

> **Confidentiality &amp; IP Boundary:** This public repository (`ProjectLightforge`) showcases verified **AMD Vivado 2026.1** hardware sign-off reports, architectural specifications, and **XSim** verification metrics. To protect patent novelty and manufacturing trade secrets, proprietary Verilog RTL (`.v`), physical constraints (`.xdc`), Flip-Chip GDSII layouts, 4-layer PCB Gerber files, and C++/Python microkernel runtime sources reside exclusively in our **private repository** (`CodeTheEagle/HocsIntegrated`). Accredited **investors, OEM partners, and competition judges** may request temporary **read-only due-diligence access**.

---

<div align="center">

<img src="assets/lightforge-logo.png" alt="Project LightForge" width="540" />

<h3>288-Bit Dual-Rail Optical-Electronic Acceleration, Thermo-Optic Control &amp; Aegis Hardware Security</h3>

<p>
  <img src="https://img.shields.io/badge/Target_Silicon-AMD_Kria_KV260_(xck26)-ED1C24?style=for-the-badge&amp;logo=amd&amp;logoColor=white" alt="AMD Kria KV260" />
  <img src="https://img.shields.io/badge/Peak_Bridge-300_MHz_%7C_86.4_Gbps-FF6A00?style=for-the-badge" alt="300 MHz 86.4 Gbps" />
  <img src="https://img.shields.io/badge/Power_Envelope-2.888_W_%40_25%C2%B0C-008080?style=for-the-badge" alt="2.888 W" />
  <img src="https://img.shields.io/badge/Aegis_IDF-0_Logic_Cells_in_Y2_Moat-B22222?style=for-the-badge" alt="Aegis IDF" />
  <img src="https://img.shields.io/badge/V3.0_TITAN-352_DSP_%7C_32_URAM_%7C_896_Gbps-0F172A?style=for-the-badge" alt="TITAN V3.0" />
  <img src="https://img.shields.io/badge/Verified-Vivado_2026.1_%26_XSim-2E7D32?style=for-the-badge" alt="Vivado 2026.1" />
</p>

</div>

**Project LightForge** (`V2.0` &rarr; `V2.5` &rarr; `V3.0 TITAN`) is HOCS Integrated's hardware execution engine targeting **AMD Xilinx Kria KV260 (`xck26-sfvc784-2LV-c`)** silicon, coupling host DDR4 memory directly to a 144 &times; 144 optical crossbar with sub-cycle safety interlocks.

<div align="center">
  <img src="assets/anim-dual-rail-flow.svg" alt="LightForge 288-Bit Dual-Rail Photonic Pipeline Animation" width="100%" />
</div>

| Peak Single-Bridge Throughput | Active Datacenter Power | Aegis Physical Moat | V3.0 TITAN Full-Die Scale |
| :---: | :---: | :---: | :---: |
| **`86.4 Gbps`** | **`2.888 W`** | **`0` Cross-Fence Cells** | **`896 Gbps`** |
| `300 MHz` (`WNS +0.017 ns`) | `Tj = 31.7 °C` @ `25 °C` Ambient | Red `4,129` \| `Y2` Moat `0` \| Black `23,474` | `8` Clusters \| `352` DSP48E2 \| `32` URAM288 |

---

<a id="for-investors"></a>
## Part II &mdash; For Investors, Strategic Partners &amp; Competition Juries

- **Real Routed Bitstreams &mdash; Zero Slideware:** Unlike conceptual pitch decks, LightForge produces complete deployable **Vivado 2026.1** hardware bundles (`.bit`, `.bit.bin`, `.xsa`, `.hwh`, `shell.json`) across three distinct silicon builds: [KV260 Base](reports/01_kv260_signoff_report.txt), [Aegis IDF Security](reports/03_aegis_isolation_scorecard.txt), and [Full-SoC V2.5](reports/04_full_soc_v25_scorecard.txt).
- **Structural Datacenter Power &amp; TCO Advantage:** Post-route power analysis measures **`2.888 W`** at `25°C` (`Tj = 31.7°C`) and only **`3.023 W`** under **`55°C` edge server rack** airflow (`Tj = 60.6°C`), unlocking fan-cooled photonic inference at a fraction of discrete GPU electrical budgets.
- **Full-Stack Defensible IP Moat:** Co-designed across **four proprietary layers** &mdash; custom `Si₃N₄ + CuO` Flip-Chip optical layout, 4-layer carrier PCB, synthesizable Dual-Rail + Aegis RTL with physical `CONTAIN_ROUTING` Pblock fencing, and an LSS-6D C++/Python microkernel runtime.
- **Proven Multi-Generation Scaling Curve:** Verified along a concrete hardware ladder from a single **`86.4 Gbps`** bridge (`V2.0`), to a unified 5-core integrated SoC (`V2.5`), up to a full 12-clock-region **8-Cluster Supercomputer (`V3.0 TITAN`, `896 Gbps` aggregate)**.
- **Auditability &amp; Licensing Readiness:** Clean separation between public verification evidence (`ProjectLightforge`) and trade-secret sources (`HocsIntegrated`) preserves patent novelty while streamlining technical due diligence.

> Read the standalone due-diligence document: [**Executive Investor &amp; Partner Brief &rarr;**](docs/INVESTOR_BRIEF.md)

---

<a id="for-engineers"></a>
## Part III &mdash; For Silicon, FPGA &amp; Photonics Engineers

### 1. Subsystem Technical Specifications (IP-Safe Architectural Overview)

#### A. 288-Bit Dual-Rail AXI4-Stream Bridge (`V2.0`)
- **Clock Domain &amp; Data Path:** Converts `128-bit` Zynq UltraScale+ HP0 AXI DMA bursts (`MM2S` &amp; `S2MM`, burst size `64`) into synchronous **`288-bit` Dual-Rail frames** (`144-bit Bank A` + `144-bit complementary Bank B`) with runtime `144-bit` single-ended compatibility mode.
- **Zero-Loss Skid Buffer:** Full `TVALID/TREADY` elastic pipeline guarantees zero dropped or overwritten beats under arbitrary downstream DMA backpressure stalls.
- **1-Cycle Folded IEEE 802.3 CRC32:** Single-stage LUT XOR-matrix computes live streaming `TX_CRC` and `RX_CRC` checksums every `4.0 ns` clock cycle to close timing above `300 MHz`.
- **Hardware Trash &amp; Common-Mode EMI Shield:** Evaluates `chip_rx_a` and `chip_rx_b` in hardware, dropping **Dead-Bus (`all-0`)**, **Photodiode Saturation (`all-1`)**, and **Common-Mode EMI** fault beats while incrementing dedicated diagnostic hardware counters (`DEAD_CNT`, `SAT_CNT`, `EMI_CNT`).
- **4-District Power Gating &amp; Watchdog:** Independently gates `4 × 36` optical channels (`1,152` SerDes lane enables) for `50%` eco-mode power scaling and flushes frozen DMA pipelines via a programmable watchdog timer.

#### B. Aegis 144-Bit Enclave &amp; Physical Silicon Isolation (`IDF`)
- **Challenge-Response Hardware Lock:** Boots locked (`laser_quench_n = 0`, `s_axis_tready = 0`) until an exact 144-bit key provisions via AXI4-Lite.
- **Sub-Cycle Optical Cut (`4.0 ns`):** Any runtime key mismatch or tamper attempt asserts `laser_quench_n = 0` and zeroes `chip_laser_gate[3:0]` within **one `250 MHz` clock cycle**.
- **Physical Pblock Partitioning (`xck26-sfvc784-2LV-c`):** Enforced post-route using AMD Isolation Design Flow (IDF) Pblocks with hard routing containment on the security zone across an unpopulated `Y2` clock-region moat:

<div align="center">
  <img src="assets/anim-aegis-isolation-die.svg" alt="Aegis Red/Y2-Moat/Black Physical Silicon Isolation Animation" width="100%" />
</div>

#### C. Full-SoC V2.5 Unified Photonic Coprocessor Hub
Combines the 288-bit Dual-Rail Bridge with three hardware photonic accelerators inside a single routed KV260 bitstream (`12,129 LUTs`, `17,126 FFs`, `5 BRAM`, `12 DSP48E2`, `2.958 W`):
1. **4-District Thermo-Optic Phase-Lock PID (`12 DSP48E2`):** Parallel `Q8.8` PID loops (`3 DSP48E2` per district with absorbed pre-adder &amp; accumulator registers) driving `12-bit` micro-heater DAC trims with anti-windup saturation to hold optical phase drift within **`±0.08°`**.
2. **Gemma 1152 Optical Matrix Tiler (`8 × 144` Passes):** Accumulates partial optical dot-products across `16` parallel INT16 lanes (`20,736` MACs per tile pass), applies arithmetic scaling + selectable nonlinear activation (**Linear, ReLU, Gemma Piecewise SiLU**), and emits quantized **`INT8`** output vectors.
3. **112G PAM4 Gray-Coded PRBS-31 Engine:** Executes `x³¹ + x²⁸ + 1` PRBS generation at 2 bits/cycle onto Gray-mapped PAM4 symbols (`00 -> -3`, `01 -> -1`, `11 -> +1`, `10 -> +3`), proving single-bit error per adjacent-level slip in hardware.

#### D. Flip-Chip Optical Die &amp; 4-Layer Carrier PCB Co-Design
- **VIPPO Photonic Interconnect Die (`144 × 144` Crossbar):** Custom `Si₃N₄ + CuO` Dual-Rail waveguide architecture modeled with deterministic `34 ps` optical propagation characteristics for hardware-in-the-loop verification.
- **4-Layer High-Speed Carrier PCB:** Controlled-impedance stackup (`GTL`, `G1`, `G2`, `GBL`) with plated through-hole (`PTH`) &amp; `NPTH` drill profiles and automated flying-probe test coverage *(physical manufacturing Gerbers &amp; GDSII strictly protected inside private `CodeTheEagle/HocsIntegrated`)*.

---

### 2. V3.0 TITAN (`8-Cluster Full-Die Supercomputer`, `12 / 12` Clock Regions)

Architected to saturate **all 12 clock regions** of `xck26-sfvc784-2LV-c` with zero BRAM/URAM column violations (`X0` compute-only, `X1` compute + local `BRAM36`, `X2` dedicated `URAM288` + `BRAM36` Vault):

- **Verified Vivado 2026.1 OOC Synthesis (`0` Errors, `8` Threads):** **`21,359 CLB LUTs (18.24%)`** &bull; **`23,043 FFs (9.84%)`** &bull; **`352 DSP48E2 (28.21%)`** &bull; **`32 URAM288 (50.00%)`** &bull; **`32 BRAM36 (22.22%)`**
- **Aggregate SerDes Optical Fabric:** `8 × 112G PAM4` links = **`896 Gbps`** alongside **`32`** parallel thermo-optic PID loops.

<div align="center">
  <img src="assets/anim-titan-v3-die.svg" alt="Project LightForge V3.0 TITAN 8-Cluster Full-Die Supercomputer" width="100%" />
</div>

---

### 3. Quantitative Vivado 2026.1 Implementation, Fmax &amp; Thermal Evidence

<div align="center">
  <img src="assets/anim-thermal-fmax-telemetry.svg" alt="Fmax 300 MHz Overclock and 3-Corner Thermal Telemetry" width="100%" />
</div>

| Build / Verification Flow | Observed Silicon Metrics (Verbatim Tool Output) | Deliverable &amp; Status | Raw Report |
| :--- | :--- | :--- | :--- |
| **KV260 Turnkey 288-Bit SoC (@ 250 MHz)** | `WNS +0.170 ns` (`0 / 45,678` failing), `WHS +0.010 ns`, `8,825 LUTs (7.54%)`, `15,956 FFs (6.81%)`, `2.888 W`, `Tj 31.7 °C` | Routed `.bit` / `.xsa` / `.hwh` + 9 Sign-Off Reports | [`01_kv260_signoff_report.txt`](reports/01_kv260_signoff_report.txt) |
| **Fmax Overclock Sweep (288b Bridge)** | **`300 MHz` (`86.4 Gbps`) PASS** &mdash; `WNS +0.017 ns`, `WHS +0.062 ns`, Measured Fmax `301.6 MHz` (`0 / 3,390` failing) | Routed `300 MHz` Checkpoint | [`02_fmax_overclock_scorecard.txt`](reports/02_fmax_overclock_scorecard.txt) |
| **Aegis Physical Silicon Isolation (IDF)** | **RED (`X1Y3:X2Y3`):** `4,129` cells (`CONTAIN_ROUTING=1`) \| **Y2 Moat:** `0` crossing logic \| **BLACK (`X0Y0:X2Y1`):** `23,474` cells \| `WNS +0.119 ns` | Routed `.bit` / `.xsa` + Fence Audit PASS | [`03_aegis_isolation_scorecard.txt`](reports/03_aegis_isolation_scorecard.txt) |
| **Full-SoC V2.5 (5 Integrated Cores)** | 288b Bridge + 4-District PID + Gemma GEMM + 112G PAM4 + AXI DMA: `12,129 LUTs`, `17,126 FFs`, `5 BRAM`, `12 DSP48E2`, `2.958 W` | Routed `.bit` / `.xsa` / `.hwh` | [`04_full_soc_v25_scorecard.txt`](reports/04_full_soc_v25_scorecard.txt) |
| **3-Corner Thermal &amp; Congestion Audit** | `25°C`: `2.888 W` (`Tj 31.7°C`) \| `55°C Rack`: `3.023 W` (`Tj 60.6°C`) \| `75°C Passive`: `3.562 W` (`Tj 97.8°C`), **0 congestion &gt; Level 5** | Post-Route Power &amp; Congestion Sign-Off | [`05_thermal_congestion_scorecard.txt`](reports/05_thermal_congestion_scorecard.txt) |

---

### 4. Vivado XSim Hardware Verification Suites (`100%` Pass Rate)

| Verification Suite | Simulation Horizon | Result | Quantitative Assertions Proven |
| :--- | :---: | :---: | :--- |
| **Bridge + VIPPO Photonic Twin** | `250 MHz` | **`22 / 22 PASS`** | Aegis challenge-response, IEEE 802.3 CRC32, Zero-Loss Skid under stall, Trash Shield, Watchdog |
| **Photonic Coprocessor Suite** | `3,982 ns` | **`9 / 9 PASS`** | `4`-District PID convergence `&le; 0.08°`, Gemma SiLU GEMM tiling, PAM4 Gray-slip 1-bit invariant |
| **8-Phase Mega Stress Suite** | `100,258 ns` | **`18 / 18 PASS`** | `128/128` forged keys rejected, `2,048/2,048` LFSR-stalled beats, **`134,161,920` optical MACs (`808` rows)**, `16,384` clean PRBS-31 symbols + `512` slips |
| **V3.0 TITAN Supercomputer** | `11,786 ns` | **`8 / 8 PASS`** | `256`-row 32-URAM + 32-BRAM burst, `2,048`-cycle 8-cluster fire, `32`-district lock `0xFFFFFFFF`, **`896 Gbps`** lock `0xFF`, 1-cycle quench |

---

## Documentation Index &amp; Verification Reports

| Document | Audience | Contents |
| :--- | :---: | :--- |
| [**docs/INVESTOR_BRIEF.md**](docs/INVESTOR_BRIEF.md) | Investors &amp; Partners | *Beyond Silicon* market thesis, TCO power advantage, de-risking matrix, and IP governance |
| [**docs/ARCHITECTURE.md**](docs/ARCHITECTURE.md) | Hardware Engineers | 288b Dual-Rail data path, Aegis IDF floorplan, PID, GEMM, PAM4, TITAN topology &amp; telemetry |
| [**docs/BENCHMARKS.md**](docs/BENCHMARKS.md) | Hardware Engineers | Complete Vivado 2026.1 timing, utilization, 3-corner thermal, and XSim endurance tables |
| [**docs/ROADMAP.md**](docs/ROADMAP.md) | Investors &amp; Engineers | Verified silicon milestones (`V2.0` &rarr; `V2.5` &rarr; `V3.0 TITAN`) and next-stage cluster roadmap |
| [**SECURITY.md**](SECURITY.md) | Security &amp; Audit | 144-bit Aegis enclave, `4.0 ns` laser quench interlock, and read-only due-diligence access policy |
| [**reports/**](reports/) | Auditors &amp; Juries | Direct path-sanitized Vivado 2026.1 sign-off reports (`01_` through `05_`) |
| [**CITATION.cff**](CITATION.cff) | Researchers | Standard academic &amp; technical citation metadata for Project LightForge (`v2.6.0`) |

---

<div align="center">

<sub>&copy; 2026 <strong>HOCS Integrated</strong> &mdash; <em>Beyond Silicon.</em> &nbsp;|&nbsp; Project LightForge V2.0 / V2.5 / V3.0 TITAN &nbsp;|&nbsp; Proprietary Core IP Protected in Private Repo</sub>

</div>
