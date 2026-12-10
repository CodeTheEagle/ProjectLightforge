# LightForge V3.0 TITAN: 8-Cluster Full-Die Scale-Out Architecture

**V3.0 TITAN** validates that Project LightForge's hybrid photonic control plane scales from a single **Full-SoC V2.5** core (`10.86%` of K26 LUTs) across **all 12 Clock Regions (`X0Y0..X2Y3`)** of the AMD Xilinx Kria K26 (`xck26-sfvc784-2LV-c`) while preserving over **80% free LUT capacity**.

<div align="center">
  <img src="../assets/vivado_xck26_titan_8cluster_die.png" alt="AMD Vivado v2026.1 Post-Route Device View - V3.0 TITAN 8-Cluster Full Die across 12 Clock Regions" width="100%" />
  <p><sub><em>AMD Vivado v2026.1 post-route Device View of V3.0 TITAN on <code>xck26-sfvc784-2LV-c</code>: 8 compute clusters (distinct per-region cell highlighting), shared right-column SRAM tensor vault (32 URAM288 + 16 BRAM36), and inter-region routing across all 12 clock regions (22,494 LUTs / 19.21%, 352 DSP48E2, 0 DRC errors).</em></sub></p>
</div>

---

## 1. Conceptual Full-Die Spatial Organization

To illuminate all 12 K26 clock regions concurrently without overflowing LUT or DSP limits, V3.0 TITAN partitions resources across three vertical die columns (internal floorplan Pblock/instance identifiers reserved under NDA):

| Die Column | Covered Clock Regions | Allocated Subsystems | Resource Share |
| :--- | :--- | :--- | :--- |
| **Left Compute Column** | `X0` Region Stack (4 clusters) | Even systolic optical GEMM tilers, 14-bit `Mod-360` PIDs, and PAM4 PRBS-31 checkers | Logic + `4 x 44` DSP48E2 |
| **Center Compute & Cache Column** | `X1` Region Stack (4 clusters) | Odd systolic clusters paired with local BRAM36 activation caches | Logic + `4 x 44` DSP48E2 + `16` BRAM36 |
| **Right Vault & Bridge Column** | `X2` Region Stack | Shared on-die weight vault + master 288b Dual-Rail AXI bridge & Vexis interlock | `32` URAM288 (`50%`) + `16` BRAM36 |

- **32 Autonomous Optical Districts:** Scaling from `1` cluster (`4` districts) to `8` clusters expands concurrent optical phase management to `32` independent thermal districts and `8 x 112G PAM4` telemetry engines (**896.0 Gbps aggregate optical link capacity**).
- **Persistent Weight Residency:** Integrating `32 x URAM288` (`50.00%` of K26 UltraRAM) alongside `32 x BRAM36` caches transformer weights directly on-die to minimize external PCIe weight fetches during autoregressive decode.

---

## 2. Post-Route Sign-Off Metrics & Transparent Fmax Analysis

Evaluated directly on **Vivado 2026.1 Post-Route P&R** (`titan_fast_routed.dcp`) and **XSim 8-Cluster Stress**:

| Verification Axis | Measured Post-Route Result | Interpretation & Scaling Path |
| :--- | :--- | :--- |
| **CLB LUT Utilization** | `22,494 / 117,120` (**19.21%**) | **80.79% of K26 LUT fabric remains free** across 12 regions |
| **CLB Flip-Flop Utilization** | `25,133 / 234,240` (**10.73%**) | 89.27% FF headroom free for PCIe Gen4/5 host logic |
| **DSP48E2 / URAM288 / BRAM36** | `352 / 1,248` (`28.21%`) \| `32 / 64` (`50.00%`) \| `32 / 144` (`22.22%`) | Matches 8 clusters x 44 DSPs + 32-URAM weight vault |
| **Post-Route DRC Status** | **`0` errors** (`32` advisory DPOP-3, `1` RTSTAT-10) | Physically clean full-die routing |
| **Hold Timing (`WHS`)** | **`+0.055 ns`** (`0` failing hold paths) | Hold-safe across all 12 clock regions |
| **Achieved Full-Die PL Fmax** | **`143.37 MHz`** (`WNS -0.308 ns` vs `150.0 MHz` constraint) | Rev-1 synchronous broadcast bus ceiling across 12 regions |
| **Fabric Throughput** | **896.0 Gbps** optical capacity \| **513.8 Gbps** achieved PL (@ `143.37 MHz`) | Adding 1 pipeline register slice on broadcast bus in Rev-2 restores `250 MHz` full-die closure |
| **8-Cluster XSim Stress** | **`8 / 8 PASS` (`0 FAIL`)** | Cold-boot lockout, golden unlock, 32-URAM/BRAM burst, 2,048+ systolic cycles, 32-district lock, 8x112G BER, runtime tamper quench |
| **2-Corner Thermal (`25%` toggle)** | `25.0 C` (`250 LFM`): **0.849 W** (`Tj 27.0 C`) \| `75.0 C` (`0 LFM`): **1.239 W** (`Tj 82.9 C`) | Stays 17.1 C below 100 C silicon trip even at 75 C still air |

### Timing Integrity Note: Single-Cluster V2.5 vs. 12-Region V3.0 TITAN
We maintain strict numerical transparency between single-cluster and full-die synchronization:
- **Single-Cluster Full-SoC V2.5** closes **250.0 MHz** cleanly (`WNS +0.079 ns`, `0 / 51,685` fail).
- **12-Region Synchronous V3.0 TITAN** without cross-die broadcast pipelining achieves **143.37 MHz** post-route (`0` hold errors, `0` DRC errors) due to physical Manhattan flight distance between the `X2` master bridge and `X0Y0..X0Y3` far clusters. Inserting a single deterministic pipeline register stage on the inter-column broadcast bus in Rev-2 scales full-die PL closure back to `250 MHz` without altering optical array geometry.

---

## 3. Multi-Generation Card & Rack Migration (`Gen-1` -> `Gen-2` -> `Gen-3`)

1. **Gen-1 (`Rev 1` Kria K26 + FR-4 Carrier):** Proves `250 MHz` V2.5 control closure, `300 MHz` bridge headroom, SDF Slow/Fast sign-off, and 12-region V3.0 TITAN feasibility on affordable off-the-shelf SoM silicon.
2. **Gen-2 (`PCIe Gen4 / Gen5 x8-x16 Card`):** Replaces the Rev-1 PCIe Gen2 x4 PS-GTR endpoint with a high-transceiver FPGA or structured ASIC hosting Rev-2 pipelined 8-cluster TITAN at `250 MHz` using the exact same `288-bit` AXI4-Stream and `LSS-6D` DMA ring ABI (`8x-16x` host I/O lift).
3. **Gen-3 (`Multi-Card 4U Node Optical Mesh`):** Links multiple Gen-2 OXPU accelerators directly over `850 nm` / `112G PAM4` optical ports (`896 Gbps` per card), bypassing lossy electrical chassis backplane retimers across multi-node transformer collective tiles.
