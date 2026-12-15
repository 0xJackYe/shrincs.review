---
id: "CON-lit-d02-foundational-ots-traversals"
type: "concept"
title: "Literature Domain II: Foundational OTS, incomparable encodings, and Merkle traversals ([P-013]-[P-036])"
summary: "Annotated cryptographic bibliography ([P-013]-[P-036]) covering Lamport, Winternitz, Bos-Chaum constant-sum encodings, directed-acyclic-graph OTS, UOWHF/TCR foundations, and Fractal/Szydlo/BDS Merkle tree traversal algorithms."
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
    target: "CON-lamport-ots"
  - type: "explains"
    target: "CON-wots"
  - type: "explains"
    target: "CON-merkle-tree"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "SPC-wots-schemes"
  - type: "cites"
    target: "SPC-xmss"
  - type: "cites"
    target: "FND-000020"
  - type: "cites"
    target: "FND-015045"
  - type: "cites"
    target: "GRV-000109"
sources:
  - url: "https://eprint.iacr.org/2005/192"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2019/844"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/3-540-48184-2_32"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/0-387-34805-0_21"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/73007.73011"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/BF02254791"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/3-540-48071-4_1"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/3-540-48658-5_9"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/3-540-60922-9_35"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/BFb0034843"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/BFb0052256"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/11586821_8"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-540-88403-3_8"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1016/j.ipl.2008.05.004"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-21969-6_23"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/3-540-36563-X_21"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-540-24676-3_32"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-540-88403-3_5"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-540-72738-5_3"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-540-85893-5_8"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-35999-6_9"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-662-49384-7_17"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain II: Foundational OTS, incomparable encodings, and Merkle traversals ([P-013]-[P-036])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-013] Lamport (1979) — *Constructing Digital Signatures from a One-Way Function*
- **Citation:** Leslie Lamport. *"Constructing Digital Signatures from a One-Way Function."* SRI International Technical Report `CSL-98`, Oct 18, 1979. URL: `lamport.azurewebsites.net/pubs/dig-sig.pdf`
- **Core Result:** Constructs the first one-time signature scheme from an arbitrary one-way function $f: \{0,1\}^n \to \{0,1\}^n$ by revealing one preimage from each of $m$ bit-pairs $\{x_{i,0}, x_{i,1}\}$.
- **SHRINCS Relevance & Prior Check:** Foundation of one-wayness reductions for `WOTS+C`, `WOTS-TW`, and `FORS` leaves, and illustrates why two-time OTS disclosure immediately leaks the bitwise/coordinate envelope for forgery.

### [P-014] Merkle (1979) — *Secrecy, Authentication, and Public Key Systems*
- **Citation:** Ralph C. Merkle. *"Secrecy, Authentication, and Public Key Systems."* PhD Dissertation, Stanford University, Technical Report `1979-1`, June 1979. URL: `www.ralphmerkle.com/papers/Certified1979.pdf`
- **Core Result:** Invents binary **Merkle authentication trees**, compressed checksum Lamport OTS, and records Robert Winternitz's multi-step hash-chain OTS compression.
- **SHRINCS Relevance & Prior Check:** Cited as `[^merkle]` in `SHRINCS.md`. Original untweaked Merkle trees required $2n$-bit collision resistance; SHRINCS halves node width to $n = 16$ B by adding `pk_seed` + directional `ADRS` tweaks.

### [P-015] Merkle (CRYPTO 1987) — *A Digital Signature Based on a Conventional Encryption Function*
- **Citation:** Ralph C. Merkle. *"A Digital Signature Based on a Conventional Encryption Function."* In *Advances in Cryptology — CRYPTO '87*, Springer LNCS vol. 293, pp. 369–378, 1988. DOI: `10.1007/3-540-48184-2_32`
- **Core Result:** Builds multi-time tree signatures solely from symmetric compression primitives and introduces dynamic multi-layer certification where upper OTS leaves sign child tree roots on demand.
- **SHRINCS Relevance & Prior Check:** Direct ancestor of SHRINCS's stateless $d=5$ hypertree, contrasting with SHRINCS's deliberate choice of a *single-tree* (non-hierarchical) `FXMSS` stateful path to keep 1st-spend signatures at 548 bytes.

### [P-016] Merkle (CRYPTO 1989) — *A Certified Digital Signature*
- **Citation:** Ralph C. Merkle. *"A Certified Digital Signature."* In *Advances in Cryptology — CRYPTO '89*, Springer LNCS vol. 435, pp. 218–238, 1990. DOI: `10.1007/0-387-34805-0_21`
- **Core Result:** Archival exposition of **Winternitz OTS (`WOTS`)** with inverse-sum checksum $C = \sum_{i=0}^{\ell_1 - 1}(w - 1 - a_i)$ and growing unbalanced certification trees.
- **SHRINCS Relevance & Prior Check:** Defines `WOTS_TW_CHECKSUM_MAX - sum(msg_indexes)` in SHRINCS's stateless `WOTS-TW` (including the 4-bit left-shift alignment for 9-bit checksums into 3 base-16 nibbles verified in `GRV-000109`), and inspires `UXMSS`'s growing authentication spine without intermediate OTS links.

### [P-017] Naor & Yung (STOC 1989) — *Universal One-Way Hash Functions and Their Cryptographic Applications*
- **Citation:** Moni Naor and Moti Yung. *"Universal One-Way Hash Functions and their Cryptographic Applications."* In *Proceedings of the 21st Annual ACM Symposium on Theory of Computing (STOC '89)*, pp. 33–43, ACM, 1989. DOI: `10.1145/73007.73011`
- **Core Result:** Introduces **UOWHFs** (pre-key target commitment $x$, post-key second-preimage resistance $h_k(x') = h_k(x)$), proving digital signatures do not require collision-resistant hash functions ($2^{n/2}$ birthday bound).
- **SHRINCS Relevance & Prior Check:** Explains `SHRINCS.md` footnote `[^why128]`: honest-key EU-CMA security reaches ~121.5–127 classical bits using **128-bit truncated SHA-256 outputs** (`n = 16` B) because every hash is keyed by `pk_seed` or per-signature randomizer `R`—whereas malicious-key `BUFF` `MBS` (`[P-137]`, `FND-000020`) *does* fall back to the birthday bound!

### [P-018] Even, Goldreich, & Micali (CRYPTO 1989 / *J. Cryptology* 1996) — *On-Line/Off-Line Digital Signatures*
- **Citation:** Shimon Even, Oded Goldreich, and Silvio Micali. *"On-Line/Off-Line Digital Signatures."* In *CRYPTO '89*, LNCS vol. 435, pp. 263–275, 1990; journal version in *Journal of Cryptology*, 9(1):35–67, 1996. DOI: `10.1007/BF02254791`
- **Core Result:** Formalizes splitting signing into message-independent off-line precomputation and ultra-fast on-line execution once the message arrives.
- **SHRINCS Relevance & Prior Check:** Underpins `FXMSS` tree caching (reducing on-line stateful signing to ~338 hashes on average), while highlighting that `WOTS+C` retains an irreducible *on-line* message-dependent grinding loop averaging ~65.8 `H_grind` calls (up to 65,536 worst-case spikes on hardware wallets).

### [P-019] Bos & Chaum (CRYPTO 1992) — *Provably Unforgeable Signatures*
- **Citation:** Jurjen N. Bos and David Chaum. *"Provably Unforgeable Signatures."* In *Advances in Cryptology — CRYPTO '92*, Springer LNCS vol. 740, pp. 1–14, 1993. DOI: `10.1007/3-540-48071-4_1`
- **Core Result:** Formulates checksum-free one-time signatures via **Sperner antichains (incomparable encodings)**—specifically constant-weight subsets and constant-sum chain vectors $\{a \in \{0,\dots,w-1\}^\ell : \sum a_i = S\}$ where no distinct valid vector dominates another coordinate-wise.
- **SHRINCS Relevance & Prior Check:** Direct mathematical foundation of `WOTS+C` (`32` chains, $w=16$, Sperner middle-slice sum $S = 240$ of cardinality $\approx 2^{121.9627}$), while showing why signing *two* messages shatters the antichain (intersecting upper cones cover $\sim 2^{83.5}$ valid sum-240 vectors, `[P-163]`).

### [P-020] Bleichenbacher & Maurer (CRYPTO 1994) — *Directed Acyclic Graphs, One-Way Functions and Digital Signatures*
- **Citation:** Daniel Bleichenbacher and Ueli M. Maurer. *"Directed Acyclic Graphs, One-Way Functions and Digital Signatures."* In *CRYPTO '94*, Springer LNCS vol. 839, pp. 75–82, 1994. DOI: `10.1007/3-540-48658-5_9`
- **Core Result:** Models general black-box OWF one-time signature schemes as **Directed Acyclic Graphs (DAGs)** whose valid signatures form maximal antichains of compatible vertex patterns.
- **SHRINCS Relevance & Prior Check:** Explains why SHRINCS uses 32 disjoint parallel chains (`WOTS+C`) rather than coupled multi-input DAGs: parallel chains enable 8-way SIMD (`sha256x8`) vectorization and tight $w$-hybrid multi-target `SM-UD` reductions.

### [P-021] Bleichenbacher & Maurer (STACS 1996) — *Optimal Tree-Based One-Time Digital Signature Schemes*
- **Citation:** Daniel Bleichenbacher and Ueli M. Maurer. *"Optimal Tree-Based One-Time Digital Signature Schemes."* In *STACS '96*, Springer LNCS vol. 1046, pp. 363–374, 1996. DOI: `10.1007/3-540-60922-9_35`
- **Core Result:** Characterizes exact combinatorial message capacity across tree-structured OTS DAGs for fixed signature length and hash evaluation budget.
- **SHRINCS Relevance & Prior Check:** Together with `[P-069]`, confirms that constant-sum Winternitz (`WOTS+C`) achieves the theoretical size minimum among all tree-based OTS encodings at $w = 16, n = 128$.

### [P-022] Bleichenbacher & Maurer (ASIACRYPT 1996) — *On the Efficiency of One-Time Digital Signatures*
- **Citation:** Daniel Bleichenbacher and Ueli M. Maurer. *"On the Efficiency of One-Time Digital Signatures."* In *ASIACRYPT '96*, Springer LNCS vol. 1163, pp. 145–158, 1996. DOI: `10.1007/BFb0034843`
- **Core Result:** Investigates minimal OWF evaluations per signed bit in general non-tree OTS DAGs (whose claimed non-tree optimality construction was later shown flawed after 27 years by Zhang, Cui, and Yu `[P-069]`).
- **SHRINCS Relevance & Prior Check:** Historical cautionary tale motivating mechanized verification (`Lean 4` / `Rocq`) of incomparable OTS antichain reductions.

### [P-023] Bellare & Rogaway (CRYPTO 1997) — *Collision-Resistant Hashing: Towards Making UOWHFs Practical*
- **Citation:** Mihir Bellare and Phillip Rogaway. *"Collision-Resistant Hashing: Towards Making UOWHFs Practical."* In *CRYPTO '97*, Springer LNCS vol. 1294, pp. 470–484, 1997. DOI: `10.1007/BFb0052256`
- **Core Result:** Introduces **Target Collision Resistance (`TCR` / `eTCR`)** and proves that naive Merkle–Damgård iteration fails to preserve `TCR` without per-level keys/bitmasks.
- **SHRINCS Relevance & Prior Check:** Highlights a crucial SHRINCS prior: because SHRINCS uses the unmasked **`Simple`** construction (`sha256(pk_seed || 0^48 || ADRS || M)[:16]`) over multi-block `T_sl` (11 blocks) and `T_sf` (10 blocks) without XOR bitmasks, its security relies on ROM/QROM modeling of 256-bit-state SHA-256 (`Assumption 4.1`), not standard-model single-block `TCR`.

### [P-024] Coronado García (2005) — *On the Security and the Efficiency of the Merkle Signature Scheme*
- **Citation:** Luis Carlos Coronado García. *"On the Security and the Efficiency of the Merkle Signature Scheme."* IACR Cryptology ePrint Archive, Report `2005/192`, 2005. URL: `https://eprint.iacr.org/2005/192`
- **Core Result:** Shows that structural layer/leaf ambiguity in plain Merkle trees lets birthday-collision attackers forge via subtree truncation/extension, and proves reductions to Second-Preimage Resistance (`SPR`) via domain separation.
- **SHRINCS Relevance & Prior Check:** Directly informs shape-agnostic `FXMSS`, where leaves can reside at *any* depth $\delta \in [1, 255]$ unknown to the verifier: `T_sf` (`SF_WOTS_C_PK = 17`, 598 B) and `H` (`SF_FXMSS_TREE = 18`, 118 B) are separated via `SM-TCR-EXCL` and the prefix-free full-binary-tree anchor invariant $\mathcal{A} \cap \mathcal{I} = \emptyset$.

### [P-025] Dods, Smart, & Stam (IMACC 2005) — *Hash Based Digital Signature Schemes*
- **Citation:** Chris Dods, Nigel P. Smart, and Martijn Stam. *"Hash Based Digital Signature Schemes."* In *Cryptography and Coding (IMACC 2005)*, Springer LNCS vol. 3796, pp. 96–115, 2005. DOI: `10.1007/11586821_8`
- **Core Result:** Introduces the **Undetectability (`UD`)** hash property (indistinguishability of $H(u)$ on uniform secret $u$ from random) required to embed preimage challenges into iterated Winternitz chains.
- **SHRINCS Relevance & Prior Check:** Cited as `[DSS05]` in `[P-004]` Table 6; enters Theorems 4.1–4.3 multiplied by $w = 16$ (`16ξ / 2^128` classical, `64ξ^2 / 2^128` quantum per path).

### [P-026] Dahmen, Okeya, Takagi, & Vuillaume (PQCrypto 2008) — *Digital Signatures Out of Second-Preimage Resistant Hash Functions*
- **Citation:** Erik Dahmen, Katsuyuki Okeya, Tsuyoshi Takagi, and Camille Vuillaume. *"Digital Signatures Out of Second-Preimage Resistant Hash Functions."* In *PQCrypto 2008*, Springer LNCS vol. 5299, pp. 109–123, 2008. DOI: `10.1007/978-3-540-88403-3_8`
- **Core Result:** Reduces stateful Merkle EU-CMA security in the standard model purely to `SPR` and `OW` by combining per-signature PRF randomizers $R$ with keyed message compression.
- **SHRINCS Relevance & Prior Check:** Explains why SHRINCS's `H_msg_sf` outputs **32 full bytes (256 bits)** into `H_grind` (driving the `SM-rTCR` digest-collision term down to $8(q+1)^2 / 2^{256}$ so only the 128-bit `R` reprogramming term remains).

### [P-027] Steinwandt & Villányi (2008) — *A One-Time Signature Using Run-Length Encoding*
- **Citation:** Rainer Steinwandt and Viktória I. Villányi. *"A One-Time Signature Using Run-Length Encoding."* *Information Processing Letters*, 108(4):179–185, Oct 2008. DOI: `10.1016/j.ipl.2008.05.004`
- **Core Result:** Compresses OTS chains via deterministic run-length incomparable encodings mapped onto unequal chain lengths.
- **SHRINCS Relevance & Prior Check:** Contrasts variable-length chain encodings (which impede 8-way SIMD `sha256x8` batching) against `WOTS+C`'s uniform 32×16 chains.

### [P-028] Buchmann, Dahmen, Ereth, Hülsing, & Rückert (AFRICACRYPT 2011) — *On the Security of the Winternitz One-Time Signature Scheme*
- **Citation:** Johannes Buchmann, Erik Dahmen, Sarah Ereth, Andreas Hülsing, and Markus Rückert. *"On the Security of the Winternitz One-Time Signature Scheme."* In *AFRICACRYPT 2011*, Springer LNCS vol. 6737, pp. 363–378, 2011. DOI: `10.1007/978-3-642-21969-6_23` | IACR ePrint: `2011/191`
- **Core Result:** Quantifies the $w^2$ / exponential tightness degradation of untweaked iterated Winternitz chains $f^k(x)$ under `CR` or `PRF` reductions.
- **SHRINCS Relevance & Prior Check:** Explains why every step $j \in \{0,\dots,14\}$ in `wots_tw_chain_iter` and `wots_c_chain_iter` increments `hash_index` inside `ADRS` word 3.

### [P-029] Jakobsson, Leighton, Micali, & Szydlo (CT-RSA 2003) — *Fractal Merkle Tree Representation and Traversal*
- **Citation:** Markus Jakobsson, Frank Thomson Leighton, Silvio Micali, and Michael Szydlo. *"Fractal Merkle Tree Representation and Traversal."* In *CT-RSA 2003*, Springer LNCS vol. 2612, pp. 314–326, 2003. DOI: `10.1007/3-540-36563-X_21`
- **Core Result:** Bounds sequential balanced height-$H$ Merkle signing to $2H/\log_2 H$ worst-case hash evaluations per signature in $O(H^2/\log_2 H)$ node storage via stacked `Exist`/`Desire` pebbles.
- **SHRINCS Relevance & Prior Check:** Enables kilobyte-RAM sequential signing for `BXMSS` ($D = 20$), while warning that corrupting persisted auxiliary traversal caches injects invalid authentication paths unless checked against `sf_root`.

### [P-030] Szydlo (EUROCRYPT 2004) — *Merkle Tree Traversal in Log Space and Time*
- **Citation:** Michael Szydlo. *"Merkle Tree Traversal in Log Space and Time."* In *EUROCRYPT 2004*, Springer LNCS vol. 3027, pp. 541–554, 2004. DOI: `10.1007/978-3-540-24676-3_32`
- **Core Result:** Proves the asymptotic optimum for balanced Merkle traversal: $H/2$ worst-case leaf computations in $\le 3H$ stored nodes.
- **SHRINCS Relevance & Prior Check:** Establishes a ~960-byte SRAM floor ($3 \times 20 \times 16\text{ B}$) for million-signature `BXMSS-20` traversal on Secure Elements.

### [P-031] Buchmann, Dahmen, & Schneider (PQCrypto 2008) — *Merkle Tree Traversal Revisited (The BDS Algorithm)*
- **Citation:** Johannes A. Buchmann, Erik Dahmen, and Michael Schneider. *"Merkle Tree Traversal Revisited."* In *PQCrypto 2008*, Springer LNCS vol. 5299, pp. 63–78, 2008. DOI: `10.1007/978-3-540-88403-3_5` | IACR ePrint: `2008/306`
- **Core Result:** Introduces **BDS traversal**, achieving $(H-K)/2$ worst-case leaf evaluations per signature in $3.5H - 4 + 2^K - K - 1$ stored nodes by caching top-$K$ right nodes and `keep` parents.
- **SHRINCS Relevance & Prior Check:** Contrasts bottom-up `BXMSS` BDS traversal against top-down `UXMSS` (`depth = 255`): with a 4,080-byte (`255 * 16 B`) NVRAM spine cache, `UXMSS` needs **zero** sibling leaf recomputations (~3.1k hashes/sig), whereas stateless-APDU devices without spine caching (`IMP-famb-ledger`) pay worst-case 256-leaf recomputation (~266k hashes) on the very first spend!

### [P-032] Buchmann, Dahmen, Klintsevich, Okeya, & Vuillaume (ACNS 2007) — *Merkle Signatures with Virtually Unlimited Signature Capacity (`GMSS`)*
- **Citation:** Johannes Buchmann, Erik Dahmen, Elena Klintsevich, Katsuyuki Okeya, and Camille Vuillaume. *"Merkle Signatures with Virtually Unlimited Signature Capacity."* In *ACNS 2007*, Springer LNCS vol. 4521, pp. 31–45, 2007. DOI: `10.1007/978-3-540-72738-5_3` | IACR ePrint: `2007/074`
- **Core Result:** Schedules BDS traversal across $L$ stacked stateful Merkle layers for real-time signing up to $2^{80}$ signatures.
- **SHRINCS Relevance & Prior Check:** Demonstrates the severe multi-layer state-serialization complexity SHRINCS avoids by rejecting `GMSS`/`XMSS^MT` on its stateful path.

### [P-033] Rohde, Eisenbarth, Dahmen, Buchmann, & Paar (CARDIS 2008) — *Fast Hash-Based Signatures on Constrained Devices*
- **Citation:** Sebastian Rohde, Thomas Eisenbarth, Erik Dahmen, Johannes Buchmann, and Christof Paar. *"Fast Hash-Based Signatures on Constrained Devices."* In *CARDIS 2008*, Springer LNCS vol. 5189, pp. 104–117, 2008. DOI: `10.1007/978-3-540-85893-5_8`
- **Core Result:** Implements stateful MSS + BDS traversal on an 8-bit AVR smartcard within 4 KB SRAM and 32 KB EEPROM.
- **SHRINCS Relevance & Prior Check:** Confirms feasibility of stateful `FXMSS` signing within tiny Secure Element memory budgets.

### [P-034] Hülsing, Busold, & Buchmann (SAC 2012) — *Forward Secure Signatures on Smart Cards (`XMSS+`)*
- **Citation:** Andreas Hülsing, Christoph Busold, and Johannes Buchmann. *"Forward Secure Signatures on Smart Cards."* In *SAC 2012*, Springer LNCS vol. 7707, pp. 119–133, 2013. DOI: `10.1007/978-3-642-35999-6_9` | IACR ePrint: `2018/924`
- **Core Result:** Engineers full on-card keygen and signing on an Infineon `SLE78` Secure Element, addressing EEPROM $10^5$-cycle page wear, user-consent gating, and USB/card-tearing atomic NVRAM commits.
- **SHRINCS Relevance & Prior Check:** Direct hardware engineering benchmark exposing `DmitriiKJ/ledger_shrincs` (`PIN-R4-famB-ledger`, `FND-015045`), which failed to persist `state_ctr` in NVRAM altogether!

### [P-035] Hülsing, Rijneveld, & Schwabe (PKC 2016) — *ARMed SPHINCS: Computing a 41KB Signature in 16KB of RAM*
- **Citation:** Andreas Hülsing, Joost Rijneveld, and Peter Schwabe. *"ARMed SPHINCS: Computing a 41KB signature in 16KB of RAM."* In *PKC 2016*, Springer LNCS vol. 9614, pp. 446–470, 2016. DOI: `10.1007/978-3-662-49384-7_17` | IACR ePrint: `2015/1042`
- **Core Result:** Streams multi-kilobyte stateless hypertree signatures chunk-by-chunk in $< 16\text{ KB}$ SRAM without buffering the full signature.
- **SHRINCS Relevance & Prior Check:** Exposes a critical APDU streaming vs. fault-safety trap: if a hardware wallet streams layers `0..3` over USB before checking layer `4`, a glitch during layer `4` leaks unverified lower chunks! Hardware wallets must buffer the 5,777 B signature or AEAD-encrypt streamed chunks under an ephemeral key released *only* after full self-verification passes.

### [P-036] Kannwischer, Rijneveld, Schwabe, & Stoffelen (2019) — *pqm4: Testing and Benchmarking NIST PQC on ARM Cortex-M4*
- **Citation:** Matthias J. Kannwischer, Joost Rijneveld, Peter Schwabe, and Ko Stoffelen. *"pqm4: Testing and Benchmarking NIST PQC on ARM Cortex-M4."* IACR Cryptology ePrint Archive, Report `2019/844`, 2019. URL: `https://eprint.iacr.org/2019/844`
- **Core Result:** Establishes cycle-accurate ARM Cortex-M4 latency and stack benchmarks for SHA-256 `SPHINCS+` (~hundreds of millions of cycles per stateless signature).
- **SHRINCS Relevance & Prior Check:** Quantifies the multi-second MCU execution window of SHRINCS's 1.71M-compression stateless fallback (`[P-169]` blind voltage-glitching window) and motivates `UXMSS` (~3.1k cached compressions) for interactive hardware-wallet UX.

