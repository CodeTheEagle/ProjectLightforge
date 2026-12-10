# Security & IP Protection Policy

## 1. HOCS Vexis & Ring -1 Hardware Security Architecture

**Project LightForge** enforces physical, cryptographic, bus-level, privilege-ring, and fault-failover protections directly inside hardware via the **HOCS Vexis** (*Vertical Axis*) security enclave and **Ring -1 Hardware Silicon Supervisor**:

| Defense Layer | Mechanism | Verified Quantitative Evidence |
| :--- | :--- | :--- |
| **1. Hardware Challenge-Response Lock** | Holds AXI4-Stream handshake disabled and gates optical TX/RX lanes until hardware authentication succeeds; diagnostic paths cannot bypass quench | `128 / 128` forged brute-force keys blocked in stress suite; tamper quench closed in Post-Route Gate-Level SDF Slow & Fast corners (`12/12 PASS`) |
| **2. Physical Silicon Isolation (`AMD IDF`)** | Floorplan partition isolating the Red Enclave (enforced isolated routing) from untrusted AXI DMA logic across an empty silicon isolation moat | `0` crossing cells in Silicon Moat (`WNS +0.119 ns` baseline / `+0.135 ns` isolated rebuild, `4,129-4,207` Red, `23,474` Black) |
| **3. 4.0 ns Optical Laser Quench Interlock** | Tamper, lockout, or integrity fault pulls the optical quench line low and zeroes all district laser gates in one clock cycle with priority over sparsity and failover muxes | `1` clock cycle (`4.0 ns` at 250 MHz) quench; verified across 8 TITAN clusters (`8/8`), Zero-Skip SDF (`30/30`), and Self-Healing SDF (`30/30`) |
| **4. 1-Cycle District Quarantine & Bus Shield** | Single-cycle IEEE 802.3 CRC32 (TX/RX), Dead-Bus, Photodiode Saturation, Common-Mode EMI Shield, bounded DMA watchdog, and circular district failover | `2,048 / 2,048` LFSR-stalled beats preserved; 1-cycle (`4.0 ns`) district quarantine with zero payload drop across SDF Slow/Fast (`30/30 PASS`, [`09`](reports/09_self_healing_optical_failover_signoff.txt)) |
| **5. Hardware Over-Temperature Cutoff** | Embedded silicon thermal trip policy paired with multi-corner thermal characterization | Verified below 100 C shutdown ceiling even at 75 C still air (*T*<sub>j</sub> = `97.8-98.3 C` in V2.5, `82.9 C` in TITAN) |
| **6. Ring -1 Silicon Supervisor & `HOCS-Boot`** | 4-stage `HOCS-Boot` (PMU -> FSBL -> `Ring -1` -> `Ring 0..3`) locks PMP/EL3 key protection before booting `PhotonX-OS`; illegal kernel/user faults trap to `Ring -1` | `12 / 12 PASS` on `RV64IMAC` QEMU (`mcause=2` illegal CSR & `mcause=5` PMP breaches trapped with `4.0 ns` quench, [`07`](reports/07_ring_m1_supervisor_signoff.txt)) |

### Post-Route HOCS Vexis Silicon Isolation (AMD Vivado 2026.1)

<div align="center">
  <img src="assets/vivado_xck26_vexis_moat_die.png" alt="AMD Vivado v2026.1 Post-Route HOCS Vexis Silicon Moat Isolation on xck26 at 250 MHz" width="100%" />
  <p><sub><em>AMD Vivado v2026.1 post-route Device View of HOCS Vexis Physical Isolation on <code>xck26-sfvc784-2LV-c</code> at 250 MHz (WNS +0.135 ns). The RED Vexis Enclave (upper fabric) is separated from the CYAN Black AXI DMA Fabric (lower region) by an unpopulated Silicon Moat (0 crossing logic cells). UI chrome, paths, and hierarchy labels are omitted.</em></sub></p>
</div>

### 5-Level Hardware & Telemetry Privilege Hierarchy (Ring -1 to Ring 3) & 4.0 ns Quench

```mermaid
flowchart TB
    RM1["Ring -1: Hardware Silicon Supervisor (RV64 M-Mode PMP / ARM64 EL3)<br/>Key Vault Owner | 4.0 ns Laser Quench Veto | Chip Introspection"] -->|"Drops via mret/eret after Stage 2 PMP Lock"| R0["Ring 0: PhotonX-OS v2.0 Microkernel (S-Mode / EL1)<br/>Zero-Copy Dual-Rail DMA Rings & Bounded Watchdog"]
    R0 -->|"Hardware Abstraction"| R1["Ring 1: Photonic HAL Sub-Layer<br/>AXI DMA, Bridge Integrity & District Control"]
    R1 -->|"Sandboxed RO Telemetry Boundary"| R2["Ring 2: Read-Only Optical Telemetry & Diagnostics (RO Window)<br/>PRBS-31 BER, Mod-360 Thermal, Zero-Skip & Failover Audit - Zero Write Access"]
    R2 -->|"Controlled Syscall Gate"| R3["Ring 3: LSS-6D & PyTorch User Runtime (U-Mode / EL0)<br/>No Direct Key/CSR Access - Faults Trap to Ring -1"]
    RM1 -.->|"PMP Violation or Illegal CSR (mcause=2/5)"| QUENCH["4.0 ns Unconditional Optical Laser Quench"]
```

```mermaid
sequenceDiagram
    participant Host as Ring 0 / Ring 3 Host
    participant Vexis as Ring -1 / Vexis Enclave (Red Zone)
    participant Laser as Optical Laser Bias Driver

    alt Authorized Hardware Challenge-Response
        Host->>Vexis: Submit Hardware Challenge Token
        Vexis->>Laser: Enable Optical Bias & Dynamic District Gate
        Vexis-->>Host: Unlock 288b Dual-Rail & Optical I/O
    else Forged Key, Privilege Violation, or Bus Tamper
        Host->>Vexis: Invalid Key / PMP Breach / Illegal CSR
        Vexis->>Laser: Assert Hardware Quench (1 cycle / 4.0 ns)
        Vexis-->>Host: Trap Fault, Raise Interrupt & Quarantine Channel
    end
```

---

## 2. Proprietary Source & Trade-Secret Firewall

This public repository (`CodeTheEagle/ProjectLightforge`) contains **sanitized verification reports and architecture documentation only**. Core Verilog RTL (`.v`), physical constraints (`.xdc`), routed checkpoints/bitstreams (`.dcp`/`.bit`/`.xsa`), Flip-Chip GDSII layouts, 4-layer PCB Gerber/BOM files, register maps, cryptographic keys, and `PhotonX-OS` / `LSS-6D` source implementations reside exclusively in **`CodeTheEagle/HocsIntegrated`**.

Technical auditors or partners requiring code-level due diligence may contact [yusuf@hocsintegrated.com](mailto:yusuf@hocsintegrated.com) for temporary read-only NDA access.

---

## 3. Reporting Security Issues

Please report discrepancies or security findings privately to [yusuf@hocsintegrated.com](mailto:yusuf@hocsintegrated.com) rather than opening public issues with sensitive disclosures.
