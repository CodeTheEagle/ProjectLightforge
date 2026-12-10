# Investor & Technical Due-Diligence FAQ (OXPU & Project LightForge)

This 44-question institutional diligence reference addresses hardware physics, scalability, foundry yield, verification rigor, IP protection, 24-month milestones, and commercialization for **HOCS Integrated's OXPU** and **Project LightForge**.

> **IP Firewall & Anti-Clone Notice:** Quantitative benchmarks below come from **AMD Xilinx Vivado 2026.1**, **Vivado XSim Post-Route Gate-Level SDF**, and **QEMU 11.1.0 (`RV64IMAC`)** sign-off runs. Proprietary photonic material stacks and thicknesses, GDSII cell geometry, RTL module/signal names, control coefficients, register offsets, Pblock coordinates, and board schematics remain inside our private repository (`CodeTheEagle/HocsIntegrated`) under mutual NDA.

### Section Index
- **Section I: Core Physics & Differentiation:** [Q1](#q1-how-is-hocs-integrated-different-from-gpus-tpus-or-cmos-ai-asics) &middot; [Q2](#q2-why-850-nm-vcsel-and-200-mm-si3n4-vippo-instead-of-monolithic-1550-nm-inp-photonics) &middot; [Q3](#q3-how-does-oxpu-maintain-ai-accuracy-against-optical-noise-and-quantization) &middot; [Q4](#q4-what-happens-when-the-photonic-chip-heats-up-25-to-75-c) &middot; [Q5](#q5-why-vertical-co-packaging-vippo-instead-of-pluggable-or-edge-coupled-optics) &middot; [Q6](#q6-how-are-optical-and-electronic-pipeline-stages-balanced)
- **Section II: Workload Fit, Tiling & Scale:** [Q7](#q7-how-does-a-144-x-144-crossbar-run-large-transformer-models) &middot; [Q8](#q8-which-operators-execute-optically-versus-in-digital-silicon) &middot; [Q9](#q9-how-does-oxpu-handle-llm-prefill-decode-vision-and-scientific-workloads) &middot; [Q10](#q10-do-dac-and-adc-conversions-negate-optical-energy-savings) &middot; [Q11](#q11-why-prototype-rev-1-on-kria-k26-pcie-gen2-x4-before-an-asic-tape-out) &middot; [Q12](#q12-is-v30-titan-verified-post-route-on-k26-and-how-does-it-scale)
- **Section III: Verification Rigor & Readiness:** [Q13](#q13-what-is-verified-today-versus-in-physical-bring-up) &middot; [Q14](#q14-why-require-post-route-gate-level-sdf-slow-and-fast-sign-off) &middot; [Q15](#q15-what-role-does-the-vippo-optical-twin-play-before-bench-coupling) &middot; [Q16](#q16-what-are-the-staged-bring-up-gates-for-the-fabricated-rev-1-pcb)
- **Section IV: Foundry, Yield & Economics:** [Q17](#q17-how-does-vippo-ensure-foundry-capacity-and-supply-resilience) &middot; [Q18](#q18-how-do-wafer-yield-flip-chip-assembly-and-self-test-work) &middot; [Q19](#q19-does-oxpu-require-liquid-cooling) &middot; [Q20](#q20-how-do-bom-cost-and-margins-scale-from-rev-1-to-gen-2) &middot; [Q21](#q21-why-sequence-fpga-closure-and-bare-pcb-fabrication-before-wafer-runs)
- **Section V: Software, Failover & Operations:** [Q22](#q22-how-does-oxpu-integrate-with-pytorch-onnx-and-standard-linux) &middot; [Q23](#q23-how-portable-is-the-firmware-beyond-arm-cortex-a53) &middot; [Q24](#q24-do-ml-engineers-manage-optical-phase-or-heater-calibration) &middot; [Q25](#q25-how-does-lightforge-handle-channel-faults-and-self-healing-failover)
- **Section VI: Hardware Security & Multi-Tenancy:** [Q26](#q26-how-does-hocs-aegis-differ-from-software-firewalls) &middot; [Q27](#q27-how-does-physical-enclave-isolation-support-multi-tenant-ai) &middot; [Q28](#q28-what-hardware-safeties-govern-tampers-stalls-and-over-temperature)
- **Section VII: Market, CPO & Anti-Clone Moat:** [Q29](#q29-what-are-the-initial-target-workloads-and-deployments) &middot; [Q30](#q30-is-co-packaged-optics-cpo-a-threat-or-a-tailwind) &middot; [Q31](#q31-what-lowers-customer-adoption-friction) &middot; [Q32](#q32-why-cannot-a-competitor-clone-oxpu-from-this-public-repo)
- **Section VIII: Team, Risks & NDA Data Room:** [Q33](#q33-who-are-the-founders-and-what-is-the-current-stage) &middot; [Q34](#q34-what-are-the-milestone-gated-execution-phases) &middot; [Q35](#q35-what-are-the-main-remaining-technical-risks) &middot; [Q36](#q36-what-is-inside-the-private-nda-data-room)
- **Section IX: Commercialization, 24-Month Execution & Governance:** [Q37](#q37-how-is-silicon-used-differently-between-rev-1-and-gen-2-cards) &middot; [Q38](#q38-what-is-hocs-integrateds-business-and-go-to-market-model) &middot; [Q39](#q39-which-foundry-osat-and-eda-partnerships-matter-most-over-24-months) &middot; [Q40](#q40-what-are-the-concrete-24-month-technical-and-customer-milestones) &middot; [Q41](#q41-how-do-you-manage-capital-efficiency-and-financial-projections) &middot; [Q42](#q42-what-are-the-realistic-long-term-exit-or-scale-pathways) &middot; [Q43](#q43-what-non-technical-or-organizational-gaps-remain-honestly-open) &middot; [Q44](#q44-how-are-corporate-governance-and-foundry-ip-access-structured)

---

## Section I: Core Physics & Differentiation

### Q1. How is HOCS Integrated different from GPUs, TPUs, or CMOS AI ASICs?
Electronic GPUs and CMOS ASICs transport weights, partial sums, and activations across copper PCB traces and high-speed electrical SerDes links, where interconnect capacitance and retimer heat increasingly dominate system power over arithmetic. **HOCS OXPU** keeps orchestration, SRAM tiling, nonlinear functions, and security deterministic in digital silicon while offloading dense matrix multiplication into 850 nm vertical optical crossbars (`VIPPO`). It integrates into standard servers as a hybrid optical-electronic PCIe coprocessor.

### Q2. Why 850 nm VCSEL and 200 mm Si3N4 VIPPO instead of monolithic 1550 nm InP photonics?
Monolithic III-V laser bonding inside custom CMOS foundries creates compound yield loss and specialized wafer-tooling dependence. **VIPPO** (*Vertically Integrated Packaging Photonic Optics*) separates the stack across standard industrial supply chains:
- **Waveguide Plane:** Standard 200 mm CMOS-compatible Si3N4 wafers paired with a proprietary electro-optic modulation stack (NDA).
- **Optical Sources:** High-volume commercial 850 nm datacom VCSEL arrays mated vertically via Flip-Chip bonding.
- **Carrier Hardware:** Standard 4-layer FR-4 carrier SMT assembly (Rev 1 bare PCB already fabricated).

### Q3. How does OXPU maintain AI accuracy against optical noise and quantization?
Four mechanisms protect numerical parity without exposing internal analog trim constants:
- **Differential Dual-Rail Signaling:** Paired optical channels cancel common-mode laser intensity drift and baseline offset prior to digital capture.
- **Deterministic Digital Post-Processing:** Accumulation, scaling, nonlinear activations (Linear, ReLU, Piecewise SiLU), and INT4 / INT8 / FP8 quantization run in timing-closed digital logic.
- **Continuous Thermal Phase Lock (`<= +/- 0.08 deg`):** Prevents *dn/dT* phase drift across sustained rack loads.
- **Inline Fault Screening:** Hardware Dead-Bus, Saturation, and Common-Mode EMI filters block corrupted frames (`134,161,920` Gemma optical MACs verified).

### Q4. What happens when the photonic chip heats up (25 to 75 C)?
A 50 C rack-to-hotspot swing induces > 2,590 deg (`7.2 x 2pi`) of cumulative waveguide phase shift (*dn/dT*), saturating fixed-range heater DACs.
- **HOCS Architecture:** Our pipelined **14-bit `Mod-360` PID** exploits optical `2pi` periodicity via automatic 360-deg flyback inside `250 MHz` hardware logic.
- **Verification:** Holds `<= +/- 0.08 deg` lock across 25 to 75 C in both **Vivado Post-Route Gate-Level SDF Slow (`-sdfmax`) & Fast (`-sdfmin`)** (`4/4 PASS` each) and bare-metal **QEMU `RV64`** (`12/12` DAC calibration parity).

### Q5. Why vertical co-packaging (VIPPO) instead of pluggable or edge-coupled optics?
Pluggable optics (`QSFP`/`OSFP`) convert signals only after burning energy across PCB traces and retimers; edge-coupled fiber arrays limit perimeter bandwidth density and tighten mechanical alignment tolerances. Vertical 850 nm coupling onto a 200 mm Si3N4 Flip-Chip die eliminates long RF trace losses between modulation and control logic.

### Q6. How are optical and electronic pipeline stages balanced?
Optical matrix propagation incurs picosecond-class physical flight delay, while digital pre-conditioning, SRAM accumulation, activation scaling, CRC32 checking, and `Mod-360` tracking execute synchronously inside a 250 MHz (`4.0 ns`; 300 MHz bridge-tested) pipeline with zero-loss skid buffering and 64B-aligned DMA rings.

---

## Section II: Workload Fit, Tiling & Scale

### Q7. How does a 144 x 144 crossbar run large transformer models?
Larger GEMM layers tile onto 144 x 144 optical passes using on-die SRAM (`URAM288` / `BRAM36`):
- Hidden dimension 1,152 (Gemma-class) maps onto `8 x 144` passes (`165,888` MACs/row), closed at 250 MHz in Full-SoC V2.5 and endurance-tested across `134,161,920` optical MACs (`808` rows).
- `V3.0 TITAN` expands on-die storage to `32` URAM288 (`50%` of K26) + `32` BRAM36 for persistent weight caching on 2,048-8,192+ layers.

### Q8. Which operators execute optically versus in digital silicon?
- **Optical Crossbar (`VIPPO`):** High-density linear projections (Q/K/V/O, FFN/MLP GEMMs, dense vision transforms).
- **Digital Silicon (`xck26` PL/PS):** Tile scheduling, INT4/INT8/FP8 quantization, Linear/ReLU/Piecewise SiLU activations, CRC32/EMI checks, `Mod-360` thermal tracking, and laser gating.

### Q9. How does OXPU handle LLM prefill, decode, vision, and scientific workloads?
- **Prefill & Batched Inference:** Multi-token GEMMs amortize E/O/E conversion energy across 144 x 144 passes.
- **Autoregressive Decode:** On-die `32 URAM288 + 32 BRAM36` residency reduces repetitive PCIe weight reloads.
- **Scientific Computing:** Low-bitwidth / mixed-precision dense linear algebra benefits from sub-4 W control power.

### Q10. Do DAC and ADC conversions negate optical energy savings?
OXPU addresses E/O/E overhead across three mechanisms together:
1. High on-die SRAM weight reuse (`165,888` MACs/row at 1,152-dim).
2. Native INT4 / INT8 / FP8 quantization with 112G PAM4 Gray-coded telemetry.
3. **Zero-Skip Dynamic Optical Sparsity (`250 MHz` Closed, `30/30` SDF):** Hardware zero/deadband classifier and 1-cycle VCSEL power gate cut logic dynamic power `42.9%-53.6%` (`0.056 W` -> `0.026 W`) and VCSEL laser duty `50.0%-62.5%` with `0 LSB` error.

### Q11. Why prototype Rev 1 on Kria K26 (`PCIe Gen2 x4`) before an ASIC tape-out?
Closing `250 MHz` timing (`WNS +0.079 ns`), `80/80` Gate-Level SDF, `12/12` `RV64` firmware parity, and Rev 1 bare PCB fabrication on K26 proves system determinism before multi-million-dollar ASIC NRE. Because the `288-bit` Dual-Rail AXI4-Stream & `LSS-6D` ABI are controller-agnostic, swapping Gen-2 to PCIe Gen4/Gen5 x8-x16 lifts host link bandwidth `8x-16x` without redesigning the optical core.

### Q12. Is V3.0 TITAN verified post-route on K26, and how does it scale?
Yes. In **Vivado 2026.1 Post-Route P&R** across all 12 K26 clock regions (`X0Y0..X2Y3`), **V3.0 TITAN (`8` clusters, `352` DSP48E2, `32` URAM288, `32` BRAM36, `896 Gbps` 8x112G optical capacity)** uses `22,494` LUTs (`19.21%`) and `25,133` FFs (`10.73%`), leaving `80.79%` of LUTs free, with `0` DRC errors, `0` hold violations (`WHS +0.055 ns`), **`143.37 MHz` achieved PL Fmax** (`WNS -0.308 ns` vs `150.0 MHz`, `513.8 Gbps` achieved PL throughput), `8/8` XSim stress PASS, and `0.849 W` (25 C) / `1.239 W` (75 C) thermal dissipation. A 1-stage broadcast pipeline cut in Rev-2 restores `250 MHz` PL closure across all 8 clusters before Gen-2 PCIe Gen4/5 multi-card rack scaling.

---

## Section III: Verification Rigor & Readiness

### Q13. What is verified today versus in physical bring-up?

| Verification Domain | Verified Today (Signed Off) | Active Physical Bring-Up |
| :--- | :--- | :--- |
| **Control Silicon (`xck26`)** | Full-SoC V2.5 (`250 MHz`, `WNS +0.079 ns`, `0/51,685` fail), `300 MHz` bridge, Zero-Skip (`+0.329 ns`), Self-Healing (`+1.475 ns`), V3.0 TITAN P&R (`143.37 MHz`, `0` DRC) | Live JTAG / `xmutil` load onto physical KV260 hardware |
| **Gate-Level SDF & Firmware** | `80/80` 7-suite SDF Slow/Fast + `30/30` Zero-Skip SDF + `30/30` Self-Healing SDF + `44/44` RTL + `12/12` `RV64IMAC` QEMU | Physical SPI DAC/ADC waveform capture against real optical heaters |
| **Carrier Hardware (Rev 1)** | Bare 4-layer FR-4 PCB fabricated; PCI-SIG Gen2 impedance & IPC-2152 via resonance (`> 6.8 GHz`) passed | Bare-board screening, power-first staged SMT assembly & scope bring-up |
| **850 nm Photonic Layer** | Flip-Chip GDSII (`200 mm` `Si3N4`) + cycle-accurate VIPPO Optical Twin closed across all SDF suites | Flip-Chip optical coupling characterization & closed-loop 850 nm bench AI execution |

### Q14. Why require Post-Route Gate-Level SDF Slow and Fast sign-off?
Behavioral RTL assumes zero routing delay and ideal clock skew. Running `write_verilog -mode timesim` + `write_sdf` at both **Slow (`-sdfmax`)** and **Fast (`-sdfmin`)** routed corners with GSR initialization verifies thermal tracking, sparsity gating, failover quarantine, and tamper quench under real FPGA wire delays.

### Q15. What role does the VIPPO Optical Twin play before bench coupling?
The cycle-accurate HDL **VIPPO Optical Twin** models 4-district laser gating, *dn/dT* phase drift across 25 to 75 C (`> 2,590 deg`), automatic `360-deg` flyback, and fault injection inside XSim against the routed netlist so firmware and RTL converge before benchtop optical runs.

### Q16. What are the staged bring-up gates for the fabricated Rev 1 PCB?
1. Bare-board continuity, short/open checks, and plane resistance screening.
2. Staged power-first SMT isolating digital rails from low-noise analog/RX rails before populating optical/K26 modules.
3. Kria KV260 `Bootgen v2026.1` `xmutil` / JTAG register handshake and SPI DAC/ADC test.
4. Coupled 850 nm optical alignment, `PRBS-31` BER validation, and closed-loop inference runs.

---

## Section IV: Foundry, Yield & Economics

### Q17. How does VIPPO ensure foundry capacity and supply resilience?
Separating passive `200 mm` Si3N4 waveguides from commodity `850 nm` VCSEL arrays and standard Kria/ASIC control packaging avoids single-fab III-V monolithic bottlenecks and uses commercial silicon-photonics MPW/pilot lines.

### Q18. How do wafer yield, Flip-Chip assembly, and self-test work?
VIPPO avoids multiplicative compound yield loss via Known-Good-Die (KGD) decoupling: passive `200 mm` dies and `850 nm` VCSEL arrays are screened independently prior to Flip-Chip mating, then validated over PCIe via the on-chip `PRBS-31` `112G PAM4` BER engine and IEEE 802.3 CRC32 checks.

### Q19. Does OXPU require liquid cooling?
No. Vivado 2026.1 multi-corner thermal analysis confirms standard air-cooled operation:
- **Full-SoC V2.5:** `2.902-2.958 W` at 25 C (*T*<sub>j</sub> = 31.9 C), `3.094 W` at 55 C rack (*T*<sub>j</sub> = 60.7 C), and `3.645 W` at 75 C still air (`0 LFM`, *T*<sub>j</sub> = 98.3 C < 100 C trip).
- **V3.0 TITAN (8 Clusters):** `0.849 W` (*T*<sub>j</sub> = 27.0 C) at 25 C and `1.239 W` (*T*<sub>j</sub> = 82.9 C) at 75 C (`25%` toggle).

### Q20. How do BOM cost and margins scale from Rev 1 to Gen-2?
Rev 1 uses MPW shuttles, off-the-shelf K26 SoM, and FR-4 assembly to bound early burn; dedicated 200 mm multi-hundred-die wafer lots amortize photonic masks in pilot runs, while Gen-2 consolidates discrete regulators/drivers into integrated PMICs and a volume structured ASIC/FPGA controller.

### Q21. Why sequence FPGA closure and bare PCB fabrication before wafer runs?
Verifying 250 MHz timing closure, Gate-Level SDF Slow/Fast, `RV64` firmware parity, and Rev 1 FR-4 signal integrity first ensures optical wafer spend scales onto tested digital infrastructure.

---

## Section V: Software, Failover & Operations

### Q22. How does OXPU integrate with PyTorch, ONNX, and standard Linux?
Ships as a Kria `xmutil` / UIO user-space package (`.dtsi` Device Tree Overlay, `.bit.bin`, `shell.json`) with `64B`-aligned Zero-Copy DMA rings (`LSS-6D`) offloading linear projections while falling back to CPU/GPU for unsupported ops.

### Q23. How portable is the firmware beyond ARM Cortex-A53?
`PhotonX-OS` executes across both ARM Cortex-A53 and 64-bit RISC-V `RV64IMAC` (`12/12 PASS` on QEMU `11.1.0` matching SDF 14-bit DAC codes bit-for-bit).

### Q24. Do ML engineers manage optical phase or heater calibration?
No. `14-bit Mod-360` thermal tracking, automatic `360-deg` flyback, `Zero-Skip` district gating, and channel failover run autonomously in 250 MHz hardware and `PhotonX-OS`.

### Q25. How does LightForge handle channel faults and Self-Healing failover?
Beyond 32-district autonomy (`V3.0 TITAN`), bounded DMA watchdogs, and real-time `PRBS-31` BER telemetry, HOCS verified **Self-Healing Optical Failover (`09`, 250 MHz `WNS +1.475 ns`, `65` LUTs, `30/30` SDF Slow/Fast PASS)**: any single, dual, or triple BER/thermal channel fault is quarantined within `1` clock cycle (`4.0 ns`), its laser bias zeroes immediately, and live streaming payloads circularly remap onto healthy neighbor districts with zero drop (`4/4` catastrophic faults force immediate `0000` dark fail-safe + `Ring -1` interrupt).

---

## Section VI: Hardware Security & Multi-Tenancy

### Q26. How does HOCS Aegis differ from software firewalls?
OS firewalls operate in microseconds/milliseconds and miss physical bus faults. **HOCS Aegis** enforces zero-trust in 250 MHz silicon: challenge-response lock (`128/128` forged keys blocked), **AMD IDF** physical enclave isolation (`0` cells in Silicon Moat separating `4,129-4,207` Red cells from `23,474` Black cells), and `1`-cycle (`4.0 ns`) hardware laser quench verified closed in Post-Route SDF.

### Q27. How does physical enclave isolation support multi-tenant AI?
Authentication state and optical gate authority sit inside an isolated floorplan partition behind an empty silicon moat (`0` crossing cells), paired with **Ring -1** hardware PMP/EL3 separation that traps illegal kernel/user CSR or memory probes (`12/12` QEMU `RV64` trap pass).

### Q28. What hardware safeties govern tampers, stalls, and over-temperature?
Unauthenticated commands, CRC32 mismatches, Dead-Bus/Saturation faults, watchdog timeouts, or thermal threshold crossings assert unconditional `1`-cycle laser quench (overriding `Zero-Skip` and failover muxes), notify `Ring -1` / host via interrupt, and enforce `< 100 C` thermal cutoff.

---

## Section VII: Market, CPO & Anti-Clone Moat

### Q29. What are the initial target workloads and deployments?
Power-capped enterprise/edge inference racks (`< 4 W` control SoC), transformer linear-projection / vision nodes (`d_model >= 1152`), and sovereign or confidential deployments requiring physical silicon moat isolation (`IDF`) and hardware quench.

### Q30. Is Co-Packaged Optics (CPO) a threat or a tailwind?
An industrial tailwind: hyperscaler CPO targets passive switch-to-switch packet transport while leaving matrix math in electronic transistors. **OXPU** uses photonics for the matrix compute transform itself while benefiting directly from industry investment in `850 nm` VCSEL arrays and `200 mm` `Si3N4` packaging ecosystems.

### Q31. What lowers customer adoption friction?
Standard PCIe carrier form factor, standard air-cooled rack thermal envelope (`<= 75 C` ambient), standard Linux `xmutil`/UIO interfaces, and ARM64 + `RV64` portability.

### Q32. Why cannot a competitor clone OXPU from this public repo?
Replication requires four coupled proprietary layers intentionally absent here:
1. Proprietary electro-optic waveguide thicknesses/materials and Flip-Chip GDSII geometry (plus filed National Patent, PCT planned).
2. Closed-loop fixed-point PID gains, DAC calibration curves, and internal failover firmware tables.
3. Synthesizable RTL modules, `.xdc` IDF isolation constraints, and register offsets in `CodeTheEagle/HocsIntegrated`.
4. Full-stack timing closure + `PhotonX-OS` DMA scheduling + isolated analog/digital PCB power delivery.

---

## Section VIII: Team, Risks & NDA Data Room

### Q33. Who are the founders, and what is the current stage?
**HOCS Integrated** (*Beyond Silicon.*) is Pre-Seed / Pre-Incorporation, co-founded by Muhammed Yusuf Çobanoğlu (CEO, [yusuf@hocsintegrated.com](mailto:yusuf@hocsintegrated.com)), Sinan Taşdelen (COO), Mikail Yusuf Urğun (CSO), and Mert Poyraz Akcan (CTO) ([hocsintegrated.com/ekip.html](https://hocsintegrated.com/ekip.html)).

### Q34. What are the milestone-gated execution phases?
- **Completed (Phase 1):** `250 MHz` Full-SoC V2.5 (`WNS +0.079 ns`), `300 MHz` (`86.4 Gbps`) bridge, `80/80` + `30/30` Zero-Skip + `30/30` Self-Healing SDF, `V3.0 TITAN` 12-region post-route P&R (`143.37 MHz` Fmax, `0` DRC, `8/8` XSim), `12/12` `RV64` QEMU, National patent filed, bare Rev 1 FR-4 PCB fabricated.
- **Active (Phase 2):** Power-first SMT assembly on Rev 1 bare PCB, live KV260 JTAG/`xmutil` bring-up, SPI DAC/ADC telemetry.
- **Next (Phase 3):** `850 nm` VCSEL + `Si3N4` Flip-Chip optical coupling, closed-loop bench AI execution, and international PCT filing.
- **Scale-Out (Phase 4-5):** Rev-2 pipelined 250 MHz TITAN + PCIe Gen4/Gen5 card and multi-card `4U` optical node meshes.

### Q35. What are the main remaining technical risks?

| Remaining Risk Area | Honest Engineering Challenge | Concrete HOCS Mitigation Strategy |
| :--- | :--- | :--- |
| **Optical Coupling & Loss** | Physical Flip-Chip alignment and VCSEL-to-`Si3N4` coupling govern real link margin | Pre-screened KGD assembly, vertical `VIPPO` coupling, and built-in `PRBS-31` BER telemetry |
| **Analog SNR vs. Quantization** | Photodiode/TIA noise must stay inside digital quantization budget | Differential Dual-Rail common-mode rejection + `<= +/- 0.08 deg` lock + isolated analog rails |
| **Host vs. Fabric Bandwidth** | Rev-1 PS-GTR Gen2 x4 (`1.6-1.8 GB/s`) is narrower than internal PL fabric (`72-896 Gbps`) | `32 URAM288` on-die caching + unchanged `288b` AXI / `LSS-6D` ABI for Gen-2 PCIe Gen4/5 host migration |

### Q36. What is inside the Private NDA Data Room?
`CodeTheEagle/HocsIntegrated` holds synthesizable Verilog RTL, `.xdc` constraints, Flip-Chip GDSII layouts, 4-layer Rev 1 PCB Gerbers/BOM/schematics, `Bootgen` `.bit`/`.xsa` images, raw Vivado reports, and `PhotonX-OS` / `LSS-6D` source code. Contact [yusuf@hocsintegrated.com](mailto:yusuf@hocsintegrated.com) for read-only NDA access.

---

## Section IX: Commercialization, 24-Month Execution & Governance

### Q37. How is silicon used differently between Rev 1 and Gen-2 cards?
**Rev 1** uses an off-the-shelf AMD Kria K26 SoM (`xck26`) paired with a fabricated 4-layer FR-4 carrier PCB and the passive `200 mm Si3N4` + `850 nm VCSEL` VIPPO optical interposer. This validates closed-loop optical physics and `Mod-360` thermal tracking without spending millions on an initial custom digital CMOS ASIC spin. **Gen-2** keeps the identical `288-bit` AXI4-Stream & `LSS-6D` ABI while upgrading the digital host controller to a high-transceiver PCIe Gen4/Gen5 FPGA or structured CMOS ASIC running Rev-2 pipelined 8-cluster TITAN at `250 MHz`.

### Q38. What is HOCS Integrated's business and go-to-market model?
Commercialization steps cleanly through three revenue tiers: (1) **Paid Evaluation Kits & NRE Pilots** (`Gen-1` cards running standard Linux `xmutil` + PyTorch/ONNX offload for lighthouse server OEMs and sovereign labs); (2) **Commercial Accelerator Cards (`Gen-2`)** shipped in PCIe form factors backed by `200 mm` pilot wafer runs; and (3) **High-Margin Subsystem / Architecture Licensing** of `VIPPO` crossbar, `Mod-360`, `Zero-Skip`, `Self-Healing`, and `HOCS Aegis` IP blocks.

### Q39. Which foundry, OSAT, and EDA partnerships matter most over 24 months?
Four priority ecosystem pillars accelerate time to volume: (1) `200 mm CMOS-compatible Si3N4` silicon-photonics MPW foundries; (2) KGD opto-electronic Flip-Chip OSAT partners experienced in `850 nm` VCSEL alignment; (3) enterprise photonic/thermal EDA & Gen-2 ASIC toolchain providers; and (4) 2-3 Tier-1 server OEM or cloud infrastructure partners for pilot rack qualification.

### Q40. What are the concrete 24-month technical and customer milestones?
Months 1-6 close power-first Rev 1 PCB SMT assembly, KV260 `xmutil` boot, and SPI DAC/ADC telemetry; Months 7-12 deliver coupled `850 nm` bench characterization and `200 mm Si3N4` MPW tape-out; Months 13-18 achieve coupled optical GEMM AI execution on returned MPW dies alongside Rev-2 `250 MHz` TITAN closure; Months 19-24 sample Gen-2 PCIe Gen4/Gen5 cards inside external evaluation testbeds. Full table: [16-Pillar Diligence Dossier](INSTITUTIONAL_DILIGENCE_DOSSIER.md#13-24-month-milestones--concrete-deliverables).

### Q41. How do you manage capital efficiency and financial projections?
All EDA closure (`250 MHz` V2.5, `140/140` SDF Slow/Fast, `V3.0 TITAN` 12-region P&R) and Rev 1 bare-PCB fabrication were achieved via bootstrapped discipline before raising institutional capital or burning ASIC masks. Current cash, burn scenarios, BOM trajectories, and 1-, 2-, and 5-year financial models are furnished confidentially under mutual NDA rather than publishing speculative revenue tables publicly.

### Q42. What are the realistic long-term exit or scale pathways?
Three durable outcomes align with deep-tech semiconductor investors: (1) strategic acquisition by major AI accelerator, networking CPO, or hyperscale silicon leaders integrating low-power optical compute tiles; (2) architectural IP licensing across Tier-1 semiconductor vendors; or (3) scaling into an independent optical-electronic interconnect & compute hardware supplier for air-cooled data centers.

### Q43. What non-technical or organizational gaps remain honestly open?
Beyond physical optical bench coupling and Rev-1 PCIe Gen2 host throughput limits, HOCS is transparent about organizational maturity gaps: we are pre-incorporation with 4 core engineering founders and intentionally seek institutional incubator/investor support to formalize corporate entity governance, lock multi-project wafer (MPW) and OSAT supply slots, and expand senior packaging & bring-up headcount.

### Q44. How are corporate governance and foundry IP access structured?
All public materials strictly follow a black-box disclosure model. Formal incorporation and IP assignment agreements align cleanly with Pre-Seed institutional onboarding, while external third-party partners receive compartmentalized NDA access: foundries see only passive optical reticle geometry, OSATs see Flip-Chip bond maps, and software partners see `xmutil`/`LSS-6D` user-space interfaces rather than the combined end-to-end crown jewels (`CodeTheEagle/HocsIntegrated`).
