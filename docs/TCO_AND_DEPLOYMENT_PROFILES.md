# Deployment Profiles, Workload Efficiency & Manufacturing Trajectory

This document analyzes **verified physical power envelopes**, **workload arithmetic intensity**, and the **three-stage hardware manufacturing roadmap** for OXPU and Project LightForge. All numerical power, area, and timing claims come directly from **Vivado 2026.1** post-route reports; no speculative unit-price projections are included here.

---

## 1. Enterprise Air-Cooled Rack Deployment Profiles (`xck26`)

| Deployment Profile | Platform Configuration | Ambient & Cooling | Measured Total Power | Junction Temp (*T*<sub>j</sub>) | Rack Thermal Margin |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Edge / Lab Bench (`Rev 1`)** | Full-SoC V2.5 (`5` cores on-die, 250 MHz) | `25.0 C` / `250 LFM` | `2.902-2.958 W` | `31.9 C` | `68.1 C` below 100 C trip |
| **19-Inch Server Rack** | Full-SoC V2.5 (`20%` toggle, 250 MHz) | `55.0 C` / `500 LFM` | `3.094 W` | `60.7 C` | `39.3 C` headroom |
| **Extreme Fan-Loss Air** | Full-SoC V2.5 (`35%` toggle, passive) | `75.0 C` / `0 LFM` | `3.645 W` | `98.3 C` | `1.7 C` (stays below trip) |
| **8-Cluster `V3.0 TITAN`** | 12/12 Regions (`352` DSP, `32` URAM, `25%` tog) | `25.0 C` / `250 LFM` | **`0.849 W`** (`0.556 W` dyn) | **`27.0 C`** | `73.0 C` headroom |
| **8-Cluster `V3.0 TITAN` Stress** | 12/12 Regions (`25%` tog, zero airflow) | `75.0 C` / `0 LFM` | **`1.239 W`** (`0.556 W` dyn) | **`82.9 C`** | `17.1 C` headroom |

*(Note: Measured FPGA core/PL power figures reflect the Vivado 2026.1 post-route digital control plane and SRAM vault. Total add-in card board power in full Gen-1/Gen-2 optical operation adds discrete optical emitter and carrier board losses characterized during Phase 3 bench bring-up.)*

---

## 2. AI Workload Efficiency & Arithmetic Intensity

Because Rev-1 prototype brings in tensors over PCIe Gen2 x4 (`~1.6-1.8 GB/s`) while executing optical passes internally across `144 x 144` differential channels (`20,736` MACs per beat), workload efficiency depends directly on **on-die data reuse** and **dynamic optical sparsity gating**:

| Workload Class | Tiling & Memory Residency | Optical Efficiency Levers | Verified Hardware Support |
| :--- | :--- | :--- | :--- |
| **Transformer Prefill (Dense GEMM)** | `8 x 144` passes (`1,152`-dim) streaming through on-die accumulators | High MACs/byte transferred (`165,888` MACs per output vector) amortizes DAC/ADC overhead | **134.16M MACs** verified in V2.5 (`WNS +0.079 ns`) |
| **Sparse / Pruned LLM & ReLU Inference** | Per-district classification + zero-row accumulator bypass | Cuts digital logic power **-42.9% to -53.6%** (`0.056 W -> 0.026 W`) and VCSEL active duty **-50.0% to -62.5%** | **Zero-Skip** closed at 250 MHz (`WNS +0.329 ns`, `30/30` SDF) |
| **Autoregressive Decode (Multi-Layer)** | Persistent weight caching inside `32 x URAM288` (`50%` K26) + `32 x BRAM36` | Reduces repeated external PCIe weight transfers between token generation steps | **V3.0 TITAN** post-route (`0` DRC, `8/8` XSim PASS) |
| **Continuous High-Load Sovereign Nodes** | Redundant 4-district optical lanes + isolated silicon moat (`0` crossing cells) | 1-cycle (`4.0 ns`) channel quarantine sustains execution under partial VCSEL wear | **Self-Healing** (`65` LUTs, `30/30` SDF) + **Aegis** (`03`, `07`) |

---

## 3. Manufacturing Evolution Trajectory (`Rev 1` -> `Pilot` -> `Gen-2`)

| Program Stage | Optical Wafer & Emitter Strategy | Electronic Control Plane | Primary Economic Effect |
| :--- | :--- | :--- | :--- |
| **Gen-1 (`Rev 1` Active)** | `200 mm` CMOS-compatible Si3N4 MPW reticle + KGD 850 nm VCSEL Flip-Chip + 4-layer FR-4 carrier (bare PCB fabricated) | AMD Kria K26 SoM (`xck26`) off-the-shelf (`2.902 W` V2.5; `80.79%` LUTs free in TITAN) | Eliminates upfront multi-million-dollar CMOS ASIC mask NRE prior to bench optical closure |
| **Pilot Wafer Lots** | Dedicated `200 mm` multi-hundred-die Si3N4 runs + KGD 850 nm transceiver arrays | Integrated Kria / UltraScale+ carrier PMICs + on-chip `PRBS-31` auto-calibration | Amortizes photonic reticle tooling across wafer batches; cuts discrete regulator count |
| **Gen-2 Commercial Cards** | Scaled `200 mm` optical crossbars + optical card-to-card `850 nm / 112G PAM4` rack links | PCIe Gen4/Gen5 x8-x16 controller hosting Rev-2 pipelined 8-cluster TITAN (`250 MHz` PL) | Lifts host ingress `8x-16x` using the unchanged `288b` AXI & `LSS-6D` ABI |
