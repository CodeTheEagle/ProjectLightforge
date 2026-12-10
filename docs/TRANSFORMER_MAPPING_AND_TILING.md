# Transformer Workload Mapping, Optical Tiling & Quantized Dataflow

How modern Large Language Models (`Gemma`-class, `Llama`-scale) and Vision Transformers map onto HOCS Integrated's **`144 x 144` Dual-Rail** optical crossbar without changing photonic die dimensions per neural architecture.

---

## 1. Decomposing Arbitrary Matrices Into `144 x 144` Optical Passes

Fixed physical arrays become practical for arbitrary neural architectures only when paired with deterministic spatial-temporal SRAM tiling. Each physical pass across OXPU's `144 x 144` optical crossbar evaluates `144 x 144 = 20,736` multiply-accumulate (`MAC`) operations per active beat across paired differential channels:

| Target Model Width (`d_model`) | Required `144 x 144` Tile Passes | Optical MACs per Output Row | On-Die Accumulation Strategy | Verification Status |
| :---: | :---: | :---: | :--- | :--- |
| **`144`** (Native Core) | `1 pass` | `20,736` | Direct differential capture to DMA ring | Verified (V2.0 / V2.5) |
| **`1,152`** (`Gemma`-Class) | `8 passes` (`8 x 144`) | `165,888` | 8-pass pipelined digital accumulator + activation + INT8 | **Verified (`808` rows = `134,161,920` MACs)** |
| **`2,048`** | `15 passes` | `311,040` | Persistent SRAM accumulation (`32 URAM288` + `32 BRAM36`) | Supported by routed `V3.0 TITAN` vault |
| **`4,096`** | `29 passes` | `601,344` | Multi-cluster `V3.0 TITAN` weight residency | Supported by routed `V3.0 TITAN` vault |
| **`8,192`** | `57 passes` | `1,181,952` | Streaming multi-cluster tiling (`896 Gbps` optical cap) | Supported by routed `V3.0 TITAN` vault |

Notice that expanding from `d_model = 1,152` to `8,192` adds zero complexity to the optical chip layout: the digital **Gemma Optical Matrix Tiler** sequences partial inner products in `URAM288`/`BRAM36` accumulators, scales the completed `165,888`-MAC vector once per row, and emits quantized output activations back to host or next-layer buffers.

---

## 2. Operator Partitioning Across Optical Core, Digital PL & Host

Attempting to compute `Softmax` exponentials, `RMSNorm` divisions, or KV-cache pointer hashing inside optical waveguides wastes dynamic range. **OXPU (`LSS-6D`)** assigns each operator class where its physical substrate wins:

```mermaid
flowchart LR
    H["Host / PS8 Runtime<br/>Tokenization, KV Paging, Softmax & RMSNorm"] -->|"64B Zero-Copy DMA (LSS-6D)"| GATE["Zero-Skip & Failover<br/>1-Cycle District Power Gate"]
    GATE -->|"Active Districts Only"| OPT["144 x 144 Optical Crossbar<br/>Q/K/V/O & FFN Up/Gate/Down GEMMs"]
    OPT -->|"Differential ADC Capture"| ACC["Digital Accumulator & Tiler<br/>Bit-Shift Scaling + Linear / ReLU / Piecewise SiLU"]
    ACC -->|"INT4 / INT8 / FP8 Packed Output"| H
```

1. **Optical Crossbar (`VIPPO`):** Transformer attention projections (`Q, K, V, O`), MLP/FFN up/down/gate projections, embedding linear classifiers, and batched convolutional im2col GEMMs.
2. **Deterministic Digital PL (`xck26` @ 250 MHz):** `Zero-Skip` sparsity masking, partial-sum accumulation across tile passes, bit-shift dynamic range alignment, nonlinear **Linear**, **ReLU**, and **Piecewise SiLU** evaluation, and **INT4 / INT8 / FP8** re-quantization (`9/9` Advanced Photonic suite PASS verifying Piecewise SiLU & ReLU accuracy).
3. **Host CPU / Fallback Runtime (`ARM64` / `RV64` / Host x86):** High-precision normalization (`LayerNorm` / `RMSNorm`), causal masking, `Softmax`, and KV-cache pointer management.

---

## 3. Prefill vs. Decode Roofline & `V3.0 TITAN` On-Die Weight Vault

Transformer inference spans two distinct bottlenecks:
- **Prefill / Context Ingestion (Compute-Bound):** Multi-token prompts form large `[SeqLen x d_model]` activations against shared weight blocks. Weight configurations remain resident while hundreds of input rows stream across the `144 x 144` array, keeping arithmetic intensity high and amortizing electro-optic DAC/ADC conversions cleanly.
- **Autoregressive Token Decode (Memory-Bandwidth-Bound):** Generating one token at a time transfers large weight matrices for small batch-1 activation vectors. Pushing weights repeatedly across **PCIe Gen2 x4 (`~1.6-1.8 GB/s`)** on Rev-1 prototypes would bottleneck decode latency. **V3.0 TITAN** directly addresses this on-die by integrating **`32 x URAM288` (`50.00%` of K26 UltraRAM) + `32 x BRAM36`**, caching active tensor weight tiles adjacent to the 8 compute clusters before scaling host ingress `8x-16x` via Gen-2 PCIe Gen4/Gen5.

---

## 4. Sparsity Amplification (`Zero-Skip`) on Pruned & ReLU Workloads

Real inference activations exhibit high temporal and spatial sparsity (`50%` after standard ReLU, `62.5%+` under magnitude thresholding and `2:4`/unstructured pruning):

| Sparsity Regime | Dynamic Logic Power (`xck26`) | Power Reduction vs. Dense | Active VCSEL District Duty | Output Parity (`RTL` + `SDF Slow/Fast`) |
| :--- | :---: | :---: | :---: | :---: |
| **0% Dense Baseline** | `0.056 W` | Baseline (`0%`) | `100%` active districts | `0 LSB` error |
| **50.0% Sparse** | `0.032 W` | **-42.9%** | `50%` duty (`128/256` tiles skipped) | `0 LSB` error |
| **62.5% LLM Sparse** | `0.026 W` | **-53.6%** | `37%` duty (`-62.5%`, `160/256` skipped) | `0 LSB` error |
| **100% All-Zero Row** | Fast-path bypass | Zero accumulator toggling | `0000` dark idle state | Exact `0` output (`8/8` rows) |

Across a `1,024`-tile endurance campaign (**21,233,664 MACs**, `544` skipped tiles, `32` fast-pathed zero rows), hardware `Zero-Skip` closed `250 MHz` (`WNS +0.329 ns`, `WHS +0.112 ns`, `255` LUT / `263` FF overhead) with **`30 / 30 PASS`** across RTL and Post-Route SDF Slow/Fast corners.

---

**Chapter Navigation:** Previous: [OXPU Whitepaper](WHITEPAPER_OXPU_OVERVIEW.md) &middot; Next: [High-Speed Signaling & 112G PAM4 Integrity](HIGH_SPEED_SIGNALING_AND_PAM4.md) &middot; [Index](../README.md)
