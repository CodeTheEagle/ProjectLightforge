# Host Developer, Linux `xmutil` & ML Framework Integration Guide

Adopting a novel optical accelerator fails if customers must recompile their Linux kernel or rewrite machine-learning frameworks from scratch. **Project LightForge** ships standard **AMD Kria `xmutil`** acceleration packaging alongside ISA-agnostic `64B`-aligned Zero-Copy DMA queues (`PhotonX-OS` + `LSS-6D`) compatible with both **ARM Cortex-A53** and **RISC-V (`RV64IMAC`)** hosts.

*(Note: Register offsets, AXI base addresses, source drivers, and binary images remain inside `CodeTheEagle/HocsIntegrated` under mutual NDA; this guide documents architectural interfaces and deployment flow.)*

---

## 1. Zero-Kernel-Fork Linux Deployment (`xmutil` + UIO)

On **AMD Kria KV260 / K26 SoM** running standard Kria Ubuntu / PetaLinux, OXPU hardware integrates cleanly using Xilinx's standard FPGA Manager ecosystem:

```mermaid
flowchart TB
    APP["PyTorch / ONNX Runtime / Python AI Client<br/>(U-Mode / EL0 - Ring 3)"] -->|"Offloads Dense GEMM Graphs"| LSS["LSS-6D Runtime & Zero-Copy Allocator<br/>64B Cache-Line Aligned Tensor Descriptors"]
    LSS -->|"UIO User-Space mmap & IRQ Wait"| KRN["Standard Linux Kernel (No Custom Fork)<br/>FPGA Manager + UIO + Device Tree (.dtsi)"]
    KRN <-->|"HP0 128-bit AXI + Interrupts"| FW["Ring -1 Silicon Supervisor & PhotonX-OS<br/>HOCS-Boot + PMP/EL3 Vault + 4.0 ns Quench"]
    FW <-->|"288b Dual-Rail AXI4-Stream (250-300 MHz)"| PL["Closed Full-SoC V2.5 Bitstream (.bit.bin)<br/>Tiler + 14b Mod-360 PID + Zero-Skip + Self-Healing"]
```

### Packaged Deployment Bundle (`Bootgen v2026.1`)
Every closed V2.5 release exports:
- **Byte-Swapped `.bit.bin`:** Converted via `Bootgen v2026.1` for runtime dynamic loading via Linux FPGA Manager (`xmutil loadapp`).
- **Device Tree Overlay (`.dtsi`) & `shell.json`:** Declares UIO memory windows, clock domains, and bounded watchdog interrupt lines cleanly to user space.
- **Hardware Handoff (`.xsa` & `.hwh`):** Standard Vivado/Vitis platform descriptors for bare-metal JTAG debugging and cross-ISA BSP generation.

---

## 2. Zero-Copy `64B` DMA Ring Contract (`LSS-6D`)

To minimize host CPU overhead during streaming inference:
1. **Cache-Line Alignment:** All ingress activation tensors, packed weights, and egress quantized vectors align to `64-byte` (`512-bit`) cache boundaries, eliminating host CPU bounce buffers.
2. **Producer-Consumer Doorbell Semantics:** The user-space `LSS-6D` runtime writes DMA ring descriptors (`matrix dims`, `activation mode: Linear/ReLU/Piecewise SiLU`, `sparsity deadband policy`) into shared ring memory, triggering autonomous multi-pass `144 x 144` hardware execution.
3. **Opaque Calibration Independence:** ML engineers never touch heater DAC trims or optical phase locks; the `250 MHz` `14-bit Mod-360` PID and `Self-Healing` district remapper manage electro-optical stability silently beneath the DMA contract.

---

## 3. Graph Offload Boundary & Host Deadlock Immunity

- **Execution Provider Partitioning:** Linear projections (`d_model = 144`, `1,152`, `2048+`), linear/MLP blocks, and quantized `INT4/INT8/FP8` matmuls execute on OXPU; scalar operations (`Softmax`, `LayerNorm`, token sampling) stay cleanly on host CPU/GPU via standard ONNX/PyTorch graph partitioning.
- **Deterministic Bounded Watchdog Recovery:** Every AXI/DMA burst is guarded by a hardware countdown watchdog. If physical tamper interlocks (`HOCS Aegis` `4.0 ns` quench) or external laser faults block handshake completion, hardware cleanly aborts the stalled beat, notifies `PhotonX-OS` via interrupt, and restores clean bus responsiveness (`4/4` QEMU & SDF freeze-recovery checks PASS).

---

## 4. Proven Cross-ISA Portability (`ARM64` + `RISC-V RV64IMAC`)

To ensure OXPU control software never locks customers into a single processor vendor, `PhotonX-OS` compiles cleanly across heterogeneous hosts:
- **ARM Cortex-A53 (`ARMv8-A EL3/EL1/EL0`):** Native Kria K26 PS8 deployment target (`Full-SoC V2.5`).
- **64-Bit RISC-V (`RV64IMAC M/S/U`):** Compiled with AMD Vitis RISC-V `GCC 13.4.0` and verified live inside **QEMU `11.1.0`** (`12 / 12 PASS` kernel/DMA/DAC parity vs Gate-Level SDF + `12 / 12 PASS` `Ring -1` hardware trap isolation; [`06`](../reports/06_gate_level_sdf_and_qemu_signoff.txt), [`07`](../reports/07_ring_m1_supervisor_signoff.txt)).

---

**Chapter Navigation:** Previous: [Foundry & Packaging Ecosystem](FOUNDRY_AND_PACKAGING_ECOSYSTEM.md) &middot; Next: [Technical Glossary](GLOSSARY.md) &middot; [Index](../README.md)
