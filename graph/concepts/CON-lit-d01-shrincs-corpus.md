---
id: "CON-lit-d01-shrincs-corpus"
type: "concept"
title: "Literature Domain I: Primary SHRINCS corpus, formal pins, and hybrid-tree precursors ([P-001]-[P-012])"
summary: "Annotated cryptographic bibliography ([P-001]-[P-012]) covering primary SHRINCS specifications (Family A and B), security-analysis reports, Rocq/Lean 4 formalizations, and unbalanced shallow-deep XMSS hardware precursors."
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
    target: "CON-shrincs"
  - type: "explains"
    target: "SPC-overview"
  - type: "explains"
    target: "SPC-rationale"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "PIN-R4-bip"
  - type: "cites"
    target: "PIN-R4-sa"
  - type: "cites"
    target: "PIN-R4-libshrincs"
  - type: "cites"
    target: "PIN-R4-sa-lean-1"
  - type: "cites"
    target: "PIN-R4-sa-lean-2"
  - type: "cites"
    target: "PIN-R4-famB-spec"
  - type: "cites"
    target: "FND-000010"
  - type: "cites"
    target: "FND-000014"
  - type: "cites"
    target: "FND-000745"
  - type: "cites"
    target: "FND-000841"
  - type: "cites"
    target: "FND-000842"
  - type: "cites"
    target: "FND-001619"
  - type: "cites"
    target: "FND-003585"
  - type: "cites"
    target: "FND-003661"
  - type: "cites"
    target: "FND-004121"
  - type: "cites"
    target: "FND-004661"
  - type: "cites"
    target: "FND-005994"
  - type: "cites"
    target: "FND-007724"
  - type: "cites"
    target: "FND-008302"
  - type: "cites"
    target: "FND-009823"
  - type: "cites"
    target: "FND-017745"
  - type: "cites"
    target: "FND-018244"
  - type: "cites"
    target: "FND-019736"
  - type: "cites"
    target: "FND-024376"
  - type: "cites"
    target: "FND-028562"
  - type: "cites"
    target: "FND-030066"
  - type: "cites"
    target: "GRV-020201"
sources:
  - url: "https://eprint.iacr.org/2025/2203"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/2626"
    accessed: "2026-12-15"
  - url: "https://github.com/SHRINCS/libshrincs/tree/e33b4a62a686330f68b043e1c75ff70deeb8db71"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/194"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-10433-6_31"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/319709.319722"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain I: Primary SHRINCS corpus, formal pins, and hybrid-tree precursors ([P-001]-[P-012])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-001] Kudinov & Nick (2025) — *Hash-based Signature Schemes for Bitcoin*
- **Citation:** Mikhail Kudinov and Jonas Nick. *"Hash-based Signature Schemes for Bitcoin."* IACR Cryptology ePrint Archive, Report `2025/2203`, received Dec 5, 2025, posted Dec 8, 2025. URL: `https://eprint.iacr.org/2025/2203`
- **Core Result:** Evaluates hash-based signature schemes under Bitcoin's fee-per-byte witness economics, SHA-256 consensus availability, single/few-spend UTXO distribution, and static BIP-39 seed backup requirements. Analyzes stateless `SLH-DSA` parameter scaling at reduced budgets ($2^{20}$–$2^{40}$) alongside `WOTS+C`, `TL-WOTS-TW`, and `PORS+FP`, and sketches in its Appendix the composite **stateful unbalanced XMSS + stateless SPHINCS+ fallback** construction under a single public key that became SHRINCS.
- **SHRINCS Relevance & Prior Check:** Cited as `[^hbsb]` in `PIN-R4-bip`. Marks the exact branching point between Family B (`[P-002]`, `PORS+FP` + `WOTS+C` hypertree) and canonical Family A (`[P-003]`, `FXMSS` + FIPS-205-compatible `SLH-DSA`), and documents fundamental HBS limits in Bitcoin: absence of unhardened BIP-32 `xpub` derivation, absence of algebraic MuSig2/FROST aggregation, and RBF/PSBT state-reuse hazards.

### [P-002] Nick & Blockstream Research Team (2025–2026) — *Early SHRINCS ("Family B"), SHRIMPS, and OP_CHECKSHRINCS*
- **Citation:** (1) Jonas Nick, *"SHRINCS: 324-byte stateful post-quantum signatures with static backups,"* Delving Bitcoin topic 2158 (`delvingbitcoin.org/t/shrincs-324-byte-stateful-post-quantum-signatures-with-static-backups/2158`), Dec 2025; (2) Mikhail Kudinov, Dmitrii Kurbatov, Oleksandr Kurbatov, Viktor Mashtaliar, and Jonas Nick, *"`BlockstreamResearch/shrincs-specification`"* (`@85e7794`, `PIN-R4-famB-spec`), 2025–2026; (3) Jonas Nick, *"SHRIMPS"* (Mar 2026) and *"OP_CHECKSHRINCS"* (May 12, 2026), Blockstream Research Blog.
- **Core Result:** Defines Family B's two parameter profiles—`SHRINCS-B` (Bitcoin byte-optimized: 324 B initial signature, 2,043 verify hashes via `UXMSS` + `WOTS+C`, paired with `PORS+FP`/Octopus stateless fallback) and `SHRINCS-L` (Liquid Simplicity hash-optimized: 1,092 B initial signature, 55 verify hashes)—plus *SHRIMPS* (dual bounded-budget stateless trees for multi-device seed sharing).
- **SHRINCS Relevance & Prior Check:** `shrincs.review` exposed severe cryptographic breaks in Family B's specification and implementations: `FND-019736` (`tree_address=0` cross-instance FORS/PORS folding $\to 2^{48.4}$ forgery), `FND-003661` (70.3% top-layer `WOTS+C` reuse in `shrincs-rs` $\to 2^{26.4}$ forgery), `FND-003585` (non-deterministic OpenMP `H_grind` race in `shrincs-cpp` $\to 2^{29}$ forgery), and `FND-009823` (`SHRINCS-B`/`SHRINCS-L` cross-parameter seed reuse)—validating Family A's simpler, single-parameter design.

### [P-003] Nick, Ruffing, conduition, Eagen, Heilman, Kudinov, Kurbatov, & remix7531 (2026) — *SHRINCS BIP Draft v0.2.0 (`SHRINCS.md`, `bitcoin/bips PR 2407`)*
- **Citation:** Jonas Nick, Tim Ruffing, conduition, Liam Eagen, Ethan Heilman, Mikhail Kudinov, Oleksandr Kurbatov, and remix7531. *"SHRINCS: A Compact Hash-Based Signature Scheme."* Draft BIP v0.2.0 (`SHRINCS/shrincs-bip@4a01ad55578d83931ffa4b29f6a8931691725a12`, `bitcoin/bips PR 2407`, Dec 10, 2026; `PIN-R4-bip`). URL: `https://github.com/SHRINCS/shrincs-bip`
- **Core Result:** Normatively specifies canonical Family A SHRINCS (with executable Python 3 reference code) over 128-bit truncated SHA-256 (`n = 16` B): 48B `PK = pk_seed || sl_root || sf_root`, 82B `SK`, 22B compressed `ADRS`, stateful `FXMSS` (`UXMSS` shape `0` and `BXMSS` shape `1`, height 255, `WOTS+C` $w=16, \ell=32, S=240$, 16-bit `H_grind` counter, `548..4,619 B`, `255..509` verify compressions), and stateless `SLH-DSA` ($q_s \le 2^{40}, d=5, h'=9, a=13, k=10$, `5,777 B`, `467..2,792` verify compressions) alongside `docs/state.md`.
- **SHRINCS Relevance & Prior Check:** Primary specification audited by `shrincs.review`. Key priors challenged by the swarm include: normative state-backup contradiction with `docs/state.md` (`FND-000010`), loss of stateless recovery from a 48-byte seed without the 2-byte `sf_structure` (`FND-028562`), faulty computation-fault guidance at L3357–3366 (`FND-000842`, `FND-001619`, `FND-000841`), and 77-commit spec drift versus deployed `shrincsnet/bitcoin-dev@d8b7845` (`f6ec72b` vs `4a01ad5`; recorded in the Baseline R2 spec-version map, no dedicated finding).

### [P-004] Kudinov (2026) — *SHRINCS: Shrunken SPHINCS+ — Security Analysis*
- **Citation:** Mikhail Kudinov. *"SHRINCS: Shrunken SPHINCS+ — Security analysis."* Technical Report (`SHRINCS/Security-Analysis@2553a7f`, 131 pages, Nov 18, 2026; `PIN-R4-sa`). URL: `https://github.com/SHRINCS/Security-Analysis`
- **Core Result:** Establishes the game-based ROM and QROM EU-CMA reductions for composite SHRINCS (Theorem 4.1), standalone shape-agnostic `FXMSS` (Theorem 4.2), and $2^{40}$-budget `SLH-DSA` (Theorem 4.3). Introduces `SM-TCR-EXCL` (preventing leaf-vs.-internal-node role confusion in shape-agnostic `FXMSS`), collection-oracle runtime accounting (`Definition 4.12`, `Conjecture 4.1`), fixes the invalid `[HRS16]` quadratic `ZeroDist` QROM bound to linear $2q/\sqrt{|\mathcal{P}|}$, and certifies 121.47-bit classical query security and $2^{58.0}$-query QROM crossing.
- **SHRINCS Relevance & Prior Check:** Direct audit of `PIN-R4-sa` uncovered: (1) a work-free **$2^{-43.9}$ / $2^{-42.9}$ zero-query QROM floor** and **58.0-bit query crossing** vs. `SHRINCS.md`'s 64-bit Category 1 claim (`FND-000014`); (2) refutation of `Conjecture 4.1` at $p=1$ and via SHA-256 block-prefix sharing (`FND-000745`); (3) 112-byte (`0^4`) vs. R1 116-byte (`zeros(8)`) `H_grind` padding drift (`FND-017745`); and (4) unbound RHS variables `(L, I, q_h)` falsifying printed `InSec` inequalities (`FND-024376`).

### [P-005] Kudinov (2025) — *Hash Functions in a Post-Quantum World* (PhD Dissertation)
- **Citation:** Mikhail Kudinov. *"Hash Functions in a Post-Quantum World."* PhD Dissertation, Eindhoven University of Technology (TU/e), defended Oct 27, 2025 (Promotor: Andreas T. Hülsing; Copromotor: Kathrin Hövelmanns). URL: `research.tue.nl/`
- **Core Result:** Consolidates the mathematical foundations of `WOTS-TW` tight proofs, `SPHINCS+C` counter grinding (`S-TCR(+C)`), hash-based multi-signatures (`SM-rTCR`), and QROM generic bounds for `SM-PRE`, `ZeroDist`, and `Avg-Search`.
- **SHRINCS Relevance & Prior Check:** Cited as `[Kud25]` throughout `[P-004]`. Note that `[P-004]` Remark C.7 and `[P-062]` explicitly *supersede* two bounds in `[Kud25]` (replacing `[HRS16]`'s broken quadratic `ZeroDist` term in `S-TCR(+C)` with linear O2H, and sharpening quantum `SM-UD`/`SM-PRE` from linear $12q/\sqrt{|\mathcal{M}|}$ to quadratic $4q^2/|\mathcal{M}|$).

### [P-006] Kudinov, Wagner, & Wambsgans (2026) — *The Exact Bit Security of Hash-Based Signatures*
- **Citation:** Mikhail Kudinov, Benedikt Wagner, and Emile Wambsgans. *"The Exact Bit Security of Hash-Based Signatures."* IACR Cryptology ePrint Archive, Report `2026/2626`, Oct 24, 2026. URL: `https://eprint.iacr.org/2026/2626`
- **Core Result:** Proves (with machine-checked Lean 4 proofs and matching attacks) that the classical ROM bit security of 128-bit `XMSS` and `SLH-DSA-128s` is **127 bits** under standard `time + query` resource accounting, but drops to **122 bits** (with a matching multi-target harvesting + 1-query verifier-amplification attack) under pure adversary-query-only accounting where $q_s$ signing queries and final verification hashes are uncharged.
- **SHRINCS Relevance & Prior Check:** Resolves the apparent 6.5-bit discrepancy between `SHRINCS.md`'s "128-bit classical security" claim and `[P-004]`'s 121.47-bit query-counting theorem (`2^-111.2` zero-query constant), while showing how shape-agnostic `FXMSS` (`leaf_height = 0` $\to$ 497 free verifier hashes) amplifies zero/one-query verification-free attacks.

### [P-007] remix7531 (`SHRINCS/libshrincs`, 2026) — *Rocq 9.2 Proofs & C Implementation of the SHRINCS WOTS+C Leaf*
- **Citation:** remix7531. *"`SHRINCS/libshrincs`: Rocq 9.2 formal specification, security proof, and C refinement of the SHRINCS WOTS+C leaf and SHA-256."* Commit `e33b4a62a686330f68b043e1c75ff70deeb8db71` (targeting BIP commit `86cfca6`; `PIN-R4-libshrincs`), 2026. URL: `https://github.com/SHRINCS/libshrincs/tree/e33b4a62a686330f68b043e1c75ff70deeb8db71`
- **Core Result:** Contains 85 `.v` files in Rocq 9.2 establishing `shrincs_correct_and_secure` and `sha256_c_correct` (`proof/theorem.v`) for standalone one-time `WOTS+C` leaf signing/verification and C SHA-256 compression.
- **SHRINCS Relevance & Prior Check:** Swarm audit refuted treating `libshrincs` as end-to-end R1 assurance: it sits **185 commits behind R1** (`0^4` 112B `H_grind` vs R1 `zeros(8)` 116B, `FND-018244`), proves only a single WOTS+C leaf (not FXMSS or SLH-DSA), excludes CompCert/VST from CI while shipping `gcc -O2`, and its `declarations.awk` axiom auditor had 15 bypasses (`FND-004121`, `FND-007724`, `FND-008302`).

### [P-008] `kevaundray` & `error0024` (2026) — *Lean 4 / VCVio Draft Formalizations of SHRINCS Security Analysis & Reprogramming*
- **Citation:** (1) `kevaundray`, *"`kevaundray/SHRINCS-Security-Analysis` (`lean-formalization`, `PR 1`, 227 `.lean` files)"* (`@70b8733c`, `PIN-R4-sa-lean-1`), 2026; (2) `error0024`, *"`SHRINCS/Security-Analysis` (`lean-reprogramming-note`, `PR 2`, 26 `.lean` files)"* (`@3c915682`, `PIN-R4-sa-lean-2`), 2026.
- **Core Result:** Unmerged AI-generated Lean 4 developments built on `VCVio` (`[P-147]`, `[P-148]`) formalizing classical game hops of `[P-004]`/`[P-061]`/`[P-062]` (`sa-lean-1`) and Fourier/O2H QROM reprogramming bounds of `[P-119]` (`sa-lean-2`).
- **SHRINCS Relevance & Prior Check:** Although both pass `lake build` with zero `sorry` or user axioms (`GRV-020201`), swarm audit proved `sa-lean-1` is **classical-only** (zero QROM theorems), leaves `Th_λ` abstract without concrete SHA-256 `ADRS`, models stateless `opt_rand` as uniform rather than R1's deterministic `None` default (`FND-005994`, `FND-030066`), and `sa-lean-2` hardcodes single-wire qubit dimensions (`FND-004661`).

### [P-009] Kniep (2021) — *Post-Quantum FIDO2 Security Keys Using Hash-Based Signatures (`sd-XMSS`)*
- **Citation:** Quentin M. Kniep. *"Post-Quantum FIDO2 Security Keys using Hash-Based Signatures."* Master's Thesis, Institut für Informatik, Humboldt-Universität zu Berlin, 2021. URL: `edoc.hu-berlin.de/handle/18452/24096`
- **Core Result:** Designs and benchmarks **Shallow-Deep Unbalanced Merkle Trees (`sd-MSS` / `sd-XMSS`)** parameterized by $(s, d)$ ($s < d$) on USB microcontroller tokens, joining a fast-keygen shallow left subtree of height $s$ with a deep lazily-evaluated right subtree of height $d$.
- **SHRINCS Relevance & Prior Check:** Direct empirical prior art for `SHRINCS.md` L342–346's custom `FXMSS` hybrid tree shapes (`shape >= 2`), confirming that SHRINCS's shape-agnostic `FXMSS` verifier natively supports shallow-deep unbalanced hardware-wallet trees with zero consensus verifier changes.

### [P-010] Zhang, Chu, Wei, Dai, Shen, & Tian (2026) — *A Unified Hardware Architecture for Stateful and Stateless Hash-Based Key/Signature Generations*
- **Citation:** Yechu Zhang, Yuxuan Chu, Yaodong Wei, Yueqin Dai, Qiu Shen, and Jing Tian. *"A Unified Hardware Architecture for Stateful and Stateless Hash-Based Key/Signature Generations."* IACR Cryptology ePrint Archive, Report `2026/194`, 2026. URL: `https://eprint.iacr.org/2026/194`
- **Core Result:** Demonstrates an FPGA/ASIC architecture executing both stateful (`XMSS`/`LMS`) and stateless (`SPHINCS+`/`SLH-DSA`) keygen and signing over shared hash compression cores, `ADRS` generators, and tree stacks with $< 15\%$ logic area overhead over standalone `SLH-DSA`.
- **SHRINCS Relevance & Prior Check:** Validates `SHRINCS.md` L276–286's claim that combining stateful `FXMSS` (`WOTS+C`) and stateless `SLH-DSA` (`WOTS-TW` + `FORS`) adds negligible silicon datapath overhead on dedicated hardware wallets.

### [P-011] Dahmen & Krauß (CANS 2009) — *Short Hash-Based Signatures for Wireless Sensor Networks*
- **Citation:** Erik Dahmen and Christoph Krauß. *"Short Hash-Based Signatures for Wireless Sensor Networks."* In *Cryptology and Network Security (CANS 2009)*, Springer LNCS vol. 5888, pp. 463–476, 2009. DOI: `10.1007/978-3-642-10433-6_31`
- **Core Result:** Introduces `DKSS`, optimizing small-budget asymmetric/chained Winternitz Merkle layouts for constrained devices signing only tens to hundreds of messages over their operational lifetime.
- **SHRINCS Relevance & Prior Check:** Validates the small-budget workload optimization behind SHRINCS `UXMSS` (`548 B`, `565 B`, `581 B` for spends $1, 2, 3$), matching Bitcoin's empirical 1-to-3-signature per-UTXO lifecycle.

### [P-012] Rohatgi (CCS 1999) — *A Compact and Fast Hybrid Signature Scheme for Multicast Packet Authentication*
- **Citation:** Pankaj Rohatgi. *"A Compact and Fast Hybrid Signature Scheme for Multicast Packet Authentication."* In *Proceedings of the 6th ACM Conference on Computer and Communications Security (CCS '99)*, pp. 93–100, ACM, 1999. DOI: `10.1145/319709.319722`
- **Core Result:** Combines outer long-term public-key certification with Target-Collision-Resistant (TCR) $n$-bit truncated hash chains to shrink $k$-time hash-based signatures into the ~300–550-byte regime.
- **SHRINCS Relevance & Prior Check:** Early precursor demonstrating both 128-bit TCR hash truncation in OTS chains and hybridizing compact bounded-use OTS leaves with an outer fallback mechanism.

