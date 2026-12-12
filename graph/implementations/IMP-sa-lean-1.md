---
id: "IMP-sa-lean-1"
type: "implementation"
title: "Lean 4 formalisation of the main analysis, ITSR and undetectability (draft PR 1)"
summary: "An unmerged Lean 4 draft (227 files, on VCVio and mathlib v4.36.0) claiming every proved result of the main, ITSR and undetectability papers, except listed deviations, with no sorry or axioms, including Theorems 4.1-4.3. AI-generated per its pin; not human-reviewed."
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
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/tree/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean"
links:
  - type: "cites"
    target: "PIN-R1-sa-lean-1"
    note: "the pin of this formalisation"
  - type: "implements"
    target: "SPC-sa-main"
  - type: "implements"
    target: "SPC-sa-itsr"
  - type: "cites"
    target: "CON-formal-verification-map"
license: "MIT"
---

# Lean 4 formalisation of the main analysis, ITSR and undetectability (draft PR 1)

- **Where:** `kevaundray/SHRINCS-Security-Analysis`, branch `lean-formalization`, at `70b8733c…`. It is the head of
  upstream `SHRINCS/Security-Analysis` PR 1, which is unmerged. Licence CC-BY-4.0. The pin records it as AI-generated.
- **Stack:** Lean `v4.36.0`, mathlib `v4.36.0`, VCVio `f1e63c7` (the framework of leanVM's leanSPHINCS and leanXMSS
  proofs). 227 `.lean` files under `lean/`.
- **What its README claims:** every result proved in the three documents is formalised, except items in
  `DEVIATIONS.md`, which records each departure and why. No `sorry`, `axiom` or `native_decide`, only the three
  standard axioms. Its result table includes:
  - the ITSR theorems and corollary (`SPC-sa-itsr`);
  - the main paper's scheme correctness, Theorem 4.2 for FXMSS (with Conjecture 3.1 as a hypothesis), Theorem 4.3 for
    SLH-DSA, Theorem 4.1 for SHRINCS, and the grinding lemmas;
  - kernel-checked evaluations of the paper's concrete figures.
- **Caution:** a green build shows only that Lean accepts the statements as written. Whether they match the papers is
  what `DEVIATIONS.md` and human review must settle. See `CON-formal-verification-map`.
