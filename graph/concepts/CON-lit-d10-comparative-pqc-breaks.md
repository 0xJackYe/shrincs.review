---
id: "CON-lit-d10-comparative-pqc-breaks"
type: "concept"
title: "Literature Domain X: Comparative post-quantum signature paradigms and algebraic cryptanalysis ([P-205]-[P-215])"
summary: "Annotated cryptographic bibliography ([P-205]-[P-215]) contrasting hash-based SHRINCS against lattice (ML-DSA, Falcon/FALCON Down), MPC-in-the-head (Picnic, FAEST, SDitH/AIMer), multivariate/isogeny (MAYO, SQIsign), and Rainbow/SIDH structural breaks."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
links:
  - type: "explains"
    target: "SPC-rationale"
  - type: "explains"
    target: "SPC-why-sha256"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "CON-shrincs"
  - type: "cites"
    target: "FND-000005"
  - type: "cites"
    target: "FND-000006"
  - type: "cites"
    target: "FND-000009"
  - type: "cites"
    target: "FND-000010"
  - type: "cites"
    target: "FND-000014"
  - type: "cites"
    target: "FND-000020"
  - type: "cites"
    target: "FND-000153"
  - type: "cites"
    target: "FND-000178"
  - type: "cites"
    target: "FND-000187"
  - type: "cites"
    target: "FND-000287"
  - type: "cites"
    target: "FND-000408"
  - type: "cites"
    target: "FND-000505"
  - type: "cites"
    target: "FND-000599"
  - type: "cites"
    target: "FND-000745"
  - type: "cites"
    target: "FND-000766"
  - type: "cites"
    target: "FND-000801"
  - type: "cites"
    target: "FND-000841"
  - type: "cites"
    target: "FND-000842"
  - type: "cites"
    target: "FND-001080"
  - type: "cites"
    target: "FND-001143"
  - type: "cites"
    target: "FND-001426"
  - type: "cites"
    target: "FND-001619"
  - type: "cites"
    target: "FND-001841"
  - type: "cites"
    target: "FND-002215"
  - type: "cites"
    target: "FND-003257"
  - type: "cites"
    target: "FND-003585"
  - type: "cites"
    target: "FND-003646"
  - type: "cites"
    target: "FND-003661"
  - type: "cites"
    target: "FND-004121"
  - type: "cites"
    target: "FND-004661"
  - type: "cites"
    target: "FND-005913"
  - type: "cites"
    target: "FND-005942"
  - type: "cites"
    target: "FND-005956"
  - type: "cites"
    target: "FND-005994"
  - type: "cites"
    target: "FND-007724"
  - type: "cites"
    target: "FND-008302"
  - type: "cites"
    target: "FND-009823"
  - type: "cites"
    target: "FND-010148"
  - type: "cites"
    target: "FND-013818"
  - type: "cites"
    target: "FND-015045"
  - type: "cites"
    target: "FND-017745"
  - type: "cites"
    target: "FND-018244"
  - type: "cites"
    target: "FND-018344"
  - type: "cites"
    target: "FND-018423"
  - type: "cites"
    target: "FND-019736"
  - type: "cites"
    target: "FND-019759"
  - type: "cites"
    target: "FND-020917"
  - type: "cites"
    target: "FND-021287"
  - type: "cites"
    target: "FND-024291"
  - type: "cites"
    target: "FND-024376"
  - type: "cites"
    target: "FND-024623"
  - type: "cites"
    target: "FND-026132"
  - type: "cites"
    target: "FND-028562"
  - type: "cites"
    target: "FND-030066"
  - type: "cites"
    target: "GRV-000109"
  - type: "cites"
    target: "GRV-000188"
  - type: "cites"
    target: "GRV-000268"
  - type: "cites"
    target: "GRV-000341"
  - type: "cites"
    target: "GRV-001413"
  - type: "cites"
    target: "GRV-001811"
sources:
  - url: "https://doi.org/10.1109/DAC18074.2021.9586131"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/3133956.3133997"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-38554-4_19"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-15979-4_16"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-30589-4_15"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain X: Comparative post-quantum signature paradigms and algebraic cryptanalysis ([P-205]-[P-215])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-205] NIST FIPS 204 (Aug 2024) & Ducas et al. (TCHES 2018) — *Module-Lattice Digital Signature Standard (`ML-DSA` / CRYSTALS-Dilithium)*
- **Citation:** (1) NIST `FIPS PUB 204`, *Module-Lattice-Based Digital Signature Standard (ML-DSA)*, Aug 13, 2024 (DOI `10.6028/NIST.FIPS.204`); (2) Léo Ducas, Eike Kiltz, Tancrède Lepoint, Vadim Lyubashevsky, Peter Schwabe, Gregor Seiler, and Damien Stehlé, *"CRYSTALS-Dilithium: A Lattice-Based Digital Signature Scheme,"* *IACR TCHES*, 2018(1):238–268 (`ePrint 2017/633`).
- **Core Result:** Standardizes Fiat–Shamir-with-Aborts Module-LWE/SIS signatures (`ML-DSA-44`: `1,312 B` PK + `2,420 B` sig = **`3,732 B` combined witness**, ~50–80 $\mu\text{s}$ integer NTT verify).
- **SHRINCS Relevance & Prior Check:** Explains why SHRINCS beats `ML-DSA-44` by **6.26× in on-chain witness footprint** for 1st-spend P2MR UTXOs (`597 B` vs `3,732 B`, since P2MR reveals both `PK` and `sig`!) while avoiding structured algebraic lattice assumptions over 30-year dormant UTXO horizons.

### [P-206] Fouque et al. (2020 / Draft NIST FIPS 206) — *Falcon / `FN-DSA`: Fast-Fourier Lattice-Based Compact Signatures over NTRU*
- **Citation:** Pierre-Alain Fouque, Jeffrey Hoffstein, Paul Kirchner, Vadim Lyubashevsky, Thomas Pornin, Thomas Prest, Thomas Ricosset, Gregor Seiler, William Whyte, and Zhenfei Zhang. *"Falcon: Fast-Fourier Lattice-Based Compact Signatures over NTRU."* NIST PQC Round 3 / Draft `FIPS 206 (FN-DSA)`, 2020–2026. URL: `falcon-sign.info/falcon.pdf`
- **Core Result:** Achieves `897 B` PK + `666 B` sig = **`1,563 B` combined witness** over NTRU cyclotomic rings via integer NTT verification and **53-bit IEEE-754 double-precision floating-point Fast Fourier Sampling** during signing.
- **SHRINCS Relevance & Prior Check:** Still **2.62× larger** `PK + Sig` than SHRINCS's 597-byte 1st spend (`548 B` sig + `49 B` key), fails `BUFF` exclusive ownership out-of-the-box (`[P-137]`), and introduces severe IEEE-754 floating-point hardware-wallet hazards (`[P-207]`).

### [P-207] Karabulut & Aysu (DAC 2021) — *FALCON Down: Breaking Falcon Post-Quantum Signature Scheme Through Side-Channel Attacks*
- **Citation:** Emre Karabulut and Aydin Aysu. *"FALCON Down: Breaking Falcon Post-Quantum Signature Scheme through Side-Channel Attacks."* In *58th ACM/IEEE Design Automation Conference (DAC 2021)*, pp. 691–696, IEEE, 2021. DOI: `10.1109/DAC18074.2021.9586131` | IACR ePrint: `2021/772`
- **Core Result:** Recovers Falcon NTRU secret keys via electromagnetic side-channel leakage on IEEE-754 floating-point multiplications inside Fast Fourier Gaussian sampling.
- **SHRINCS Relevance & Prior Check:** Reinforces SHRINCS's pure bitwise/32-bit integer SHA-256 architecture (zero floating-point arithmetic, zero Gaussian rejection-sampling side channels) for embedded Bitcoin hardware wallets.

### [P-208] Chase et al. (CCS 2017) — *Picnic: Post-Quantum Zero-Knowledge and Signatures from Symmetric-Key Primitives*
- **Citation:** Melissa Chase, David Derler, Steven Goldfeder, Claudio Orlandi, Sebastian Ramacher, Christian Rechberger, Daniel Slamanig, and Greg Zaverucha. *"Post-Quantum Zero-Knowledge and Signatures from Symmetric-Key Primitives."* In *ACM CCS '17*, pp. 1825–1842, ACM, 2017. DOI: `10.1145/3133956.3133997` | IACR ePrint: `2017/279`
- **Core Result:** Pioneers completely stateless, unlimited-budget ($q_s = \infty$) symmetric-assumption signatures via MPC-in-the-Head (`MPCitH`) proofs of block-cipher inversion (`LowMC`).
- **SHRINCS Relevance & Prior Check:** Initiates the stateless symmetric competitor class (`[P-209]`, `[P-210]`) benchmarked against SHRINCS's `5,777 B` ($2^{40}$-budget) fallback and `548 B` stateful primary path.

### [P-209] Baum et al. (CRYPTO 2023) — *FAEST: Publicly Verifiable Zero-Knowledge and Post-Quantum Signatures from VOLE-in-the-Head*
- **Citation:** Carsten Baum, Lennart Braun, Cyprien Delpech de Saint Guilhem, Michael Klooß, Emmanuela Orsini, Lawrence Roy, and Peter Scholl (with the NIST PQC Add. Sigs. Round 2 *FAEST* team). *"Publicly Verifiable Zero-Knowledge and Post-Quantum Signatures from VOLE-in-the-Head."* In *CRYPTO 2023*, Part V, Springer LNCS vol. 14085, pp. 581–615, 2023. DOI: `10.1007/978-3-031-38554-4_19` | IACR ePrint: `2023/996`
- **Core Result:** Constructs stateless, unlimited-budget signatures from standard **AES-128** + SHAKE via `VOLE-in-the-Head` (`FAEST-128s` / `FAEST-EM-128s`: 32B PK, ~4,100–5,000 B sigs).
- **SHRINCS Relevance & Prior Check:** Sharpest symmetric-primitive benchmark against SHRINCS: `FAEST-128s` (~4.5 KB) slightly beats SHRINCS's 5,777 B fallback without a $2^{40}$ cap, *but* requires adding AES + $\mathbb{F}_{2^{128}}$ VOLE + SHAKE to Bitcoin consensus and remains **8× larger** than SHRINCS's 548-byte SHA-256-only stateful spend!

### [P-210] Aguilar-Melchor et al. (*SDitH*, EUROCRYPT 2023) & Kim et al. (*AIMer*, CCS 2023) — *Syndrome-Decoding & Algebraic-S-Box MPC-in-the-Head Signatures*
- **Citation:** (1) Carlos Aguilar-Melchor et al., *"Threshold Linearly Homomorphic Commitments and Their Applications (SDitH),"* *EUROCRYPT 2023*, LNCS vol. 14008, pp. 64–96 (`ePrint 2022/1603`); (2) Seongkwang Kim et al., *"AIM: Symmetric Primitive for Shorter Signatures with Stronger Security (AIMer),"* *ACM CCS '23*, pp. 401–415 (`ePrint 2023/936`).
- **Core Result:** Achieves ~4–9 KB stateless MPCitH signatures from code-based syndrome decoding (`SDitH`) or algebraic Mersenne S-boxes (`AIM`, whose early parameterizations faced algebraic attacks requiring `AIM2` patches).
- **SHRINCS Relevance & Prior Check:** Demonstrates why introducing novel bespoke symmetric ciphers (`LowMC`, `AIM`) into Bitcoin consensus carries far higher cryptanalytic risk than SHRINCS's exclusive reliance on 64-round `SHA-256`.

### [P-211] Beullens (*MAYO*, SAC 2021) & De Feo, Kohel, Leroux, Petit, & Wesolowski (*SQIsign*, ASIACRYPT 2020) — *Compact Algebraic Multivariate & Isogeny Signatures*
- **Citation:** (1) Ward Beullens, *"MAYO: Practical Post-Quantum Signatures from Oil-and-Vinegar Maps,"* in *SAC 2021*, LNCS vol. 13203, pp. 355–376, 2022 (`ePrint 2021/1144`); (2) Luca De Feo, David Kohel, Antonin Leroux, Christophe Petit, and Benjamin Wesolowski, *"SQIsign: compact post-quantum signatures from quaternions and isogenies,"* in *ASIACRYPT 2020*, LNCS vol. 12491, pp. 64–93, 2020 (`ePrint 2020/1240`).
- **Core Result:** Achieves ultra-compact stateless PQ signatures (`MAYO-1`: ~330 B sig, ~1.2 KB PK; `SQIsign` Category 1: **64 B PK + 148–177 B sig** via Deuring correspondence over supersingular quaternion algebras, though heavy millisecond-to-second signing/verifying math and evolving 1D/2D isogeny security landscape).
- **SHRINCS Relevance & Prior Check:** Explains the fundamental Bitcoin consensus trade-off: `SQIsign` (~241 B `PK + Sig`) is 2.5× smaller than 1st-spend SHRINCS (`597 B`), *but* relies on young, intricate quaternion-isogeny number theory (`[P-214]`) rather than SHA-256 preimage resistance.

### [P-212] Arnon, Chiesa, Fenzi, & Yogev (*WHIR*, EUROCRYPT 2025) & Diamond & Posen (*Binius*, EUROCRYPT 2025) — *Sub-Millisecond Reed–Solomon & Binary-Field Succinct Proofs for SHA-256*
- **Citation:** (1) Gal Arnon, Alessandro Chiesa, Giacomo Fenzi, and Eylon Yogev, *"WHIR: Reed–Solomon Proximity Testing with Super-Fast Verification,"* in *EUROCRYPT 2025*, Springer LNCS, 2025 (`ePrint 2024/1586`); (2) Benjamin E. Diamond and Jim Posen, *"Polylogarithmic Proofs for Multilinears over Binary Towers (Binius),"* in *EUROCRYPT 2025*, Springer LNCS, 2025 (`ePrint 2023/1784`).
- **Core Result:** `WHIR` verifies Reed–Solomon IOPs in ~360–500 $\mu\text{s}$; `Binius` eliminates prime-field bit-decomposition overhead for bitwise primitives (`SHA-256`, `Keccak`) via binary tower fields $\mathbb{F}_2 \subset \mathbb{F}_{2^2} \subset \dots \subset \mathbb{F}_{2^{128}}$.
- **SHRINCS Relevance & Prior Check:** Establishes the leading succinct-proof aggregation path (`starius/flockroot` `[P-076]`) if a future Bitcoin cross-input signature aggregation (`CISA`) soft fork aggregates hundreds of SHA-256 SHRINCS signatures per block without abandoning SHA-256 for Poseidon2 (`[P-070]`).

### [P-213] Beullens (CRYPTO 2022) — *Breaking Rainbow Takes a Weekend on a Laptop*
- **Citation:** Ward Beullens. *"Breaking Rainbow Takes a Weekend on a Laptop."* In *Advances in Cryptology – CRYPTO 2022*, Part II, Springer LNCS vol. 13508, pp. 464–479, 2022. DOI: `10.1007/978-3-031-15979-4_16` | IACR ePrint: `2022/214`
- **Core Result:** Completely breaks NIST PQC Round 3 Finalist **Rainbow** (Security Level I) in **53 hours on a standard laptop** via rectangular MinRank + differential invariant intersection attacks.
- **SHRINCS Relevance & Prior Check:** Landmark empirical validation of `SHRINCS.md` L30–35's core conservative prior (Axis 1): structured algebraic signature schemes that survive years of NIST standardization review can collapse overnight, whereas unrotated 30-year Bitcoin UTXOs locked to SHA-256 SHRINCS rest solely on symmetric preimage/second-preimage resistance.

### [P-214] Castryck & Decru (EUROCRYPT 2023) — *An Efficient Key Recovery Attack on SIDH*
- **Citation:** Wouter Castryck and Thomas Decru. *"An Efficient Key Recovery Attack on SIDH."* In *Advances in Cryptology – EUROCRYPT 2023*, Part V, Springer LNCS vol. 14008, pp. 423–447, 2023. DOI: `10.1007/978-3-031-30589-4_15` | IACR ePrint: `2022/975`
- **Core Result:** Breaks NIST Round 4 Alternate **SIKE/SIDH** in **classical polynomial time** (minutes on a single CPU core) via Kani's reducibility criterion on $(2,2)$-isogenies of abelian surfaces.
- **SHRINCS Relevance & Prior Check:** Second landmark algebraic PQC collapse reinforcing why Bitcoin's permanent PQ anchor (`0xc2` `SHRINCS`) avoids structured algebraic assumptions—and why `CHECKSIGMUX` (`[P-187]`) retains extensible scheme-flag multiplexing (`key_version`) so faster compact schemes can be added later *alongside* an unbreakable SHA-256 SHRINCS anchor.

### [P-215] Chalkias et al. (*BPQS*, IEEE Blockchain 2018), Fernández-Caramés & Fraga-Lamas (*IEEE Access* 2020), & Buser et al. (*ACM Comput. Surv.* 2023) — *Post-Quantum Blockchain Signatures, RBF State Hazards & Exotic Primitives*
- **Citation:** (1) Konstantinos Chalkias, James Brown, Mike Hearn, Tommy Lillehagen, Igor Nitto, and Thomas Schroeter, *"Blockchained Post-Quantum Signatures (BPQS),"* in *2018 IEEE Blockchain*, pp. 1196–1203, 2018 (`ePrint 2018/658`); (2) Tiago M. Fernández-Caramés and Paula Fraga-Lamas, *"Towards Post-Quantum Blockchain,"* *IEEE Access*, 8:21091–21116, 2020; (3) Maxime Buser et al., *"A Survey on Exotic Signatures for Post-Quantum Blockchain: Challenges and Research Directions,"* *ACM Computing Surveys*, 55(12):262, 2023 (`ePrint 2021/1641`).
- **Core Result:** Systematizes blockchain-specific HBS state-burn/reuse vectors (RBF fee-bumping, chain reorgs, mempool eviction, PSBT multi-round signing) and non-homomorphic replacements for `xpub`, MuSig2, FROST, and PTLC adaptor signatures (`OP_CHECKSIGADD` script multisig + HTLCs).
- **SHRINCS Relevance & Prior Check:** Directly governs Zone 4 wallet findings in `shrincs.review` (`FND-000801`, `FND-003257`, `FND-020917`, `FND-021287`): every RBF fee bump or PSBT re-sign **must** advance `state_ctr` only after validating BIP-65/68/125 broadcastability, while `0x03`/`0x07` hybrids provide defense-in-depth against accidental WOTS+C reuse so long as classical ECC holds!

---

## Master Component & Prior-Checking Quick-Lookup Index

| SHRINCS / Consensus Subsystem | Key Swarm Findings (`shrincs.review`) | Primary Governing Papers (`[P-001]`–`[P-215]`) |
| :--- | :--- | :--- |
| **Composite `FXMSS` + `SLH-DSA` Architecture** | `FND-028562`, `FND-009823`, `GRV-000109` | `[P-001]`, `[P-002]`, `[P-003]`, `[P-009]`, `[P-010]`, `[P-048]`, `[P-052]`, `[P-053]`, `[P-054]` |
| **`WOTS+C`, `H_grind` & Sperner Antichains** | `FND-003585`, `FND-017745`, `FND-018244`, `GRV-000341` | `[P-019]`, `[P-021]`, `[P-063]`, `[P-065]`, `[P-068]`, `[P-069]`, `[P-071]`, `[P-074]` |
| **`FORS` vs. Family B `PORS+FP` + Octopus** | `FND-003661`, `FND-019736`, `GRV-000188` | `[P-037]`, `[P-038]`, `[P-039]`, `[P-040]`, `[P-048]`, `[P-072]`, `[P-073]`, `[P-078]` |
| **ROM/QROM Reductions, `ITSR` & `SM-DSPR`** | `FND-000014`, `FND-000745`, `FND-001426`, `FND-001841`, `FND-024376` | `[P-004]`, `[P-005]`, `[P-006]`, `[P-061]`, `[P-062]`, `[P-064]`, `[P-066]`, `[P-077]`, `[P-085]`, `[P-087]`, `[P-102]`, `[P-105]`, `[P-112]`, `[P-115]`, `[P-117]`, `[P-118]`, `[P-119]` |
| **SHA-256 `chop-MD` & `MAXDEPTH` Gate Cost** | `FND-000745`, `GRV-000109` | `[P-079]`–`[P-083]`, `[P-090]`–`[P-098]`, `[P-104]`, `[P-120]`, `[P-121]`–`[P-135]` |
| **`BUFF` (`S-CEO`, `S-DEO`, `MBS`, `NR`)** | `FND-002215`, `FND-000020`, `GRV-000268`, `GRV-001413` | `[P-124]`, `[P-129]`, `[P-136]`, `[P-137]`, `[P-138]`, `[P-139]`, `[P-140]` |
| **Lean 4 (`VCVio`) & Rocq (`VST`/`CompCert`)** | `FND-005994`, `FND-004661`, `FND-030066`, `FND-004121`, `FND-007724`, `FND-008302` | `[P-007]`, `[P-008]`, `[P-141]`, `[P-142]`, `[P-143]`, `[P-144]`, `[P-145]`, `[P-146]`, `[P-147]`, `[P-148]`, `[P-158]` |
| **State Management, Rollback & 2-Msg Reuse** | `FND-000010`, `FND-005913`, `FND-015045`, `FND-018423`, `FND-010148`, `FND-024291`, `FND-005942`, `FND-005956` | `[P-029]`–`[P-034]`, `[P-049]`, `[P-050]`, `[P-149]`, `[P-150]`, `[P-151]`, `[P-159]`, `[P-160]`, `[P-161]`, `[P-162]`, `[P-163]`, `[P-164]`, `[P-215]` |
| **Threshold / MPC HBS (`SHRINCS-MPC`)** | `FND-019759`, `FND-026132`, `FND-000766` | `[P-156]`, `[P-157]`, `[P-165]`, `[P-166]`, `[P-167]` |
| **Fault Injection, Hedging & Side Channels** | `FND-000842`, `FND-001619`, `FND-000841`, `FND-000505` | `[P-035]`, `[P-055]`, `[P-152]`, `[P-154]`, `[P-155]`, `[P-168]`–`[P-180]`, `[P-180b]` |
| **Bitcoin P2MR, `CHECKSIGMUX` & Hybrids** | `FND-000005`, `FND-000006`, `FND-000009`, `FND-000187`, `FND-000408`, `FND-001143`, `FND-003646`, `FND-013818`, `FND-018344` | `[P-181]`–`[P-192]` |
| **P-521 (`0xc4`), Quantum Tripwire & Shor ECDLP** | `FND-000178`, `FND-000287`, `FND-000599`, `FND-000153`, `FND-001080`, `FND-024623`, `GRV-001811` | `[P-153]`, `[P-181]`, `[P-182]`, `[P-193]`–`[P-204]` |
| **Comparative PQC & Algebraic Collapse Risks** | Axis 1 & Axis 12 Architecture Trade-offs | `[P-060]`, `[P-076]`, `[P-205]`–`[P-215]` |
