---
id: "CON-lit-d07-quantum-sha256-buff-formal"
type: "concept"
title: "Literature Domain VII: Quantum SHA-256 circuits, BUFF security, and mechanized verification ([P-121]-[P-148])"
summary: "Annotated cryptographic bibliography ([P-121]-[P-148]) covering Grover/BHT/CNS bounds, MAXDEPTH SHA-256 T-depth circuits, Beyond Unforgeability Features (BUFF), CompCert/VST C verification, EasyCrypt/Jasmin/SSProve SLH-DSA proofs, and Lean 4 VCVio."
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
    target: "CON-buff-security"
  - type: "explains"
    target: "CON-formal-verification-map"
  - type: "explains"
    target: "CON-libshrincs-proof-architecture"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "PIN-R4-libshrincs"
  - type: "cites"
    target: "PIN-R4-sa-lean-1"
  - type: "cites"
    target: "SPC-contexts"
  - type: "cites"
    target: "FND-000014"
  - type: "cites"
    target: "FND-000020"
  - type: "cites"
    target: "FND-001426"
  - type: "cites"
    target: "FND-002215"
  - type: "cites"
    target: "FND-004121"
  - type: "cites"
    target: "FND-004661"
  - type: "cites"
    target: "FND-005994"
  - type: "cites"
    target: "FND-007724"
  - type: "cites"
    target: "FND-018244"
  - type: "cites"
    target: "FND-024376"
  - type: "cites"
    target: "FND-030066"
  - type: "cites"
    target: "GRV-000268"
  - type: "cites"
    target: "GRV-000334"
  - type: "cites"
    target: "GRV-001413"
  - type: "cites"
    target: "GRV-003326"
  - type: "cites"
    target: "GRV-022257"
sources:
  - url: "https://csrc.nist.gov/projects/post-quantum-cryptography"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2024/1819"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/899"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/237814.237866"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1002/(SICI)1521-3978(199806)46:4/5<493::AID-PROP493>3.0.CO;2-P"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/BFb0054319"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/PL00003816"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1103/PhysRevA.60.2746"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-69453-5_18"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-72565-9_16"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-70697-9_8"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-26948-7_2"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-45724-2_10"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1049/ise2.12074"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1137/S0097539705447311"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-319-29360-8_3"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/11496137_10"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1109/SP40001.2021.00093"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-77861-2_9"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-78020-2_12"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-75764-8_4"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-032-26734-4_6"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/2701415"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/3290346"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-38554-4_14"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-981-96-0894-2_2"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.46586/tches.v2026.i3.958-981"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain VII: Quantum SHA-256 circuits, BUFF security, and mechanized verification ([P-121]-[P-148])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-121] Grover (STOC 1996) — *A Fast Quantum Mechanical Algorithm for Database Search*
- **Citation:** Lov K. Grover. *"A fast quantum mechanical algorithm for database search."* In *ACM STOC '96*, pp. 212–219, ACM, 1996. DOI: `10.1145/237814.237866` | arXiv: `quant-ph/9605043`
- **Core Result:** Unstructured search over $N$ items in $\frac{\pi}{4}\sqrt{N}$ coherent quantum oracle evaluations.
- **SHRINCS Relevance & Prior Check:** Sets SHRINCS's 64-bit nominal quantum query ceiling ($\frac{\pi}{4}2^{64} \approx 2^{63.65}$ reversible SHA-256 oracle calls on 128-bit truncated outputs).

### [P-122] Boyer, Brassard, Høyer, & Tapp (*Fortschr. Phys.* 1998) — *Tight Bounds on Quantum Searching (`BBHT`)*
- **Citation:** Michel Boyer, Gilles Brassard, Peter Høyer, and Alain Tapp. *"Tight bounds on quantum searching."* *Fortschritte der Physik*, 46(4–5):493–505, 1998. DOI: `10.1002/(SICI)1521-3978(199806)46:4/5<493::AID-PROP493>3.0.CO;2-P` | arXiv: `quant-ph/9605034`
- **Core Result:** Generalizes Grover search to $t \ge 1$ (including unknown $t$) solutions with $q$-query success $\sin^2((2q+1)\arcsin\sqrt{t/N}) \le (2q+1)^2 t/N \approx 4q^2 t/N$.
- **SHRINCS Relevance & Prior Check:** Explains the exact leading constant $4$ in Kudinov's `4q^2 / |M|` quantum `SM-UD` theorem (`[P-062]`) and shows why untweaked $p$-target preimage search drops to $\frac{\pi}{4}\sqrt{2^{128}/p}$.

### [P-123] Brassard, Høyer, & Tapp (LATIN 1998) — *Quantum Cryptanalysis of Hash and Claw-Free Functions (`BHT`)*
- **Citation:** Gilles Brassard, Peter Høyer, and Alain Tapp. *"Quantum cryptanalysis of hash and claw-free functions."* In *LATIN '98*, Springer LNCS vol. 1380, pp. 163–169, 1998. DOI: `10.1007/BFb0054319` | arXiv: `quant-ph/9705002`
- **Core Result:** Finds $n$-bit hash collisions in $O(2^{n/3})$ quantum queries using $O(2^{n/3})$ unit-cost QRAM.
- **SHRINCS Relevance & Prior Check:** Honest-key SHRINCS EU-CMA is immune to BHT ($2^{42.7}$ queries on 128-bit hashes) because no game hop relies on collision resistance; malicious-signer `BUFF` `MBS` (`FND-000020`) hits $2^{43.7}$ queries under unit-cost QRAM (see `[P-126]`, `[P-129]`).

### [P-124] van Oorschot & Wiener (*J. Cryptol.* 1999) — *Parallel Collision Search with Cryptanalytic Applications (`PCS`)*
- **Citation:** Paul C. van Oorschot and Michael J. Wiener. *"Parallel Collision Search with Cryptanalytic Applications."* *Journal of Cryptology*, 12(1):1–28, 1999 (preliminary *ACM CCS '94*). DOI: `10.1007/PL00003816`
- **Core Result:** Memoryless distinguished-point parallel collision search achieving linear $M$-processor speedup $T = \sqrt{\pi N/2}/M$ (time-space optimal per `[P-088]`).
- **SHRINCS Relevance & Prior Check:** Exact algorithm underpinning `FND-000020`'s **$2^{67.35}$ classical SHA-256 `H_grind` collision** on SHRINCS's stateful `WOTS+C` sum-240 slice ($\sqrt{\frac{\pi}{2} 2^{121.96}} \cdot 2^{6.04}$) and `FND-002215`'s **$2^{64.3}$ tree-eval ($2^{75.8}$ compression) honest-key stateless `MBS` collision**.

### [P-125] Zalka (*Phys. Rev. A* 1999) — *Grover's Quantum Searching Algorithm Is Optimal*
- **Citation:** Christof Zalka. *"Grover's quantum searching algorithm is optimal."* *Physical Review A*, 60(4):2746–2751, 1999. DOI: `10.1103/PhysRevA.60.2746` | arXiv: `quant-ph/9711070`
- **Core Result:** Proves exact query optimality of Grover search and the **`MAXDEPTH` parallelization penalty**: splitting search over $P$ parallel quantum processors of depth $D \le \text{MAXDEPTH}$ inflates total quantum gate work linearly to $W = P \cdot D = \Omega(N / \text{MAXDEPTH})$.
- **SHRINCS Relevance & Prior Check:** Physical bedrock of SHRINCS's 128-bit truncated SHA-256 outputs under NIST `MAXDEPTH` $\in [2^{40}, 2^{96}]$, forcing massive parallelization penalties on $2^{64}$-iteration Grover preimage attacks.

### [P-126] Bernstein (SHARCS 2009) — *Cost Analysis of Hash Collisions: Will Quantum Computers Make SHARCS Obsolete?*
- **Citation:** Daniel J. Bernstein. *"Cost analysis of hash collisions: Will quantum computers make SHARCS obsolete?"* In *SHARCS '09*, pp. 105–116, 2009. URL: `cr.yp.to/hash/collisioncost-20090517.pdf`
- **Core Result:** Proves under realistic hardware area-time ($A \cdot T$) metrics that classical memoryless parallel rho (`[P-124]`, $O(2^{n/2})$) strictly outperforms BHT quantum collision search ($\Omega(2^{2n/3})$ active QRAM area-time).
- **SHRINCS Relevance & Prior Check:** Grounds FIPS-205 / SHRINCS Category 1 sizing at $n = 128$ bits rather than $192$ bits, and confirms classical ASIC PCS ($2^{67.35}$ hashes) is a more practical hardware threat to stateful `BUFF` `MBS` than QRAM BHT.

### [P-127] Amy, Di Matteo, Gheorghiu, Mosca, Parent, & Schanck (SAC 2016) — *Estimating the Cost of Generic Quantum Pre-image Attacks on SHA-2 and SHA-3*
- **Citation:** Matthew Amy, Olivia Di Matteo, Vlad Gheorghiu, Michele Mosca, Alex Parent, and John Schanck. *"Estimating the cost of generic quantum pre-image attacks on SHA-2 and SHA-3."* In *SAC 2016*, Springer LNCS vol. 10532, pp. 317–337, 2017. DOI: `10.1007/978-3-319-69453-5_18` | IACR ePrint: `2016/992`
- **Core Result:** Synthesizes fault-tolerant Clifford+$T$ reversible SHA-256 circuits (2,402 logical qubits, $2.29 \times 10^5$ $T$-gates, $T$-depth 70,400, $4.72 \times 10^5 \approx 2^{18.8}$ total gates/iteration), placing 128-bit SHA-256 preimage search at $\approx 2^{82.5}$ unbounded logical gates and $\approx 2^{164.6}/\text{MAXDEPTH}$ under depth limits.
- **SHRINCS Relevance & Prior Check:** Translates SHRINCS's QROM query thresholds into concrete NIST Category 1 surface-code gate counts.

### [P-128] Banegas & Bernstein (SAC 2017) — *Low-Communication Parallel Quantum Multi-Target Preimage Search*
- **Citation:** Gustavo Banegas and Daniel J. Bernstein. *"Low-communication parallel quantum multi-target preimage search."* In *SAC 2017*, Springer LNCS vol. 10719, pp. 285–295, 2018. DOI: `10.1007/978-3-319-72565-9_16` | IACR ePrint: `2017/789`
- **Core Result:** Demonstrates on 2D mesh architectures under `MAXDEPTH` that distinct internal per-target tweaks defeat multi-target Grover batching across parallel quantum processors.
- **SHRINCS Relevance & Prior Check:** Hardware-level validation of injecting 22-byte `ADRS` tweaks inside SHA-256 Block 2.

### [P-129] Chailloux, Naya-Plasencia, & Schrottenloher (ASIACRYPT 2017) — *An Efficient Quantum Collision Search Algorithm (`CNS`)*
- **Citation:** André Chailloux, María Naya-Plasencia, and André Schrottenloher. *"An Efficient Quantum Collision Search Algorithm and Implications on Symmetric Cryptography."* In *ASIACRYPT 2017*, Springer LNCS vol. 10625, pp. 211–240, 2017. DOI: `10.1007/978-3-319-70697-9_8` | IACR ePrint: `2017/847`
- **Core Result:** Achieves **QRAM-free** quantum collision search in $\tilde{O}(2^{2n/5})$ quantum time using only $\tilde{O}(2^{n/5})$ ordinary classical RAM and $O(n)$ logical qubits.
- **SHRINCS Relevance & Prior Check:** Gives the realistic **QRAM-free** post-quantum collision complexity for SHRINCS `BUFF` `MBS`: **$2^{51.2}$ layer-3 root evaluations ($2^{61.7}$ compressions)** on honest-key stateless `MBS` (`FND-002215`) and **$2^{54.8}$ `H_grind` evaluations** on malicious-key stateful `MBS` (`FND-000020`)!

### [P-130] Jaques & Schanck (CRYPTO 2019) — *Quantum Cryptanalysis in the RAM Model: Claw-Finding Attacks on SIKE*
- **Citation:** Samuel Jaques and John M. Schanck. *"Quantum Cryptanalysis in the RAM Model: Claw-Finding Attacks on SIKE."* In *CRYPTO 2019*, Springer LNCS vol. 11692, pp. 32–61, 2019. DOI: `10.1007/978-3-030-26948-7_2` | IACR ePrint: `2019/103`
- **Core Result:** Formalizes **$D \cdot W$ (depth $\times$ qubit-width)** fault-tolerant surface-code active-volume cost, proving coherent superposition lookup over size-$M$ memory costs $\Omega(M)$ gates/qubit-cycles.
- **SHRINCS Relevance & Prior Check:** Validates Bernstein's (`[P-126]`) $\Omega(2^{2n/3})$ surface-code QRAM penalty and confirms multi-target lookup against $p$ SHRINCS WOTS/FORS values cannot bypass per-target `ADRS` tweaking.

### [P-131] Jaques, Naehrig, Roetteler, & Virdia (EUROCRYPT 2020) — *Implementing Grover Oracles for Quantum Key Search on AES and LowMC*
- **Citation:** Samuel Jaques, Michael Naehrig, Martin Roetteler, and Fernando Virdia. *"Implementing Grover Oracles for Quantum Key Search on AES and LowMC."* In *EUROCRYPT 2020*, Springer LNCS vol. 12106, pp. 280–310, 2020. DOI: `10.1007/978-3-030-45724-2_10` | IACR ePrint: `2019/1146`
- **Core Result:** Establishes the Q#-verified inner-parallelization `MAXDEPTH` gate formula $G_{\text{total}} = \frac{\pi^2}{16} \frac{2^k G_{\text{oracle}} D_{\text{oracle}}}{\text{MAXDEPTH}}$ calibrating NIST PQC Categories 1, 3, and 5 (`AES-128` $\approx 2^{157}/\text{MAXDEPTH}$ to $2^{170}/\text{MAXDEPTH}$).
- **SHRINCS Relevance & Prior Check:** Exact NIST Category 1 yardstick for evaluating SHRINCS's 128-bit truncated SHA-256 tweaks (`SHRINCS.md` L23, L265–270).

### [P-132] Lee, Lee, Lee, & Choi (ICISC 2021 / *IET Inf. Secur.* 2023) — *T-Depth Reduction Method for Efficient SHA-256 Quantum Circuit Construction*
- **Citation:** Jongheon Lee, Sokjoon Lee, You-Seok Lee, and Dooho Choi. *"T-depth Reduction Method for Efficient SHA-256 Quantum Circuit Construction."* In *ICISC 2021*, Springer LNCS vol. 13218, pp. 354–371, 2022; extended in *IET Information Security*, 17(1):82–96, 2023. DOI: `10.1049/ise2.12074`
- **Core Result:** Restructures SHA-256's 64-round critical path to 3 quantum adders per round, slashing SHA-256 width to **768 logical qubits** (down from 2,402 in `[P-127]`) and Toffoli-depth by **>85% to 4,418** ($\approx 2^{12.1}$).
- **SHRINCS Relevance & Prior Check:** Reduces `MAXDEPTH`-penalized 128-bit SHA-256 preimage gate cost by ~3 bits (to $\approx 2^{161}/\text{MAXDEPTH}$), reinforcing why closing SHRINCS's 6-bit QROM reduction gap (`2^{58.0}` vs `2^{64}` in `FND-000014`) is important for clean Category 1 gate margin.

### [P-133] National Institute of Standards and Technology (Dec 2016) — *NIST PQC Call for Proposals & Security Categories 1–5 (`MAXDEPTH`)*
- **Citation:** National Institute of Standards and Technology. *"Submission Requirements and Evaluation Criteria for the Post-Quantum Cryptography Standardization Process."* NIST Official Call, Dec 2016. URL: `https://csrc.nist.gov/projects/post-quantum-cryptography`
- **Core Result:** Defines PQC Security Categories 1–5 via concrete classical/quantum gate counts parameterized by `MAXDEPTH` $\in [2^{40}, 2^{96}]$ (`Category 1` = AES-128 key search; `Category 2` = SHA-256 collision search).
- **SHRINCS Relevance & Prior Check:** Normative definition behind `SHRINCS.md` L23's "NIST Security Category 1" claim.

### [P-134] Ambainis (FOCS 2004 / *SIAM J. Comput.* 2007) — *Quantum Walk Algorithm for Element Distinctness*
- **Citation:** Andris Ambainis. *"Quantum Walk Algorithm for Element Distinctness."* *SIAM Journal on Computing*, 37(1):210–239, 2007 (preliminary *IEEE FOCS 2004*). DOI: `10.1137/S0097539705447311` | arXiv: `quant-ph/0311001`
- **Core Result:** Achieves $O(N^{2/3})$ quantum query complexity for element distinctness / collision search on Johnson graphs.
- **SHRINCS Relevance & Prior Check:** Foundation of quantum-walk collision trade-offs benchmarked against `chop-MD` SHA-256 in `[P-126]` and `[P-130]`.

### [P-135] Grassl, Langenberg, Roetteler, & Steinwandt (PQCrypto 2016) — *Applying Grover's Algorithm to AES: Quantum Resource Estimates*
- **Citation:** Markus Grassl, Brandon Langenberg, Martin Roetteler, and Rainer Steinwandt. *"Applying Grover's Algorithm to AES: Quantum Resource Estimates."* In *PQCrypto 2016*, Springer LNCS vol. 9606, pp. 29–43, 2016. DOI: `10.1007/978-3-319-29360-8_3` | arXiv: `1512.04965`
- **Core Result:** Establishes the original reversible AES-128 Clifford+$T$ circuit estimates underpinning NIST's $2^{170}/\text{MAXDEPTH}$ Category 1 gate formula (`[P-133]`).
- **SHRINCS Relevance & Prior Check:** Baseline comparator for 128-bit SHA-256 reversible circuit depth (`[P-127]`, `[P-132]`).

### [P-136] Pornin & Stern (ACNS 2005) — *Digital Signatures Do Not Guarantee Exclusive Ownership*
- **Citation:** Thomas Pornin and Julien P. Stern. *"Digital Signatures Do Not Guarantee Exclusive Ownership."* In *ACNS 2005*, Springer LNCS vol. 3531, pp. 138–150, 2005. DOI: `10.1007/11496137_10`
- **Core Result:** Formulates **Conservative/Destructive Exclusive Ownership (`CEO`/`DEO`)** (preventing rogue key $pk' \neq pk$ claims over an honest signature $\sigma$) and proposes the Pornin–Stern public-key hashing transform $H(pk \parallel M)$.
- **SHRINCS Relevance & Prior Check:** Explains why SHRINCS's 48-byte composite key `pk_seed || sl_root || sf_root` **must** cross-bind `sl_root` on the stateful path and `sf_root` on the stateless path (`GRV-000268`, `GRV-000334`)—without which swapping the unused sibling root would break `CEO` in $O(1)$!

### [P-137] Cremers, Düzlü, Fiedler, Fischlin, & Janson (IEEE S&P 2021) — *BUFFing Signature Schemes Beyond Unforgeability and the Case of Post-Quantum Signatures*
- **Citation:** Cas Cremers, Samed Düzlü, Rune Fiedler, Marc Fischlin, and Christian Janson. *"BUFFing signature schemes beyond unforgeability and the case of post-quantum signatures."* In *2021 IEEE Symposium on Security and Privacy (SP)*, pp. 1696–1714, IEEE, May 2021. DOI: `10.1109/SP40001.2021.00093` | IACR ePrint: `2020/1525`
- **Core Result:** Formalizes **`S-CEO`**, **`S-DEO`**, **`MBS` (Message-Bound Signatures)**, and **`NR` (Non-Resignability)**, defines the generic `BUFF` transform, and proves Category 1 `SPHINCS+` satisfies `S-CEO`/`S-DEO` at $\sim 2^{128}$ while failing `MBS` at the message-index birthday bound unless a $2\lambda$-bit digest is bound into $\sigma$.
- **SHRINCS Relevance & Prior Check:** Directly governs two accepted `shrincs.review` Medium findings: `FND-000020` (malicious-key stateful `MBS` breaks in **$2^{67.35}$ classical / $2^{43.7}$ QRAM / $2^{54.8}$ CNS quantum** `H_grind` calls) and `FND-002215` (**even under an honestly generated key**, stateless `MBS` breaks in **$2^{64.3}$ layer-3 root evals / $2^{75.8}$ compressions** classically and **$2^{51.2}$ evals / $2^{61.7}$ compressions** quantum CNS because `hypertree_verify` does not bind layers `0..3` to `sk_seed`!).

### [P-138] Don, Fehr, Huang, & Struck (CRYPTO 2024) & Don, Fehr, Huang, Liao, & Struck (TCC 2024) — *QROM Non-Resignability (`NR`) & Hide-and-Seek for BUFF*
- **Citation:** (1) Jelle Don, Serge Fehr, Yu-Hsuan Huang, and Patrick Struck, *"On the (In)Security of the BUFF Transform,"* in *CRYPTO 2024*, LNCS vol. 14920, pp. 246–275, 2024 (DOI: `10.1007/978-3-031-77861-2_9`, ePrint `2023/1634`); (2) Jelle Don, Serge Fehr, Yu-Hsuan Huang, Jyun-Jie Liao, and Patrick Struck, *"Hide-and-Seek and the Non-Resignability of the BUFF Transform,"* in *TCC 2024*, LNCS vol. 15366, pp. 347–370, 2024 (DOI: `10.1007/978-3-031-78020-2_12`, ePrint `2024/793`).
- **Core Result:** Exposes auxiliary-leakage failures of unsalted `BUFF` `NR` proofs and establishes positive ROM/QROM `NR` security via salted hashing and the **Hide-and-Seek** QROM game.
- **SHRINCS Relevance & Prior Check:** Validates SHRINCS's positive `NR` holds (`GRV-001413`, `GRV-003326`): unlike explicit unsalted `BUFF`, SHRINCS omits `H_msg` from $\sigma$ and salts both `H_msg_sf` and `H_msg_sl` with 128-bit secret-derived `R` while hiding signed digits behind `SM-UD`.

### [P-139] Düzlü & Struck (ISC 2024) — *The Role of Message-Bound Signatures for BUFF and Weak Keys*
- **Citation:** Samed Düzlü and Patrick Struck. *"The Role of Message-Bound Signatures for the Beyond UnForgeability Features and Weak Keys."* In *ISC 2024*, Springer LNCS vol. 15259, pp. 62–82, 2024. DOI: `10.1007/978-3-031-75764-8_4` | IACR ePrint: `2024/1669`
- **Core Result:** Proves `MBS` formally rules out weak/ambiguous public keys and characterizes exactly when lightweight Pornin–Stern public-key prefixing (`H(pk, M)` without +32B signature bloat) suffices.
- **SHRINCS Relevance & Prior Check:** Confirms SHRINCS's 0-byte-overhead root prefixing gives full third-party `S-CEO`/`S-DEO` while leaving malicious-signer weak-key ambiguity strictly bounded by `FND-000020` / `FND-002215` (fixable at `+32 B/sig` via `GRV-022257` or on-chain via `0x03`/`0x07` Schnorr hybrids).

### [P-140] Struck & Weishäupl (PKC 2026) — *A Framework for Advanced Signature Notions*
- **Citation:** Patrick Struck and Maximiliane Weishäupl. *"A Framework for Advanced Signature Notions."* In *PKC 2026*, Springer LNCS vol. 16552, pp. 156–188, 2026. DOI: `10.1007/978-3-032-26734-4_6` | IACR ePrint: `2025/960`
- **Core Result:** Unifies `S-CEO`, `S-DEO`, `MBS`, `NR`, key-binding, and signature-binding into a commitment-style binding lattice with exact separations.
- **SHRINCS Relevance & Prior Check:** Classifies which Bitcoin protocols can safely use bare `0x01` SHRINCS (honest-key UTXO spending = EU-CMA; `CHECKSIGMUX` key isolation = `S-CEO`) versus off-chain DLC/fraud-proof commitments (where `MBS` requires external 256-bit message commitments or `0x03`/`0x07` hybrids).

### [P-141] Appel (*ACM TOPLAS* 2015) — *Verification of a Cryptographic Primitive: SHA-256*
- **Citation:** Andrew W. Appel. *"Verification of a Cryptographic Primitive: SHA-256."* *ACM Transactions on Programming Languages and Systems (TOPLAS)*, 37(2):7, pp. 7:1–7:31, 2015. DOI: `10.1145/2701415`
- **Core Result:** Machine-checks functional correctness and absence of C undefined behavior for OpenSSL's `SHA-256` against FIPS 180-4 in Coq/Rocq using **Verified Software Toolchain (`VST`)** separation logic over **CompCert** Clight.
- **SHRINCS Relevance & Prior Check:** Gold-standard yardstick exposing gaps in `SHRINCS/libshrincs` (`[P-007]`): `libshrincs` excludes VST/CompCert from CI (`gcc -O2` build only) and relied on regex `declarations.awk` checks bypassed 15 ways (`FND-004121`, `FND-007724`).

### [P-142] Beringer, Petcher, Ye, & Appel (USENIX Security 2015) — *Verified Correctness and Security of OpenSSL HMAC*
- **Citation:** Lennart Beringer, Adam Petcher, Katherine Q. Ye, and Andrew W. Appel. *"Verified Correctness and Security of OpenSSL HMAC."* In *24th USENIX Security Symposium (USENIX Security 15)*, pp. 207–221, 2015. URL: `www.usenix.org/conference/usenixsecurity15/technical-sessions/presentation/beringer`
- **Core Result:** Links game-based Coq PRF proofs (`FCF`) $\leftrightarrow$ FIPS 198-1 functional spec $\leftrightarrow$ `VST` C verification $\leftrightarrow$ `CompCert` assembly for `HMAC-SHA-256`, showing spec-interface drift is the #1 mechanized-crypto failure point.
- **SHRINCS Relevance & Prior Check:** Directly diagnoses `libshrincs`'s 185-commit `H_grind` spec-interface drift (`0^4` vs R1 `zeros(8)`, `FND-018244`) and validates `HMAC-SHA-256` in `PRF_msg_*`.

### [P-143] Unruh (*PACMPL / POPL* 2019) — *Quantum Relational Hoare Logic (`qRHL`)*
- **Citation:** Dominique Unruh. *"Quantum Relational Hoare Logic."* *PACMPL*, 3(POPL):33, pp. 33:1–33:31, ACM, 2019. DOI: `10.1145/3290346` | arXiv: `1802.03188`
- **Core Result:** Mechanizes Hilbert-space QROM game-playing and the O2H lemma in Isabelle/HOL (`qrhl-tool`), exposing hidden ancilla-dimension and measurement-commutativity assumptions in pen-and-paper QROM proofs.
- **SHRINCS Relevance & Prior Check:** Explains `FND-004661` in `sa-lean-2` (`[P-008]`), where AI-generated Lean 4 code restricted quantum queries to single-wire dimensions rather than general arbitrary-ancilla Hilbert-space CPTP maps.

### [P-144] Barbosa, Dupressoir, Grégoire, Hülsing, Meijers, & Strub (CRYPTO 2023) — *Machine-Checked Security for XMSS as in RFC 8391 and SPHINCS+*
- **Citation:** Manuel Barbosa, François Dupressoir, Benjamin Grégoire, Andreas Hülsing, Matthias Meijers, and Pierre-Yves Strub. *"Machine-Checked Security for XMSS as in RFC 8391 and $\mathrm{SPHINCS}^{+}$."* In *CRYPTO 2023*, Part V, Springer LNCS vol. 14085, pp. 421–454, 2023. DOI: `10.1007/978-3-031-38554-4_14` | IACR ePrint: `2023/408`
- **Core Result:** Mechanizes EU-CMA security and `ADRS` tweak disjointness of RFC 8391 `XMSS` and `SPHINCS+` internal trees in **EasyCrypt**.
- **SHRINCS Relevance & Prior Check:** Blueprint for `FXMSS` game hops in `[P-004]` and highlights what `sa-lean-1` still lacks: mechanized `ADRS^c` byte-level injectivity across arbitrary variable-depth unbalanced `FXMSS` trees.

### [P-145] Barbosa, Dupressoir, Hülsing, Meijers, & Strub (ASIACRYPT 2024) — *A Tight Security Proof for SPHINCS+, Formally Verified*
- **Citation:** Manuel Barbosa, François Dupressoir, Andreas Hülsing, Matthias Meijers, and Pierre-Yves Strub. *"A Tight Security Proof for $\mathrm{SPHINCS}^{+}$, Formally Verified."* In *ASIACRYPT 2024*, Part IV, Springer LNCS vol. 15487, pp. 35–67, 2024. DOI: `10.1007/978-981-96-0894-2_2` | IACR ePrint: `2024/910`
- **Core Result:** Machine-checks `[P-066]` (`[HK22]`)'s full tight classical reduction of `SPHINCS+` in EasyCrypt.
- **SHRINCS Relevance & Prior Check:** Profound meta-lesson for `shrincs.review`: `[HK22]`'s $2^{72}$-hash virtual-hypertree runtime accounting bug (`[P-004]` §5.3) *survived* EasyCrypt verification in `[P-145]` because abstract adversary modules did not sum reduction collection calls into concrete `InSec` budgets—proving why human audit of concrete cost expressions in `sa-lean-1` is indispensable!

### [P-146] Barbosa, Dupressoir, Fernandes, Hülsing, Meijers, & Strub (TCHES 2026) — *Completing the Chain: Verified Implementations of Hash-Based Signatures and Their Security*
- **Citation:** Manuel Barbosa, François Dupressoir, Rui Fernandes, Andreas Hülsing, Matthias Meijers, and Pierre-Yves Strub. *"Completing the Chain: Verified Implementations of Hash-Based Signatures and Their Security."* *IACR TCHES*, 2026(3):958–981, 2026. DOI: `10.46586/tches.v2026.i3.958-981` | IACR ePrint: `2026/134`
- **Core Result:** Links `[P-144]`/`[P-145]`'s EasyCrypt tight EU-CMA proofs end-to-end down to memory-safe, **constant-time Jasmin assembly implementations** of `XMSS` and `SPHINCS+`/`SLH-DSA`.
- **SHRINCS Relevance & Prior Check:** Sets the 2026 end-to-end formal verification benchmark, exposing how SHRINCS's R1 formal pins (`libshrincs` leaf-only Rocq without constant-time vs. `sa-lean-1/2` abstract games with zero executable link) remain disconnected islands.

### [P-147] Tuma & Hopper (2024) — *VCVio: A Formally Verified Forking Lemma and Fiat–Shamir Transform*
- **Citation:** Devon Tuma and Nicholas J. Hopper. *"VCVio: A Formally Verified Forking Lemma and Fiat-Shamir Transform, via a Flexible and Expressive Oracle Representation."* IACR Cryptology ePrint Archive, Report `2024/1819`, Nov 2024. URL: `https://eprint.iacr.org/2024/1819`
- **Core Result:** Introduces **`VCVio`** in Lean 4, modeling probabilistic oracle computations `OracleComp spec α` via free monads interpreted into sub-probability mass functions (`SPMF`) by `simulateQ` effect handlers.
- **SHRINCS Relevance & Prior Check:** Exact Lean 4 library (`VCVio@f1e63c7`) used by `sa-lean-1` and `sa-lean-2` (`[P-008]`), explaining `SPMF` abort-scoring and stateful reservation-handler pitfalls audited in `FND-001426` and `FND-030066`.

### [P-148] Tuma, Dao, Waters, Hicks, & Hopper (2026) — *VCVio: Verified Cryptography in Lean via Oracle Effects and Handlers*
- **Citation:** Devon Tuma, Quang Dao, James Waters, Alexander Hicks, and Nicholas Hopper. *"VCVio: Verified Cryptography in Lean via Oracle Effects and Handlers."* IACR Cryptology ePrint Archive, Report `2026/899`, 2026. URL: `https://eprint.iacr.org/2026/899`
- **Core Result:** Expands `VCVio`'s algebraic-effect handlers and relational game-hopping tactics powering `leanXMSS`/`leanSPHINCS` (`[P-006]`) and AI-assisted Lean 4 cryptographic formalization.
- **SHRINCS Relevance & Prior Check:** Confirms Lean 4.36 + `VCVio` is kernel-sound (`no sorry`), placing 100% of the audit burden in `sa-lean-1/2` on `DEVIATIONS.md` game definitions and top-level theorem statements (`FND-005994`, `FND-024376`).

