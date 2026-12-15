---
id: "COD-libshrincs-proof-audit"
type: "code-location"
title: "Six-gate Rocq honesty auditor and assumption-cone allowlist (libshrincs)"
summary: "Shell and Rocq audit gates in proof/audit/ enforcing git-tracked source compilation, zero Admitted gaps, public import isolation, statement pins and the ten-axiom library allowlist."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "1-188"
    symbol: "check.sh; allowed.txt; probe.v; statement.v"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L1-L188"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
  - type: "cites"
    target: "CON-formal-verification-map"
license: "MIT"
---

# Six-gate Rocq honesty auditor and assumption-cone allowlist (libshrincs)

Implements `dune build @proof/audit` across `proof/audit/check.sh` (188 lines), `allowed.txt` (31 lines), `probe.v` (12 lines) and `statement.v` (77 lines): checks tracked `.v` registration, rejects unfinished proofs or local axioms, pins the exact types of `shrincs_correct_and_secure` and `sha256_c_correct`, verifies `Print Assumptions` output against `allowed.txt` (where two distinct modules print under short prefix `Axioms.*`), and enforces that top-level definition files import no `Shrincs.internal` module.

Location: `proof/audit/check.sh` lines 1-188 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
