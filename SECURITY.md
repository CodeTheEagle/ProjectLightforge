# Security & IP Protection Policy

## 1. Hardware Security Architecture (Aegis Enclave)

Project LightForge implements physical and cryptographic safeguards directly in silicon rather than relying solely on host software controls:

- **144-Bit Challenge-Response Authentication:** Both the 288-bit Dual-Rail AXI4-Stream data path and all 1,152 SerDes lane enables remain hardware-locked (`s_axis_tready = 0`) until a valid 144-bit Aegis key is provisioned.
- **Sub-Cycle Optical Quench Interlock (`4.0 ns`):** Any runtime key tamper, lockout, or integrity violation pulls `laser_quench_n = 0` and zeroes all 4 optical district gates (`chip_laser_gate = 4'b0000`) within **one clock cycle (`4.0 ns` @ `250 MHz`)**.
- **Physical Silicon Isolation (`Isolation Design Flow`):** Verified post-route on `xck26-sfvc784-2LV-c` with `CONTAIN_ROUTING=1` on the Red Aegis Enclave (`X1Y3:X2Y3`) and **zero crossing logic cells** inside the `Y2` isolation moat (`WNS = +0.119 ns`).
- **Thermal Over-Temperature Protection:** Bitstreams embed `BITSTREAM.CONFIG.OVERTEMPSHUTDOWN ENABLE` for automated hardware thermal cutoff.

---

## 2. Proprietary Source Access Policy

This public repository contains **verified documentation and sanitized benchmark reports only**. Core RTL (`.v`), physical constraints (`.xdc`), GDSII layouts, 4-layer PCB Gerber files, and C++/Python microkernel implementations remain private under **HOCS Integrated** copyright (`lightforge-core`).

Competition judges, technical auditors, or strategic partners requiring code-level due diligence may request temporary **read-only repository access**.

---

## 3. Reporting Security Issues

If you identify a discrepancy in our published benchmark reports or require a security review under NDA, please contact **HOCS Integrated** directly through your official competition/partner channel rather than opening a public issue containing sensitive disclosures.
