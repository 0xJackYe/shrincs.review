---
id: "SPC-sa-main"
type: "spec-section"
title: "SHRINCS security analysis: specification and EU-CMA proof (Kudinov draft)"
summary: "The main author-side analysis (draft of 18 November 2026): a self-contained SHRINCS description and an EU-CMA proof (Theorem 4.1) reducing security to tweakable-hash, message-digest and PRF properties, built on the SPHINCS+ and SPHINCS+C proofs and covering every FXMSS shape."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
baseline: "R1"
pins:
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: "part-of"
    target: "PIN-R1-sa"
  - type: "cites"
    target: "CON-security-analysis-map"
license: "MIT"
---

# SHRINCS security analysis: specification and EU-CMA proof (Kudinov draft)

`SHRINCS-Security-Analysis.pdf` (Mikhail Kudinov, draft of 18 November 2026; SHA-256 `3ca0b863…`, unchanged since R0).
It is marked as a proposal for discussion: not a specification, not audited.

**Contents**

- **The scheme.** A self-contained description of WOTS-TW, WOTS+C, XMSS, FXMSS with its UXMSS and BXMSS shapes,
  FORS, the SLH-DSA composition and the addressing, mainly following the reference specification.
- **The proof.** Theorem 4.1 reduces SHRINCS's EU-CMA security to properties of the tweakable hashes, message-digest
  functions and PRFs. It builds on the SPHINCS+ proof [HK22] for the stateless path and the SPHINCS+C proof
  [HKRY23] for WOTS+C. It opens both component proofs rather than composing their bounds as black boxes. The
  adversary picks the FXMSS structure before key generation, so the bound covers every admissible shape, using a
  variant of SM-TCR with exclusive tweaks.
- **Accounting.** The reductions' own hashing goes through a collection oracle on tweaks disjoint from the challenge
  tweaks. The transfer to concrete collections is stated as Conjecture 4.1.
- **Reprogramming.** One reprogramming hop is shared by both paths and bounded more sharply: classically with exact
  bounds, and quantumly with the lemma of Liao, Ge, Xue and Zhou (`CON-adaptive-reprogramming`).
- **Sizes stated in the abstract.** UXMSS: 532 + 16q bytes for the q-th signature, q ≤ 8. BXMSS: 854 bytes at depth
  20. Stateless: 5,777 bytes.

**Model.** Keys are generated honestly. BUFF-type properties are not covered (`CON-buff-security`). Its companions
are `SPC-sa-itsr`, `SPC-sa-undetectability` and `SPC-sa-reprogramming`.
