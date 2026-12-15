---
id: "CON-lit-d05-tweakable-hashes-md"
type: "concept"
title: "Literature Domain V: Tweakable hashes, multi-target security, and Merkle-Damgard cryptanalysis ([P-079]-[P-098])"
summary: "Annotated cryptographic bibliography ([P-079]-[P-098]) covering Pre/Sec/Coll separations, Kelsey-Schneier/herding attacks, HAIFA, XMSS-T tweakable hash functions, AI-ROM, SM-DSPR, chop-MD indifferentiability, HMAC, and SHA-256."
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
    target: "CON-tweakable-hash"
  - type: "explains"
    target: "CON-hash-function"
  - type: "explains"
    target: "CON-adrs"
  - type: "explains"
    target: "CON-message-digest"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "SPC-tweakable-hash"
  - type: "cites"
    target: "SPC-adrs"
  - type: "cites"
    target: "SPC-why-sha256"
  - type: "cites"
    target: "SPC-message-digests"
  - type: "cites"
    target: "FND-000020"
  - type: "cites"
    target: "FND-000745"
  - type: "cites"
    target: "FND-001426"
  - type: "cites"
    target: "FND-001841"
  - type: "cites"
    target: "FND-019736"
sources:
  - url: "https://eprint.iacr.org/2007/278"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-540-25937-4_24"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/11426639_28"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/11761679_12"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/s00145-015-9206-4"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-32009-5_19"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-662-49384-7_15"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-78381-9_9"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-34618-8_2"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-45721-1_15"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1109/FOCS46700.2020.00068"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/0-387-34805-0_40"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/0-387-34805-0_39"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/3-540-68697-5_1"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.6028/NIST.FIPS.180-4"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-540-28628-8_19"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-540-24638-1_2"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/11535218_26"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/11761679_25"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/11818175_36"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-38348-9_16"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain V: Tweakable hashes, multi-target security, and Merkle-Damgard cryptanalysis ([P-079]-[P-098])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-079] Rogaway & Shrimpton (FSE 2004) — *Cryptographic Hash-Function Basics: Definitions, Implications, and Separations*
- **Citation:** Phillip Rogaway and Thomas Shrimpton. *"Cryptographic Hash-Function Basics: Definitions, Implications, and Separations for Preimage Resistance, Second-Preimage Resistance, and Collision Resistance."* In *FSE 2004*, Springer LNCS vol. 3017, pp. 371–388, 2004. DOI: `10.1007/978-3-540-25937-4_24` | IACR ePrint: `2004/035`
- **Core Result:** Proves every implication and black-box separation among `Pre`, `aPre`, `ePre`, `Sec`, `aSec`, `eSec` (`TCR`), and `Coll`, notably proving **`Sec` fails completely to imply `Pre` on length-preserving functions** ($m = \ell$).
- **SHRINCS Relevance & Prior Check:** Explains why `SM-TCR` on SHRINCS's length-preserving chain function `F: {0,1}^128 -> {0,1}^128` cannot imply `SM-PRE`, necessitating `SM-UD` and `SM-DSPR` in `[P-004]`.

### [P-080] Kelsey & Schneier (EUROCRYPT 2005) — *Second Preimages on $n$-Bit Hash Functions for Much Less than $2^n$ Work*
- **Citation:** John Kelsey and Bruce Schneier. *"Second Preimages on $n$-Bit Hash Functions for Much Less than $2^n$ Work."* In *EUROCRYPT 2005*, Springer LNCS vol. 3494, pp. 474–490, 2005. DOI: `10.1007/11426639_28` | IACR ePrint: `2004/304`
- **Core Result:** Breaks $2^n$ second-preimage resistance on strengthened Merkle–Damgård hashes over $2^k$-block messages in $k \cdot 2^{n/2+1} + 2^{n-k+1}$ work via expandable messages.
- **SHRINCS Relevance & Prior Check:** Neutralized in SHRINCS because SHA-256 retains a **256-bit internal chaining state** ($n_{\text{state}} = 256 \implies$ internal state collisions cost $> 2^{128}$) while outputs truncate to 128 bits with fixed per-function input lengths.

### [P-081] Kelsey & Kohno (EUROCRYPT 2006) — *Herding Hash Functions and the Nostradamus Attack*
- **Citation:** John Kelsey and Tadayoshi Kohno. *"Herding Hash Functions and the Nostradamus Attack."* In *EUROCRYPT 2006*, Springer LNCS vol. 4004, pp. 183–200, 2006. DOI: `10.1007/11761679_12` | IACR ePrint: `2005/281`
- **Core Result:** Builds $2^k$-wide **diamond collision structures** in $2^{n/2 + k/2 + 2}$ work to herd arbitrary prefixes into pre-committed Merkle–Damgård digests.
- **SHRINCS Relevance & Prior Check:** Confirms why 10-to-11-block `T_sf` and `T_sl` (which inject `ADRS` only in Block 2!) remain secure at 128-bit Category 1 *only* because SHA-256's internal state is 256 bits ($> 2^{128 + k/2}$ diamond cost), not 128 bits.

### [P-082] Biham & Dunkelman (2007) — *A Framework for Iterative Hash Functions – HAIFA*
- **Citation:** Eli Biham and Orr Dunkelman. *"A Framework for Iterative Hash Functions – HAIFA."* IACR Cryptology ePrint Archive, Report `2007/278`, 2007. URL: `https://eprint.iacr.org/2007/278`
- **Core Result:** Eliminates expandable-message, herding, and offline multi-target attacks by injecting a salt and bit-position counter into compression calls.
- **SHRINCS Relevance & Prior Check:** SHRINCS emulates HAIFA over plain SHA-256 via 64-byte `BlockPad(pk_seed)` (salting the initial chaining state `CV_1`) + 22-byte positional `ADRS` in Block 2.

### [P-083] Andreeva, Bouillaguet, Dunkelman, Fouque, Hoch, Kelsey, Shamir, & Zimmer (*J. Cryptol.* 2016) — *New Second-Preimage Attacks on Hash Functions*
- **Citation:** Elena Andreeva et al. *"New Second-Preimage Attacks on Hash Functions."* *Journal of Cryptology*, 29(4):657–696, 2016 (extending *EUROCRYPT 2008*, LNCS vol. 4965, pp. 270–288). DOI: `10.1007/s00145-015-9206-4`
- **Core Result:** Generalizes diamond-structure second-preimage attacks to multi-target Merkle tree nodes ($2^t$ untweaked targets drop work to $2^{n-t}$).
- **SHRINCS Relevance & Prior Check:** Proves why disjoint `ADRS` coordinates across all `FXMSS` and `SLH-DSA` nodes are essential; directly informs `FND-019736` (where Family B left `tree_address=0` across FORS/PORS instances!).

### [P-084] Bellare, Ristenpart, & Tessaro (CRYPTO 2012) — *Multi-Instance Security and Its Application to Password-Based Cryptography*
- **Citation:** Mihir Bellare, Thomas Ristenpart, and Stefano Tessaro. *"Multi-Instance Security and its Application to Password-Based Cryptography."* In *CRYPTO 2012*, Springer LNCS vol. 7417, pp. 312–329, 2012. DOI: `10.1007/978-3-642-32009-5_19` | IACR ePrint: `2012/313`
- **Core Result:** Proves per-instance random salting bounds amortized multi-user attacks across $u$ users to $O(q/2^n + q_{\text{offline}}/2^{|\text{salt}|})$.
- **SHRINCS Relevance & Prior Check:** Guarantees multi-user isolation across millions of Bitcoin SHRINCS UTXOs via independent 128-bit `pk_seed` salts.

### [P-085] Hülsing, Rijneveld, & Song (PKC 2016) — *Mitigating Multi-Target Attacks in Hash-Based Signatures (`XMSS-T` & `HRS`)*
- **Citation:** Andreas Hülsing, Joost Rijneveld, and Fang Song. *"Mitigating Multi-Target Attacks in Hash-Based Signatures."* In *PKC 2016*, Springer LNCS vol. 9614, pp. 387–416, 2016. DOI: `10.1007/978-3-662-49384-7_15` | IACR ePrint: `2015/1256`
- **Core Result:** Defines `SM-TCR`, `M-eTCR`, `DM-SPR`, and `Avg-Search_lambda` ($\le 8\lambda(q+1)^2$), proving distinct per-target tweaks achieve $p$-independent $\Theta(q/2^n)$ classical and $\Theta(q^2/2^n)$ QROM security.
- **SHRINCS Relevance & Prior Check:** Bedrock of SHRINCS's 128-bit tweakable hash design (`[HRS16]`), **except** for `[HRS16]`'s equation `(**)` claiming quadratic $4q^2/2^k$ for `ZeroDist`—proven **FALSE** against a 1-query superposition attack by Kudinov (`[P-004]` Remark C.7), replacing `4q^2/2^128` with linear `2q/2^64` and capping SHRINCS's QROM crossing at 58.0 bits!

### [P-086] Coretti, Dodis, Guo, & Steinberger (EUROCRYPT 2018) — *Random Oracles and Non-Uniformity (`AI-ROM`)*
- **Citation:** Sandro Coretti, Yevgeniy Dodis, Siyao Guo, and John Steinberger. *"Random Oracles and Non-Uniformity."* In *EUROCRYPT 2018*, Springer LNCS vol. 10820, pp. 227–258, 2018. DOI: `10.1007/978-3-319-78381-9_9` | IACR ePrint: `2017/937`
- **Core Result:** Proves in the Auxiliary-Input ROM that a $k$-bit public salt (`pk_seed`) limits $S$-bit offline preprocessing tables (Hellman tables built on SHA-256 before keygen) to $O((S+T)/2^k + T/2^n)$.
- **SHRINCS Relevance & Prior Check:** Validates SHRINCS's 128-bit `pk_seed` against classical stage-1 pre-keygen SHA-256 preprocessing ($\xi_1$ in `[P-004]` Lemma 4.1).

### [P-087] Bernstein & Hülsing (ASIACRYPT 2019) — *Decisional Second-Preimage Resistance: When Does SPR Imply PRE? (`SM-DSPR`)*
- **Citation:** Daniel J. Bernstein and Andreas Hülsing. *"Decisional Second-Preimage Resistance: When Does SPR Imply PRE?"* In *ASIACRYPT 2019*, Springer LNCS vol. 11923, pp. 33–62, 2019. DOI: `10.1007/978-3-030-34618-8_2` | IACR ePrint: `2019/492`
- **Core Result:** Introduces **`DSPR` / `SM-DSPR`** (deciding whether $|F^{-1}(F(x))| \ge 2$ above the $1 - 2/e$ random baseline) so `SPR + DSPR => PRE` on length-preserving functions, proving $p=1$ QROM bounds while leaving $p$-independent multi-target `SM-DSPR` open.
- **SHRINCS Relevance & Prior Check:** Source of `[P-004]` Table 6's conjectured `SM-DSPR` row (`(2q+1)/2^128` classical, `32(q+1)^2/2^128` quantum)—now removable via `[P-077]` (`ePrint 2026/632`) and `FND-001426`.

### [P-088] Dinur (EUROCRYPT 2020) — *Tight Time-Space Lower Bounds for Finding Multiple Collision Pairs*
- **Citation:** Itai Dinur. *"Tight Time-Space Lower Bounds for Finding Multiple Collision Pairs and Their Applications."* In *EUROCRYPT 2020*, Springer LNCS vol. 12105, pp. 405–434, 2020. DOI: `10.1007/978-3-030-45721-1_15` | IACR ePrint: `2020/229`
- **Core Result:** Proves unconditional $T^2 \cdot S = \tilde{\Omega}(C^2 \cdot N)$ time-space optimality of parallel collision search (`[P-124]`).
- **SHRINCS Relevance & Prior Check:** Proves optimality of `FND-000020`'s memoryless $2^{67.35}$ classical `H_grind` collision attack on stateful `BUFF` `MBS`.

### [P-089] Chung, Guo, Liu, & Qian (FOCS 2020) — *Tight Quantum Time-Space Tradeoffs for Function Inversion*
- **Citation:** Kai-Min Chung, Siyao Guo, Qipeng Liu, and Luowen Qian. *"Tight Quantum Time-Space Tradeoffs for Function Inversion."* In *IEEE FOCS 2020*, pp. 673–684, 2020. DOI: `10.1109/FOCS46700.2020.00068` | IACR ePrint: `2020/705`
- **Core Result:** Bounds quantum function inversion with classical/quantum preprocessing advice (Quantum AI-ROM) and salted pre-seed stage-1 queries.
- **SHRINCS Relevance & Prior Check:** Directly informs `[P-004]` Lemma 4.1(ii)'s stage-1 $4\xi_1 / \sqrt{|\mathcal{P}|} = 4\xi_1 / 2^{64}$ pre-reveal amplitude term (`FND-001841`).

### [P-090] Merkle (CRYPTO 1989) & Damgård (CRYPTO 1989) — *The Strengthened Merkle–Damgård Iterative Hash Construction*
- **Citation:** (1) Ralph C. Merkle, *"One Way Hash Functions and DES,"* in *CRYPTO '89*, LNCS vol. 435, pp. 428–446, 1990 (DOI: `10.1007/0-387-34805-0_40`); (2) Ivan B. Damgård, *"A Design Principle for Hash Functions,"* in *CRYPTO '89*, LNCS vol. 435, pp. 416–427, 1990 (DOI: `10.1007/0-387-34805-0_39`).
- **Core Result:** Proves collision-resistance preservation of length-strengthened iterative compression functions (`MD` strengthening).
- **SHRINCS Relevance & Prior Check:** Explains SHA-256's 64-byte block structure and length-padding exploited for `BlockPad(pk_seed)` midstate caching—and explains the block-prefix sharing refutation of `Conjecture 4.1` in `FND-000745` (where multi-block SHA-256 evaluations share intermediate MD chaining states!).

### [P-091] Bellare, Canetti, & Krawczyk (CRYPTO 1996) & NIST FIPS 198-1 — *Keying Hash Functions for Message Authentication (`HMAC`)*
- **Citation:** (1) Mihir Bellare, Ran Canetti, and Hugo Krawczyk, *"Keying Hash Functions for Message Authentication,"* in *CRYPTO '96*, LNCS vol. 1109, pp. 1–15, 1996 (DOI: `10.1007/3-540-68697-5_1`); (2) NIST `FIPS PUB 198-1`, *The Keyed-Hash Message Authentication Code (HMAC)*, July 2008.
- **Core Result:** Defines `HMAC(K, m) = H((K ⊕ opad) || H((K ⊕ ipad) || m))` and proves MAC/PRF security from compression-function properties.
- **SHRINCS Relevance & Prior Check:** Governs `PRF_msg_sl` and `PRF_msg_sf` (`HMAC-SHA-256(sk_prf, ...)` truncated to 16 B) in `SHRINCS.md`.

### [P-092] National Institute of Standards and Technology (Aug 2015) — *NIST FIPS PUB 180-4: Secure Hash Standard (`SHA-256` & `SHA-512`)*
- **Citation:** National Institute of Standards and Technology. *"Secure Hash Standard (SHS)."* `FIPS PUB 180-4`, Aug 2015. DOI: `10.6028/NIST.FIPS.180-4`
- **Core Result:** Normatively specifies 64-round `SHA-256` (32-bit words, 64B blocks, 256-bit state) and 80-round `SHA-512` (64-bit words, 128B blocks, 512-bit state).
- **SHRINCS Relevance & Prior Check:** Sole cryptographic primitive underlying SHRINCS (`SHA-256`) and P-521 Schnorr challenges (`SHA-512` in `p521.cpp`). Verified byte-level `H_grind` layout in R1 (`10B ADRS + 32B digest + 8B zeros + 2B counter = 52B` in Block 2 $\le 55$B single-block MD payload limit!).

### [P-093] Joux (CRYPTO 2004) — *Multicollisions in Iterated Hash Functions*
- **Citation:** Antoine Joux. *"Multicollisions in Iterated Hash Functions. Application to Cascaded Constructions."* In *CRYPTO 2004*, Springer LNCS vol. 3152, pp. 306–316, 2004. DOI: `10.1007/978-3-540-28628-8_19`
- **Core Result:** Constructs $2^t$-way multicollisions on $n$-bit-state Merkle–Damgård hashes in $t \cdot 2^{n/2}$ work (rather than $2^{n(2^t-1)/2^t}$).
- **SHRINCS Relevance & Prior Check:** Confirms why 256-bit internal SHA-256 chaining width ($2^{128}$ per block collision) is mandatory for 128-bit security across multi-block `T_sl`/`T_sf` compressions.

### [P-094] Maurer, Renner, & Holenstein (TCC 2004) — *Indifferentiability, Impossibility Results on Reductions, and Applications to the ROM*
- **Citation:** Ueli Maurer, Renato Renner, and Clemens Holenstein. *"Indifferentiability, Impossibility Results on Reductions, and Applications to the Random Oracle Methodology."* In *TCC 2004*, Springer LNCS vol. 2951, pp. 21–39, 2004. DOI: `10.1007/978-3-540-24638-1_2`
- **Core Result:** Introduces **indifferentiability** from an ideal primitive, guaranteeing secure composition in single-stage games when replacing a monolithic Random Oracle with an iterative compression construction.
- **SHRINCS Relevance & Prior Check:** Governs `Assumption 4.1` of `[P-004]` (instantiating ideal `Th_lambda` with SHA-256 compression calls), subject to multi-stage/public caveats (`[P-120]`).

### [P-095] Coron, Dodis, Malinaud, & Puniya (CRYPTO 2005) — *Merkle–Damgård Revisited: How to Construct a Hash Function (`chop-MD`)*
- **Citation:** Jean-Sébastien Coron, Yevgeniy Dodis, Cécile Malinaud, and Prashant Puniya. *"Merkle-Damgård Revisited: How to Construct a Hash Function."* In *CRYPTO 2005*, Springer LNCS vol. 3621, pp. 430–448, 2005. DOI: `10.1007/11535218_26` | IACR ePrint: `2004/314`
- **Core Result:** Proves plain full-output Merkle–Damgård fails indifferentiability due to length extension, whereas **output-truncated `chop-MD`** (dropping $s$ bits of an $n_{\text{state}}$-bit chaining state) and **HMAC/NMAC** achieve classical indifferentiability up to $O(\ell^2 q^2 / 2^s)$.
- **SHRINCS Relevance & Prior Check:** Because SHRINCS's six tweakable hashes (`F`, `H`, `T_sl`, `T_sf`, `T_k`, `H_grind`) truncate 256-bit SHA-256 by $s = 128$ bits (`[:16]`), `chop-MD` indifferentiability holds classically up to $q \approx 2^{64}$ (and up to $2^{84}$ in QROM per `[P-105]`), whereas full-32-byte `H_msg_sf` relies on its outer fixed-length two-pass SHA-256 envelope!

### [P-096] Bellare & Rogaway (EUROCRYPT 2006) — *The Security of Triple Encryption and a Framework for Code-Based Game-Playing Proofs*
- **Citation:** Mihir Bellare and Phillip Rogaway. *"The Security of Triple Encryption and a Framework for Code-Based Game-Playing Proofs."* In *EUROCRYPT 2006*, Springer LNCS vol. 4004, pp. 409–426, 2006. DOI: `10.1007/11761679_25` | IACR ePrint: `2004/331`
- **Core Result:** Formalizes code-based `identical-until-bad` game hops (`Pr[G_0] - Pr[G_1] <= Pr[bad]`).
- **SHRINCS Relevance & Prior Check:** Governs the `GAME.0 -> GAME.6` and `F.0 -> F.9` structure of `[P-004]` and its Lean 4 translation in `sa-lean-1` (`[P-008]`).

### [P-097] Bellare (CRYPTO 2006) — *New Proofs for NMAC and HMAC: Security Without Collision-Resistance*
- **Citation:** Mihir Bellare. *"New Proofs for NMAC and HMAC: Security Without Collision-Resistance."* In *CRYPTO 2006*, Springer LNCS vol. 4117, pp. 602–619, 2006. DOI: `10.1007/11818175_36` | IACR ePrint: `2006/043`
- **Core Result:** Proves `HMAC` is a secure `PRF` solely under `PRF` assumptions on the underlying compression function, even if the hash function's collision resistance is broken.
- **SHRINCS Relevance & Prior Check:** Ensures `PRF_msg_sl` and `PRF_msg_sf` (`HMAC-SHA-256`) maintain 128-bit classical-query PRF security (`cPRF`) without collision-resistance assumptions.

### [P-098] Mendel, Nad, & Schläffer (EUROCRYPT 2013) & Li, Liu, & Wang (CRYPTO 2024) — *Reduced-Round Cryptanalysis of SHA-256*
- **Citation:** (1) Florian Mendel, Tomislav Nad, and Martin Schläffer, *"Improving Local Collisions: New Attacks on Reduced SHA-256,"* in *EUROCRYPT 2013*, LNCS vol. 7881, pp. 262–278, 2013 (DOI: `10.1007/978-3-642-38348-9_16`); (2)명 / Hao Li, Fukang Liu, and Gaoli Wang (and New Collision/Preimage Records on Reduced SHA-256 up to 31/39 of 64 rounds), *CRYPTO 2024*, Springer LNCS, 2024 (ePrint `2024/349`).
- **Core Result:** After two decades of intensive differential/SAT/MILP cryptanalysis, practical collisions reach at most 31/64 rounds and theoretical collision/preimage attacks reach ~38–39/64 (or 45/64 free-start/pseudo-preimage) rounds of SHA-256, leaving a massive **25+ round (~39%–50%) structural safety margin** on full 64-round SHA-256.
- **SHRINCS Relevance & Prior Check:** Empirically anchors Axis 1 of `shrincs_swarm_consensus_and_spec_analysis.md`: full 64-round SHA-256 exhibits one of the largest unbroken cryptanalytic margins in modern cryptography.

