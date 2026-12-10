# `PhotonX-OS` Microkernel, `HOCS-Boot` & `LSS-6D` Runtime

This specification documents the system software architecture, boot-time hardware key sealing (`HOCS-Boot`), 5-level privilege separation (`Ring -1` to `Ring 3`), and 6-dimensional Zero-Copy tensor runtime (`LSS-6D`) driving **Project LightForge**. Source implementations remain strictly private inside `CodeTheEagle/HocsIntegrated`; only external behavioral contracts and verified QEMU/hardware outputs are published here.

> Related documents: [Security Policy & Aegis](../SECURITY.md) | [Security Threat Model](SECURITY_THREAT_MODEL.md) | [`07_ring_m1_supervisor_signoff.txt`](../reports/07_ring_m1_supervisor_signoff.txt)

---

## 1. 4-Stage Deterministic Boot Chain (`HOCS-Boot`)

Before unprivileged AI workloads or OS kernel drivers interact with optical lanes, **`HOCS-Boot`** establishes hardware root-of-trust and locks cryptographic PMP/EL3 memory boundaries:

| Boot Stage | Hardware Privilege Context | Primary Verification & Isolation Actions |
| :---: | :--- | :--- |
| **Stage 0** | **PMU / Silicon Root** | Power-domain sequence check (`Digital` vs `Low-Noise Analog/RX`), silicon identity check, initial dark optical state |
| **Stage 1** | **FSBL / Early Bootloader** | Bitstream integrity validation, Kria K26 PS-PL reset alignment, PMP/EL3 security region setup |
| **Stage 2** | **`Ring -1` Silicon Supervisor** | Seals private key vault inside hardware PMP/EL3, verifies Aegis enclave state, locks supervisor introspection before dropping privilege |
| **Stage 3** | **`Ring 0` (`PhotonX-OS`) & `Ring 3` (`LSS-6D`)** | Launches zero-copy Dual-Rail DMA rings and user-space tensor runtime with zero direct access to sealed hardware secrets |

---

## 2. 5-Level Hardware & Telemetry Privilege Hierarchy (`Ring -1` to `Ring 3`)

Standard kernels operate at OS privilege (`Ring 0` / `S-Mode` / `EL1`), leaving system integrity exposed if a kernel driver is compromised or if observability tools gain DMA/key write rights. HOCS partitions execution across five ordered privilege layers:

| Ring Level | `RISC-V (RV64)` Mode | `ARM64 (Kria K26)` Mode | Operational Responsibility & Constraint |
| :---: | :--- | :--- | :--- |
| **`Ring -1`** | `M-Mode` + Hardware `PMP` | `EL3` Secure Monitor | Owns hardware authentication state, immutable chip telemetry, and unconditional `4.0 ns` optical quench authority |
| **`Ring 0`** | `S-Mode` (`PhotonX-OS v2.0`) | `EL1` Kernel Space | Manages `64B`-aligned Zero-Copy Dual-Rail DMA rings, interrupt service routines, and bounded timeouts |
| **`Ring 1`** | Supervised Driver / HAL | Protected HAL Sub-Layer | Mediates AXI DMA descriptors, `Mod-360` thermal setpoint loops, and hardware bridge control |
| **`Ring 2`** | Read-Only PMP / Telemetry Sub-Layer | Sandboxed Read-Only UIO / Diagnostics | Reads live `PRBS-31 PAM4` BER, `Mod-360` thermal margins, `Zero-Skip` duty, and `Self-Healing` district health; strictly barred from writing DMA buffers, key vaults, or clearing hardware fault quarantines |
| **`Ring 3`** | `U-Mode` (`LSS-6D` / PyTorch) | `EL0` User Space | Submits quantized tensor descriptors; any illegal CSR write or PMP access traps directly to `Ring -1` |

*Architecture Note:* Because `RV64` (`M/S/U`) and `ARM64` (`EL3/EL1/EL0`) do not dedicate a separate hardware ring number to `Ring 2`, HOCS enforces **`Ring 2` Read-Only Optical Telemetry & Diagnostics** via capability-restricted read-only MMIO/PMP windows positioned strictly above user ML workloads (`Ring 3`) and below privileged DMA/control drivers (`Ring 0/1`).

### Verified `Ring -1` Hardware Trap Sign-Off (`QEMU 11.1.0`)
In bare-metal `RV64IMAC` emulation ([`07_ring_m1_supervisor_signoff.txt`](../reports/07_ring_m1_supervisor_signoff.txt), `12 / 12 PASS`), live privilege escalation attempts from `Ring 0` (PMP load fault, `mcause=5`) and `Ring 3` (illegal machine CSR attempt, `mcause=2`) are intercepted directly by the **`Ring -1` Supervisor**, which immediately triggers the optical quench path (`4.0 ns`) and isolates the offending context without rebooting hardware.

```mermaid
flowchart TB
    RM1["Ring -1: Silicon Supervisor (M-Mode PMP / EL3)<br/>Seals Key Vault | Holds 4.0 ns Optical Quench Veto"] -->|"Drops via mret / eret after Stage 2"| R0["Ring 0: PhotonX-OS v2.0 (S-Mode / EL1)<br/>64B Zero-Copy DMA Rings & Bounded Watchdog"]
    R0 -->|"HAL Dispatch"| R1["Ring 1: Photonic HAL Sub-Layer<br/>DMA Descriptors & District Control"]
    R1 -->|"Read-Only Telemetry Window"| R2["Ring 2: Read-Only Optical Telemetry & Diagnostics<br/>PRBS-31 BER, Thermal & Failover Audit - No Write Access"]
    R2 -->|"Controlled Syscall Boundary"| R3["Ring 3: LSS-6D & ML User Runtime (U-Mode / EL0)<br/>Tensor Tile Offload Only"]
    R0 -.->|"PMP Breach (mcause=5)"| TRAP["Trap to Ring -1 -> Assert 4.0 ns Optical Quench"]
    R3 -.->|"Illegal CSR (mcause=2)"| TRAP
```

---

## 3. `LSS-6D` 6-Dimensional Tensor Scheduling Contract

`LSS-6D` maps transformer and dense linear-algebra graphs onto the `144 x 144` Dual-Rail optical crossbar using six coupled dimensions:

| Dimension | Physical / Logical Domain | Black-Box Behavioral Specification |
| :---: | :--- | :--- |
| **`D1`** | **Spatial Channels** | 144 parallel optical lanes organized across 4 autonomous 36-channel districts (32 districts in V3.0 TITAN) |
| **`D2`** | **Differential Rail Phase** | Paired Bank A / Bank B differential signaling eliminating common-mode intensity offsets |
| **`D3`** | **Optical Carrier Domain** | 850 nm VCSEL vertical excitation mapped onto 200 mm Si3N4 waveguides |
| **`D4`** | **Precomputed Phase Indexing** | `O(1)` lookup indexing avoiding transcendental math inside deterministic hot paths |
| **`D5`** | **Quantized Dynamic Range** | Mixed-precision INT4, INT8, and FP8 operand packing aligned with 112G PAM4 Gray-coded telemetry |
| **`D6`** | **Temporal DMA Burst** | 64B-aligned circular Dual-Rail AXI4-Stream bursts across `250-300 MHz` PL bridges |

---

## 4. Zero-Copy DMA Ring Lifecycle & Host Deadlock Immunity

1. **Zero-Copy Buffer Posting:** User space (`LSS-6D`) aligns activation and weight tiles on `64-byte` boundaries matching PS8 HP0 AXI cache lines, avoiding intermediate host CPU copies.
2. **Bounded Watchdog Recovery:** If physical optical interlocks, `Zero-Skip` flushes, or simulated laser stalls halt handshake progress, a deterministic hardware timeout completes the AXI4-Stream transaction cleanly and raises an interrupt so neither `ARM Cortex-A53` nor `RISC-V` host CPUs hang on PCIe/AXI accesses.
3. **Standard Linux User-Space Flow:** Deployment on Kria K26 uses standard `xmutil` packages (`.dtsi` Device Tree Overlay, FPGA Manager `.bit.bin`, `shell.json`, and UIO mapping) with no out-of-tree kernel forks required.
4. **Cross-ISA Parity (`ARM64` + `RV64`):** Identical zero-copy scheduling and 14-bit `Mod-360` thermal control execute on ARM Cortex-A53 (`V2.5` `Bootgen v2026.1`) and `RV64IMAC` (`12/12 PASS` on QEMU `11.1.0`, matching Gate-Level SDF 14-bit DAC calibration codes across 40/55/65/75 C).
