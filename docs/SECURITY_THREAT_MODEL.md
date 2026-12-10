# Hardware Security Threat Model & Enclave Verification Matrix

**Project LightForge** secures multi-tenant optical AI execution at the **physical FPGA partition and microkernel root-of-trust boundaries**, eliminating reliance on host OS software checks alone. This threat model maps realistic adversary vectors to hardened **HOCS Vexis** (`AMD IDF`) and **`Ring -1` Silicon Supervisor** (`HOCS-Boot`) hardware controls.

> Related documents: [Security & IP Policy](../SECURITY.md) | [`03_vexis_isolation_scorecard.txt`](../reports/03_vexis_isolation_scorecard.txt) | [`07_ring_m1_supervisor_signoff.txt`](../reports/07_ring_m1_supervisor_signoff.txt)

---

## 1. Security Perimeter & Trust Assumptions

| Trust Zone | Components | Hardware Boundary Enforcement |
| :--- | :--- | :--- |
| **Root of Trust (`Ring -1`)** | `M-Mode` (`RV64`) / `EL3` (`ARM64`), PMP hardware regions, Key Vault, Red Enclave | Enforced isolated routing (`AMD IDF`), separated from untrusted logic by `0`-cell Silicon Moat |
| **OS & DMA Plane (`Ring 0 / 1`)** | `PhotonX-OS` microkernel, HAL, `128-bit` HP0 AXI DMA Black Fabric | Physical Silicon Moat (`0` crossing cells); illegal vault access traps to `Ring -1` (`mcause=5`) |
| **Optical Observability Plane (`Ring 2`)** | Sandboxed Read-Only Telemetry & Diagnostics (`PRBS-31` BER, `Mod-360` thermal, `Zero-Skip`, `Self-Healing`) | Capability-restricted RO MMIO/PMP window: zero write access to DMA rings, key vaults, or fault-clear registers |
| **User Tenant Plane (`Ring 3`)** | `LSS-6D`, PyTorch / ONNX runtime | Allowed zero-copy DMA descriptor submission only; illegal CSR writes trap (`mcause=2`) |
| **Optical Bus (`VIPPO`)** | 4 laser bias districts (`36` ch each), `144 x 144` Dual-Rail paths | Single-cycle IEEE 802.3 CRC32, EMI/Saturation shield, `4.0 ns` quench, 1-cycle quarantine |

---

## 2. Adversary Threat & Mitigation Matrix

| # | Threat Vector | Adversary Action | Enforced Hardware Mitigation | Verified Sign-Off Evidence |
| :---: | :--- | :--- | :--- | :--- |
| **T1** | **Unprivileged User Escape (`Ring 3`)** | Tenant code attempts direct CSR / key vault manipulation or privilege elevation | `HOCS-Boot` Stage 2 seals PMP/EL3 before dropping to user space; hardware traps directly to `Ring -1` and zeroes lasers | **`12 / 12 PASS`** QEMU `RV64` (`mcause=2` trap -> `4.0 ns` quench; [`07`](../reports/07_ring_m1_supervisor_signoff.txt)) |
| **T2** | **Compromised Kernel Driver (`Ring 0`)** | Rogue kernel module tries to dump sealed optical keys or forge challenge tokens | Physical `PMP` vault lock denies `S-Mode`/`EL1` reads (`mcause=5`); `128/128` challenge-response rejects unauthenticated tokens | **`12 / 12 PASS`** QEMU `Ring -1` + **`128 / 128`** brute-force lockout (`06`, `07`) |
| **T3** | **DMA / AXI Routing Crosstalk & Probing** | Untrusted DMA fabric tries to bridge or probe enclave state on the FPGA die | `AMD IDF` places an unpopulated **Silicon Isolation Moat** between Red (`4,129-4,207` cells) and Black (`23,474` cells) logic | **`0` crossing cells** post-route (`WNS +0.135 ns`; [`03`](../reports/03_vexis_isolation_scorecard.txt)) |
| **T4** | **Diagnostic Tamper / Optical Fault Injection** | Attacker toggles diagnostic paths or injects optical EMI/saturation spikes on TX/RX rails | Diagnostic paths cannot bypass unauthenticated quench; single-cycle CRC32 & EMI/Dead-Bus/Sat shield drop lasers in `4.0 ns` | Closed in **SDF Slow (`-sdfmax`) & Fast (`-sdfmin`)** (`06`); `2,048/2,048` beats clean |
| **T5** | **Sparsity / Failover Safety Bypass** | Malicious zero-sparse frame or channel-fault loop tries to hold laser enable high under quench | Hardware quench holds unconditional veto priority over both `Zero-Skip` gating and `Self-Healing` remapping; sticky safety blocks unprivileged clears | **`30 / 30 PASS`** Zero-Skip SDF (`08`) + **`30 / 30 PASS`** Self-Healing SDF (`09`) |
| **T6** | **Thermal Runaway / Laser Degradation** | Ambient heat spike or cooling failure forces out-of-range waveguide drift or emitter failure | 14-bit `Mod-360` PID + automatic 360-deg flyback (`<= +/- 0.08 deg`), circular district failover (`4.0 ns`), `< 100 C` silicon trip | **`8/8 PASS`** 25->75 C SDF (`06`); `30/30` Failover (`09`); `Tj <= 98.3 C` (`05`) |

---

## 3. Quench Priority Hierarchy

Whenever concurrent requests reach laser bias control drivers inside `250 MHz` silicon, priority is strictly ordered by safety criticality:

1. **Highest Priority:** Hardware Thermal Cutoff (`>= 100 C`) & **HOCS Vexis / Ring -1 Quench** -> forces all districts dark (`4'b0000`) within **1 clock cycle (`4.0 ns`)**.
2. **Second Priority:** **Self-Healing District Quarantine** -> masks faulted districts and remaps workloads onto surviving channels.
3. **Third Priority:** **Zero-Skip Sparsity Gate** -> disables active laser bias on zero/deadband tensor districts.
4. **Baseline Priority:** Authenticated active `144 x 144` Dual-Rail GEMM execution.
