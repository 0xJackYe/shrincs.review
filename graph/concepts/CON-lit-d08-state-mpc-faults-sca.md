---
id: "CON-lit-d08-state-mpc-faults-sca"
type: "concept"
title: "Literature Domain VIII: State continuity, two-message reuse, threshold HBS, faults, and side channels ([P-149]-[P-180b])"
summary: "Annotated cryptographic bibliography ([P-149]-[P-180b]) covering SP 800-208, RFC 10033 state continuity, Memoir/Ariadne/ROTE rollback logs, 2-message WOTS+C collapse, threshold HBS impossibility vs PRAWNS, fault grafting, and SHA-2 ADRS CPA."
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
    target: "CON-stateful-hbs"
  - type: "explains"
    target: "CON-state-counter"
  - type: "explains"
    target: "CON-bitcoin-state-reuse"
  - type: "explains"
    target: "SPC-docs-state-md"
  - type: "explains"
    target: "SPC-computation-faults"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "PIN-R4-bip"
  - type: "cites"
    target: "PIN-R4-net-wallet"
  - type: "cites"
    target: "PIN-R4-famB-ledger"
  - type: "cites"
    target: "PIN-R4-impl-mpc"
  - type: "cites"
    target: "FND-000010"
  - type: "cites"
    target: "FND-000841"
  - type: "cites"
    target: "FND-000842"
  - type: "cites"
    target: "FND-001619"
  - type: "cites"
    target: "FND-004694"
  - type: "cites"
    target: "FND-005913"
  - type: "cites"
    target: "FND-005942"
  - type: "cites"
    target: "FND-005956"
  - type: "cites"
    target: "FND-007561"
  - type: "cites"
    target: "FND-019759"
sources:
  - url: "https://www.rfc-editor.org/rfc/rfc10033.html"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/2584"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2023/1905"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/2194"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/2142"
    accessed: "2026-12-15"
  - url: "https://csrc.nist.gov/projects/multi-party-threshold-cryptography"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2018/674"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/759"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/2753"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2024/500"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-49100-4_11"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.17487/RFC10033"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/3372297.3417272"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/3372297.3417268"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.13154/tches.v2020.i3.243-268"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-35199-1_7"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.62056/a6ksudy6b"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/1538788.1538814"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/1179474.1179485"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1109/SP.2011.38"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-72565-9_15"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-79063-3_8"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.46586/tches.v2023.i2.80-114"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-40003-2_24"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-10366-7_14"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1109/EuroSP.2018.00031"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-76953-0_19"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-45721-1_23"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-76953-0_10"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-89641-0_10"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain VIII: State continuity, two-message reuse, threshold HBS, faults, and side channels ([P-149]-[P-180b])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-149] McGrew, Kampanakis, Fluhrer, Gazdag, Butin, & Buchmann (SSR 2016) — *State Management for Hash-Based Signatures*
- **Citation:** David A. McGrew, Panos Kampanakis, Scott R. Fluhrer, Stefan-Lukas Gazdag, Denis Butin, and Johannes A. Buchmann. *"State Management for Hash-Based Signatures."* In *SSR 2016*, Springer LNCS vol. 10074, pp. 244–260, 2016. DOI: `10.1007/978-3-319-49100-4_11` | IACR ePrint: `2016/357`
- **Core Result:** Catalogs VM snapshot, disk-cache, and clone failures of stateful HBS; introduces **$R$-window state reservation** (cutting NVRAM flash wear by $1/R$) and hybrid upper-stateful / lower-stateless trees that degrade gracefully even under *undetected* rollback.
- **SHRINCS Relevance & Prior Check:** Exposes SHRINCS's core operational asymmetry: because SHRINCS places `FXMSS` and `SLH-DSA` **side-by-side** rather than stacking stateless randomness *below* `state_ctr`, stateless fallback only helps *detected* state loss (`state_ctr = None`); silent rollback causes immediate 2-message `WOTS+C` collapse (`[P-163]`). Also notes `R`-window reservation is suitable for `BXMSS` (`O(1)` sig size) whereas skipping leaves in `UXMSS` permanently inflates future signature sizes by `16(R-1)` bytes.

### [P-150] Wiggers, Bashiri, Kölbl, Goodman, & Kousidis (Sept 2026) — *IETF RFC 10033: Hash-Based Signatures: State and Backup Management*
- **Citation:** Thom Wiggers, Kaveh Bashiri, Stefan Kölbl, Jasmine L. N. (Jim) Goodman, and Stavros Kousidis. *"Hash-Based Signatures: State and Backup Management."* IETF PQUIP Working Group `RFC 10033`, Sept 2026. DOI: `10.17487/RFC10033` (`https://www.rfc-editor.org/rfc/rfc10033.html`)
- **Core Result:** Codifies IETF engineering mandates against backup/restore counter rewind, raw counter export TOCTOU split-brain, and wall-clock time-indexed counters.
- **SHRINCS Relevance & Prior Check:** Validates SHRINCS's BIP-39 seed-backup recovery motivation while siding decisively with `SHRINCS.md` L2988–2990's strict ban on counter backup/export in its normative contradiction against `docs/state.md` L149–176 (`FND-000010`).

### [P-151] Ristenpart & Yilek (NDSS 2010) — *When Good Randomness Goes Bad: Virtual Machine Reset Vulnerabilities and Hedging*
- **Citation:** Thomas Ristenpart and Scott Yilek. *"When Good Randomness Goes Bad: Virtual Machine Reset Vulnerabilities and Hedging Deployed Cryptography."* In *NDSS 2010*, Internet Society, 2010.
- **Core Result:** Demonstrates VM snapshot/clone state-and-RNG rewind attacks on cloud hypervisors and shows hedging (`PRF(sk, rng || msg)`) rescues stateless/classical signatures.
- **SHRINCS Relevance & Prior Check:** Proves why hedging rescues SHRINCS's *stateless* `SLH-DSA` path under VM snapshots, **but CANNOT rescue stateful `FXMSS`** (whose leaf index is fixed by `state_ctr`, not `R`), mandating `sf_root = 0^16` (stateless-only) for all cloud/Docker/VM Bitcoin services!

### [P-152] Mus, Islam, & Sunar (CCS 2020) — *QuantumHammer: A Practical Hybrid Attack on the LUOV Signature Scheme (Rowhammer on PQC)*
- **Citation:** Koksal Mus, Saad Islam, and Berk Sunar. *"QuantumHammer: A Practical Hybrid Attack on the LUOV Signature Scheme."* In *ACM CCS '20*, pp. 1071–1084, ACM, 2020. DOI: `10.1145/3372297.3417272` | IACR ePrint: `2020/971`
- **Core Result:** Injects remote software DRAM bit-flips (Rowhammer) into co-located PQC signing daemons to extract keys/forgeries without physical access.
- **SHRINCS Relevance & Prior Check:** Extends Tree Grafting (`[P-168]`) and stateful sum/chain faults (`[P-172]`) from physical smartcards to **shared-DRAM cloud/desktop wallets** caching `FXMSS` or `SLH-DSA` nodes in RAM!

### [P-153] Aranha, Novaes, Takahashi, Tibouchi, & Yarom (CCS 2020) — *LadderLeak: Breaking ECDSA with Less than One Bit of Nonce Leakage*
- **Citation:** Diego F. Aranha, Felipe Rodrigues Novaes, Akira Takahashi, Mehdi Tibouchi, and Yuval Yarom. *"LadderLeak: Breaking ECDSA with Less than One Bit of Nonce Leakage."* In *ACM CCS '20*, pp. 225–242, ACM, 2020. DOI: `10.1145/3372297.3417268` | IACR ePrint: `2020/615`
- **Core Result:** Recovers elliptic-curve private keys from $< 1$ bit of side-channel nonce leakage via Fourier/HNP analysis.
- **SHRINCS Relevance & Prior Check:** Applies directly to non-constant-time P-521 signing wallets (`0xc4` / `0x03` / `0x07`) on SHRINCSNET (`[P-198]`).

### [P-154] Kannwischer, Pessl, & Primas (TCHES 2020) — *Single-Trace Attacks on Keccak (`SASCA`)*
- **Citation:** Matthias J. Kannwischer, Peter Pessl, and Robert Primas. *"Single-Trace Attacks on Keccak."* *IACR TCHES*, 2020(3):243–268, 2020. DOI: `10.13154/tches.v2020.i3.243-268` | IACR ePrint: `2020/371`
- **Core Result:** Recovers secret seeds from hash-based PRFs in a **single power/EM trace** via Soft Analytical Side-Channel Attacks (`SASCA`) belief propagation, bypassing per-signature randomizers and counters.
- **SHRINCS Relevance & Prior Check:** Proves unmasked software SHA-256 on Secure Elements (`IMP-famb-ledger`) cannot rely on single-use counters for side-channel protection; hardware-masked hash peripherals are mandatory.

### [P-155] Carrera Rodriguez, Zahreddine, Monthieu, Vasselle, & Liardet (2026) — *SHAKEing SLH-DSA with Non-Profiled SCAs*
- **Citation:** Rafael Carrera Rodriguez, Jad Zahreddine, André Monthieu, Aurélien Vasselle, and Pierre-Yvan Liardet. *"SHAKEing SLH-DSA with Non-profiled SCAs."* IACR Cryptology ePrint Archive, Report `2026/2584`, 2026. URL: `https://eprint.iacr.org/2026/2584`
- **Core Result:** Extracts full `SK.seed` from `SLH-DSA` via intra-signature subtrace averaging across internal `PRF(SK.seed, ADRS)` calls + partial-to-total CPA.
- **SHRINCS Relevance & Prior Check:** Sister paper to Chang et al. (`[P-180]`), confirming intra-signature `ADRS` sweeping makes *both* SHAKE and SHA-2 `SLH-DSA`/SHRINCS vulnerable to single-signature non-profiled `sk_seed` extraction without masking.

### [P-156] Cozzo & Smart (IMACC 2019) — *Sharing the LUOV: Threshold Post-Quantum Signatures (MPC Gate Cost of HBS)*
- **Citation:** Daniele Cozzo and Nigel P. Smart. *"Sharing the LUOV: Threshold Post-Quantum Signatures."* In *IMACC 2019*, Springer LNCS vol. 11929, pp. 128–153, 2019. DOI: `10.1007/978-3-030-35199-1_7` | IACR ePrint: `2019/1060`
- **Core Result:** Quantifies Boolean MPC gate overhead of `SPHINCS+` (~22,500 non-linear `AND` gates per SHA-256 compression across $> 1.5 \times 10^6$ secret compressions).
- **SHRINCS Relevance & Prior Check:** Explains the **5,800× MPC asymmetry** in `pGerhart/SHRINCS-MPC` (`PIN-R4-impl-mpc`): once the 256 `UXMSS` leaf pubkeys are precomputed at keygen, online stateful `UXMSS` signing requires only **274 MPC SHA-256 compressions (~6.1M `AND` gates, ~50–200 ms)**, whereas stateless `SLH-DSA` fallback requires **~1.6M MPC compressions ($\approx 3.6 \times 10^{10}$ `AND` gates)**—and `SHRINCS-MPC` `ff4` suffered an unauthenticated WOTS+C digit-oracle bug (`FND-019759`).

### [P-157] Kelsey, Lucks, & Lang (*IACR CiC* 2025) — *Haystack: Turning Hash-Based Signatures into Distributed and Threshold Signatures*
- **Citation:** John Kelsey, Stefan Lucks, and Nathalie Lang. *"Turning Hash-Based Signatures into Distributed Signatures and Threshold Signatures: Delegate Your Signing Capability, and Distribute it Among Trustees."* *IACR Communications in Cryptology (CiC)*, 2(2):24, 2025. DOI: `10.62056/a6ksudy6b` | IACR ePrint: `2022/241`
- **Core Result:** Builds $t$-of-$n$ coalition/threshold HBS from pre-delegated trustee OTS leaf shares with microsecond local hashing and rollback-fault isolation across trustees.
- **SHRINCS Relevance & Prior Check:** Shows that native Bitcoin script-level $t$-of-$n$ (`OP_CHECKSIGADD` over independent SHRINCS keys) captures *Haystack*'s rollback isolation out-of-the-box: if 1 of 3 hardware wallets loses state, only that 1 co-signer drops to 5,777 B stateless fallback while the other 2 remain at 548 B!

### [P-158] Leroy (*CACM* 2009) & Abate et al. (CSF 2021) — *CompCert Verified C Compiler & SSProve Foundational Coq Proofs*
- **Citation:** (1) Xavier Leroy, *"Formal Verification of a Realistic Compiler,"* *Communications of the ACM*, 52(7):107–115, 2009 (DOI: `10.1145/1538788.1538814`); (2) Carmine Abate, Philipp G. Haselwimmer, Roberto Blanco, Léon Gondelman, Benjamin Grégoire, Catalin Hritcu, Matteo Patrignani, Marco Stronati, and Pierre-Yves Strub, *"SSProve: A Foundational Framework for Modular Cryptographic Proofs in Coq,"* in *IEEE CSF 2021*, pp. 1–15, 2021 (ePrint `2021/397`).
- **Core Result:** `CompCert` eliminates compiler-introduced miscompilation between `VST`-verified Clight and assembly; `SSProve` provides state-separated modular game-playing in Coq/Rocq.
- **SHRINCS Relevance & Prior Check:** Explains why `libshrincs` (`[P-007]`) compiling production binaries via `gcc -O2` rather than `ccomp` severs its `VST` refinement guarantee.

### [P-159] Sarmenta, van Dijk, O'Donnell, Rhodes, & Devadas (ACM STC 2006) — *Virtual Monotonic Counters and Count-Limited Objects Using a TPM*
- **Citation:** Luis F. G. Sarmenta, Marten van Dijk, Charles W. O'Donnell, Jonathan Rhodes, and Srinivas Devadas. *"Virtual Monotonic Counters and Count-Limited Objects using a TPM without a Trusted OS."* In *ACM STC '06*, pp. 27–42, ACM, 2006. DOI: `10.1145/1179474.1179485`
- **Core Result:** Invents offloading millions of virtual monotonic counters to an untrusted host via a hardware-rooted **Merkle Counter Tree**, and proves that without an NVRAM **last-transition recovery log**, a crash between hardware root update and host disk flush causes **permanent global livelock across all $N$ keys**!
- **SHRINCS Relevance & Prior Check:** `docs/state.md` L49–148 reinvents Sarmenta et al.'s Merkle counter tree **without its crash-recovery log and without specifying 32-byte domain-separated hashes** (corroborating `FND-005942`, `FND-005956`, `FND-004694`): a single USB disconnect mid-APDU desynchronizes the root and bricks stateful signing for all $2^{32}$ wallet addresses, while 16-byte/unkeyed tree hashes let a malicious host forge counter rollbacks!

### [P-160] Parno, Lorch, Douceur, Mickens, & McCune (IEEE S&P 2011) — *Memoir: Practical State Continuity for Protected Modules*
- **Citation:** Bryan Parno, Jacob R. Lorch, John R. Douceur, James Mickens, and Jonathan M. McCune. *"Memoir: Practical State Continuity for Protected Modules."* In *2011 IEEE Symposium on Security and Privacy (SP)*, pp. 379–394, IEEE, 2011. DOI: `10.1109/SP.2011.38`
- **Core Result:** Achieves rollback resistance **and crash resilience** via a small NVRAM History Summary (`HS`) transition log allowing deterministic host roll-forward after interrupted sessions.
- **SHRINCS Relevance & Prior Check:** Adding a 40-byte *Memoir* transition record `(prev_root, key_idx, new_ctr)` to `docs/state.md` completely cures the USB-disconnect global livelock of `[P-159]`.

### [P-161] Strackx & Piessens (USENIX Security 2016) — *Ariadne: A Minimal Approach to State Continuity*
- **Citation:** Raoul Strackx and Frank Piessens. *"Ariadne: A Minimal Approach to State Continuity."* In *25th USENIX Security Symposium (USENIX Security 16)*, pp. 875–892, 2016. URL: `www.usenix.org/conference/usenixsecurity16/technical-sessions/presentation/strackx`
- **Core Result:** Reduces crash-resilient state continuity to flipping 1 bit / incrementing 1 hardware monotonic counter by maintaining dual parity-tagged host slots `(S_old, S_new)` flushed to disk *before* hardware counter commit.
- **SHRINCS Relevance & Prior Check:** Direct anti-tearing protocol upgrade for `docs/state.md` and Ledger BOLOS Secure Elements (`IMP-famb-ledger`).

### [P-162] Matetić, Ahmed, Kostiainen, Dhar, Sommer, Gervais, Juels, & Čapkun (USENIX Security 2017) — *ROTE: Rollback Protection for Trusted Execution*
- **Citation:** Siniša Matetić, Mansoor Ahmed, Kari Kostiainen, Aritra Dhar, David Sommer, Arthur Gervais, Ari Juels, and Srdjan Čapkun. *"ROTE: Rollback Protection for Trusted Execution."* In *26th USENIX Security Symposium (USENIX Security 17)*, pp. 1289–1306, 2017. IACR ePrint: `2017/048`
- **Core Result:** Replaces slow/wear-prone local TPM NVRAM writes with a $(2f+1)$ BFT attested enclave quorum surviving $f$ offline/crashed nodes with zero rollback risk.
- **SHRINCS Relevance & Prior Check:** Exposes `docs/state.md` L153–175's `n-of-n` remote write rule as an availability trap (any 1 unreachable cloud server halts stateful signing!) and replaces it with standard majority quorums `(W = ⌊n/2⌋ + 1, R = ⌊n/2⌋ + 1)` (`FND-007561`).

### [P-163] Groot Bruinderink & Hülsing (SAC 2017) — *"Oops, I Did It Again" – Security of One-Time Signatures Under Two-Message Attacks*
- **Citation:** Leon Groot Bruinderink and Andreas Hülsing. *"'Oops, I Did It Again' – Security of One-Time Signatures under Two-Message Attacks."* In *SAC 2017*, Springer LNCS vol. 10719, pp. 299–322, 2017. DOI: `10.1007/978-3-319-72565-9_15` | IACR ePrint: `2016/1042`
- **Core Result:** Quantifies passive ($d$-rMA) and active ($d$-CMA) multi-message forgery complexity on `WOTS`/`WOTS+`, showing halving digest width from 256 bits to 128 bits slashes 2-message security quadratically into practical territory.
- **SHRINCS Relevance & Prior Check:** Exact dynamic programming over SHRINCS's 128-bit `WOTS+C` ($\ell=32, w=16, S=240$, where an attacker freely grinds `(R, counter)`) proves **passive 2-message state reuse collapses to $2^{38.47}$ median SHA-256 calls** (**$2^{33.66}$ luckiest 10% $\approx 1\text{ s}$ on 1 GPU; $2^{29.35}$ luckiest 1% $< 1\text{ s}$ on CPU!**), **3-message reuse collapses to $2^{24.56}$ hashes (~15 ms)**, and **1-chosen-message active rollback drops below $2^{26}$ hashes**! Makes silent rollback bugs (`FND-005913`, `015045`, `018423`, `010148`, `024291`) instantaneously fatal.

### [P-164] Fluhrer (2023) — *Oops, I Did It Again Revisited: Another Look at Reusing One-Time Signatures*
- **Citation:** Scott R. Fluhrer. *"Oops, I did it again revisited: another look at reusing one-time signatures."* IACR Cryptology ePrint Archive, Report `2023/1905`, 2023. URL: `https://eprint.iacr.org/2023/1905`
- **Core Result:** Models exact generating-function interdependence between message digit sums and checksum nibbles in `WOTS+`, proving equal-sum message collisions suffer dramatically faster forgery than unequal-sum collisions.
- **SHRINCS Relevance & Prior Check:** Explains *why* `WOTS+C` is uniquely fragile under 2-message reuse: by eliminating checksum nibbles and forcing **every** signed message onto the *exact same* digit sum $S_1 = S_2 = 240$, `WOTS+C` permanently places 100% of 2-message collisions into Fluhrer's worst-case equal-sum overlap regime!

### [P-165] Kondi & Kumar (2026) — *A Black-Box Impossibility Result for Threshold Signing Standard Hash-Based Signatures*
- **Citation:** Yashvanth Kondi and Naman Kumar. *"A Black-Box Impossibility Result for Threshold Signing Standard Hash-Based Signatures."* IACR Cryptology ePrint Archive, Report `2026/2194`, 2026. URL: `https://eprint.iacr.org/2026/2194`
- **Core Result:** Proves standardized `XMSS` and `SLH-DSA` (and hence `SHRINCS`) **cannot** admit black-box threshold signing protocols; thresholdizing standard wire-format HBS provably requires either non-black-box hash-circuit MPC (`[P-156]`) or replacing `PRF(sk_seed, ...)` with an algebraic Threshold PRF (`[P-166]`).
- **SHRINCS Relevance & Prior Check:** Settles a foundational Bitcoin wallet architecture question: no lightweight MuSig2/FROST-style black-box threshold protocol can ever exist for unmodified SHRINCS keys.

### [P-166] Boneh, Bünz, Drake, Litchev, & Nazirkhanova (2026) — *PRAWNS: Threshold Hash-Based Signatures from Threshold PRFs*
- **Citation:** Dan Boneh, Benedikt Bünz, Justin Drake, Yavor Litchev, and Kamilla Nazirkhanova. *"$\mathsf{PRAWNS}$: Threshold Hash-Based Signatures from Threshold $\mathsf{PRFs}$."* IACR Cryptology ePrint Archive, Report `2026/2142`, 2026. URL: `https://eprint.iacr.org/2026/2142`
- **Core Result:** Replaces `PRF(sk_seed, ADRS)` at offline keygen with an algebraic **Threshold PRF** + precomputed masked chain openings so $t$ parties reconstruct *only* the chain values $c_{i, a_i}$ in 1 online round—producing **100% standard, unmodified SHA-256 `XMSS`/`FXMSS` signatures** with zero online SHA-256 MPC circuits!
- **SHRINCS Relevance & Prior Check:** **Breakthrough upgrade path for `SHRINCS-MPC`!** Even better, because SHRINCS's 48-byte `PK = pk_seed || sl_root || sf_root` decouples `sf_root` from `sl_root` at verification, a threshold custody vault can run **1-round `PRAWNS` on `sf_root`** for millisecond daily spending while anchoring `sl_root` to an offline Shamir-shared cold disaster-recovery seed!

### [P-167] Gündoğan (NIST TCPT3 2026) — *TALH & ASPEN: Leaf-Sharing & One-Round Stateful Threshold HBS*
- **Citation:** Muhammed Said Gündoğan. *"TALH: Threshold Authentication via Leaf-sharing in Hash-based Signatures"* and *"ASPEN: Stateful Threshold Hash-Based Signatures."* 3rd NIST Threshold Cryptography Workshop (`TCPT3`), NIST MPTC Project, 2026. URL: `https://csrc.nist.gov/projects/multi-party-threshold-cryptography`
- **Core Result:** Explores leaf-sharing stateless (`TALH`) and 1-round stateful (`ASPEN`) threshold HBS trade-offs against wire-format immutability.
- **SHRINCS Relevance & Prior Check:** Reinforces that verifier-transparent thresholdization (`PRAWNS` `[P-166]` or Bitcoin `OP_CHECKSIGADD` multisig) dominates wire-format-altering threshold HBS for soft-fork consensus.

### [P-168] Castelnovi, Martinelli, & Prest (PQCrypto 2018) — *Grafting Trees: A Fault Attack Against the SPHINCS Framework*
- **Citation:** Laurent Castelnovi, Ange Martinelli, and Thomas Prest. *"Grafting Trees: A Fault Attack Against the SPHINCS Framework."* In *PQCrypto 2018*, Springer LNCS vol. 10786, pp. 165–184, 2018. DOI: `10.1007/978-3-319-79063-3_8` | IACR ePrint: `2018/102`
- **Core Result:** Discovers **Tree Grafting**: a single transient fault in stateless hypertree layer $j < d-1$ corrupts root $R_j \to R'_j$, causing parent layer $j+1$ to validly sign $R'_j$ up to `PK.root` (**passing `Verify`!**) and leaking a 2-message `WOTS` collision $(R_j, R'_j)$ onto which an attacker grafts a rogue subtree!
- **SHRINCS Relevance & Prior Check:** Cited as `[^grafting]` in `SHRINCS.md` L3359. Because SHRINCS's top layer (`layer 4`, $h'=9$) has only 512 leaves and uses 128-bit 35-chain `WOTS-TW` (plus `fors_pubkey` omitted from L3362's advice!), a single faulted stateless signature compromises the **entire composite SHRINCS keypair forever** (`FND-000842`, `FND-001619` $\to 2^{28.9}$–$2^{46}$ forgery).

### [P-169] Genêt, Kannwischer, Pelletier, & McLauchlan (FDTC 2018) — *Practical Fault Injection Attacks on SPHINCS*
- **Citation:** Aymeric Genêt, Matthias J. Kannwischer, Hervé Pelletier, and Andrew McLauchlan. *"Practical Fault Injection Attacks on SPHINCS."* In *FDTC 2018* & IACR Cryptology ePrint Archive, Report `2018/674`, 2018. URL: `https://eprint.iacr.org/2018/674`
- **Core Result:** Executes Tree Grafting physically via blind VCC voltage glitching on an ARM Cortex-M3 within seconds without instruction-accurate timing.
- **SHRINCS Relevance & Prior Check:** Cited as `[^sphincs-faults]` in `SHRINCS.md`; confirms SHRINCS's 1.71M-compression stateless execution on MCUs presents a wide multi-second blind-glitch target.

### [P-170] Genêt (TCHES 2023) — *On Protecting SPHINCS+ Against Fault Attacks*
- **Citation:** Aymeric Genêt. *"On Protecting SPHINCS+ Against Fault Attacks."* *IACR TCHES*, 2023(2):80–114, 2023. DOI: `10.46586/tches.v2023.i2.80-114` | IACR ePrint: `2023/042`
- **Core Result:** Proves intermediate XMSS root caching/recomputation **alone** fails if a fault hits `wots_sign` after root checking and the unverified signature is emitted, while final `Verify` **alone** fails against lower-layer root grafting—mandating **BOTH** intermediate root integrity **AND** fault-hardened final verification before outputting a single byte!
- **SHRINCS Relevance & Prior Check:** Directly refutes `SHRINCS.md` L3360–3363 (`FND-000842`), which dismissed verify-before-release and recommended physically impossible 512 TB full `fors_pubkey` caching!

### [P-171] Azouaoui, Schneider, & Verbakel (2026) — *A Scalable Fault Countermeasure for SLH-DSA*
- **Citation:** Melissa Azouaoui, Tobias Schneider, and Denise Verbakel. *"A Scalable Fault Countermeasure for SLH-DSA: Trade-offs Between Memory, Performance, and Fault Resilience."* IACR Cryptology ePrint Archive, Report `2026/759`, 2026. URL: `https://eprint.iacr.org/2026/759`
- **Core Result:** Replaces 2× full hypertree recomputation with **compressed intermediate-root tag caching** ($< 4$–$256\text{ KB}$ flash).
- **SHRINCS Relevance & Prior Check:** Practical fix for `SHRINCS.md` L3362 on Secure Elements: caching 8-to-16-byte tags for SHRINCS's 512 layer-3 roots takes only **4–8 KB of NVRAM**!

### [P-172] Wagner, Wesselkamp, Oberhansl, Schink, & Strieder (PQCrypto 2023) — *Faulting Winternitz One-Time Signatures to Forge LMS, XMSS, or SPHINCS+ Signatures*
- **Citation:** Alexander Wagner, Vera Wesselkamp, Felix Oberhansl, Marc Schink, and Emanuele Strieder. *"Faulting Winternitz One-Time Signatures to Forge LMS, XMSS, or SPHINCS+ Signatures."* In *PQCrypto 2023*, Springer LNCS vol. 14135, pp. 658–687, 2023. DOI: `10.1007/978-3-031-40003-2_24` | IACR ePrint: `2023/1572`
- **Core Result:** Demonstrates that single faults in **stateful `LMS`/`XMSS`** WOTS chain loops, checksum checks, or counter persistence leak under-hashed preimages $c_{i, a'_i}$ ($a'_i < a_i$), enabling universal forgery unless `Verify` is run before signature release.
- **SHRINCS Relevance & Prior Check:** **Directly refutes `SHRINCS.md` L3364** (*"Computation faults during stateful signing are less likely to enable forgeries"*), corroborated by `FND-000841` (a single zero-state-reuse glitch skipping `WOTS+C` `sum == 240` or exiting `wots_c_sign` early leaks low-sum preimages $\to 2^{24.9}$ forgery—and unlike stateless `SLH-DSA`, running `shrincs_verify` before release **catches 100% of single-tree `FXMSS` computation faults**!).

### [P-173] Boneh, DeMillo, & Lipton (EUROCRYPT 1997 / *J. Cryptol.* 2001) — *On the Importance of Checking Cryptographic Protocols for Faults*
- **Citation:** Dan Boneh, Richard A. DeMillo, and Richard J. Lipton. *"On the Importance of Checking Cryptographic Protocols for Faults."* In *EUROCRYPT '97*, LNCS vol. 1233, pp. 37–51, 1997 (*Journal of Cryptology*, 14(2):101–119, 2001, DOI `10.1007/s001450010016`).
- **Core Result:** Establishes the Bellcore fault model and verify-before-release defense for deterministic single-layer signatures.
- **SHRINCS Relevance & Prior Check:** Explains why verify-before-release suffices for single-tree `FXMSS` (+ NVRAM counter read-back) while requiring supplementary intermediate-root checks on multi-layer `SLH-DSA`.

### [P-174] Bellare, Brakerski, Naor, Ristenpart, Segev, Shacham, & Yilek (ASIACRYPT 2009) — *Hedged Public-Key Encryption: How to Protect Against Bad Randomness*
- **Citation:** Mihir Bellare et al. *"Hedged Public-Key Encryption: How to Protect against Bad Randomness."* In *ASIACRYPT 2009*, Springer LNCS vol. 5912, pp. 232–249, 2009. DOI: `10.1007/978-3-642-10366-7_14` | IACR ePrint: `2009/426`
- **Core Result:** Formalizes hedging `R = PRF(sk_prf, opt_rand || msg)` so security survives total RNG failure while preserving randomized non-determinism whenever `opt_rand` has entropy.
- **SHRINCS Relevance & Prior Check:** Adopted in SHRINCS `PRF_msg_sl` (though disabled by `opt_rand = None` default!) and intentionally *omitted* from stateful `PRF_msg_sf` so accidental idempotent PSBT/network retries of the *exact same* transaction at a fixed `state_ctr` do not produce two different digests $R_1 \neq R_2$ and self-destruct!

### [P-175] Poddebniak, Somorovsky, Schinzel, Lochter, & Rösler (EuroS&P 2018) — *Attacking Deterministic Signature Schemes Using Fault Attacks*
- **Citation:** Damian Poddebniak, Juraj Somorovsky, Sebastian Schinzel, Manfred Lochter, and Paul Rösler. *"Attacking Deterministic Signature Schemes using Fault Attacks."* In *2018 IEEE EuroS&P*, pp. 338–352, IEEE, 2018. DOI: `10.1109/EuroSP.2018.00031`
- **Core Result:** Shows deterministic signing turns signers into repeatable fault oracles on identical messages $M$.
- **SHRINCS Relevance & Prior Check:** Proves why `SHRINCS.md`'s stateless default `opt_rand = None` (deterministic `pk_seed`) is dangerous (`FND-001619`): querying the same $M$ twice (once honest, once glitched) forces both executions onto the **exact same 45-bit hypertree path**, cutting Grafting Trees (`[P-168]`) to **1 honest + 1 faulted signature** (`2^{28.9}` forgery)! Stateless signing MUST default to fresh random `opt_rand`.

### [P-176] Ambrose, Bos, Fay, Joye, Lochter, & Murray (CT-RSA 2018) — *Differential Attacks on Deterministic Signatures*
- **Citation:** Christopher Ambrose, Joppe W. Bos, Björn Fay, Marc Joye, Manfred Lochter, and Bruce Murray. *"Differential Attacks on Deterministic Signatures."* In *CT-RSA 2018*, Springer LNCS vol. 10808, pp. 339–353, 2018. DOI: `10.1007/978-3-319-76953-0_19` | IACR ePrint: `2017/975`
- **Core Result:** Extracts secret keys via combined DPA/DFA on unmasked `HMAC(sk_prf, msg)` message-prefix hashing.
- **SHRINCS Relevance & Prior Check:** In `PRF_msg_sf = HMAC-SHA-256(sk_prf, pk_seed || leaf_height || leaf_index || bound_message)`, all prefix inputs are publicly known, letting ~100–256 unmasked stateful signatures leak `sk_prf` via first-order CPA (enabling chosen-message `R` prediction).

### [P-177] Aranha, Orlandi, Takahashi, & Zaverucha (EUROCRYPT 2020) — *Security of Hedged Fiat–Shamir Signatures Under Fault Attacks*
- **Citation:** Diego F. Aranha, Claudio Orlandi, Akira Takahashi, and Greg Zaverucha. *"Security of Hedged Fiat–Shamir Signatures under Fault Attacks."* In *EUROCRYPT 2020*, Part I, Springer LNCS vol. 12105, pp. 644–674, 2020. DOI: `10.1007/978-3-030-45721-1_23` | IACR ePrint: `2019/956`
- **Core Result:** Proves which internal signing wires are protected by per-signature hedging and directly motivated NIST FIPS 204/205's switch to hedged-by-default signing.
- **SHRINCS Relevance & Prior Check:** Supports flipping `SHRINCS.md`'s stateless `opt_rand` default from deterministic to hedged (`os.urandom(16)`).

### [P-178] Samwel, Batina, Bertoni, Daemen, & Susella (CT-RSA 2018) — *Breaking Ed25519 in WolfSSL*
- **Citation:** Niels Samwel, Lejla Batina, Guido Bertoni, Joan Daemen, and Ruggero Susella. *"Breaking Ed25519 in WolfSSL."* In *CT-RSA 2018*, Springer LNCS vol. 10808, pp. 171–187, 2018. DOI: `10.1007/978-3-319-76953-0_10` | IACR ePrint: `2017/985`
- **Core Result:** Practical EM DPA on STM32F4 Cortex-M4 extracting secret SHA-2 prefix chaining states in ~4,000 traces.
- **SHRINCS Relevance & Prior Check:** Empirical physical attack template against unmasked `HMAC-SHA-256(sk_prf, ...)` and P-521 deterministic SHA-512 nonce derivation on embedded wallets.

### [P-179] Kannwischer, Genêt, Butin, Krämer, & Buchmann (COSADE 2018) — *Differential Power Analysis of XMSS and SPHINCS*
- **Citation:** Matthias J. Kannwischer, Aymeric Genêt, Denis Butin, Juliane Krämer, and Johannes Buchmann. *"Differential Power Analysis of XMSS and SPHINCS."* In *COSADE 2018*, Springer LNCS vol. 10815, pp. 168–188, 2018. DOI: `10.1007/978-3-319-89641-0_10` | IACR ePrint: `2018/673`
- **Core Result:** Contrasts stateful `XMSS` vs. stateless `SPHINCS` DPA surfaces, pinning `PRF(SK.seed, ADRS)` across known varying `ADRS` tweaks as the primary multi-trace DPA target.
- **SHRINCS Relevance & Prior Check:** Exposes SHRINCS's **shared-`sk_seed` cross-path side-channel coupling**: a single stateless signature runs `171,520` `PRF(sk_seed, ADRS)` compressions (and uncached `UXMSS` runs `8,192`), and leaking `sk_seed` on *either* path compromises **both `sl_root` and `sf_root` simultaneously**!

### [P-180] Chang, Lee, Min, & Han (2026) — *Correlation Power Analysis of SHA-2-Based SLH-DSA*
- **Citation:** Jinwook Chang, Minjeong Lee, Jin Yong Min, and Dong-Guk Han. *"Correlation Power Analysis of SHA-2-Based SLH-DSA."* IACR Cryptology ePrint Archive, Report `2026/2753`, 2026. URL: `https://eprint.iacr.org/2026/2753`
- **Core Result:** Mounts a **non-profiled stage-wise CPA** on Cortex-M4 (`STM32F303`) targeting the exact SHA-256 compressed 22-byte `ADRS^c` block `SHA256_compress(H_0(PK.seed), ADRS^c || SK.seed || pad)`: because `ADRS^c` ($W_0..W_5$) varies across thousands of known leaf/chain calls *within a single signature* while `SK.seed` ($W_5..W_9$) stays constant, **a single signing/keygen execution leaks all 128 bits of `SK.seed`**!
- **SHRINCS Relevance & Prior Check:** **Bullseye hit on SHRINCS's exact `PRF_sl` and `SF_WOTS_C_PRF` block layout!** Proves unmasked C implementations (`IMP-famb-ledger`, `libshrincs`) leak master `sk_seed` from **one physical power/EM trace**, mandating masked SHA-256 hardware peripherals (`[P-055]`) or `[P-180b]` tree re-keying on hardware wallets.

### [P-180b] Fluhrer (2024) — *Side Channel Resistant SPHINCS+*
- **Citation:** Scott R. Fluhrer. *"Side Channel Resistant Sphincs+."* IACR Cryptology ePrint Archive, Report `2024/500`, 2024. URL: `https://eprint.iacr.org/2024/500`
- **Core Result:** Replaces flat `PRF(SK.seed, ADRS)` sweeping with a **binary GGM-style PRF key tree** where each intermediate secret hashes at most $q = 2$ fixed inputs (`0`/`1`), bounding DPA data complexity per secret state to 2 traces **while remaining 100% wire-compatible with unmodified FIPS-205 verifiers**!
- **SHRINCS Relevance & Prior Check:** Because `shrincs_verify` is completely oblivious to how the signer derives initial WOTS/FORS leaf secrets, standardizing Fluhrer's GGM binary PRF tree in a SHRINCS hardware-wallet derivation BIP neutralizes `[P-180]`'s `ADRS^c` sweep algorithmically with **zero consensus verifier changes**!

