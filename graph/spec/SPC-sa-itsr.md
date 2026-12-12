---
id: "SPC-sa-itsr"
type: "spec-section"
title: "ITSR without reprogramming: classical bounds with exact constants"
summary: "Kudinov's draft (18 November 2026) proving interleaved target subset resilience of the SPHINCS+/SLH-DSA message hash in the classical ROM without reprogramming. For SLH-DSA-128s with 2^64 signatures and queries the randomizer term is 2^-130.9, where the reprogramming argument gives 1."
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
    path: "ITSR-Classical.pdf"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/ITSR-Classical.pdf"
links:
  - type: "part-of"
    target: "PIN-R1-sa"
  - type: "depends-on"
    target: "SPC-sa-main"
license: "MIT"
---

# ITSR without reprogramming: classical bounds with exact constants

`ITSR-Classical.pdf` (Mikhail Kudinov, Blockstream, draft of 18 November 2026; SHA-256 `8cbbcbf9…`).

- **Problem.** ITSR (`CON-itsr`) protects FORS. Every earlier proof replaces the signing oracle with one that
  reprograms the random oracle. That adds a term depending only on the numbers of signatures and queries and the size
  of the randomizer space. At 128-bit SLH-DSA parameters, that term alone makes the bound vacuous.
- **Key observation.** A randomizer that hits an earlier adversary query only pulls an already known digest into the
  revealed set. Such a pull helps only if it completes the coverage of another digest.
- **Result.** A bound with exact constants, whose leading randomizer term is a pull rate times the harm one pull can
  do. For SLH-DSA-128s with 2^64 signatures and 2^64 queries that term is 2^-130.9. The bound is then dominated by the
  search term in the form Bernstein et al. conjectured.
- **Evaluation.** Bounds at every SLH-DSA parameter set, and at a set with 2^40 signatures, which is SHRINCS's
  stateless budget.

The main analysis uses it for the classical part of its message-digest bound (`SPC-sa-main`). The Lean draft
`IMP-sa-lean-1` formalises its theorems.
