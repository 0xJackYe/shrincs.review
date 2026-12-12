---
id: "IMP-famb-simplicity"
type: "implementation"
title: "shrincs-simplicity-verifier (Simplicity, family B)"
summary: "Family-B SHRINCS verification written in Simplicity (Simfony source) for Liquid, with Lamport, WOTS, UXMSS and SPHINCS-style components, stateful and stateless witness examples and an on-Liquid cost report. It ships a prebuilt simfony binary that must never be run."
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
  - pin: "PIN-R1-famB-simplicity"
    path: "."
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/tree/9d3791a2331928d6596abf922c5125ffec58aeeb/"
links:
  - type: "cites"
    target: "PIN-R1-famB-simplicity"
    note: "the pin of this implementation"
  - type: "implements"
    target: "SPC-famb-spec-overview"
license: "MIT"
---

# shrincs-simplicity-verifier (Simplicity, family B)

- **Repository:** `BlockstreamResearch/shrincs-simplicity-verifier` at `9d3791a2331928d6596abf922c5125ffec58aeeb`
  (CC0-1.0).
- **Contents:** `.simf` programs for Lamport and WOTS, `shrincs/shrincs.simf` with `unbalanced_xmss.simf`, and a
  `sphincs/` directory for the stateless path. There are example witnesses for stateful and stateless spends, and
  scripts that preprocess with `mcpp`.
- **Measurements:** `docs/shrincs_liquid_benchmarks/performance_report.md` gives sizes, witness vbytes, hash counts and
  fees on Liquid for a SHRINCS-L variant.
- **Safety note:** the repository contains a prebuilt Mach-O `simfony` binary. The review pin says never run it
  (protocol F3).
- **Reference:** links `IMP-famb-cpp` as the implementation it follows.
