# Technical Glossary (OXPU & Project LightForge)

| Term / Acronym | Concise Technical Definition |
| :--- | :--- |
| **OXPU** | **Optical Crossbar Processing Unit:** HOCS Integrated's hybrid optical-electronic AI accelerator combining an 850 nm 144 x 144 Dual-Rail optical matrix core with a deterministic FPGA/ASIC control plane. |
| **VIPPO** | **Vertically Integrated Packaging Photonic Optics:** HOCS's vertical packaging architecture mating 850 nm VCSEL arrays and a 200 mm CMOS-compatible Si3N4 waveguide plane directly via Known-Good-Die (KGD) Flip-Chip bonding. |
| **Dual-Rail (288-Bit)** | Paired differential Bank A + Bank B signaling (`144` channels x `2` = `288 bits`) rejecting common-mode laser drift and baseline offset. |
| **`Mod-360` Optical Flyback** | Modulo-`2pi` thermo-optic heater wrapping inside HOCS's 14-bit hardware PID that holds `<= +/- 0.08 deg` phase lock across `> 2,590 deg` thermal drift (25 to 75 C) without actuator saturation. |
| **Gemma `1152` GEMM Tiler** | Deterministic `8 x 144` optical tiling pipeline accumulating `20,736` MACs/beat (`165,888`/row), followed by scaling and Linear / ReLU / Piecewise SiLU -> INT8 quantization. |
| **Zero-Skip Sparsity** | 1-cycle hardware magnitude classifier and per-district VCSEL power gate (`4.0 ns`) with all-zero row fast-path bypass, reducing logic power `-53.6%` and laser duty `-62.5%` (`30/30` SDF PASS). |
| **Self-Healing Failover** | 1-cycle (`4.0 ns`) autonomous optical district quarantine and circular healthy-neighbor payload remapper supporting `4/4 -> 3/4 -> 2/4 -> 1/4` graceful degradation and `0/4` dark fail-safe (`30/30` SDF PASS). |
| **HOCS Vexis** | **Vertical Axis:** 6-layer hardware/optical security subsystem spanning the vertical privilege axis (`Ring -1` to `Ring 3`) and VIPPO optical axis, combining challenge-response authentication (`128/128` blocked), AMD IDF physical isolation (`0` moat cells), `4.0 ns` laser quench, CRC32/EMI checks, thermal cutoff, and `Ring -1`. |
| **AMD IDF (Silicon Moat)** | Isolated Design Flow physical partitioning creating an unpopulated silicon gap (`0` crossing logic cells post-route) between the cryptographic Red Enclave and untrusted Black AXI DMA logic. |
| **`Ring -1` Silicon Supervisor** | Hardware privilege layer (`RV64 M-Mode PMP` / `ARM64 EL3`) initialized below OS kernel space (`Ring 0`), isolating hardware secrets and routing illegal traps (`mcause=2/5`) to `4.0 ns` optical quench. |
| **`HOCS-Boot`** | Deterministic 4-stage boot flow (`PMU -> FSBL -> Ring -1 -> Ring 0/3`) verifying hardware state and PMP locks prior to launching `PhotonX-OS`. |
| **`PhotonX-OS` & `LSS-6D`** | Deterministic bare-metal microkernel (`ARM64` + `RV64IMAC`) and 6-dimensional Zero-Copy `64B`-aligned Dual-Rail DMA tensor scheduler. |
| **V3.0 TITAN** | 8-cluster, 32-district full-die expansion across all 12 Kria K26 (`xck26`) clock regions (`352` DSP48E2, `32` URAM288, `32` BRAM36, `896 Gbps` optical capacity, `143.37 MHz` post-route Fmax, `0` DRC errors). |
| **Post-Route SDF (`-sdfmax` / `-sdfmin`)** | Gate-level timing simulation back-annotating routed physical wire and cell delays from Vivado (`write_sdf`) at both worst-case Slow (`-sdfmax`) and best-case Fast (`-sdfmin`) corners. |
| **WNS / WHS / WPWS** | Worst Negative Setup Slack, Worst Hold Slack, and Worst Pulse Width Slack reported by Vivado static timing analysis; values `>= 0.000 ns` indicate full timing closure at the target clock. |
| **KGD** | **Known-Good-Die:** Pre-bond component screening preventing faulty emitters from scrapping good photonic waveguide dies in Flip-Chip assembly. |
| **`PRBS-31` `112G PAM4`** | Standardized pseudo-random bit sequence stress engine mapped over Gray-coded `-3, -1, +1, +3` pulse-amplitude levels separating symbol vs bit errors in hardware telemetry. |
| **`xmutil` (`Bootgen v2026.1`)** | Standard AMD Kria Linux utility loading hardware bitstreams (`.bit.bin`), Device Tree Overlays (`.dtsi`), and `shell.json` accelerators dynamically without custom kernel forks. |
