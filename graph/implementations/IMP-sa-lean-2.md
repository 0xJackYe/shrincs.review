---
id: "IMP-sa-lean-2"
type: "implementation"
title: "Lean 4 draft formalising the reprogramming note (Security-Analysis PR 2)"
summary: "A standalone Lean 4 project (26 files, VCVio and mathlib v4.36.0) formalising the reprogramming note's Fourier lemma, sharpened O2H, adaptive reprogramming theorem and read-back variants. Its README says it is fully AI-generated and checked against the LaTeX only by AI audits."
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
  - pin: "PIN-R1-sa-lean-2"
    path: "lean-reprogramming/"
    permalink: "https://github.com/SHRINCS/Security-Analysis/tree/3c915682f2332b92809ea1cadaa1004485d59e38/lean-reprogramming"
links:
  - type: "cites"
    target: "PIN-R1-sa-lean-2"
    note: "the pin of this formalisation"
  - type: "implements"
    target: "SPC-sa-reprogramming"
  - type: "cites"
    target: "CON-formal-verification-map"
license: "MIT"
---

# Lean 4 draft formalising the reprogramming note (Security-Analysis PR 2)

- **Where:** `SHRINCS/Security-Analysis`, branch `lean-reprogramming-note`, at `3c915682…`. It is the head of PR 2,
  an open draft. Licence CC-BY-4.0.
- **Stack:** Lean `v4.36.0`, mathlib `v4.36.0`, VCVio `f1e63c7`. A standalone Lake project of 26 `.lean` files. It
  copies two modules unchanged from the first formalisation (`IMP-sa-lean-1`): the multi-stage QROM reprogramming
  experiment and a real-number helper.
- **Scope:** sections 2-6 of `SPC-sa-reprogramming`, as its README lists them:
  - the Fourier representation with several reprogrammings;
  - the sharpened double-oracle O2H and its XOR corollary;
  - the tighter adaptive reprogramming theorem;
  - the variable-query and hash-based instantiation;
  - the read-back variants, and closing gaps.
- **Provenance, in its own words:** fully AI-generated (by Claude) and not reviewed by a human. Statements were
  compared with the note's LaTeX of 2026-12-08 by AI audits, not by a person and not against the PDF. Departures are in
  `DEVIATIONS.md`. CI checks for no `sorry`, `axiom` or `native_decide`.
