# Investor & Technical Due-Diligence FAQ (OXPU & Project LightForge)

This 65-question institutional diligence reference addresses hardware physics, scalability, foundry yield, verification rigor, IP protection, 24-month milestones, and commercialization for **HOCS Integrated's OXPU** and **Project LightForge**.

> **IP Firewall & Anti-Clone Notice:** Quantitative benchmarks below come from **AMD Xilinx Vivado 2026.1**, **Vivado XSim Post-Route Gate-Level SDF**, and **QEMU 11.1.0 (`RV64IMAC`)** sign-off runs. Proprietary photonic material stacks and thicknesses, GDSII cell geometry, RTL module/signal names, control coefficients, register offsets, Pblock coordinates, and board schematics remain inside our private repository (`CodeTheEagle/HocsIntegrated`) under mutual NDA.

### Section Index
- **Section I: Core Physics & Differentiation:** [Q1](#q1-how-is-hocs-integrated-different-from-gpus-tpus-or-cmos-ai-asics) &middot; [Q2](#q2-why-850-nm-vcsel-and-200-mm-si3n4-vippo-instead-of-monolithic-1550-nm-inp-photonics) &middot; [Q3](#q3-how-does-oxpu-maintain-ai-accuracy-against-optical-noise-and-quantization) &middot; [Q4](#q4-what-happens-when-the-photonic-chip-heats-up-25-to-75-c) &middot; [Q5](#q5-why-vertical-co-packaging-vippo-instead-of-pluggable-or-edge-coupled-optics) &middot; [Q6](#q6-how-are-optical-and-electronic-pipeline-stages-balanced)
- **Section II: Workload Fit, Tiling & Scale:** [Q7](#q7-how-does-a-144-x-144-crossbar-run-large-transformer-models) &middot; [Q8](#q8-which-operators-execute-optically-versus-in-digital-silicon) &middot; [Q9](#q9-how-does-oxpu-handle-llm-prefill-decode-vision-and-scientific-workloads) &middot; [Q10](#q10-do-dac-and-adc-conversions-negate-optical-energy-savings) &middot; [Q11](#q11-why-prototype-rev-1-on-kria-k26-pcie-gen2-x4-before-an-asic-tape-out) &middot; [Q12](#q12-is-v30-titan-verified-post-route-on-k26-and-how-does-it-scale)
- **Section III: Verification Rigor & Readiness:** [Q13](#q13-what-is-verified-today-versus-in-physical-bring-up) &middot; [Q14](#q14-why-require-post-route-gate-level-sdf-slow-and-fast-sign-off) &middot; [Q15](#q15-what-role-does-the-vippo-optical-twin-play-before-bench-coupling) &middot; [Q16](#q16-what-are-the-staged-bring-up-gates-for-the-fabricated-rev-1-pcb)
- **Section IV: Foundry, Yield & Economics:** [Q17](#q17-how-does-vippo-ensure-foundry-capacity-and-supply-resilience) &middot; [Q18](#q18-how-do-wafer-yield-flip-chip-assembly-and-self-test-work) &middot; [Q19](#q19-does-oxpu-require-liquid-cooling) &middot; [Q20](#q20-how-do-bom-cost-and-margins-scale-from-rev-1-to-gen-2) &middot; [Q21](#q21-why-sequence-fpga-closure-and-bare-pcb-fabrication-before-wafer-runs)
- **Section V: Software, Failover & Operations:** [Q22](#q22-how-does-oxpu-integrate-with-pytorch-onnx-and-standard-linux) &middot; [Q23](#q23-how-portable-is-the-firmware-beyond-arm-cortex-a53) &middot; [Q24](#q24-do-ml-engineers-manage-optical-phase-or-heater-calibration) &middot; [Q25](#q25-how-does-lightforge-handle-channel-faults-and-self-healing-failover)
- **Section VI: Hardware Security & Multi-Tenancy:** [Q26](#q26-how-does-hocs-vexis-differ-from-software-firewalls) &middot; [Q27](#q27-how-does-physical-enclave-isolation-support-multi-tenant-ai) &middot; [Q28](#q28-what-hardware-safeties-govern-tampers-stalls-and-over-temperature)
- **Section VII: Market, CPO & Anti-Clone Moat:** [Q29](#q29-what-are-the-initial-target-workloads-and-deployments) &middot; [Q30](#q30-is-co-packaged-optics-cpo-a-threat-or-a-tailwind) &middot; [Q31](#q31-what-lowers-customer-adoption-friction) &middot; [Q32](#q32-why-cannot-a-competitor-clone-oxpu-from-this-public-repo)
- **Section VIII: Team, Risks & NDA Data Room:** [Q33](#q33-who-are-the-founders-and-what-is-the-current-stage) &middot; [Q34](#q34-what-are-the-milestone-gated-execution-phases) &middot; [Q35](#q35-what-are-the-main-remaining-technical-risks) &middot; [Q36](#q36-what-is-inside-the-private-nda-data-room)
- **Section IX: Commercialization, 24-Month Execution & Governance:** [Q37](#q37-how-is-silicon-used-differently-between-rev-1-and-gen-2-cards) &middot; [Q38](#q38-what-is-hocs-integrateds-business-and-go-to-market-model) &middot; [Q39](#q39-which-foundry-osat-and-eda-partnerships-matter-most-over-24-months) &middot; [Q40](#q40-what-are-the-concrete-24-month-technical-and-customer-milestones) &middot; [Q41](#q41-how-do-you-manage-capital-efficiency-and-financial-projections) &middot; [Q42](#q42-what-are-the-realistic-long-term-exit-or-scale-pathways) &middot; [Q43](#q43-what-non-technical-or-organizational-gaps-remain-honestly-open) &middot; [Q44](#q44-how-are-corporate-governance-and-foundry-ip-access-structured)
- **Section X: Deep Photonic Physics, Packaging Reliability & Hardware Telemetry:** [Q45](#q45-how-does-the-144-x-144-optical-link-budget-handle-splitting-loss-and-target-enob) &middot; [Q46](#q46-how-is-mode-field-diameter-mfd-mismatch-bridged-between-850-nm-vcsels-and-si3n4-waveguides) &middot; [Q47](#q47-how-does-oxpu-suppress-optical-back-reflections-mode-hopping-and-rin-degradation-in-850-nm-vcsels) &middot; [Q48](#q48-what-are-the-optical-trade-offs-of-850-nm-for-si3n4-transparency-silicon-photodetectors-and-sidewall-scattering) &middot; [Q49](#q49-how-is-thermal-crosstalk-isolated-across-adjacent-heaters-in-a-dense-144-x-144-array) &middot; [Q50](#q50-does-mod-360-automatic-360-deg-flyback-cause-data-loss-or-pipeline-stalls-during-matrix-execution) &middot; [Q51](#q51-do-reported-2902-w-v25-and-1239-w-titan-power-figures-include-external-dacadc-and-vcsel-drivers) &middot; [Q52](#q52-how-do-112g-pam4-snr-and-ber-relate-to-analog-ai-inference-accuracy) &middot; [Q53](#q53-do-zero-skip-laser-gating-and-self-healing-failover-introduce-unpredictable-latency-jitter) &middot; [Q54](#q54-how-does-vippo-achieve-passive-alignment-in-volume-manufacturing-without-costly-active-alignment) &middot; [Q55](#q55-how-does-packaging-manage-cte-mismatch-across-gaas-vcsels-si3n4-dies-and-underfill-over-25-to-75-c) &middot; [Q56](#q56-how-are-optical-wafer-level-testing-wlt-and-known-good-die-kgd-screening-handled-before-dicing) &middot; [Q57](#q57-how-are-channel-to-channel-insertion-loss-variations-calibrated-across-all-144-lanes-in-production) &middot; [Q58](#q58-who-requires-40-ns-hardware-laser-quench-and-ring--1-security-defensesovereign-sectors-or-commercial-cloud) &middot; [Q59](#q59-why-use-polarization-locked-single-mode-850-nm-vcsels-instead-of-multi-mode-arrays) &middot; [Q60](#q60-how-does-oxpu-achieve-high-int8-inference-accuracy-within-a-5-bit-class-analog-optical-enob) &middot; [Q61](#q61-given-si3n4s-lower-thermo-optic-coefficient-dndt-do-micro-heaters-consume-excessive-power) &middot; [Q62](#q62-do-hocs-vexis-6-layer-security-checks-or-pcie-transfers-stall-the-optical-pipeline) &middot; [Q63](#q63-why-do-16-active-36-x-36-sub-crossbars-use-1152-tias-in-full-parallel-mode-versus-288-tias-in-41-edge-mode) &middot; [Q64](#q64-what-engineering-problems-does-phi-wave-golden-ratio-phi--1618034-and-f12--144-geometry-solve) &middot; [Q65](#q65-how-do-hocs-modulo-zero-skip-rx-tia-bias-gating-and-4-bit-optical-dac-scaling-work-together)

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

### Q26. How does HOCS Vexis differ from software firewalls?
OS firewalls operate in microseconds/milliseconds and miss physical bus faults. **HOCS Vexis** enforces zero-trust in 250 MHz silicon: challenge-response lock (`128/128` forged keys blocked), **AMD IDF** physical enclave isolation (`0` cells in Silicon Moat separating `4,129-4,207` Red cells from `23,474` Black cells), and `1`-cycle (`4.0 ns`) hardware laser quench verified closed in Post-Route SDF.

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
Commercialization steps cleanly through three revenue tiers: (1) **Paid Evaluation Kits & NRE Pilots** (`Gen-1` cards running standard Linux `xmutil` + PyTorch/ONNX offload for lighthouse server OEMs and sovereign labs); (2) **Commercial Accelerator Cards (`Gen-2`)** shipped in PCIe form factors backed by `200 mm` pilot wafer runs; and (3) **High-Margin Subsystem / Architecture Licensing** of `VIPPO` crossbar, `Mod-360`, `Zero-Skip`, `Self-Healing`, and `HOCS Vexis` IP blocks.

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

---

## Section X: Deep Photonic Physics, Packaging Reliability & Hardware Telemetry

### Q45. How does the 144 x 144 optical link budget handle splitting loss and target ENOB?
Passively splitting `1:144` and recombining `144:1` in single-mode waveguides incurs a double `10*log10(144) = 21.58 dB` Liouville reciprocity penalty (`45.47 dB` cell loss, collapsing ENOB to `0.00 bits`). OXPU resolves this by partitioning the `144 x 144` matrix into **`16` quadrant sub-crossbars of `36 x 36`** (`1:36` = `15.56 dB` split) and summing `36` miniature crosspoint PIN photodiodes per sub-bank across **two `18`-diode half-bank shunt-feedback TIAs** in the electrical photocurrent domain via Kirchhoff's Current Law (`0 dB` optical combiner loss) with Bank A / Bank B balanced RIN cancellation (`22 dB` CMRR). A 2D Laplace solve across the `14.7493 um` pitch extracts **`57.81 fF` total half-bank input load** (`36.00 fF` PDs + `20.93 fF` wire + `0.88 fF` pad), giving **`21.29 GHz` `-3 dB` TIA bandwidth** (`> 20.125 GHz` needed) and an **`88.8 mV` `28.75 Gbps NRZ` eye** in `Ngspice 45.2` ([`12`](../reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)). Driven by `3.0 mW` polarization-locked (`OPSR = 20 dB`) single-mode `850 nm` VCSELs at the **`4.14 Tb/s` (`144 x 28.75 Gbps`)** floor, each sub-bank achieves `17.87 dB` cell loss, `1.765 mW` column power, `3.22 uA_rms` noise, `33.51 dB` SNR, and **`5.27 bits` simulated ENOB** (`4.55 bits` for the Gen-3 `16.13 Tb/s` / `112G PAM4` `9`-PD quarter-bank target; [`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).

### Q46. How is Mode-Field Diameter (MFD) mismatch bridged between 850 nm VCSELs and Si3N4 waveguides?
Under `VIPPO` vertical Flip-Chip co-packaging, optical spot-size conversion between the 850 nm VCSEL output beam and the `Si3N4` waveguide mode is handled by a vertical mode-matching coupler geometry on the `200 mm` photonic reticle (exact layer parameters and dimensions protected under NDA). Where external edge-coupled fiber I/O is used for auxiliary test ports or card-to-card scale-out, inverted-taper spot-size converters (SSCs) expand the waveguide MFD to relax mechanical alignment tolerances.

### Q47. How does OXPU suppress optical back-reflections, mode-hopping, and RIN degradation in 850 nm VCSELs?
VCSELs are sensitive to optical feedback into the laser cavity. OXPU suppresses Fresnel back-reflections using angled coupling interfaces, index-matched underfill and anti-reflection coatings, and non-normal facet geometry so reflected light does not feed back into the VCSEL aperture to trigger mode-hopping. System-wide, paired Bank A / Bank B differential signaling cancels common-mode Relative Intensity Noise (RIN) and slow bias drift prior to digital accumulation.

### Q48. What are the optical trade-offs of 850 nm for Si3N4 transparency, silicon photodetectors, and sidewall scattering?
Choosing 850 nm over 1310/1550 nm exchanges slight sidewall scattering trade-offs for three major manufacturing wins: (1) high-volume datacom 850 nm VCSEL arrays already ship with mature wafer-level KGD screening, avoiding single-fab III-V laser wafer bonding; (2) `Si3N4` remains optically transparent at 850 nm (whereas silicon waveguides absorb below ~1100 nm); and (3) standard silicon photodetectors directly absorb 850 nm light without costly Ge or InGaAs integration. Higher Rayleigh sidewall scattering at shorter wavelengths is mitigated via low-loss `200 mm` CMOS-compatible `Si3N4` foundry flows and short on-die optical propagation lengths.

### Q49. How is thermal crosstalk isolated across adjacent heaters in a dense 144 x 144 array?
`CalculiX 2.21` 3D steady-state `*HEAT TRANSFER` FEA at `20 um` waveguide pitch proves neighbor thermal coupling is **`0.60%` (`+0.25 C`)** without a trench and **`0.45%` (`+0.19 C`)** with a deep air isolation trench under a `3.0 mW` heater load ([`12`](../reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)). Feeding this exact coupling matrix into a full `288`-state (`144`-loop) discrete closed-loop state-space eigenvalue solver yields a maximum Z-plane spectral radius of **`|z|_max = 0.94851 < 1.00000`** (`0.96213 < 1.00000` even at `20.0%` extreme crosstalk), proving unconditional MIMO stability without multi-loop SISO oscillation ([`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).

### Q50. Does `Mod-360` automatic 360-deg flyback cause data loss or pipeline stalls during matrix execution?
In the digital `Mod-360` hardware loop, modulo-`2pi` wrapping is deterministic across all 14-bit actuator words. On physical silicon, because thermo-optic heaters exhibit microsecond-scale thermal decay constants, blind resets mid-pass would disturb live optical phase. Flyback transitions are therefore scheduled during inter-tile blanking windows between matrix passes, while unexpected asynchronous thermal excursions are masked without frame loss by the 1-cycle (4.0 ns) `Self-Healing` circular district failover.

### Q51. Do reported 2.902 W (V2.5) and 1.239 W (TITAN) power figures include external DAC/ADC and VCSEL drivers?
No. `2.902 W` (Full-SoC V2.5), `1.239 W` (TITAN Rev-1 at 75 C), and `1.046 W / 1.457 W` (TITAN Rev-2 `250.0 MHz` at `25 C / 75 C`, [`11`](../reports/11_v30_titan_rev2_250mhz_signoff.txt)) are Vivado 2026.1 post-route figures strictly for the `xck26` digital control plane. External E-O analog front-end power is explicitly modeled in `Ngspice 45.2` ([`12`](../reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)) at `24.07 mW/emitter` TX (`73.27 GHz` `-3 dB` BW) and `14.40 mW/TIA` RX (`21.29 GHz` `-3 dB` BW on the `57.81 fF` `18`-PD half-bank):
- **Mode A - Full-Parallel `16 x (36 x 36)` (`298.08 TOPS` `INT4` / `74.52 TOPS` `INT8` at `4.14 Tb/s`):** All `16` sub-crossbars fire concurrently (`16 x 36 = 576` sub-columns x `2` half-banks = **`1,152` RX TIAs = `16.59 W` RX** + **`576` quadrant SM-VCSELs = `13.86 W` TX**), totaling **`30.45 W` external E-O analog TDP at 100% dense duty** (`~14.2 W` typical under `Zero-Skip` sparsity, comfortably inside a `< 75 W` PCIe card envelope).
- **Mode B - `4:1` Column-Multiplexed Edge (`74.52 TOPS` `INT4` / `18.63 TOPS` `INT8`):** Time-sharing **`288` half-bank RX TIAs (`4.15 W` RX)** and **`144` TX drivers (`3.47 W` TX)** across the `4` quadrants cuts external E-O power `4x` to **`7.61 W` at 100% duty**.

### Q52. How do 112G PAM4 SNR and BER relate to analog AI inference accuracy?
OXPU separates high-speed digital transport from quantized analog accumulation. On high-speed interfaces, Gray-coded `112G PAM4` links execute continuous `PRBS-31` BER telemetry and single-cycle IEEE 802.3 CRC32 screening to catch digital bit errors immediately. Inside the analog optical matrix path, INT4/INT8 quantized neural networks tolerate bounded analog variance substantially better than general-purpose FP32 compute, while differential Bank A / Bank B subtraction and per-lane trim keep effective analog error within quantization noise bounds.

### Q53. Do `Zero-Skip` laser gating and `Self-Healing` failover introduce unpredictable latency jitter?
No. Both mechanisms operate as fixed-latency, 1-cycle (4.0 ns at 250 MHz) deterministic hardware state machines guarded by zero-loss skid buffering rather than variable software interrupts. Both passed `30/30` tests across Vivado Post-Route Gate-Level SDF Slow (`-sdfmax`) and Fast (`-sdfmin`) corners with zero dropped or reordered beats (`08`, `09`).

### Q54. How does VIPPO achieve passive alignment in volume manufacturing without costly active alignment?
Primary `VIPPO` assembly avoids sub-micron active fiber alignment by mating 850 nm VCSELs vertically via Flip-Chip micro-bumps, where solder surface tension combined with optical fiducials yields passive self-alignment within standard OSAT tolerances (`+/- 1 to 2 um`). Where external edge-coupled fiber I/O is incorporated for multi-card scale-out, passive silicon V-groove stops and inverted-taper spot-size converters replace active optical alignment.

### Q55. How does packaging manage CTE mismatch across GaAs VCSELs, Si3N4 dies, and underfill over 25 to 75 C?
`CalculiX 2.21` 3D thermo-mechanical FEA across `25 C -> 75 C` (`Delta-T = 50 K`) directly quantifies facet displacement and GaAs die stress ([`12`](../reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)): replacing an organic carrier (`0.226 um` facet slip, `25.57 MPa` GaAs von Mises stress) with a CTE-matched silicon submount (`3.2 ppm/K`) and passive silicon V-groove mechanical stop reduces 3D optical facet slip **`15x` down to `0.015 um` (`15 nm`)** with **`13.83 MPa` peak GaAs stress (`4.70x` mechanical factor of safety)**, holding passive coupling penalty negligible across the full `50 C` rack envelope.

### Q56. How are optical Wafer-Level Testing (WLT) and Known-Good-Die (KGD) screening handled before dicing?
Because `VIPPO` uses vertical surface coupling rather than pure edge-only I/O, Wafer-Level Testing is a core yield advantage: passive `200 mm Si3N4` wafers can be probed optically on-wafer prior to dicing, while high-volume 850 nm VCSEL emitters arrive pre-screened as KGD from datacom supply lines. For any auxiliary edge-coupled ports, standard etched facet trenches or 5% sacrificial surface tap gratings permit pre-dicing optical test, complemented post-bond by `Self-Healing` district quarantine.

### Q57. How are channel-to-channel insertion-loss variations calibrated across all 144 lanes in production?
During bring-up and Automated Test Equipment (ATE) screening over PCIe, built-in `PRBS-31` and reference calibration sweeps measure insertion loss and phase offset across all 144 optical lanes automatically. The controller computes per-channel DAC bias and gain trim constants and seals the calibration table inside `Ring -1` hardware-protected storage so host workloads observe uniform normalized weights.

### Q58. Who requires 4.0 ns hardware laser quench and Ring -1 security: defense/sovereign sectors or commercial cloud?
Defense, government, sovereign AI, and financial infrastructure operators treat physical `AMD IDF` silicon moat isolation (`0` crossing cells), hardware PMP sealing (`Ring -1`), and 4.0 ns hardware laser quench as explicit procurement requirements, making them strong early NRE and pilot customers. Commercial cloud and enterprise multi-tenant clusters receive those exact protections at virtually zero area or latency penalty (`<= 0.5%` overhead, 0 crossing cells).

### Q59. Why use polarization-locked single-mode 850 nm VCSELs instead of multi-mode arrays?
Standard multi-mode `850 nm` VCSELs excite higher-order spatial modes that incur severe coupling loss and modal speckle noise when launched into single-mode `Si3N4` waveguides. OXPU specifies oxide-relief / surface-grating **polarization-locked (`OPSR >= 20 dB`) single-mode `850 nm` VCSEL arrays (`3.0 mW` per emitter)** paired with an on-chip adiabatic `TE-pass` polarizer (`0.04 dB` insertion loss). Single-mode excitation eliminates modal noise, `16 x (36 x 36)` KCL sub-banking preserves `1.765 mW` aggregate column optical power without needing `> 10 mW` lasers, and paired Bank A / Bank B balanced detection cancels residual polarization-converted amplitude ripple ([`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).

### Q60. How does OXPU achieve high INT8 inference accuracy within a 5-bit-class analog optical ENOB?
Rather than relying on `> 8-bit` single-shot analog optical linearity, `PhotonX-OS` pairs **`Ring -1` sealed factory/ATE calibration (`G_cal`)** with **exact `256`-code `[-128..+127]` bit-sliced `INT8` decomposition** (`W = 16*W_hi + W_lo`, `X = 16*X_hi + X_lo`, where upper nibbles are signed `[-8..+7]` and lower nibbles are unsigned `[0..+15]`, preserving `X == 0 -> (0, 0)` dark channels for `ReLU` activations). Stationary weight lower nibbles are centered on Dual-Rail banks as `W_lo_s = W_lo - 8 in [-8..+7]` to prevent DC TIA clipping, and the exact product is reconstructed digitally via **`W @ X = 256*(W_hi @ X_hi) + 16*(W_hi @ X_lo) + 16*(W_lo_s @ X_hi) + (W_lo_s @ X_lo) + 8*(1_W @ X)`**, where `+8*(1_W @ X)` is a single digital column-sum (`sum_j X_{j,k} << 3`, verified across all `65,536` `256 x 256` pairs with `0 LSB` error in [`benchmarks/reproduce_oxpu_verification.py`](../benchmarks/reproduce_oxpu_verification.py)). Across `1,000` virtual dies at `4.14 Tb/s` (`5.27-bit` ENOB), this achieves **`99.760%` tensor cosine similarity** and **`97.80%` end-to-end 2-layer (`144->144 ReLU->10`) MLP classification accuracy vs `99.00%` exact digital `INT8`** ([`13`](../reports/13_optical_budget_montecarlo_and_mimo_pid_signoff.txt)).

### Q61. Given Si3N4's lower thermo-optic coefficient (`dn/dT`), do micro-heaters consume excessive power?
No, because OXPU strictly decouples **high-speed operand modulation** from **quasi-static thermal trim**. Fast `28.75 - 112 Gbps` tensor switching runs across the low-capacitance active EO stack (under NDA) and VCSEL TX drivers (`24.07 mW/lane`), never on thermal heaters. Deep air-trench-isolated micro-heaters (`~3.0 mW` nominal per active trim zone, `0.45%` neighbor crosstalk in `CalculiX 2.21` 3D FEA; [`12`](../reports/12_vippo_multiphysics_fea_and_spice_signoff.txt)) track only slow ambient rack drift via `Mod-360` auto-flyback.

### Q62. Do HOCS Vexis 6-layer security checks or PCIe transfers stall the optical pipeline?
Neither stalls the optical core during tiled GEMM execution. First, `HOCS Vexis` (`AMD IDF` `0` cross-moat cells, single-cycle IEEE 802.3 CRC32, `144-bit` key screening, and `Ring -1` PMP enforcement) executes **in parallel inside the timing-closed `250.0 MHz` (`4.0 ns`) pipeline** (`WNS +0.119/+0.135 ns`, [`03`](../reports/03_vexis_isolation_scorecard.txt)) with zero software serialization overhead. Second, stationary Transformer weights reside on-die inside `32` `URAM288` + `32` `BRAM36` SRAM banks (`V3.0 TITAN Rev-2` closed at `250.0 MHz` / `266.81 MHz` Fmax, `896.0 Gbps` internal PL scale, [`11`](../reports/11_v30_titan_rev2_250mhz_signoff.txt)), amortizing host PCIe transfers over thousands of local optical MAC passes.

### Q63. Why do 16 active 36 x 36 sub-crossbars use 1,152 TIAs in Full-Parallel Mode versus 288 TIAs in 4:1 Edge Mode?
Partitioning a `144 x 144` (`20,736`-crosspoint) matrix into `4 x 4 = 16` quadrant sub-crossbars of `36 x 36` creates `16 x 36 = 576` sub-columns (`4` vertical `36`-PD sub-columns per logical `144`-row output column), and splitting each `36`-PD sub-column into two `18`-PD (`57.81 fF`, `21.29 GHz`) half-banks yields **`576 x 2 = 1,152` half-bank TIA channels**:
- **Mode A (Full-Parallel Data-Center PCIe Card):** Instantiates all **`1,152` RX TIAs (`16.59 W`)** + **`576` quadrant SM-VCSELs (`13.86 W`)** = **`30.45 W` E-O analog TDP** (`~14.2 W` w/ `Zero-Skip`) to execute all `20,736` crosspoints concurrently (`298.08 TOPS` `INT4` / `74.52 TOPS` `INT8` at `4.14 Tb/s`) inside a `< 75 W` PCIe slot.
- **Mode B (`4:1` Multiplexed Edge Module):** Shares **`288` RX TIAs (`4.15 W`)** + **`144` VCSELs (`3.47 W`)** = **`7.61 W` E-O analog TDP** across the `4` vertical quadrants sequentially at `1/4` sustained throughput (`74.52 TOPS` `INT4` / `18.63 TOPS` `INT8`). Both modes can be verified directly via [`benchmarks/reproduce_oxpu_verification.py`](../benchmarks/reproduce_oxpu_verification.py).

### Q64. What engineering problems does Phi-Wave Golden-Ratio (`phi = 1.618034`) and `F12 = 144` geometry solve?
In [`GOLDEN_RATIO_PHOTONIC_ARCHITECTURE.md`](GOLDEN_RATIO_PHOTONIC_ARCHITECTURE.md) and [`14`](../reports/14_golden_ratio_phi_photonics_signoff.txt), three physical bottlenecks in `850 nm` integrated photonics are addressed via exact numerical solvers:
1. **Isolator-Free Facet Anti-Reflection (`2x2` Maxwell TMM):** An `F7 = 13`-stage `phi`-apodized sub-wavelength index taper (`1.07 um` length) suppresses `850 nm` Fresnel back-reflection from `-10.88 dB` (bare) and `-33.91 dB` (linear 13-step) down to **`-55.57 dB` (`<= -53.03 dB` across `25..75 C`)**, protecting `850 nm` VCSEL RIN stability without bulk Faraday isolators.
2. **Low-Loss Compact Waveguide Turns (`b = ln(phi)/(pi/2) = 0.306349`):** Golden-Euler logarithmic spiral transitions cut compact `R_eq = 25 um` `90-deg` bend mode-mismatch + radiation loss **`54.8x`** (`0.6381 dB -> 0.0116 dB / turn`).
3. **Aperiodic Thermal Bragg Destruction (`137.508 deg` Golden Angle):** Arranging `F12 = 144` active `3.0 mW` phase-shifter actuators in annular Vogel phyllotaxis suppresses periodic spatial Fourier Bragg resonance spikes by **`-11.48 dB` (`142.93 -> 10.16`)**, lowers peak steady-state temperature (`-0.33 C`), and improves MIMO thermal matrix conditioning (`cond(H): 41.26 -> 35.49`).

### Q65. How do `HOCS Modulo`, `Zero-Skip` RX TIA bias-gating, and `4-bit` optical DAC scaling work together?
1. **`HOCS Modulo` (`CRT/RRNS`):** Using four pairwise coprime `4`-bit moduli `m = {13, 15, 16, 17}` enables carry-free exact `15.69-bit` integer reconstruction (`53,040 / 53,040 -> 0 LSB` error) inside `5.27-bit` physical sub-banks, while adding redundant modulus `m_r = 19` catches `100.00%` of single-channel optical glitches in `4.0 ns` ([`MODULO_RNS_ARCHITECTURE.md`](MODULO_RNS_ARCHITECTURE.md), [`15`](../reports/15_modulo_rns_and_rx_tia_gating_signoff.txt)).
2. **`Zero-Skip` RX TIA Warm-Standby Bias-Gating:** Gating the TIA tail-current sleep switch (`14.40 mW` active -> `0.78 mW` warm-standby, `0.88 ns` wake time in `Ngspice 45.2`) alongside TX VCSELs cuts `1,152`-TIA full-parallel external E-O power from **`30.45 W` (`100%` dense) down to `12.72 W` (`60%` sparse)**.
3. **3-Tier Product Family (`4.14 Tb/s` Entry Floor -> `4x` Speedup):** `OXPU-Edge` operates at the `4.14 Tb/s` NRZ floor (`298.08 TOPS` `INT4` / `74.52 TOPS` `INT8`; `7.61 W` `4:1` mux), `OXPU-Core` carries `4-bit` Dual-Rail optical DAC nibbles at `28.75 Gbaud` on the same `21.29 GHz` RX for **`4x` compute speedup** (`1,192.32 TOPS` dense `INT4` / `298.08 TOPS` exact `INT8`), and `OXPU-Ultra` targets `16.13+ Tb/s` at `56 Gbaud` with `9-PD` quarter-bank peaked TIAs. All 9 math/physics checks run independently in [`benchmarks/reproduce_oxpu_verification.py`](../benchmarks/reproduce_oxpu_verification.py).
