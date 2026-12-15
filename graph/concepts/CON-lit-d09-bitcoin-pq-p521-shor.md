---
id: "CON-lit-d09-bitcoin-pq-p521-shor"
type: "concept"
title: "Literature Domain IX: Bitcoin PQ consensus, P2MR, CHECKSIGMUX, hybrid combiners, P-521, and Shor ECDLP ([P-181]-[P-204])"
summary: "Annotated cryptographic bibliography ([P-181]-[P-204]) covering Bitcoin PQ migration, commit-delay rescue, BIP-360 P2MR, 0xc2 CHECKSIGMUX, RFC 10073/Bird of Prey hybrid combiners, P-521 Schnorr lattice HNP traps, and 2003-2026 Shor ECDLP estimates."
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
    target: "CON-p2mr"
  - type: "explains"
    target: "CON-p2mr-tripwire"
  - type: "explains"
    target: "CON-checksigmux"
  - type: "explains"
    target: "CON-sequential-combiner"
  - type: "explains"
    target: "CON-ctx"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "PIN-R4-net-node"
  - type: "cites"
    target: "PIN-R4-csm"
  - type: "cites"
    target: "PIN-R4-net-miniscript"
  - type: "cites"
    target: "SPC-net-node-p2mr-overview"
  - type: "cites"
    target: "SPC-net-node-p521-schnorr"
  - type: "cites"
    target: "SPC-checksigmux-0xc2"
  - type: "cites"
    target: "FND-000004"
  - type: "cites"
    target: "FND-000005"
  - type: "cites"
    target: "FND-000006"
  - type: "cites"
    target: "FND-000009"
  - type: "cites"
    target: "FND-000021"
  - type: "cites"
    target: "FND-000178"
  - type: "cites"
    target: "FND-000187"
  - type: "cites"
    target: "FND-000271"
  - type: "cites"
    target: "FND-000287"
  - type: "cites"
    target: "FND-000408"
  - type: "cites"
    target: "FND-000599"
  - type: "cites"
    target: "FND-001080"
  - type: "cites"
    target: "FND-001143"
  - type: "cites"
    target: "FND-013818"
  - type: "cites"
    target: "FND-018344"
  - type: "cites"
    target: "FND-024623"
  - type: "cites"
    target: "GRV-000532"
  - type: "cites"
    target: "GRV-001479"
  - type: "cites"
    target: "GRV-001811"
sources:
  - url: "https://datatracker.ietf.org/doc/draft-ietf-lamps-pq-composite-sigs/"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2025/1844"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/280"
    accessed: "2026-12-15"
  - url: "https://arxiv.org/abs/2612.13694"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.5195/ledger.2018.127"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1098/rsos.180410"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-59879-6_22"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.17487/RFC6979"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-32101-7_1"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-70694-8_9"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain IX: Bitcoin PQ consensus, P2MR, CHECKSIGMUX, hybrid combiners, P-521, and Shor ECDLP ([P-181]-[P-204])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-181] Aggarwal, Brennen, Lee, Santha, & Tomamichel (*Ledger* 2018) — *Quantum Attacks on Bitcoin, and How to Protect Against Them*
- **Citation:** Divesh Aggarwal, Gavin K. Brennen, Troy Lee, Miklos Santha, and Marco Tomamichel. *"Quantum attacks on Bitcoin, and how to protect against them."* *Ledger*, 3:68–90, 2018. DOI: `10.5195/ledger.2018.127` | arXiv: `1710.10377`
- **Core Result:** Partitions Bitcoin's quantum surface into SHA-256 PoW (ASIC-dominated for decades beyond signature break), **at-rest long-exposure ECC keys** (P2PK, P2TR key-path, reused addresses), and **in-transit mempool ECC keys** (vulnerable once Shor ECDLP drops below block confirmation time).
- **SHRINCS Relevance & Prior Check:** Separates BIP-360 `P2MR` (at-rest defense) from `0xc2` `SHRINCS` (mempool-transit defense), exposing why P2MR `0xc4` P-521 spends fail once CRQC runtime breaches the mempool window (`[P-204]`).

### [P-182] Stewart, Ilie, Zamyatin, Werner, Torshizi, & Knottenbelt (*RSOS* 2018) — *Committing to Quantum Resistance: A Slow Defence for Bitcoin Against a Fast Quantum Attack*
- **Citation:** Iain D. Stewart, Dragos I. Ilie, Alexey Zamyatin, Sam Werner, M. F. Torshizi, and William J. Knottenbelt. *"Committing to quantum resistance: a slow defence for Bitcoin against a fast quantum computing attack."* *Royal Society Open Science*, 5(6):180410, June 2018. DOI: `10.1098/rsos.180410` | arXiv: `1804.02811`
- **Core Result:** Proposes a two-phase **commit–delay–reveal** protocol ($T_{\text{commit}}$ burying $H(\text{salt} \parallel pk_{\text{ECC}} \parallel pk_{\text{PQ}})$ under $k$ blocks before $T_{\text{reveal}}$ exposes $pk_{\text{ECC}}$) to rescue unexposed hash-locked ECC coins even against a sub-minute CRQC.
- **SHRINCS Relevance & Prior Check:** Proves any *single-phase* ECC spend—including first-time P2MR `0xc4` spends!—is vulnerable to mempool sniping without either a `0xc2` SHRINCS leaf or a two-phase commit-delay protocol (`FND-000271`, `FND-024623`).

### [P-183] Beast, Heilman, & Foxen Duke (*BIP-360*) & Lopp et al. (*BIP-361*) — *Pay-to-Merkle-Root (`P2MR`) and Post-Quantum Legacy Sunset*
- **Citation:** (1) Hunter Beast, Ethan Heilman, and Isabel Foxen Duke, *"BIP 360: Pay-to-Merkle-Root (P2MR),"* Bitcoin Improvement Proposals (`https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki`), 2024–2026; (2) Jameson Lopp, Christian Papathanasiou, Ian Smith, Joe Ross, Steve Vaile, and Pierre-Luc Dallaire-Demers, *"BIP 361: Post Quantum Migration and Legacy Signature Sunset"* (`bips.dev/361/`), 2026.
- **Core Result:** `BIP-360` defines SegWit v2 `OP_2 <32B merkle_root>` (`bc1z...`), stripping Taproot's quantum-vulnerable internal key $P$ (and removing v0.12's `m=0` single-leaf bypass in v0.13.0); `BIP-361` analyzes phased deprecation of ~4–6M dormant exposed legacy ECC BTC.
- **SHRINCS Relevance & Prior Check:** Directly diagnoses `shrincsnet/bitcoin-dev`'s **depth-0 (`m=0`) consensus bug** (`FND-000287`, `FND-000599`): implementing BIP-360 v0.12's `set_success` return on 1-byte control blocks makes single-leaf P2MR trees **anyone-can-spend** and permanently **bypasses `SCRIPT_VERIFY_P2MR_ECC_DISABLED` post-Tripwire**!

### [P-184] Wuille, Nick, & Ruffing (*BIP-340*) — *Schnorr Signatures for `secp256k1`*
- **Citation:** Pieter Wuille, Jonas Nick, and Tim Ruffing. *"BIP 340: Schnorr Signatures for secp256k1."* Bitcoin Improvement Proposals, Final/Active, Jan 2020. URL: `https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki`
- **Core Result:** Standardizes 32B even-$y$ x-only keys, 64B `(r, s)` signatures, tagged SHA-256 hashes, key-prefixed challenges, and batch-equivalent canonical bounds.
- **SHRINCS Relevance & Prior Check:** Exposes `CHECKSIGMUX` companion `schnorr-bip340.mediawiki`'s 64B implicit-`0x00` contradiction with parent `leaf-version-0xc2.mediawiki`'s mandatory non-zero `hash_type` byte (`FND-000004`, `COV-LSE-000011`), and forms the template adapted to P-521 Schnorr in `p521.cpp`.

### [P-185] Wuille, Nick, & Towns (*BIP-341*) — *Taproot: SegWit Version 1 Spending Rules*
- **Citation:** Pieter Wuille, Jonas Nick, and Anthony Towns. *"BIP 341: Taproot: SegWit version 1 spending rules."* Bitcoin Improvement Proposals, Final/Active, Jan 2020. URL: `https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki`
- **Core Result:** Defines `OP_1 <Q>` ($Q = P + tG$), sorted `TapBranch` Merkle trees, `SigMsg`, and forward-compatible unknown leaf versions.
- **SHRINCS Relevance & Prior Check:** Proves why activating `CHECKSIGMUX` (`0xc2`) on **P2TR (`OP_1 <Q>`)** (`FND-000009`, `FND-000021`) **fails post-quantum security even with a NUMS internal key $P$**: $Q$ remains a `secp256k1` point whose discrete log $\log_G(Q)$ a CRQC computes directly via Shor's algorithm, bypassing all `0xc2` SHRINCS leaves via key-path spend!

### [P-186] Wuille, Nick, & Towns (*BIP-342*) — *Validation of Taproot Scripts*
- **Citation:** Pieter Wuille, Jonas Nick, and Anthony Towns. *"BIP 342: Validation of Taproot Scripts."* Bitcoin Improvement Proposals, Final/Active, Jan 2020. URL: `https://github.com/bitcoin/bips/blob/master/bip-0342.mediawiki`
- **Core Result:** Specifies Tapscript `0xc0`, `OP_CHECKSIGADD`, 520B max stack item, 1,000-item max stack depth, unknown pubkey auto-success, and `50 + len(witness)` validation weight debiting 50 WU *before* each sig check (~0.6 $\mu\text{s}$/WU).
- **SHRINCS Relevance & Prior Check:** Baseline violated by `CHECKSIGMUX` and `shrincsnet/bitcoin-dev`: lifting stack elements to `6,000 B` under flat 50-WU sigops yields **10.4× `OP_RIPEMD160` hashing/WU** (`FND-000187`), **51× P-521/hybrid CPU/WU** (`FND-000408`), and post-verify budget overshoot (`FND-000006`).

### [P-187] `CHECKSIGMUX` (`0xc2`), Wuille (Delving Bitcoin topic 3288), Poinsot et al. (Delving Bitcoin topic 3338), O'Beirne (*Hashcover* #3559), & O'Connor (*Simplicity*, PLAS 2017) — *Bitcoin PQC Script Multiplexing & Jet Verification*
- **Citation:** (1) conduition, Ethan Heilman, Mikhail Kudinov, and notmike, *"`pqc-workgroup/CHECKSIGMUX`"* (`@81bcdb2`, `PIN-R4-csm`), 2026; (2) Pieter Wuille, *"Separate leaf types for ECC and PQC scripts,"* Delving Bitcoin topic 3288, Dec 2026; (3) Antoine Poinsot et al., *"Design for a Bitcoin cryptography upgrade,"* Delving Bitcoin topic 3338, Dec 7–8, 2026; (4) James O'Beirne, *"Hashcover: safeguard ECC break with minimal change,"* Delving Bitcoin topic 3559, Dec 2026; (5) Russell O'Connor, *"Simplicity: A New Language for Blockchains,"* in *ACM PLAS '17*, pp. 107–120, 2017 (`arXiv:1711.03028`).
- **Core Result:** Wuille (#3288) proves mixing pure ECC and pure PQC keys inside one leaf version creates an unsolvable `AND`/`OR` coin-burn vs. anyone-can-spend paradox upon ECC sunset, motivating separate `0xc4` (ECC) and `0xc2` (PQC + atomic hybrids) leaves in Poinsot et al. (#3338 / `PIN-R4-net-node`); O'Beirne (#3559) critiques P-521 + Tripwire complexity; O'Connor (*Simplicity*) provides static Coq-verified Bit-Machine cost bounds (`PIN-R4-famB-simplicity`).
- **SHRINCS Relevance & Prior Check:** Explains the catastrophic **3-way `0xc2` consensus incompatibility** across `CHECKSIGMUX` (`0x02` = BIP-340, `0x01` unassigned anyone-can-spend `FND-018344`), `bitcoin-dev` (`0x01`/`0x03`/`0x07` bitmask, **`0x02` = anyone-can-spend**!), and `rust-miniscript-dev` (`FND-013818`)!

### [P-188] Bindel, Herath, McKague, & Stebila (PQCrypto 2017) — *Transitioning to a Quantum-Resistant PKI (Taxonomy of Hybrid Combiners)*
- **Citation:** Nina Bindel, Udyani Herath, Matthew McKague, and Douglas Stebila. *"Transitioning to a Quantum-Resistant Public Key Infrastructure."* In *PQCrypto 2017*, Springer LNCS vol. 10346, pp. 384–405, 2017. DOI: `10.1007/978-3-319-59879-6_22` | IACR ePrint: `2017/460`
- **Core Result:** Formalizes concatenation ($C_\parallel$), weak nesting, and **strong nesting ($C_{\text{str-nest}}$: $\sigma_1 = S_1(m), \sigma_2 = S_2(m \parallel \sigma_1)$)**, proving $C_{\text{str-nest}}$ is EUF-CMA if *any* component is EUF-CMA, and post-quantum SUF-CMA iff the *outermost* scheme ($S_2$) is SUF-CMA.
- **SHRINCS Relevance & Prior Check:** Exact mathematical theorem validating SHRINCSNET's sequential combiners (`0x03`: `P521 -> SHRINCS`; `0x07`: `BIP340 -> P521 -> SHRINCS`, `GRV-000532`), while showing why inner ECC `SignatureCache` Stage 1 prefix hits allow zero-fee P2P `cs_main` Stage 2 pinning (`FND-001143`).

### [P-189] Bindel & Hale (2023), Bindel et al. (IETF `pquip`), & Driscoll, Parsons, & Hale (*RFC 9794*, 2025) — *Weak vs. Strong Non-Separability & Hybrid Terminology*
- **Citation:** (1) Nina Bindel and Britta Hale, *"A Note on Hybrid Signature Schemes,"* IACR ePrint `2023/423`, Mar 2023; (2) Nina Bindel, Britta Hale, Deirdre Connolly, and Florence Driscoll, *"`draft-ietf-pquip-hybrid-signature-spectrums`,"* IETF PQUIP WG, 2024–2026; (3) Florence Driscoll, Mike Parsons, and Britta Hale, *"RFC 9794: Terminology for Post-Quantum Traditional Hybrid Schemes,"* IETF `RFC 9794`, June 2025.
- **Core Result:** Separates **Weak Non-Separability (`WNS`)** (artifact-bound inner messages) from **Strong Non-Separability (`SNS`)** (white-box entangled challenges), proving black-box hash-tree + Schnorr hybrids achieve `WNS` *only* if component keys are never reused in standalone protocols.
- **SHRINCS Relevance & Prior Check:** In `0x07` and `0x03`, the inner 64B `k` (`BIP340(m)`) and 132B `e` (`P521(m)`) are valid standalone Schnorr signatures on 32-byte `m`: on-chain stripping is blocked by `tapleaf_hash` + `key_version` inside `TapSighash`, **but** reusing component keys in off-chain challenges or future `OP_CHECKSIGFROMSTACK` allows trivial signature stripping!

### [P-190] Ounsworth, Gray, Pala, Klaußner, & Fluhrer (2025/2026) — *IETF RFC 10073: Composite ML-DSA*
- **Citation:** Mike Ounsworth, John Gray, Massimiliano Pala, Jan Klaußner, and Scott Fluhrer. *"Composite Module-Lattice-Based Digital Signature Algorithm (ML-DSA) for Use in X.509 PKI."* IETF `RFC 10073` (`draft-ietf-lamps-pq-composite-sigs`), 2025/2026. URL: `https://datatracker.ietf.org/doc/draft-ietf-lamps-pq-composite-sigs/`
- **Core Result:** Hardens black-box PQ/T composite signatures via a mandatory domain-separated pre-message envelope `Prefix || DomainOID || len(ctx) || ctx || M` and strict prohibition of component key reuse.
- **SHRINCS Relevance & Prior Check:** Directly informs `FND-000005`: `CHECKSIGMUX` leaves `ctx` unspecified and `bitcoin-dev` passes `ctx = b""`; binding a non-empty `ctx` (e.g., `"Bitcoin-P2MR-0xc2" || key_type`) brings SHRINCS consensus hybrids up to RFC 10073 defense-in-depth at zero witness byte cost!

### [P-191] Janneck (EUROCRYPT 2026) — *Bird of Prey: Practical Signature Combiners Preserving Strong Unforgeability*
- **Citation:** Jonas Janneck. *"Bird of Prey: Practical Signature Combiners Preserving Strong Unforgeability."* In *EUROCRYPT 2026*, Springer LNCS, 2026 (and Delving Bitcoin topic 2514). IACR ePrint: `2025/1844` (`https://eprint.iacr.org/2025/1844`)
- **Core Result:** Entangles black-box PQ signing (`σ_PQ = Sign_PQ(m || R_ECC)`) with Schnorr's Fiat–Shamir challenge (`e = H(R_ECC || P || pk_PQ || m || σ_PQ)`), preserving **SUF-CMA** if *either* scheme holds while compressing 32 bytes (`R_ECC` recovered from `sG - eP`) and achieving `SNS` on the Schnorr side!
- **SHRINCS Relevance & Prior Check:** Cited as `[^bop]` in `SHRINCS.md`. Contrasts directly with `bitcoin-dev`'s sequential combiner (which chose unmodified black-box BIP-340/P-521 verifiers over BoP's 32–66B savings and bilateral SUF-CMA inheritance).

### [P-192] Devevey, Guerreau, & Roméas (*Silithium*, 2025), Herzberg (CT-RSA 2005), Fischlin et al. (CT-RSA 2010), & Giacon, Heuer, & Poettering (PKC 2018) — *Non-Separable & Multi-Property-Preserving Combiners*
- **Citation:** (1) Julien Devevey, Morgane Guerreau, and Maxime Roméas, *"Silithium: Compact Non-Separable Hybrid Signatures,"* IACR ePrint `2025/2059`, 2025; (2) Amir Herzberg, *"On Tolerant Cryptographic Constructions,"* *CT-RSA 2005*, LNCS vol. 3376, pp. 172–190; (3) Marc Fischlin, Anja Lehmann, and Daniel Wagner, *"Hash Function Combiners in TLS and SSL,"* *CT-RSA 2010*, LNCS vol. 5985, pp. 268–283; (4) Federico Giacon, Felix Heuer, and Bertram Poettering, *"KEM Combiners,"* *PKC 2018*, LNCS vol. 10769, pp. 190–218 (`ePrint 2018/024`).
- **Core Result:** Proves full composite public-key transcript binding is mandatory against rogue-component key substitution and shows combiners robust for one property (EUF-CMA) routinely drop secondary properties (batch verification, DoS cost symmetry).
- **SHRINCS Relevance & Prior Check:** Diagnoses `bitcoin-dev`'s fail-fast hybrid ordering flaw (`FND-001143`): `0x03`/`0x07` runs expensive P-521 EC math (~0.9 ms) *before* checking fast SHRINCS length/header invariants (and keeps running P-521 CPU work forever even post-Tripwire!).

### [P-193] NIST FIPS 186-5 (2023), Certicom SEC 2 v2.0 (2010), Bernstein & Lange (*SafeCurves*), & Renes, Costello, & Batina (EUROCRYPT 2016) — *NIST P-521 (`secp521r1`) Specification & Complete Addition Formulas*
- **Citation:** (1) NIST `FIPS PUB 186-5`, *Digital Signature Standard*, Feb 2023 (DOI `10.6028/NIST.FIPS.186-5`) & `SEC 2 v2.0` §2.5.1 (`secp521r1`, $p = 2^{521}-1$, $h=1$); (2) Daniel J. Bernstein and Tanja Lange, *SafeCurves* (`safecurves.cr.yp.to/`) & *SSR 2015* (`ePrint 2014/571`); (3) Joost Renes, Craig Costello, and Lejla Batina, *"Complete addition formulas for prime order elliptic curves,"* in *EUROCRYPT 2016*, LNCS vol. 9665, pp. 403–428, 2016 (`ePrint 2015/1060`).
- **Core Result:** Defines short-Weierstrass P-521 over Mersenne prime $p = 2^{521}-1$ (66-byte serialization with **7 unused high bits `0xfe` in byte 0**; cofactor $h=1$, ~259-bit twist security, incomplete naive Jacobian addition unless complete formulas or explicit doubling/infinity branches are used).
- **SHRINCS Relevance & Prior Check:** Exposes two concrete P-521 footguns in SHRINCSNET: (1) pushing a bare 66-byte P-521 key into `0xc2` makes ~50% of keys (`byte[0] == 0x00`) **silently anyone-can-spend**!; and (2) `bdk-dev`'s `p521 0.13.3` crate inverts `LiftX` parity on small $y$ values due to unreduced Mersenne limb representation $2^{521}-1 \equiv 0$, breaking ~50% of signatures (`FND-001080`)!

### [P-194] Schnorr (*J. Cryptol.* 1991), Pointcheval & Stern (*J. Cryptol.* 2000), Seurin (EUROCRYPT 2012), & Neven, Smart, & Warinschi (*J. Cryptol.* 2009) — *Foundational Schnorr Provable Security & Challenge-Space Soundness*
- **Citation:** (1) Claus-Peter Schnorr, *"Efficient Signature Generation by Smart Cards,"* *J. Cryptology*, 4(3):161–174, 1991; (2) David Pointcheval and Jacques Stern, *"Security Arguments for Digital Signatures and Blind Signatures,"* *J. Cryptology*, 13(3):361–396, 2000; (3) Yannick Seurin, *"On the Exact Security of Schnorr-Type Signatures in the ROM,"* *EUROCRYPT 2012*, LNCS vol. 7237, pp. 554–571 (`ePrint 2012/029`); (4) Gregory Neven, Nigel P. Smart, and Bogdan Warinschi, *"Hash Function Requirements for Schnorr Signatures,"* *J. Cryptology*, 22(3):369–387, 2009 (`ePrint 2008/068`).
- **Core Result:** Establishes the Forking Lemma (requiring challenge invertibility $0 < |e - e'| < n$ and negligible $1/|C|$), inherent $\Omega(q_h)$ ROM tightness loss (where P-521 retains $260.5 - 128 = 132.5$ proven ROM bits at $q_h = 2^{128}$!), and random-prefix second-preimage sufficiency.
- **SHRINCS Relevance & Prior Check:** Mathematically verifies (`GRV-001479`) that `bitcoin-dev`'s unreduced 512-bit `SHA-512` challenge $e \in [0, 2^{512}) \subsetneq \mathbb{Z}_n$ ($n \approx 2^{521}$) is **100% sound for verification** ($1/|C| = 2^{-512}$), *unlike* 512-bit nonces $k$ (`[P-198]`)!

### [P-195] Bernstein (2015), Kiltz, Masny, & Pan (CRYPTO 2016), & Bellare & Dai (INDOCRYPT 2020) — *Multi-User Key-Prefixed Schnorr Tight Reductions*
- **Citation:** (1) Daniel J. Bernstein, *"Multi-user Schnorr security, revisited,"* IACR ePrint `2015/996`, 2015; (2) Eike Kiltz, Daniel Masny, and Jiaxin Pan, *"Optimal Security Proofs for Signatures from Identification Schemes,"* *CRYPTO 2016*, LNCS vol. 9815, pp. 33–61 (`ePrint 2016/191`); (3) Mihir Bellare and Wei Dai, *"The Multi-Base Discrete Logarithm Problem,"* *INDOCRYPT 2020*, LNCS vol. 12578, pp. 529–552 (`ePrint 2020/416`).
- **Core Result:** Proves key-prefixing $H(R \parallel P \parallel m)$ eliminates multi-user security loss and achieves tight SUF-CMA under `MBDL`.
- **SHRINCS Relevance & Prior Check:** Validates `P521Schnorr/challenge(r || P || m)` key-prefixing across multi-user Bitcoin UTXOs.

### [P-196] Chalkias, Garillot, & Nikolaenko (SSR 2020) & Brendel, Cremers, Jackson, & Zhao (IEEE S&P 2021) — *Taming the Many EdDSAs: Consensus-Splitting Verification Edge Cases*
- **Citation:** (1) Konstantinos Chalkias, François Garillot, and Valeria Nikolaenko, *"Taming the many EdDSAs,"* in *SSR 2020*, Springer LNCS vol. 12529, pp. 67–90, 2020 (`ePrint 2020/1244`); (2) Jacqueline Brendel, Cas Cremers, Dennis Jackson, and Mang Zhao, *"The Provable Security of Ed25519: Theory and Practice,"* in *2021 IEEE S&P*, pp. 1659–1676, 2021 (`ePrint 2020/823`).
- **Core Result:** Demonstrates how non-canonical field/scalar encodings ($r \ge p$, $s \ge n$), parity tie-breaking bugs, and batch-vs.-single discrepancies split blockchain consensus.
- **SHRINCS Relevance & Prior Check:** Directly predicted `FND-001080` (`p521.cpp` vs `bdk-dev` `LiftX` parity divergence on P-521!) and governs cross-verifier differential fuzzing across all Family A SHRINCS verifiers (ensuring non-minimal valid 16-bit `WOTS+C` counters are accepted identically everywhere).

### [P-197] Pornin (Aug 2013) — *IETF RFC 6979: Deterministic Usage of DSA and ECDSA (P-521 Modular Nonce Bias)*
- **Citation:** Thomas Pornin. *"Deterministic Usage of the Digital Signature Algorithm (DSA) and Elliptic Curve Digital Signature Algorithm (ECDSA)."* IETF `RFC 6979`, Aug 2013. DOI: `10.17487/RFC6979`
- **Core Result:** Standardizes `HMAC-DRBG` deterministic nonces, explicitly demonstrating in §3.2 that **521-bit P-521 with 512-bit SHA-512 requires two HMAC blocks (1,024 bits) + `bits2int` rejection sampling** because a single 512-bit SHA-512 digest is 9 bits shorter than $n \approx 2^{521}$!
- **SHRINCS Relevance & Prior Check:** Normative standard that `doc/p2mr-pqc.md` failed to mandate for P-521 Schnorr signing (`[P-198]`).

### [P-198] Breitner & Heninger (FC 2019) — *Biased Nonce Sense: Lattice Attacks Against Weak ECDSA/Schnorr Signatures in Cryptocurrencies*
- **Citation:** Joachim Breitner and Nadia Heninger. *"Biased Nonce Sense: Lattice Attacks against Weak ECDSA Signatures in Cryptocurrencies."* In *Financial Cryptography and Data Security (FC 2019)*, Springer LNCS vol. 11598, pp. 3–20, 2019. DOI: `10.1007/978-3-030-32101-7_1` | IACR ePrint: `2019/023`
- **Core Result:** Recovers $N$-bit cryptocurrency private keys via Boneh–Venkatesan Hidden Number Problem (`HNP`) BKZ lattice reduction from $m \approx \lceil N / (b - \epsilon) \rceil$ signatures whenever nonces $k$ exhibit $b$ fixed/biased MSBs.
- **SHRINCS Relevance & Prior Check:** **Critical wallet hazard in SHRINCSNET:** because `doc/p2mr-pqc.md` uses a single 512-bit `SHA-512` for `P521Schnorr/challenge` and leaves signing unspecified, any third-party wallet porting BIP-340's single-hash nonce formula with 512-bit `SHA-512` produces nonces $k < 2^{512} = 2^{521 - 9}$ (**9 fixed zero MSBs on every signature**), leaking the full 521-bit private key in **$\lceil 521/8.5 \rceil \approx 62$ signatures (< 1 s via BKZ-30 on a laptop)**! P-521 signing specs MUST normatively mandate $\ge 649$-bit (1,024-bit SHA-512 DRBG) nonce expansion.

### [P-199] Shor (FOCS 1994 / *SIAM J. Comput.* 1997) & Proos & Zalka (*QIC* 2003) — *Shor's Quantum ECDLP Algorithm & Linear Qubit Scaling*
- **Citation:** (1) Peter W. Shor, *"Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer,"* *SIAM J. Comput.*, 26(5):1484–1509, 1997 (`quant-ph/9508027`); (2) John Proos and Christof Zalka, *"Shor's discrete logarithm quantum algorithm for elliptic curves,"* *Quantum Information & Computation*, 3(4):317–344, 2003 (`quant-ph/0301141`).
- **Core Result:** Collapses $n$-bit elliptic-curve discrete logarithms to $O(n)$ logical qubits ($\approx 5n + 8\sqrt{n} + 5\log_2 n$) and $O(n^3)$ reversible gates via semiclassical QFT—needing far fewer qubits than 3072-bit RSA.
- **SHRINCS Relevance & Prior Check:** Establishes the linear ~2× logical qubit scaling between 256-bit `secp256k1` and 521-bit `P-521`.

### [P-200] Roetteler, Naehrig, Svore, & Lauter (ASIACRYPT 2017) — *Quantum Resource Estimates for Computing Elliptic Curve Discrete Logarithms*
- **Citation:** Martin Roetteler, Michael Naehrig, Krysta M. Svore, and Kristin Lauter. *"Quantum Resource Estimates for Computing Elliptic Curve Discrete Logarithms."* In *ASIACRYPT 2017*, Part I, Springer LNCS vol. 10624, pp. 241–270, 2017. DOI: `10.1007/978-3-319-70694-8_9` | IACR ePrint: `2017/598`
- **Core Result:** Simulator-verified reversible Toffoli circuits ($\le 9n + 2\lceil\log_2 n\rceil + 10$ qubits): **2,330 logical qubits & $1.26 \times 10^{11}$ Toffolis** for 256-bit ECC vs. **4,719 logical qubits & $1.14 \times 10^{12}$ Toffolis** for 521-bit P-521 (**2.025× qubits, 9.05× Toffolis**).
- **SHRINCS Relevance & Prior Check:** First concrete circuit proof that P-521 provides only a tiny constant-factor (~2× width) buffer against a CRQC.

### [P-201] Häner, Jaques, Naehrig, Roetteler, & Soeken (PQCrypto 2020) & Webber et al. (*AVS Quantum Sci.* 2022) — *Windowed Quantum ECDLP Circuits & Surface-Code Bitcoin Mempool Estimates*
- **Citation:** (1) Thomas Häner, Samuel Jaques, Michael Naehrig, Martin Roetteler, and Mathias Soeken, *"Improved Quantum Circuits for Elliptic Curve Discrete Logarithms,"* in *PQCrypto 2020*, LNCS vol. 12100, pp. 425–444, 2020 (`ePrint 2020/077`); (2) Mark Webber, Vincent Elfving, Sebastian Weidt, and Winfried K. Hensinger, *"The impact of hardware specifications on reaching quantum advantage in the fault tolerant regime,"* *AVS Quantum Science*, 4(1):013801, Jan 2022 (`arXiv:2108.12371`).
- **Core Result:** Häner et al. cut $T$-gates by >20× to $7.39 \times 10^9$ at **2,124 logical qubits (256-bit) vs. 4,258 logical qubits (P-521 = 2.005×)**; Webber et al. compile 256-bit ECDLP onto 2D surface codes at 13M physical qubits (24 hr) and 317M physical qubits (1 hr).
- **SHRINCS Relevance & Prior Check:** Shows that even in a "medium-speed" (1–24 hr) CRQC regime, fee-congested P2MR `0xc4` mempool transactions stalling >1–9 hours are vulnerable to mempool hijacking.

### [P-202] Gouzien et al. (*PRL* 2023), Litinski (2023), & Babbush, Gidney, Boneh et al. (Mar 2026) — *Sub-Million Physical Qubit & Sub-10-Minute `secp256k1` Quantum Attacks*
- **Citation:** (1) Élie Gouzien, Diego Ruiz, François-Marie Le Régent, Jérémie Guillaud, and Nicolas Sangouard, *"Computing 256-bit Elliptic Curve Logarithm in 9 Hours with 126,133 Cat Qubits,"* *Phys. Rev. Lett.*, 131(4):040602, July 2023 (`arXiv:2302.06639`); (2) Daniel Litinski, *"How to compute a 256-bit elliptic curve private key with only 50 million Toffoli gates,"* `arXiv:2306.08585` / IACR ePrint `2023/1045`, June 2023 (6.91M photonic active-volume qubits in **10 minutes**); (3) Ryan Babbush, Adam Zalcman, Craig Gidney, Michael Broughton, Tanuj Khattar, Hartmut Neven, Thiago Bergamaschi, Justin Drake, and Dan Boneh, *"Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations,"* `arXiv:2603.28846`, Mar 2026 (**$< 1,200$ logical qubits, $< 70\text{M}$–$90\text{M}$ Toffolis, $< 500,000$ superconducting physical qubits in minutes**).
- **Core Result:** Slashes 256-bit `secp256k1` physical qubit counts by $20\times$–$2,500\times$ (`126k` cat qubits in 9 hr; `< 500k` superconducting qubits in minutes) and Toffoli gates by $1,800\times$–$2,500\times$ ($1.26 \times 10^{11} \to 5 \times 10^7$).
- **SHRINCS Relevance & Prior Check:** Explains the acute 2026 urgency of deploying `P2MR` + `SHRINCS` (`0xc2`) and overturns outdated assumptions that CRQCs require hundreds of millions of physical qubits.

### [P-203] Chevignard, Fouque, & Schrottenloher (EUROCRYPT 2026) — *Reducing the Number of Qubits in Quantum Discrete Logarithms on Elliptic Curves*
- **Citation:** Clémence Chevignard, Pierre-Alain Fouque, and André Schrottenloher. *"Reducing the Number of Qubits in Quantum Discrete Logarithms on Elliptic Curves."* In *Advances in Cryptology – EUROCRYPT 2026*, Springer LNCS, May 2026. IACR ePrint: `2026/280` (`https://eprint.iacr.org/2026/280`)
- **Core Result:** Replaces affine coordinate inversion with projective **Residue Number System (`RNS`)** point accumulation and 1-bit Legendre-symbol state compression, cutting logical qubit width to **1,193 logical qubits for 256-bit ECC** and **1,895 logical qubits for 521-bit NIST P-521**!
- **SHRINCS Relevance & Prior Check:** **Decisively refutes any "P-521 quantum runway" prior:** P-521 (`1,895` logical qubits) requires **fewer logical qubits than 256-bit ECC required in 2020 (`2,124`)** and only **$1.588\times$** `secp256k1`'s 1,193 logical qubits! P-521 in SHRINCSNET is strictly a *classical* curve hedge (`2^{260.5}` Pollard-rho, non-$j=0$), never a quantum buffer.

### [P-204] Khattar, Zalcman, Ekerå, Babbush, & Gidney (Dec 8, 2026) — *Quantum Attacks on Elliptic Curve Cryptography Within the Block Times of Most Cryptocurrencies*
- **Citation:** Tanuj Khattar, Adam Zalcman, Martin Ekerå, Ryan Babbush, and Craig Gidney. *"Quantum attacks on elliptic curve cryptography within the block times of most cryptocurrencies."* Preprint `arXiv:2612.13694`, Dec 8, 2026. URL: `https://arxiv.org/abs/2612.13694`
- **Core Result:** Splits Shor's ECDLP into target-independent **offline pre-key priming** and **distributed post-key execution** (1 windowed addition per CRQC across ~13 quantum-networked or **~37 purely classically networked CRQCs** via Ekerå short-exponent lattice post-processing), recovering a 256-bit ECC private key in **~21 seconds (~96% Bitcoin mempool hijack rate)** and 521-bit P-521 in **< 1 minute** (~75 classically networked CRQCs)!
- **SHRINCS Relevance & Prior Check:** **Overturns SHRINCSNET's single-use `0xc4` mempool-safety and Quantum Tripwire incentive priors:** (1) a primed CRQC fleet snipes first-time `0xc4` P-521 spends directly out of the mempool in < 1 minute via RBF; (2) a rational attacker **never** spends the P-521 NUMS Tripwire while looting `0xc4` mempool spends; (3) even if a white-hat broadcasts a Tripwire spend in block $H$, all `0xc4` thefts packed into block $H$ remain consensus-valid (`GRV-001811`, plus `RollforwardBlock` crash-loss `FND-000178`); and (4) **only `0xc2` (`SHRINCS` / `0x03` / `0x07`) spends survive 21-second mempool transit**!

