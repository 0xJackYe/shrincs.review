---
id: "CON-lit-d03-fts-standardized-hbs"
type: "concept"
title: "Literature Domain III: Few-time signatures, LMS, XMSS, SPHINCS+, SLH-DSA, and ITSR/UD notes ([P-037]-[P-062])"
summary: "Annotated cryptographic bibliography ([P-037]-[P-062]) covering BiBa, HORS, PORS, RFC 8554 LMS/HSS, RFC 8391 XMSS, SPHINCS, SPHINCS+, FIPS 205 SLH-DSA, reduced-budget stateless parameterizations, and ITSR/SM-UD proof notes."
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
    target: "CON-fors"
  - type: "explains"
    target: "CON-slh-dsa"
  - type: "explains"
    target: "CON-itsr"
  - type: "explains"
    target: "CON-sm-ud"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "SPC-slh-dsa"
  - type: "cites"
    target: "SPC-fors"
  - type: "cites"
    target: "SPC-relation-to-slh-dsa"
  - type: "cites"
    target: "PIN-R4-sa"
  - type: "cites"
    target: "FND-000014"
  - type: "cites"
    target: "FND-000801"
  - type: "cites"
    target: "FND-001426"
  - type: "cites"
    target: "FND-001841"
  - type: "cites"
    target: "FND-003661"
  - type: "cites"
    target: "FND-005913"
  - type: "cites"
    target: "FND-010148"
  - type: "cites"
    target: "FND-018423"
  - type: "cites"
    target: "FND-024291"
  - type: "cites"
    target: "FND-024376"
  - type: "cites"
    target: "GRV-000109"
  - type: "cites"
    target: "GRV-000188"
sources:
  - url: "https://eprint.iacr.org/2017/909"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2022/1725"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2024/018"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2017/349"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/501983.501989"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/3-540-45455-1_11"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-76953-0_12"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-25405-5_8"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-40588-4_14"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-662-46800-5_15"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-49100-4_12"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.17487/RFC8391"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.17487/RFC8554"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/3319535.3363229"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.6028/NIST.SP.800-208"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.6028/NIST.IR.8413"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.6028/NIST.FIPS.205"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-68382-4_8"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1109/FPL50879.2020.00015"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/3-540-45539-6_32"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/11941378_25"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/3488932.3524129"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain III: Few-time signatures, LMS, XMSS, SPHINCS+, SLH-DSA, and ITSR/UD notes ([P-037]-[P-062])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-037] Perrig (CCS 2001) — *The BiBa One-Time Signature and Broadcast Authentication Protocol*
- **Citation:** Adrian Perrig. *"The BiBa One-Time Signature and Broadcast Authentication Protocol."* In *ACM CCS '01*, pp. 28–37, ACM, 2001. DOI: `10.1145/501983.501989`
- **Core Result:** Introduces **Few-Time Signatures (FTS)** (*Bins and Balls*) with graceful multi-message security degradation.
- **SHRINCS Relevance & Prior Check:** Explains why SHRINCS's $2^{45}$-leaf stateless hypertree *must* terminate in an FTS (`FORS`) rather than an OTS: at $q_s = 2^{40}$, birthday leaf collisions start at $2^{22.5}$ signatures and peak leaves see ~15–20+ reuses.

### [P-038] Reyzin & Reyzin (ACISP 2002) — *Better than BiBa: Short One-Time Signatures with Fast Signing and Verifying (`HORS`)*
- **Citation:** Leonid Reyzin and Natan Reyzin. *"Better than BiBa: Short One-Time Signatures with Fast Signing and Verifying."* In *ACISP 2002*, Springer LNCS vol. 2384, pp. 144–153, 2002. DOI: `10.1007/3-540-45455-1_11` | IACR ePrint: `2002/014`
- **Core Result:** Introduces **HORS** (*Hash to Obtain Random Subset*), mapping message digests to $k$ subset indices out of $t = 2^a$ secret preimages with $r$-subset degradation $(rk/t)^k$.
- **SHRINCS Relevance & Prior Check:** Governs FORS occupancy degradation in SHRINCS ($k=10, t=2^{13}$) and exposes how aggressive **hypertree pruning** (`[P-078]`) rapidly drives $r$-subset collisions past the 128-bit security floor if two devices import the same pruned seed.

### [P-039] Aumasson & Endignoux (2017) — *Clarifying the Subset-Resilience Problem*
- **Citation:** Jean-Philippe Aumasson and Guillaume Endignoux. *"Clarifying the Subset-Resilience Problem."* IACR Cryptology ePrint Archive, Report `2017/909`, Sept 2017. URL: `https://eprint.iacr.org/2017/909`
- **Core Result:** Exposes weak-message duplicate-index grinding attacks on single-pool `HORS`/`HORST` (shrinking effective subset size $k' < k$) and proposes duplicate-free **PORS**.
- **SHRINCS Relevance & Prior Check:** Explains why Family A SHRINCS uses **FORS** ($k=10$ *disjoint* trees of $2^{13}$ leaves, guaranteeing exact cardinality $k=10$ via simple `base_2b` bit-slicing).

### [P-040] Aumasson & Endignoux (CT-RSA 2018) — *Improving Stateless Hash-Based Signatures (`Gravity-SPHINCS`)*
- **Citation:** Jean-Philippe Aumasson and Guillaume Endignoux. *"Improving Stateless Hash-Based Signatures."* In *CT-RSA 2018*, Springer LNCS vol. 10808, pp. 223–242, 2018. DOI: `10.1007/978-3-319-76953-0_12` | IACR ePrint: `2017/933`
- **Core Result:** Introduces `PORS`, **Octopus** deduplicated multi-leaf authentication paths, top-subtree secret caching, and maskless Merkle hashing.
- **SHRINCS Relevance & Prior Check:** Explains why Family A rejected variable-length Octopus paths (which broke `shrincs-rs` in `FND-003661`) to preserve strict fixed length (`5,777 B` stateless > `4,619 B` max stateful).

### [P-041] Leighton & Micali (1995) — *Large Provably Fast and Secure Digital Signature Schemes Based on Secure Hash Functions (`LMS`)*
- **Citation:** Frank Thomson Leighton and Silvio Micali. *"Large Provably Fast and Secure Digital Signature Schemes Based on Secure Hash Functions."* U.S. Patent `5,432,852`, filed July 27, 1993, issued July 11, 1995 (expired 2013).
- **Core Result:** Pioneers maskless prefix-tweaked tree/chain hashing `H(I || q || i || j || x)` across single-tree `LMS` and hierarchical `HSS`.
- **SHRINCS Relevance & Prior Check:** Structural ancestor of SHRINCS's `Simple` unmasked `SHA-256(pk_seed || 0^48 || ADRS || M)[:16]` tweakable hashes; unlike LMS (which embeds a 4-byte tree-height typecode in `PK`), SHRINCS omits tree shape from `PK` and relies on `SM-TCR-EXCL` (`[P-004]`).

### [P-042] Buchmann, Dahmen, & Hülsing (PQCrypto 2011) — *XMSS: A Practical Forward Secure Signature Scheme Based on Minimal Security Assumptions*
- **Citation:** Johannes A. Buchmann, Erik Dahmen, and Andreas Hülsing. *"XMSS – A Practical Forward Secure Signature Scheme Based on Minimal Security Assumptions."* In *PQCrypto 2011*, Springer LNCS vol. 7071, pp. 117–129, 2011. DOI: `10.1007/978-3-642-25405-5_8` | IACR ePrint: `2011/484`
- **Core Result:** Achieves standard-model $n$-bit EU-CMA security from $n$-bit internal tree nodes (`SPR` + `PRF`, no collision resistance) with directional positional addressing and forward-secure PRNG updates.
- **SHRINCS Relevance & Prior Check:** Justifies SHRINCS's 16-byte nodes and directional `FXMSS` trees (`[^xmss-directional]`), while highlighting a vital distinction: **SHRINCS is NOT forward-secure** because static `sk_seed` is retained for BIP-39 seed recovery and stateless fallback!

### [P-043] Hülsing, Rausch, & Buchmann (CD-ARES 2013) — *Optimal Parameters for $\text{XMSS}^{\text{MT}}$*
- **Citation:** Andreas Hülsing, Lea Rausch, and Johannes Buchmann. *"Optimal Parameters for $\text{XMSS}^{\text{MT}}$."* In *CD-ARES / MoCrySEn 2013*, Springer LNCS vol. 8128, pp. 194–208, 2013. DOI: `10.1007/978-3-642-40588-4_14` | IACR ePrint: `2017/966`
- **Core Result:** Optimizes stacked multi-tree stateful `XMSS^MT` parameters $(H, d, w)$ and multi-layer BDS state budgets.
- **SHRINCS Relevance & Prior Check:** Confirms why `SHRINCS.md` L352–375 rejects `XMSS^MT` ($\ge 2$ WOTS layers would push 1st-spend signatures $> 1,100$ B and bloat per-key state from 1–8 counter bytes to kilobytes).

### [P-044] Bernstein et al. (EUROCRYPT 2015) — *SPHINCS: Practical Stateless Hash-Based Signatures*
- **Citation:** Daniel J. Bernstein, Daira Hopwood, Andreas Hülsing, Tanja Lange, Ruben Niederhagen, Louiza Papachristodoulou, Michael Schneider, Peter Schwabe, and Zooko Wilcox-O'Hearn. *"SPHINCS: Practical Stateless Hash-Based Signatures."* In *EUROCRYPT 2015*, Springer LNCS vol. 9056, pp. 368–397, 2015. DOI: `10.1007/978-3-662-46800-5_15` | IACR ePrint: `2014/795`
- **Core Result:** First practical stateless HBS (`SPHINCS-256`, 41 KB sigs), combining a $d=12, h=60$ hypertree with pseudorandomly selected `HORST` FTS leaves.
- **SHRINCS Relevance & Prior Check:** Cited as `[^sphincs]` in `SHRINCS.md`. `SPHINCS-256` decoupled `H_msg` from leaf index selection, incurring severe multi-target FTS loss later solved by `SPHINCS+` verifiable index selection (`ITSR`).

### [P-045] Katz (SSR 2016) — *Analysis of a Proposed Hash-Based Signature Standard*
- **Citation:** Jonathan Katz. *"Analysis of a Proposed Hash-Based Signature Standard."* In *Security Standardisation Research (SSR 2016)*, Springer LNCS vol. 10074, pp. 261–273, 2016. DOI: `10.1007/978-3-319-49100-4_12`
- **Core Result:** Proves that hashing a random per-public-key 16-byte identifier `I` (`pk_seed`) into every OTS and Merkle hash call eliminates multi-user security degradation across millions of deployed keys.
- **SHRINCS Relevance & Prior Check:** Mandates that HD Bitcoin wallets (`bdk-dev`) derive an *independent* 16-byte `pk_seed` per SHRINCS child address (never sharing one `pk_seed` across addresses to cache SHA-256 midstates!).

### [P-046] Hülsing, Butin, Gazdag, Rijneveld, & Mohaisen (May 2018) — *IRTF RFC 8391: XMSS: eXtended Merkle Signature Scheme*
- **Citation:** Andreas Hülsing, Denis Butin, Stefan-Lukas Gazdag, Joost Rijneveld, and Aziz Mohaisen. *"XMSS: eXtended Merkle Signature Scheme."* IRTF CFRG `RFC 8391`, May 2018. DOI: `10.17487/RFC8391`
- **Core Result:** Standardizes `XMSS` and `XMSS^MT` with 32-byte `ADRS` hierarchy and leaf-index-bound randomized message hashing `H_msg(r || root || idx || M)`.
- **SHRINCS Relevance & Prior Check:** Cited as `[^xmss]` in `SHRINCS.md`. SHRINCS adapts RFC 8391's `H_msg` into two-pass `H_msg_sf` binding 9-byte `idx = leaf_height || leaf_index` in *both* inner and outer SHA-256 calls, while also mixing `bound_message` into `PRF_msg_sf` so accidental same-message retries at a fixed counter remain idempotent.

### [P-047] McGrew, Curcio, & Fluhrer (April 2019) — *IRTF RFC 8554: Leighton-Micali Hash-Based Signatures*
- **Citation:** David McGrew, Michael Curcio, and Scott R. Fluhrer. *"Leighton-Micali Hash-Based Signatures."* IRTF CFRG `RFC 8554`, April 2019. DOI: `10.17487/RFC8554`
- **Core Result:** Standardizes unmasked prefix-tweaked SHA-256 `LM-OTS`, `LMS`, and `HSS` with pre-signed child-tree delegation.
- **SHRINCS Relevance & Prior Check:** Benchmarks `Simple` unmasked SHA-256 verification speed and reinforces why single-tree stateful keys cannot be shared across independent signing nodes without synchronous locking.

### [P-048] Bernstein, Hülsing, Kölbl, Niederhagen, Rijneveld, & Schwabe (CCS 2019) — *The SPHINCS+ Signature Framework*
- **Citation:** Daniel J. Bernstein, Andreas Hülsing, Stefan Kölbl, Ruben Niederhagen, Joost Rijneveld, and Peter Schwabe. *"The SPHINCS+ Signature Framework."* In *ACM CCS '19*, pp. 2129–2146, ACM, 2019. DOI: `10.1145/3319535.3363229` | IACR ePrint: `2019/1086`
- **Core Result:** Introduces `Th(PK.seed, ADRS, M)`, tree-less `WOTS-TW`, $k$-tree `FORS`, joint digest+index `ITSR` ($\Gamma_{h,k,t}(q_s)$), and 64-byte `BlockPad(PK.seed)` SHA-256 midstate caching.
- **SHRINCS Relevance & Prior Check:** Cited as `[^sphincs+]` in `SHRINCS.md`. For SHRINCS's custom stateless parameters $(h=45, k=10, t=2^{13}, q_s=2^{40})$, exact evaluation gives $\Gamma_{45,10,2^{13}}(2^{40}) \le 2^{-130.23} < 2^{-128}$ (`GRV-000188`), though two proof gaps in `[P-048]` required `[P-066]` and `[P-004]`.

### [P-049] Cooper, Apon, Dang, Davidson, Dworkin, & Miller (Oct 2020) — *NIST SP 800-208: Recommendation for Stateful Hash-Based Signature Schemes*
- **Citation:** David A. Cooper, Daniel C. Apon, Quynh H. Dang, Michael S. Davidson, Morris J. Dworkin, and Carl A. Miller. *"Recommendation for Stateful Hash-Based Signature Schemes."* NIST Special Publication `800-208`, Oct 2020. DOI: `10.6028/NIST.SP.800-208`
- **Core Result:** Approves `LMS`/`HSS` and `XMSS`/`XMSS^MT` (including truncated SHA-256 sets) **strictly inside dedicated non-exportable cryptographic hardware modules** enforcing atomic non-volatile counter persistence.
- **SHRINCS Relevance & Prior Check:** Sharpest institutional check on SHRINCS's software-wallet prior: because general-purpose OS filesystems, WASM localStorage (`FND-024291`), FAT32 (`FND-010148`), and symlinks (`FND-018423`) suffer silent counter rollback, software wallets without hardware monotonic roots should default to stateless-only mode (`sf_root = 0^16`) or idempotent tx-bound leases.

### [P-050] Alagic et al. (July 2022) — *NIST IR 8413: Status Report on the Third Round of the NIST PQC Standardization Process*
- **Citation:** Gorjan Alagic et al. *"Status Report on the Third Round of the NIST Post-Quantum Cryptography Standardization Process."* `NIST IR 8413` (and `upd1`), July/Sept 2022. DOI: `10.6028/NIST.IR.8413`
- **Core Result:** Documents why NIST selected stateless `SPHINCS+` (`SLH-DSA`) over 10× smaller stateful `XMSS`/`LMS` for general software APIs, citing caller misuse of stateful `Sign(sk, m)` interfaces.
- **SHRINCS Relevance & Prior Check:** Directly informs API hardening of `shrincs_sign(..., state_ctr)`: passing raw `state_ctr` as an external caller argument invited $\log_2(N)$-bit wrap (`FND-005913`) and multi-round PSBT counter burn (`FND-000801`).

### [P-051] National Security Agency (Sept 2022) — *CNSA 2.0 Guidance on Single-Tree Stateful Hash-Based Signatures*
- **Citation:** National Security Agency. *"Announcing the Commercial National Security Algorithm Suite 2.0 (CNSA 2.0)."* NSA Cybersecurity Advisory, Sept 2022 (updated 2024). URL: `media.defense.gov/2022/Sep/07/2003071834/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS_.PDF`
- **Core Result:** Approves *only single-tree* `LMS` and *single-tree* `XMSS` for firmware/boot signing, **explicitly forbidding multi-tree `HSS` and `XMSS^MT`** due to multi-tree rollover and state-serialization assurance risks.
- **SHRINCS Relevance & Prior Check:** Strongly validates `SHRINCS.md`'s single-tree `FXMSS` design choice.

### [P-052] National Institute of Standards and Technology (Aug 2024) — *NIST FIPS PUB 205: Stateless Hash-Based Digital Signature Standard (`SLH-DSA`)*
- **Citation:** National Institute of Standards and Technology. *"Stateless Hash-Based Digital Signature Standard."* `FIPS PUB 205`, Aug 13, 2024. DOI: `10.6028/NIST.FIPS.205`
- **Core Result:** Finalizes `SLH-DSA` (`Simple` unmasked SHA-2 and SHAKE parameter sets), 22-byte compressed `ADRS^c`, `0x00 || len(ctx) || ctx || M` pure context framing, and **hedged-by-default** signing.
- **SHRINCS Relevance & Prior Check:** Cited as `[^slhdsa]` in `SHRINCS.md`. SHRINCS's 24-byte `H_msg_sl` slicing (`130` bits in 17B FORS, `36` bits in 5B `mod 2^36`, `9` bits in 2B `mod 2^9`) exhibits **zero modulo bias** (`GRV-000109`), *but* `SHRINCS.md` reverses FIPS 205's hedged default by defaulting `opt_rand = None` (deterministic), exposing hardware signers to single-fault deterministic grafting (`[P-175]`).

### [P-053] Kölbl & Philipoom (2022) — *A Note on SPHINCS+ Parameter Sets*
- **Citation:** Stefan Kölbl and Jade Philipoom. *"A Note on SPHINCS+ Parameter Sets."* IACR Cryptology ePrint Archive, Report `2022/1725`, Dec 2022. URL: `https://eprint.iacr.org/2022/1725`
- **Core Result:** Demonstrates for OpenTitan silicon root-of-trust that lowering `SPHINCS+` signature budgets from $2^{64}$ to $2^{10}$–$2^{40}$ cuts signature sizes by 25%–55% without altering FIPS-205 code.
- **SHRINCS Relevance & Prior Check:** Direct precedent for SHRINCS's 26.5% stateless size reduction (`7,856 B` $\to$ `5,777 B` at $q_s = 2^{40}$), while reminding cloud HSM operators to rate-limit unauthenticated GPU signing oracles.

### [P-054] Fluhrer & Dang (2024) — *Smaller SPHINCS+*
- **Citation:** Scott Fluhrer and Quynh Dang. *"Smaller $\mathrm{SPHINCS}^{+}$."* IACR Cryptology ePrint Archive, Report `2024/018`, 2024. URL: `https://eprint.iacr.org/2024/018`
- **Core Result:** Derives closed-form `ITSR` bounds and optimal $(h, d, k, a)$ parameter tables for reduced-budget `SLH-DSA` ($q_s \in [2^{20}, 2^{50}]$).
- **SHRINCS Relevance & Prior Check:** Confirms SHRINCS's $(h=45, d=5, k=10, a=13)$ tuple at $q_s \le 2^{40}$, and explains why omitting the hypothesis $q_s \le 2^{40}$ in `[P-004]` Theorem 4.3 (`FND-024376`) falsifies the theorem ($\Gamma(2^{50}) \approx 2^{-78.3}$).

### [P-055] Saarinen (CRYPTO 2024) — *Accelerating SLH-DSA by Two Orders of Magnitude with a Single Hash Unit (`SLotH`)*
- **Citation:** Markku-Juhani O. Saarinen. *"Accelerating SLH-DSA by Two Orders of Magnitude with a Single Hash Unit."* In *CRYPTO 2024*, Springer LNCS vol. 14922, pp. 241–271, 2024. DOI: `10.1007/978-3-031-68382-4_8` | IACR ePrint: `2024/367`
- **Core Result:** Builds a masked hardware SHA-256/Keccak root-of-trust accelerator (`SLotH`) achieving ~300× `SLH-DSA` speedup and passing 100,000-trace TVLA side-channel testing.
- **SHRINCS Relevance & Prior Check:** Hardware blueprint for protecting SHRINCS's `ADRS^c || sk_seed` SHA-256 PRF block against `[P-180]` CPA extraction on Secure Elements.

### [P-056] Amiet, Curiger, Leuenberger, & Zbinden (FPL 2020) — *FPGA-Based Accelerator for Post-Quantum Signature Scheme SPHINCS+*
- **Citation:** Dorian Amiet, Andreas Curiger, Lukas Leuenberger, and Paul Zbinden. *"FPGA-Based Accelerator for Post-Quantum Signature Scheme SPHINCS+."* In *30th International Conference on Field-Programmable Logic and Applications (FPL 2020)*, pp. 18–24, IEEE, 2020. DOI: `10.1109/FPL50879.2020.00015` | IACR ePrint: `2019/1076`
- **Core Result:** Demonstrates sub-millisecond hardware pipelining of `SPHINCS+-SHA2` compression chains and midstate caching.
- **SHRINCS Relevance & Prior Check:** Quantifies both dedicated hardware-signer throughput and high-rate adversarial stateless-oracle exhaustion speeds.

### [P-057] Shoup (EUROCRYPT 2000) — *A Composition Theorem for Universal One-Way Hash Functions*
- **Citation:** Victor Shoup. *"A Composition Theorem for Universal One-Way Hash Functions."* In *EUROCRYPT 2000*, Springer LNCS vol. 1807, pp. 445–452, 2000. DOI: `10.1007/3-540-45539-6_32` | IACR ePrint: `2000/011`
- **Core Result:** Proves optimal key-reuse bitmask schedules ($O(\log \ell)$ masks) for multi-block `UOWHF`/`TCR` Merkle–Damgård iteration.
- **SHRINCS Relevance & Prior Check:** Contrasts `Robust` bitmasked `XMSS`/`SPHINCS+` (standard-model single-block `TCR`) against SHRINCS's unmasked `Simple` 11-block `T_sl` and 10-block `T_sf` (ROM/QROM over 256-bit SHA-256 chaining state).

### [P-058] Buchmann, Coronado García, Dahmen, Döring, & Klintsevich (INDOCRYPT 2006) — *CMSS – An Improved Merkle Signature Scheme*
- **Citation:** Johannes Buchmann, Luis Carlos Coronado García, Erik Dahmen, Martin Döring, and Elena Klintsevich. *"CMSS – An Improved Merkle Signature Scheme."* In *INDOCRYPT 2006*, Springer LNCS vol. 4329, pp. 349–363, 2006. DOI: `10.1007/11941378_25`
- **Core Result:** Combines `SPR`-based level-masked trees with two-layer $O(\sqrt{N})$ keygen for practical stateful signing.
- **SHRINCS Relevance & Prior Check:** Historical bridge between Coronado (`[P-024]`) and `XMSS` (`[P-042]`) illustrating keygen-vs.-signature-size tradeoffs addressed in SHRINCS via `UXMSS` + `SLH-DSA`.

### [P-059] Kampanakis & Fluhrer (2017) — *LMS vs XMSS: Comparison of Two Hash-Based Signature Standards*
- **Citation:** Panos Kampanakis and Scott R. Fluhrer. *"LMS vs XMSS: Comparison of two Hash-Based Signature Standards."* IACR Cryptology ePrint Archive, Report `2017/349`, 2017. URL: `https://eprint.iacr.org/2017/349`
- **Core Result:** Benchmarks `RFC 8554` (`LMS`, unmasked `Simple` SHA-256) against `RFC 8391` (`XMSS`, bitmasked `Robust` + L-trees), demonstrating $2\times$–$3\times$ hash savings from unmasked prefix tweaking and tree-less WOTS compression.
- **SHRINCS Relevance & Prior Check:** Directly validates SHRINCS's adoption of LMS/SLH-DSA-style unmasked `Simple` SHA-256 tweaking and flat `T_sf`/`T_sl` compression.

### [P-060] Khaburzaniya, Chalkias, Lewi, & Malvai (AsiaCCS 2022) — *Aggregating and Thresholdizing Hash-Based Signatures Using STARKs*
- **Citation:** Irakliy Khaburzaniya, Konstantinos Chalkias, Kevin Lewi, and Harjasleen Malvai. *"Aggregating and thresholdizing hash-based signatures using STARKs."* In *ACM AsiaCCS '22*, pp. 393–407, ACM, 2022. DOI: `10.1145/3488932.3524129` | IACR ePrint: `2021/1048`
- **Core Result:** Aggregates batch/threshold `WOTS+`/`XMSS` signatures inside transparent STARK proofs, quantifying the >100 KB proof-size crossover (~200+ signatures) and SHA-256 vs. algebraic-hash prover bottleneck.
- **SHRINCS Relevance & Prior Check:** Explains why native per-input SHRINCS (`548 B`, `0.1 ms` SHA-256 verify) vastly outperforms STARK aggregation (~150 KB proof) for individual Bitcoin UTXO spends.

### [P-061] Kudinov (2026) — *Interleaved Target Subset Resilience Without Reprogramming – Classical Bounds with Exact Constants*
- **Citation:** Mikhail Kudinov. *"Interleaved target subset resilience without reprogramming – classical bounds with exact constants."* Companion Technical Note (`ITSR-Classical.pdf`) in `SHRINCS/Security-Analysis@2553a7f` (`PIN-R4-sa`), 2026.
- **Core Result:** Eliminates adaptive random-oracle reprogramming from the **classical** `ITSR` proof of `SPHINCS+`/`SLH-DSA` via a direct "pull-counting" combinatorial conditioning argument (Theorem F.1), removing the vacuous $O(q_s(q_h + q_s)/2^n)$ randomizer collision loss at $n=128, q_s \in [2^{40}, 2^{64}]$.
- **SHRINCS Relevance & Prior Check:** Secures SHRINCS's classical stateless bound ($\Gamma \le 2^{-130.23}$), **but explicitly fails to lift to the QROM** (because quantum superposition queries have no classical query-order transcript!), leaving the QROM stateless proof stuck on adaptive reprogramming with a $2^{-43.9}$ zero-query floor (`FND-000014`) until `[P-117]`'s hybrid compressed-oracle method is applied.

### [P-062] Kudinov (2026) — *A Quadratic Quantum Bound for Multi-Target Undetectability of Tweakable Hash Functions*
- **Citation:** Mikhail Kudinov. *"A quadratic quantum bound for multi-target undetectability of tweakable hash functions."* Companion Technical Note (`Undetectability.pdf`) in `SHRINCS/Security-Analysis@2553a7f` (`PIN-R4-sa`), 2026.
- **Core Result:** Embeds real and uniform challenge worlds into a planted $\mathbf{SC}_\lambda$ oracle family (`[P-100]`) and bounds the derivative $|P'(0)|$ via Zhandry's degree-$2q$ polynomial method (`[P-101]`) and Markov's brother's inequality to prove $\mathsf{Adv}^{\mathsf{SM-UD}} \le 4q^2 / |\mathcal{M}|$ (improving prior linear O2H $12q/\sqrt{|\mathcal{M}|}$ bounds!) and $\mathsf{Adv}^{\mathsf{SM-PRE}} \le 8(q+1)^2/|\mathcal{N}| + 4(q+1)^2/|\mathcal{M}|$.
- **SHRINCS Relevance & Prior Check:** Essential to SHRINCS's QROM bound because `SM-UD` is multiplied by $w = 16$ on both paths; without shifting `SM-UD` from linear $q/2^{64}$ to quadratic $4q^2/2^{128}$, SHRINCS's QROM proof would go vacuous at $q \approx 2^{56}$! Note `FND-001426` and `FND-001841` further audit how `Lemma 4.1(ii)`'s stage-1 $4\xi_1/2^{64}$ wrapper interacts with these quadratic bounds.

