---
id: "CON-lit-d06-qrom-o2h-reprogramming"
type: "concept"
title: "Literature Domain VI: QROM foundations, O2H, compressed oracles, and adaptive reprogramming ([P-099]-[P-120])"
summary: "Annotated cryptographic bibliography ([P-099]-[P-120]) covering QROM foundations, one-way-to-hiding (O2H, S2H, FP-O2H, DOFP-O2H), Zhandry compressed oracles, adaptive reprogramming bounds, hybrid query accounting, and MD QROM impossibility."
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
    target: "CON-qrom"
  - type: "explains"
    target: "CON-adaptive-reprogramming"
  - type: "explains"
    target: "SPC-sa-reprogramming"
  - type: "cites"
    target: "CON-cryptographic-literature-map"
  - type: "cites"
    target: "PIN-R4-sa"
  - type: "cites"
    target: "PIN-R4-sa-lean-2"
  - type: "cites"
    target: "FND-000014"
  - type: "cites"
    target: "FND-000020"
  - type: "cites"
    target: "FND-001701"
  - type: "cites"
    target: "FND-004661"
  - type: "cites"
    target: "FND-005994"
sources:
  - url: "https://eprint.iacr.org/2024/797"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2025/633"
    accessed: "2026-12-15"
  - url: "https://eprint.iacr.org/2026/128"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-25385-0_3"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-32009-5_44"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-642-55220-5_8"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.26421/QIC15.7-8-2"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-03326-2_10"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-26951-7_9"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-26951-7_10"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-26951-7_13"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-36033-7_3"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-56877-1_21"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-07082-2_17"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-030-92062-3_22"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-57725-3_4"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-031-58737-5_1"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1145/1008731.1008735"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-981-95-5125-5_9"
    accessed: "2026-12-15"
  - url: "https://doi.org/10.1007/978-3-032-26734-4_4"
    accessed: "2026-12-15"
license: "MIT"
---

# Literature Domain VI: QROM foundations, O2H, compressed oracles, and adaptive reprogramming ([P-099]-[P-120])

Part of `CON-cryptographic-literature-map` (Baseline R4 cryptographic literature and prior-checking corpus). Every `[P-NNN]` identifier cross-references the 12-Axis Prior-Checking Matrix in `CON-cryptographic-literature-map`.


### [P-099] Boneh, Dagdelen, Fischlin, Lehmann, Schaffner, & Zhandry (ASIACRYPT 2011) — *Random Oracles in a Quantum World*
- **Citation:** Dan Boneh, Özgür Dagdelen, Marc Fischlin, Anja Lehmann, Christian Schaffner, and Mark Zhandry. *"Random Oracles in a Quantum World."* In *ASIACRYPT 2011*, Springer LNCS vol. 7073, pp. 41–69, 2011. DOI: `10.1007/978-3-642-25385-0_3` | IACR ePrint: `2010/428`
- **Core Result:** Introduces the **Quantum Random Oracle Model (QROM)** ($|x, y\rangle \mapsto |x, y \oplus H(x)\rangle$), proving classical lazy transcript recording, naive reprogramming, and rewinding fail in superposition.
- **SHRINCS Relevance & Prior Check:** Explains why `sa-lean-1`'s classical-only Lean 4 proof (`FND-005994`) and `[P-061]`'s classical reprogramming-free `ITSR` proof do *not* establish post-quantum QROM security!

### [P-100] Zhandry (CRYPTO 2012) — *Secure Identity-Based Encryption in the Quantum Random Oracle Model*
- **Citation:** Mark Zhandry. *"Secure Identity-Based Encryption in the Quantum Random Oracle Model."* In *CRYPTO 2012*, Springer LNCS vol. 7417, pp. 758–775, 2012. DOI: `10.1007/978-3-642-32009-5_44` | IACR ePrint: `2012/076`
- **Core Result:** Introduces **semi-constant oracle distributions ($\mathbf{SC}_\lambda$)** and bounds $q$-query quantum acceptance probabilities as degree-$\le 2q$ polynomials in $\lambda$.
- **SHRINCS Relevance & Prior Check:** Direct mathematical engine behind Kudinov's `Undetectability.pdf` (`[P-062]`) quadratic $4q^2/|\mathcal{M}|$ `SM-UD` proof.

### [P-101] Zhandry (FOCS 2012 / *JACM* 2021) — *How to Construct Quantum Random Functions*
- **Citation:** Mark Zhandry. *"How to Construct Quantum Random Functions."* In *IEEE FOCS 2012*, pp. 679–687, 2012 (*JACM* 68(5):33, 2021, DOI `10.1145/3450745`). IACR ePrint: `2012/182`
- **Core Result:** Proves $2q$-wise independent functions exactly simulate $q$-query QROs and separates classical-query post-quantum PRFs (`cPRF`) from superposition-queried QPRFs.
- **SHRINCS Relevance & Prior Check:** Confirms SHRINCS's `PRF` (`sk_seed`) and `PRF_msg_*` (`sk_prf`) require only **classical-query** post-quantum PRF security (`cPRF`), because honest signing devices execute classically.

### [P-102] Unruh (EUROCRYPT 2014 / *JACM* 2015) — *Revocable Quantum Timed-Release Encryption (Original O2H Lemma)*
- **Citation:** Dominique Unruh. *"Revocable Quantum Timed-Release Encryption."* In *EUROCRYPT 2014*, Springer LNCS vol. 8441, pp. 129–146, 2014 (*JACM* 62(6):49, 2015). DOI: `10.1007/978-3-642-55220-5_8` | IACR ePrint: `2013/606`
- **Core Result:** Proves the **One-Way to Hiding (O2H) Lemma**: $|\Pr[\mathcal{A}^G=1] - \Pr[\mathcal{A}^H=1]| \le 2q\sqrt{\Pr[\mathcal{B}^G \in S]}$.
- **SHRINCS Relevance & Prior Check:** Explains the linear $2q/\sqrt{|\mathcal{P}|} = 2q/2^{64}$ `ZeroDist` term in `[P-004]` Lemma C.8 (`54ξ / 2^64` total slope across SHRINCS's `SM-TCR` / `S-TCR` hops) that restricts SHRINCS's QROM query crossing to 58.0 bits!

### [P-103] Zhandry (*QIC* 2015) — *A Note on the Quantum Collision and Set Equality Problems*
- **Citation:** Mark Zhandry. *"A Note on the Quantum Collision and Set Equality Problems."* *Quantum Information and Computation*, 15(7–8):557–567, 2015. DOI: `10.26421/QIC15.7-8-2` | IACR ePrint: `2013/688`
- **Core Result:** Proves any $q$-query quantum collision finder on a random function $H: \mathcal{X} \to \{0,1\}^n$ succeeds with probability at most $O(q^3 / 2^n)$ even for $|\mathcal{X}| \gg 2^n$.
- **SHRINCS Relevance & Prior Check:** Confirms honest-key SHRINCS EU-CMA avoids the $2^{128/3} = 2^{42.7}$ quantum collision bound (relying only on $\Theta(q^2/2^{128})$ `SM-TCR`/`SM-PRE`/`SM-UD`), whereas malicious-signer `BUFF` `MBS` (`FND-000020`) hits $\Theta(2^{43.7}–2^{44.7})$ in the unbounded-QRAM query model.

### [P-104] Hosoyamada & Yasuda (ASIACRYPT 2018) — *Building Quantum-One-Way Functions from Block Ciphers: Davies–Meyer and Merkle–Damgård*
- **Citation:** Akinori Hosoyamada and Kan Yasuda. *"Building Quantum-One-Way Functions from Block Ciphers: Davies-Meyer and Merkle-Damgård Constructions."* In *ASIACRYPT 2018*, Springer LNCS vol. 11274, pp. 275–304, 2018. DOI: `10.1007/978-3-030-03326-2_10` | IACR ePrint: `2018/354`
- **Core Result:** Analyzes SHA-2-style Davies–Meyer compression ($E_M(H) \oplus H$ over SHACAL-2) in the Quantum Ideal Cipher Model, bounding fixed-point invertibility attacks ($E_M(H) = 0$).
- **SHRINCS Relevance & Prior Check:** Validates that fixing `ADRS` in the leading 22 bytes of Block 2 + fixed input length + 128-bit truncation prevents SHACAL-2 Davies–Meyer fixed points from yielding valid `ADRS`-prefixed second preimages from the public `BlockPad(pk_seed)` midstate.

### [P-105] Zhandry (CRYPTO 2019) — *How to Record Quantum Queries, and Applications to Quantum Indifferentiability (Compressed Oracles)*
- **Citation:** Mark Zhandry. *"How to Record Quantum Queries, and Applications to Quantum Indifferentiability."* In *CRYPTO 2019*, Springer LNCS vol. 11693, pp. 239–268, 2019. DOI: `10.1007/978-3-030-26951-7_9` | IACR ePrint: `2018/276`
- **Core Result:** Invents the **Compressed Oracle Technique** (Fourier-basis sparse database recording of quantum superposition queries) and proves quantum indifferentiability of prefix-free / truncated (`chop-MD`) Merkle–Damgård up to $O(\ell^2 q^3 / 2^{n_{\text{state}}})$.
- **SHRINCS Relevance & Prior Check:** Cornerstone QROM validation of SHRINCS's 128-bit truncated SHA-256 tweakable hashes ($n_{\text{state}} = 256 \implies O(\ell^2 q^3 / 2^{256}) \ll 1$ up to $q \approx 2^{84}$), and foundation for `[P-114]`/`[P-117]` to eliminate SHRINCS's QROM `ITSR` reprogramming floor.

### [P-106] Ambainis, Hamburg, & Unruh (CRYPTO 2019) — *Quantum Security Proofs Using Semi-Classical Oracles*
- **Citation:** Andris Ambainis, Mike Hamburg, and Dominique Unruh. *"Quantum Security Proofs Using Semi-Classical Oracles."* In *CRYPTO 2019*, Springer LNCS vol. 11693, pp. 269–295, 2019. DOI: `10.1007/978-3-030-26951-7_10` | IACR ePrint: `2018/904`
- **Core Result:** Proves **Semi-Classical O2H** ($|\Pr[\mathcal{A}^G=1] - \Pr[\mathcal{A}^H=1]| \le 2\sqrt{P_{\text{find}}}$), cutting single-hop high-entropy reprogramming query loss from $2q/2^{n/2}$ to $2\sqrt{q/2^n}$.
- **SHRINCS Relevance & Prior Check:** Underpins `[P-112]` and `[P-118]`/`[P-119]`.

### [P-107] Don, Fehr, Majenz, & Schaffner (CRYPTO 2019) — *Security of the Fiat–Shamir Transformation in the QROM*
- **Citation:** Jelle Don, Serge Fehr, Christian Majenz, and Christian Schaffner. *"Security of the Fiat-Shamir Transformation in the Quantum Random-Oracle Model."* In *CRYPTO 2019*, Springer LNCS vol. 11693, pp. 356–383, 2019. DOI: `10.1007/978-3-030-26951-7_13` | IACR ePrint: `2019/190`
- **Core Result:** Proves the **Measure-and-Reprogram** lemma with multiplicative $1/(2q+1)^2$ loss when reprogramming adversary-chosen inputs.
- **SHRINCS Relevance & Prior Check:** Explains why SHRINCS prepends a secret-PRF 128-bit randomizer `R` in `H_msg_sl` and `H_msg_sf` (avoiding multiplicative $O(q^2)$ loss via additive high-entropy reprogramming) and does *not* reprogram `H_grind` per signature.

### [P-108] Bindel, Hamburg, Hövelmanns, Hülsing, & Persichetti (TCC 2019) — *Tighter Proofs of CCA Security in the QROM*
- **Citation:** Nina Bindel, Mike Hamburg, Kathrin Hövelmanns, Andreas Hülsing, and Edoardo Persichetti. *"Tighter Proofs of CCA Security in the Quantum Random Oracle Model."* In *TCC 2019*, Springer LNCS vol. 11892, pp. 61–90, 2019. DOI: `10.1007/978-3-030-36033-7_3` | IACR ePrint: `2019/590`
- **Core Result:** Tightens **Double-Oracle O2H** and square-root difference bounds $|\sqrt{\Pr[\mathcal{A}^G=1]} - \sqrt{\Pr[\mathcal{A}^H=1]}|$.
- **SHRINCS Relevance & Prior Check:** Direct parent of `[P-118]` (`DOFP-O2H`) and `[P-119]` (`Reprogramming-Techniques.pdf`), where `e = 1/2` eliminates square roots in search games (`Corollary C.1` of `[P-004]`).

### [P-109] Czajkowski, Majenz, Schaffner, & Zur (2019) — *Quantum Lazy Sampling and Game-Playing Proofs for Quantum Indifferentiability*
- **Citation:** Jan Czajkowski, Christian Majenz, Christian Schaffner, and Sebastian Zur. *"Quantum Lazy Sampling and Game-Playing Proofs for Quantum Indifferentiability."* IACR Cryptology ePrint Archive, Report `2019/428`, 2019 (revised 2021). arXiv: `1904.11477`
- **Core Result:** Extends compressed oracles to non-uniform distributions and establishes a Quantum Fundamental Lemma of Game-Playing over Fourier database predicates.
- **SHRINCS Relevance & Prior Check:** Essential machinery for sound QROM formalization of non-uniform constant-sum `H_grind` conditioning in Lean 4 (`[P-008]`).

### [P-110] Don, Fehr, & Majenz (CRYPTO 2020) — *The Measure-and-Reprogram Technique 2.0*
- **Citation:** Jelle Don, Serge Fehr, and Christian Majenz. *"The Measure-and-Reprogram Technique 2.0: Multi-Round Fiat-Shamir and More."* In *CRYPTO 2020*, Springer LNCS vol. 12172, pp. 602–631, 2020. DOI: `10.1007/978-3-030-56877-1_21` | IACR ePrint: `2020/282`
- **Core Result:** Proves optimality of $O(q^{2r})$ multiplicative QROM loss when reprogramming $r$ low-entropy adversary-chosen points.
- **SHRINCS Relevance & Prior Check:** Proves by counterexample why low-entropy/leaked `R` randomizers (`sk_prf` compromise without fresh `opt_rand`) destroy QROM simulation tightness.

### [P-111] Alagic, Bai, Katz, & Majenz (EUROCRYPT 2022) — *Post-Quantum Security of the Even–Mansour Cipher*
- **Citation:** Gorjan Alagic, Chen Bai, Jonathan Katz, and Christian Majenz. *"Post-Quantum Security of the Even-Mansour Cipher."* In *EUROCRYPT 2022*, Part III, Springer LNCS vol. 13277, pp. 458–487, 2022. DOI: `10.1007/978-3-031-07082-2_17` | IACR ePrint: `2021/1571`
- **Core Result:** Proves $\sqrt{R}$-scaling quantum permutation/oracle resampling bounds against hybrid classical-quantum distinguishers.
- **SHRINCS Relevance & Prior Check:** Precursor to Jaeger (`[P-115]`) and Liao et al. (`[P-118]`) for sublinear $\sqrt{R}$ multi-point QROM reprogramming.

### [P-112] Grilo, Hövelmanns, Hülsing, & Majenz (ASIACRYPT 2021) — *Tight Adaptive Reprogramming in the QROM (`GHHM21`)*
- **Citation:** Alex B. Grilo, Kathrin Hövelmanns, Andreas Hülsing, and Christian Majenz. *"Tight Adaptive Reprogramming in the QROM."* In *ASIACRYPT 2021*, Springer LNCS vol. 13090, pp. 637–667, 2021. DOI: `10.1007/978-3-030-92062-3_22` | IACR ePrint: `2020/1296` / `2021/545`
- **Core Result:** Proves adaptive QROM reprogramming bound $\frac{3R}{2}\sqrt{q / |X_1|}$ across $R$ classical signing queries interleaved with $q$ quantum RO queries.
- **SHRINCS Relevance & Prior Check:** Cited in `[P-004]` Remark 6.1: because $R$ sits *outside* the square root, at SHRINCS's stateless budget $R = 2^{40}$, `GHHM21` already equals $2^{-3.4}$ at $q=0$ and goes vacuous at $q = 2^{46.8}$—forcing SHRINCS to upgrade to `[P-118]`!

### [P-113] Pan & Zeng (PKC 2024) — *Selective Opening Security in the QROM, Revisited*
- **Citation:** Jiaxin Pan and Runzhi Zeng. *"Selective Opening Security in the Quantum Random Oracle Model, Revisited."* In *PKC 2024*, Springer LNCS vol. 14603, pp. 92–122, 2024. DOI: `10.1007/978-3-031-57725-3_4` | IACR ePrint: `2023/1682`
- **Core Result:** Multi-point adaptive QROM reprogramming framework unified and sharpened by Jaeger (`[P-115]`).
- **SHRINCS Relevance & Prior Check:** Intermediate link in the 2021–2026 adaptive QROM reprogramming lineage audited in `[P-119]`.

### [P-114] Hamoudi, Liu, & Sinha (EUROCRYPT 2024) — *The NISQ Complexity of Collision Finding (Hybrid Compressed Oracles)*
- **Citation:** Yassine Hamoudi, Qipeng Liu, and Makrand Sinha. *"The NISQ Complexity of Collision Finding."* In *EUROCRYPT 2024*, Springer LNCS vol. 14651, pp. 3–32, 2024. DOI: `10.1007/978-3-031-58737-5_1` | arXiv: `2211.12954`
- **Core Result:** Consistently records interleaved **classical** (standard-basis) and **quantum** (Fourier-basis) queries inside a unified **Hybrid Compressed Oracle**.
- **SHRINCS Relevance & Prior Check:** Foundational engine enabling Hülsing–Kudinov–Majenz (`[P-117]`) to analyze hybrid classical-signing + quantum-hashing HBS games without reprogramming!

### [P-115] Jaeger (ASIACRYPT 2025) — *Nonadaptive One-Way to Hiding Implies Adaptive Quantum Reprogramming (`FP-O2H`)*
- **Citation:** Joseph Jaeger. *"Nonadaptive One-Way to Hiding Implies Adaptive Quantum Reprogramming."* In *ASIACRYPT 2025*, Springer LNCS, 2025. IACR ePrint: `2024/797` (`https://eprint.iacr.org/2024/797`)
- **Core Result:** Reduces $R$ adaptive reprogrammings via **Fixed-Permutation O2H (`FP-O2H`)** to a single non-adaptive O2H extraction, moving $R$ *inside* the square root: $O(\sqrt{(Rq + R^2) p_{\max}})$!
- **SHRINCS Relevance & Prior Check:** Rescues high-budget ($R = 2^{40}$) QROM reprogramming in SHRINCS from linear-$R$ collapse.

### [P-116] Aaronson & Shi (*JACM* 2004) — *Quantum Lower Bounds for the Collision and the Element Distinctness Problems*
- **Citation:** Scott Aaronson and Yaoyun Shi. *"Quantum lower bounds for the collision and the element distinctness problems."* *Journal of the ACM*, 51(4):595–605, July 2004. DOI: `10.1145/1008731.1008735`
- **Core Result:** Proves the landmark $\Omega(N^{1/3})$ quantum query lower bound for $2$-to-$1$ / $r$-to-$1$ collision finding via the polynomial method.
- **SHRINCS Relevance & Prior Check:** Establishes the unconditional query-complexity floor underlying Zhandry (`[P-103]`) and BHT (`[P-123]`).

### [P-117] Hülsing, Kudinov, & Majenz (ASIACRYPT 2025) — *Hybrid-Query Bounds with Partial Input Control – Application to Tight `M-eTCR`*
- **Citation:** Andreas Hülsing, Mikhail Kudinov, and Christian Majenz. *"Hybrid-Query Bounds with Partial Input Control – Framework and Application to Tight M-eTCR."* In *ASIACRYPT 2025*, Springer LNCS, 2025. DOI: `10.1007/978-981-95-5125-5_9` | IACR ePrint: `2025/633` (`https://eprint.iacr.org/2025/633`)
- **Core Result:** Co-authored by Mikhail Kudinov! Extends `[P-114]`'s hybrid compressed oracle to **partially randomized classical challenge queries** $(R_j, M_j)$ (`R_j` signer-sampled, `M_j` adversary-chosen) **without reprogramming the QRO**, proving tight QROM `M-eTCR` bounds with zero $R^2/2^n$ reprogramming self-collision floor!
- **SHRINCS Relevance & Prior Check:** **Primary theoretical remedy for `FND-000014`!** Extending `[P-117]`'s partial-input-control hybrid compressed oracle from 2-way `M-eTCR` to $k$-subset FORS `ITSR` (or complementing `FND-001701`'s unique per-signature index encoding) eliminates SHRINCS's work-free $2^{-43.9}$ QROM zero-query floor!

### [P-118] Liao, Ge, Xue, & Zhou (PKC 2026) — *Non-Adaptive O2H Not Only Implies Adaptive Quantum Reprogramming, But Also Does Better (`DOFP-O2H`)*
- **Citation:** Heming Liao, Jiangxia Ge, Rui Xue, and Xiaogang Zhou. *"Non-Adaptive One-Way to Hiding Not Only Implies Adaptive Quantum Reprogramming, But Also Does Better."* In *PKC 2026*, Part II, Springer LNCS vol. 16552, pp. 96–124, 2026. DOI: `10.1007/978-3-032-26734-4_4` | IACR ePrint: `2025/1998`
- **Core Result:** Combines `[P-115]` (`FP-O2H`) with `[P-108]` (Double-Oracle O2H) to bound adaptive QROM reprogramming by $C \sqrt{(\sum_{j=1}^R \hat{q}_j)/|X_1|} \le C\sqrt{(Rq + \frac{1}{2}R(R-1))/|X_1|}$.
- **SHRINCS Relevance & Prior Check:** Direct QROM workhorse cited as `[LGX25, LGXZ26]` in `[P-004]` (`ITSR` Thm F.3, `SM-rTCR` Thm G.1, `DI-Repro` Claim 4.14), lifting SHRINCS's proven QROM crossing from $2^{46.8}$ to $2^{58.0}$—while `[P-004]` Remark C.3 caught a $\sqrt{2}$ proof-vs.-statement constant discrepancy (`4` vs `2\sqrt{2}`) in `[LGX25]` Theorem 5!

### [P-119] Kudinov (Dec 2026) — *Reprogramming Techniques in the QROM (`Reprogramming-Techniques.pdf`)*
- **Citation:** Mikhail Kudinov. *"Reprogramming techniques in the QROM"* (`Reprogramming-Techniques.pdf`, Dec 8, 2026, in `SHRINCS/Security-Analysis@2553a7f`; `PIN-R4-sa`).
- **Core Result:** Proves a direct sharpened double-oracle O2H lemma for **in-place permutation / XOR quantum oracles** reducing `[P-118]`'s leading constant from $2\sqrt{2}$ (or $4$) down to **$2$**, and introduces **Read-Back Reprogramming (`Repro^ret`)** dropping $Rq + R(R-1)/2$ to **$Rq$** whenever reprogrammed inputs are guaranteed distinct (as on SHRINCS's stateful `H_msg_sf` path, which includes one-time `(leaf_height, leaf_index)`!).
- **SHRINCS Relevance & Prior Check:** Eliminates the $R(R-1)/2$ self-collision floor on the *stateful* `FXMSS` path, while leaving the *stateless* `SLH-DSA` path (where `H_msg_sl` lacks a unique counter) subject to the $2^{-43.9}$ floor (`FND-000014`) unless `[P-117]` or `FND-001701` is adopted. Also target of `sa-lean-2` (`[P-008]`, `FND-004661`).

### [P-120] Hosoyamada (CRYPTO 2026) — *The Impossibility of Post-Quantum Public Indifferentiability for Merkle–Damgård*
- **Citation:** Akinori Hosoyamada. *"The Impossibility of Post-Quantum Public Indifferentiability for Merkle-Damgård."* In *Advances in Cryptology – CRYPTO 2026*, Springer LNCS, 2026. IACR ePrint: `2026/128` (`https://eprint.iacr.org/2026/128`)
- **Core Result:** Proves using compressed oracles that **untruncated strengthened Merkle–Damgård fails post-quantum public and sequential indifferentiability** when classical honest queries precede quantum superposition compression queries, even though truncated `chop-MD` remains protected!
- **SHRINCS Relevance & Prior Check:** Critical 2026 check on SHRINCS's SHA-256 instantiation: validates 128-bit truncation (`chop-MD`) on `F`, `H`, `T_sl`, `T_sf`, `T_k`, and `H_grind`, while demanding careful scrutiny of **untruncated 32-byte `H_msg_sf`** (protected in `SHRINCS.md` only by its nested two-pass SHA-256 envelope binding `(R, pk_seed, idx)` in both passes, cf. `[P-004]` Lemma 4.3(iii) outer/inner coincidence check).

