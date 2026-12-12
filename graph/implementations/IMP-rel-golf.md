---
id: "IMP-rel-golf"
type: "implementation"
title: "shrincs.golf (Lean contest kit, related work)"
summary: "Layr-Labs' contest for stateless hash-based signature designs: entrants submit RV64IM keygen, sign and verify programs with Lean 4 proofs of security and resource bounds against a trusted contract, ranked by signature bytes, then program bytes. Not the BIP algorithms."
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
  - pin: "PIN-R1-rel-golf"
    path: "."
    permalink: "https://github.com/Layr-Labs/shrincs.golf/tree/248bc2094066e6566975fd8dfd486af571b9af6d/"
links:
  - type: "cites"
    target: "PIN-R1-rel-golf"
    note: "the pin of this implementation"
  - type: "cites"
    target: "CON-formal-verification-map"
license: "MIT"
---

# shrincs.golf (Lean contest kit, related work)

- **Repository:** `Layr-Labs/shrincs.golf` at `248bc2094066e6566975fd8dfd486af571b9af6d` (Apache-2.0). Pinned as
  related work only.
- **The contest:** design a stateless hash-based signature scheme, submit three RV64IM programs (keygen, sign,
  verify), and prove its security and resource bounds in Lean 4.
- **Checking:** the trusted contract lives in `ShrincsGolf/`, and `verifier/` checks submissions in an isolated
  environment. The `full` track ranks by signature bytes, then total program bytes.
- **Relevance to the review:** it measures how small a machine-checked stateless signature can get. That gives a
  reference point for the BIP's 5,777-byte stateless signature, but it does not implement `SHRINCS.md`.
- **Related:** the Camus kit (`IMP-rel-camus`) mirrors an earlier commit of this contract, and the SHRINCS+ research
  (`IMP-rel-ff`) came out of this contest.
