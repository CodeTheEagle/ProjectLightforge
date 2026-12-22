# HOCS Modulo: Carry-Free Residue Arithmetic (`CRT / RRNS`) & `Mod-360` Phase Unification

**HOCS Modulo** unifies OXPU's phase-domain modulo control (`Mod-360`, wrapping `> 2,590 deg` of thermo-optic drift inside a bounded `2pi` actuator range) with **arithmetic-domain Residue Number System (RNS) computing** so `<= 5-bit` binary-encoded optical sub-banks (`5.27-5.28 bit` simulated ENOB) can execute **exact `15.69-bit` carry-free integer arithmetic**, detect single-channel analog glitches (`mod 19`), and **correct them in 1 pass with zero replay stall** (`d_min = 3` dual-parity `mod {19, 23}` **`RRNS-FEC`**).

> Related documents: [Optical Physics & VIPPO](OPTICAL_PHYSICS_AND_VIPPO.md) | [55 Architectural Innovations](FIFTY_FIVE_ARCHITECTURAL_INNOVATIONS.md) | [Open Reproducibility Script](../benchmarks/reproduce_oxpu_verification.py) | [Sign-Off Report 15](../reports/15_modulo_rns_and_rx_tia_gating_signoff.txt) | [16-Gate Report 18](../reports/18_fifty_five_innovations_and_16gate_signoff.txt)

---

## 1. Carry-Free Chinese Remainder Theorem (CRT) Optical Decomposition

Conventional analog photonic accelerators hit a hard precision wall around `4 - 6 bits` of physical ENOB: scaling to `16-bit` fixed-point or scientific/financial matrix ops normally forces either `16x` bit-serial slowdowns or unattainable `> 98 dB` analog SNR.

**HOCS Modulo** selects four pairwise coprime `<= 5-bit` binary-encoded moduli **`m = {13, 15, 16, 17}`** (`gcd(m_i, m_j) = 1`, `<= 4.09 bits` entropy):
- **Exact Dynamic Range:** `M = 13 x 15 x 16 x 17 = 53,040` exact states (`[-26,520 .. +26,519]` = **`15.69 bits`** of exact integer precision).
- **Zero Inter-Channel Carry Propagation:** Each residue lane operates strictly modulo `m_i <= 17` (`<= 4.09 bits` entropy; redundant parity `mod 19` = `4.25 bits`, `mod 23` = `4.52 bits`), fitting comfortably inside the verified **`5.27-5.28 bit`** physical sub-bank ENOB at `4.14 Tb/s` (`28.75 Gbaud`).
- **Exhaustive Verification:** All **`53,040 / 53,040`** signed integers in `[-26,520 .. +26,519]` reconstruct with **`0 LSB` error** via precomputed digital CRT weights inside `xck26` DSP48E2 logic ([`15`](../reports/15_modulo_rns_and_rx_tia_gating_signoff.txt), [`benchmarks/reproduce_oxpu_verification.py`](../benchmarks/reproduce_oxpu_verification.py)).

## 2. Redundant Modulus (`m_r = 19`, `RRNS`) Single-Channel Optical Glitch Detection

Adding one redundant coprime modulus **`m_r = 19`** creates a **Redundant Residue Number System (RRNS)** parity check:
- Every reconstructed output `X_hat` must satisfy `X_hat mod 19 == R_19`.
- Across `10,000` injected single-channel optical glitches (laser brownout, photodiode saturation, or ADC bit-flip), **`100.00%` (`10,000 / 10,000`)** are detected deterministically in hardware, feeding directly into OXPU's `4.0 ns` `Self-Healing` district quarantine state machine ([`09`](../reports/09_self_healing_optical_failover_signoff.txt), [`15`](../reports/15_modulo_rns_and_rx_tia_gating_signoff.txt)).

## 2.2 `HOCS Modulo-ECC`: Dual-Parity `{19, 23}` Single-Pass Zero-Stall Optical FEC (`d_min = 3`)

Adding a second redundant coprime modulus **`m_r2 = 23`** (`4.52 bits` entropy, `<= 5-bit` binary) gives **`19 x 23 = 437 > 16 x 17 = 272`**, yielding Hamming distance `d_min = 3`:
- **Single-Pass Algebraic Error Correction:** Any single corrupted residue lane `c in {0..5}` is uniquely located and repaired in 1 pass using `4`-of-`6` CRT subsets checked against the 5th healthy modulus inside `[-26,520, +26,519]` (**`0 LSB` error, zero replay stall**).
- **Verified Proof (Gate `[2]`, `[11]`, `[12]`):** **`5,000 / 5,000` (`100.00%`)** random single-channel faults corrected in [`benchmarks/reproduce_oxpu_verification.py`](../benchmarks/reproduce_oxpu_verification.py), driving live decoded glitch escapes to `0 / 61` (Gate `[11]`) and `0 / 38,537` inside stressed MLP inference (Gate `[12]`).

## 3. `Zero-Skip` RX TIA Tail-Current Warm-Standby Bias-Gating (`Ngspice 45.2`)

To prevent `1,152` active half-bank RX TIAs (`16.59 W`) from dominating sparse inference power, `Zero-Skip`'s `4.0 ns` `district_gate_en` signal gates both TX VCSEL drivers and RX TIA tail-current sleep switches (keeping the reference bias mirror warm at `0.65 mA @ 1.2 V = 0.78 mW`, `-94.6%` static cut). `Ngspice 45.2` transient simulation confirms `95%` gain wake-up in **`0.88 ns`** (well inside the `4.0 ns` `250 MHz` clock period), reducing full-parallel external E-O power from **`30.45 W` (`100%` dense)** to **`12.72 W` (`60%` `Zero-Skip` sparsity)** ([`15`](../reports/15_modulo_rns_and_rx_tia_gating_signoff.txt)).

<div align="center">
  <img src="../assets/ngspice_zeroskip_rx_tia_gating.png" alt="Ngspice 45.2 Zero-Skip RX TIA Warm-Standby Bias-Gating Wake-Up Transient" width="100%" />
  <p><sub><em>Ngspice 45.2 transient proof of RX TIA warm-standby bias-gating: 0.78 mW standby to 14.40 mW full-gain wake-up well within a single 4.0 ns (250 MHz) control cycle on the 57.81 fF 18-PD half-bank load.</em></sub></p>
</div>
