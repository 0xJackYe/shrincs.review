---
id: "CON-lit-d04-grinding-hypercube-tight-hbs"
type: "concept"
title: "Literature Domain IV: Counter grinding, WOTS+C, hypercube encodings, and tight HBS proofs ([P-063]-[P-078])"
summary: "Annotated cryptographic bibliography ([P-063]-[P-078]) covering W-OTS+, HK22 tweakable-WOTS tight proofs, SPHINCS+C (WOTS+C), SPHINCS-alpha, Top-of-Hypercube encodings, PORS+FP, LeanSig, SM-openPRE (ePrint 2026/632), and hypertree pruning."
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
    target: "CON-wots-c"
  - type: "explains"
    target: "CON-wots-tw"
  - type: "explains"
    target: "CON-sphincs-plus-c"
  - type: "explains"
    target: "CON-pors-fp"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "SPC-wots-c"
  - type: "cites"
    target: "SPC-h-grind"
  - type: "cites"
    target: "SPC-why-wots-c"
  - type: "cites"
    target: "PIN-R4-libshrincs"
  - type: "cites"
    target: "FND-000256"
  - type: "cites"
    target: "FND-000443"
  - type: "cites"
    target: "FND-001426"
  - type: "cites"
    target: "FND-003585"
  - type: "cites"
    target: "FND-003661"
  - type: "cites"
    target: "FND-019736"
  - type: "cites"
    target: "GRV-000341"
sources:
  - url: "https://eprint.iacr.org/2017/965"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2025/2069"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/1328"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2025/1332"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2025/1187"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/632"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-38553-7_10"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.4213/mvk367"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.46586/tches.v2021.i1.137-168"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-22972-5_1"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-35486-1_16"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1109/SP46215.2023.10179381"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-38554-4_15"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.62056/a39kbe2bc"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-032-01887-8_4"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain IV: Counter grinding, WOTS+C, hypercube encodings, and tight HBS proofs ([P-063]-[P-078])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-063] Hülsing (AFRICACRYPT 2013 / ePrint 2017/965) — *W-OTS+ – Shorter Signatures for Hash-Based Signature Schemes*
- **Citation:** Andreas Hülsing. *"W-OTS+ – Shorter Signatures for Hash-Based Signature Schemes."* In *AFRICACRYPT 2013*, Springer LNCS vol. 7918, pp. 173–188, 2013. DOI: `10.1007/978-3-642-38553-7_10` | Updated proof on IACR ePrint: `2017/965` (`https://eprint.iacr.org/2017/965`)
- **Core Result:** Replaces plain iterated Winternitz chains with step-randomized chains, reducing EU-1-CMA and SU-1-CMA in the standard model to `SPR`, `OW`/`PRE`, and `UD` (eliminating collision resistance and halving chain widths from $2n = 32$ B to $n = 16$ B for 128-bit classical security).
- **SHRINCS Relevance & Prior Check:** Explains why both `WOTS-TW` (stateless) and `WOTS+C` (stateful) use 16-byte hash elements, and why standalone one-time leaf reductions (`libshrincs` `[P-007]`) incur an $\ell \cdot w$ / $\ell \cdot w^2$ chain-step guessing factor unless opened inside multi-target `SM-PRE`/`SM-UD` (`[P-066]`).

### [P-064] Kudinov, Kiktenko, & Fedorov (2020–2021) — *Security Analysis of the W-OTS+ Signature Scheme: Updating Security Bounds*
- **Citation:** Mikhail A. Kudinov, Evgeniy O. Kiktenko, and Aleksey K. Fedorov. *"Security analysis of the W-OTS+ signature scheme: Updating security bounds."* *Matematicheskie Voprosy Kriptografii (Mathematical Aspects of Cryptography)*, 12(2):129–145, 2021 (and NIST `pqc-forum` Official Comment, July 2020). DOI: `10.4213/mvk367` | arXiv: `2002.07419`
- **Core Result:** Uncovers two flaws in prior tight proofs of `W-OTS+` (`[P-063]`) and `SPHINCS+` (`[P-048]`): iterating non-bijective random functions shrinks image support at each chain step (breaking direct uniform preimage challenge embedding), and multi-step chains cannot use single-depth `SM-DSPR` directly.
- **SHRINCS Relevance & Prior Check:** Explains the exact $w - 2 = 14$ step-by-step `SM-UD` hybrid sequence (`Game F.3 -> F.4 -> F.5 -> F.6`) required in `[P-004]` before embedding `SM-PRE` challenges into `WOTS+C` and `WOTS-TW`.

### [P-065] Bos, Hülsing, Renes, & van Vredendaal (TCHES 2021) — *Rapidly Verifiable XMSS Signatures*
- **Citation:** Joppe W. Bos, Andreas Hülsing, Joost Renes, and Christine van Vredendaal. *"Rapidly Verifiable XMSS Signatures."* *IACR TCHES*, 2021(1):137–168, Dec 2020. DOI: `10.46586/tches.v2021.i1.137-168` | IACR ePrint: `2020/898`
- **Core Result:** Introduces signer-side counter grinding in stateful `XMSS` so Winternitz message digits land in high-sum subsets, accelerating verification and fixing/eliminating checksum chains.
- **SHRINCS Relevance & Prior Check:** Direct stateful predecessor (`[BHRvV21]` in `[P-004]`) of SHRINCS `WOTS+C`; explains why SHRINCS selects the centered midpoint $S_{wn} = 240$ (maximizing $p_{240} \approx 2^{-6.037}$ so 16-bit counter exhaustion is $< 2^{-1450}$) rather than $S > 240$ (which risks 16-bit counter exhaustion).

### [P-066] Hülsing & Kudinov (ASIACRYPT 2022) — *Recovering the Tight Security Proof of SPHINCS+*
- **Citation:** Andreas Hülsing and Mikhail A. Kudinov. *"Recovering the Tight Security Proof of $\mathrm{SPHINCS}^{+}$."* In *Advances in Cryptology – ASIACRYPT 2022*, Part IV, Springer LNCS vol. 13794, pp. 3–33, 2022. DOI: `10.1007/978-3-031-22972-5_1` | IACR ePrint: `2022/346`
- **Core Result:** Repairs `[P-048]`'s `SPHINCS+` proof flaw (`[P-064]`) by formalizing `WOTS-TW` over **Collections of Tweakable Hash Functions (`Th_lambda`)** and proving tight ROM/QROM bounds via ordered bottom-to-top $w$-step `SM-UD` hybrids + `SM-TCR` + `SM-PRE` + `SM-DSPR` (alongside an alternative conjecture-free `SM-openPRE` route).
- **SHRINCS Relevance & Prior Check:** Direct proof backbone (`[HK22]`) of `[P-004]`. Crucially, `[P-004]` discovered and corrected *three* residual bugs in `[HK22]`: (1) virtual-hypertree runtime misaccounting ($> 2^{72}$ hashes in FIPS 205; $2^{62.3}$ in SHRINCS), (2) invalid merging of two separate `SM-TCR(F)` game hops, and (3) reliance on `[HRS16]`'s broken quadratic `ZeroDist` QROM bound.

### [P-067] Yuan, Tibouchi, & Abe (ACISP 2023) — *Quantum-Access Security of Hash-Based Signature Schemes*
- **Citation:** Quan Yuan, Mehdi Tibouchi, and Masayuki Abe. *"Quantum-Access Security of Hash-Based Signature Schemes."* In *ACISP 2023*, Springer LNCS vol. 13915, pp. 343–380, 2023. DOI: `10.1007/978-3-031-35486-1_16` | IACR ePrint: `2023/556`
- **Core Result:** Provides the first explicit QROM reduction for `ITSR` (combining `GHHM21` adaptive reprogramming with `Avg-Search`) and analyzes `XMSS`/`SPHINCS+` under quantum signing queries.
- **SHRINCS Relevance & Prior Check:** Cited as `[YTA23]` in `[P-004]` Appendix F, where Kudinov removes `[YTA23]`'s $(q + p + 2)^2 \Gamma$ query-count inflation down to $8(q+1)^2 \Gamma$ (saving a $2^{80}$ factor at small $q$).

### [P-068] Hülsing, Kudinov, Ronen, & Yogev (IEEE S&P 2023) — *SPHINCS+C: Compressing SPHINCS+ With (Almost) No Cost*
- **Citation:** Andreas Hülsing, Mikhail A. Kudinov, Eyal Ronen, and Eylon Yogev. *"SPHINCS+C: Compressing SPHINCS+ With (Almost) No Cost."* In *2023 IEEE Symposium on Security and Privacy (SP)*, pp. 1435–1453, IEEE, May 2023. DOI: `10.1109/SP46215.2023.10179381` | IACR ePrint: `2022/778`
- **Core Result:** Introduces **`WOTS+C`** (eliminating $\ell_2 = 3$ checksum chains via counter grinding `H_grind` onto the constant-sum hyperplane $\sum d_i = S$, backed by `S-TCR(Prop)`) and **`FORS+C`**.
- **SHRINCS Relevance & Prior Check:** Cited as `[^sphincs+c]` in `SHRINCS.md`. Checks three critical SHRINCS invariants: (1) constant 240-step chain verification work (`32 * 15 - 240 = 240`); (2) **mandatory deterministic minimal-counter iteration**—violated by `shrincs-cpp`'s OpenMP parallel race (`FND-003585`, leaking two distinct sum-240 vectors on a single retried message $\to 2^{29}$ forgery!); and (3) ~996 valid 16-bit counters exist per `(leaf, M)`, so key-holders can emit multiple valid signatures on one message while external observers cannot mutate `counter` without inverting a chain (`GRV-000341`).

### [P-069] Zhang, Cui, & Yu (CRYPTO 2023) — *Revisiting the Constant-Sum Winternitz One-Time Signature (`SPHINCS-alpha`)*
- **Citation:** Kaiyi Zhang, Hongrui Cui, and Yu Yu. *"Revisiting the Constant-Sum Winternitz One-Time Signature with Applications to SPHINCS+ and XMSS."* In *CRYPTO 2023*, Part V, Springer LNCS vol. 14085, pp. 455–483, 2023. DOI: `10.1007/978-3-031-38554-4_15` | IACR ePrint: `2023/850`
- **Core Result:** Proves constant-sum Winternitz is strictly size-optimal among all tree-based OTS schemes (refuting `[P-022]`'s non-tree DAG claim) and constructs `SPHINCS-alpha` using deterministic bijective combinatorial unranking (zero grinding, zero counter bytes, $\ell = 34$ chains for $n=128, w=16$).
- **SHRINCS Relevance & Prior Check:** Explains why SHRINCS chose surjective grinding (`WOTS+C`: 32 chains + 2B counter = `514 B`) over injective unranking (`SPHINCS-alpha`: 34 chains = `544 B`), saving 30 bytes while preserving $2^{-128}$ `S-TCR(+C)` target matching because `H_grind` outputs full 128-bit strings filtered to the $2^{121.96}$-element sum-240 slice.

### [P-070] Drake, Khovratovich, Kudinov, & Wagner (IACR CiC 2025) — *Hash-Based Multi-Signatures for Post-Quantum Ethereum*
- **Citation:** Justin Drake, Dmitry Khovratovich, Mikhail A. Kudinov, and Benedikt Wagner. *"Hash-Based Multi-Signatures for Post-Quantum Ethereum."* *IACR Communications in Cryptology (CiC)*, 2(1):13, 2025. DOI: `10.62056/a39kbe2bc` | IACR ePrint: `2025/055`
- **Core Result:** Designs epoch-synchronized stateful XMSS validator signatures for SNARK aggregation and defines **Multi-Target TCR with Random Sampling (`SM-rTCR`)** with QROM adaptive reprogramming bounds.
- **SHRINCS Relevance & Prior Check:** Cited as `[DKKW25]` in `[P-004]` Definition 4.9 & Appendix G (`Game F.0 -> F.1` on `H_msg_sf`), where `[P-004]` upgrades `[DKKW25]`'s linear-$p$ `GHHM21` reprogramming loss to $\sqrt{p}$ via `[P-118]`.

### [P-071] Khovratovich, Kudinov, & Wagner (CRYPTO 2025) — *At the Top of the Hypercube – Better Size-Time Tradeoffs for Hash-Based Signatures*
- **Citation:** Dmitry Khovratovich, Mikhail Kudinov, and Benedikt Wagner. *"At the Top of the Hypercube – Better Size-Time Tradeoffs for Hash-Based Signatures."* In *CRYPTO 2025*, Springer LNCS vol. 16005, pp. 93–123, Aug 2025. DOI: `10.1007/978-3-032-01887-8_4` | IACR ePrint: `2025/889`
- **Core Result:** Proves information-theoretic verification-hash lower bounds for all hypercube antichain encodings $\{0,\dots,w-1\}^\ell$ and introduces **Top-Layer Incomparable Encodings (`TL-WOTS-TW`)** across upper constant-sum slices ($S > \ell(w-1)/2$), cutting verification hashes by 20%–40%.
- **SHRINCS Relevance & Prior Check:** Proves mathematically that SHRINCS's 514-byte `WOTS+C` ($\ell=32, w=16, S=240$, 240 verify chain steps, ~65.8 grind hashes) sits directly on the Pareto frontier for single-slice constant-work verifiers.

### [P-072] Abri & Katz (CRYPTO 2026) — *Shorter Hash-Based Signatures Using Forced Pruning (`PORS+FP`)*
- **Citation:** Mehdi Abri and Jonathan Katz. *"Shorter Hash-Based Signatures Using Forced Pruning."* In *CRYPTO 2026*, Springer LNCS vol. 15830, pp. 573–602, Aug 2026. IACR ePrint: `2025/2069` (`https://eprint.iacr.org/2025/2069`)
- **Core Result:** Grinds an `H_msg` counter so `PORS` + `Octopus` single-tree authentication paths contain at most $M_{\max}$ internal nodes, achieving deterministic maximum signature size ~15% smaller than `FORS`/`FORS+C`.
- **SHRINCS Relevance & Prior Check:** Cited as `[^porsfp]` in `SHRINCS.md` L231 and implemented in Family B (`[P-002]`). `shrincs.review`'s discovery of Octopus tree-height/addressing bugs in Family B (`FND-003661`, `FND-019736`) strongly vindicates Family A's decision to stick with battle-tested FIPS-205 `FORS`.

### [P-073] Ren, Zhang, & Yu (2026) — *Shorter Hash-Based Signatures via Bucket Thinning (`BPORS+FP`)*
- **Citation:** Chongxu Ren, Kaiyi Zhang, and Hongbo Yu. *"Shorter Hash-Based Signatures via Bucket Thinning."* IACR Cryptology ePrint Archive, Report `2026/1328`, 2026. URL: `https://eprint.iacr.org/2026/1328`
- **Core Result:** Partitions the `PORS+FP` tree into $B$ bucketed subtrees and grinds for thinned per-bucket leaf caps, shaving several hundred additional bytes off stateless HBS signatures.
- **SHRINCS Relevance & Prior Check:** Establishes the ~4.3–4.5 KB stateless size limit achievable if a future v2 stateless HBS soft fork trades higher hardware-wallet grinding latency for witness compression.

### [P-074] Drake, Khovratovich, Kudinov, & Wagner (2025) — *Technical Note: LeanSig for Post-Quantum Ethereum*
- **Citation:** Justin Drake, Dmitry Khovratovich, Mikhail Kudinov, and Benedikt Wagner. *"Technical Note: LeanSig for Post-Quantum Ethereum."* IACR Cryptology ePrint Archive, Report `2025/1332`, 2025. URL: `https://eprint.iacr.org/2025/1332`
- **Core Result:** Concrete consensus specification of `[P-070]`/`[P-071]` (`LeanSig`), detailing tweak separation, negligible grinding-failure bounds, and STARK/Poseidon2 vs. SHA-256 arithmetization trade-offs.
- **SHRINCS Relevance & Prior Check:** Sister blockchain HBS specification by Kudinov, explaining why `LeanSig` uses algebraic hashes for 10,000-validator STARK aggregation while Bitcoin `SHRINCS` uses pure SHA-256 for zero-new-assumption per-UTXO native verification.

### [P-075] Patta (`andrepatta/hashsig`) & Quip Network (`QuipNetwork/hashsigs-rs`) (2025–2026) — *Family C Direct `ePrint 2025/2203` Implementations*
- **Citation:** (1) André Patta, *"`andrepatta/hashsig`"* (`@da711b11`, MIT, `PIN-R4-famC-hashsig`), 2026; (2) Quip Network, *"`QuipNetwork/hashsigs-rs`"* (`@2aee878f`, AGPL-3.0 inventory-only, `PIN-R4-famC-quip`), 2026.
- **Core Result:** Independent Rust/code implementations derived directly from the academic construction in `[P-001]` (`ePrint 2025/2203`) prior to BIP v0.2.0 (`SHRINCS.md`) standardization.
- **SHRINCS Relevance & Prior Check:** Classified as **Family C** in `shrincs.review` (wire-incompatible with both Family A `bitcoin/bips PR 2407` and Family B Blockstream repositories), underscoring why consensus deployment requires strict test-vector pinning (`PIN-R4-bip-vectors`).

### [P-076] Nagaev (`starius/flockroot`), Bünz, Wang, Novakovic, & Angeris (2025–2026) — *Succinct Binary-Field IOP / Ligerito Batch Aggregation for SHRINCS (`flockroot`)*
- **Citation:** (1) Boris Nagaev, Succinct Labs, Benedikt Bünz, and William Wang, *"`starius/flockroot`"* (`@246f2559`, `PIN-R4-impl-flockroot`), 2026; (2) Andrija Novakovic and Guillermo Angeris, *"Ligerito: A Small and Concretely Fast Polynomial Commitment Scheme,"* IACR ePrint `2025/1187` (`https://eprint.iacr.org/2025/1187`), 2025.
- **Core Result:** Explores succinct proof aggregation of Family A SHRINCS SHA-256 hash-based signatures using fast binary-field / Reed–Solomon polynomial commitments (`Ligerito`).
- **SHRINCS Relevance & Prior Check:** Demonstrates off-chain / L2 rollup batch aggregation over unmodified SHA-256 SHRINCS signatures, while `shrincs.review` flagged unpinned BIP-window drift in `flockroot`.

### [P-077] Do, Nguyen, Trieu, & Vu (2026) — *A Tight Security Analysis of the FIPS-205 Standard (SLH-DSA)*
- **Citation:** Dai Chi Do, Quoc Toan Nguyen, Phong Quang Trieu, and Ba Danh Vu. *"A Tight Security Analysis of the FIPS-205 Standard (SLH-DSA)."* IACR Cryptology ePrint Archive, Report `2026/632`, 2026. URL: `https://eprint.iacr.org/2026/632`
- **Core Result:** Eliminates the long-standing **conjectured multi-target `SM-DSPR` assumption** (`[P-087]`) from tight `SLH-DSA` (FIPS 205) ROM/QROM security proofs by bounding `SM-openPRE` / chain simulation loss strictly by the number of *practically revealed* targets rather than total virtual hypertree targets, recovering up to 18 classical and 9 quantum bits over non-conjectural bounds.
- **SHRINCS Relevance & Prior Check:** Directly solves Open Problem #2 in `[P-004]` Section 7 (*"Removing the SM-DSPR conjecture"*), complementing `FND-001426`'s direct $24q^2/N$ coupling proof for $|P|=|M|=|N|=2^{128}$ to make Table 6 of `SHRINCS-Security-Analysis.pdf` 100% conjecture-free!

### [P-078] conduition (2025) — *Hypertree Pruning for SLH-DSA & `fast-slh-dsa`*
- **Citation:** conduition. *"Hypertree Pruning"* (`conduition.io/cryptography/hypertree-pruning/`) and *"Fast SLH-DSA"* (`conduition.io/code/fast-slh-dsa/`), Technical Notes, 2025 (cited as `[^pruning]`, `[^sha_ni_bench]`, `[^simd_bench]`, `[^vulkan]` in `SHRINCS.md`).
- **Core Result:** Signer-side optimization replacing pruned `XMSS` subtrees with cheap surrogate hashes and grinding `R` via an XOF so stateless signatures traverse only unpruned leaves, leaving `slh_verify` unchanged.
- **SHRINCS Relevance & Prior Check:** Exposes **four unaddressed hazards** in `SHRINCS.md`'s endorsement of hypertree pruning (`FND-000256`, `FND-000443`): (1) **seed-backup desynchronization** (pruning changes `sl_root` and `PK`, yet 82B `SK` and 48B seeds encode no pruning descriptor, stranding funds upon standard-wallet seed restore!); (2) **unproven security** (invalidates uniform `ITSR` randomizers in `[P-004]`); (3) **exponential stateless budget collapse** (`FORS` collisions per `[P-038]`); and (4) **on-chain wallet fingerprinting** via restricted `(tree_index, leaf_index)` bitmasks.

