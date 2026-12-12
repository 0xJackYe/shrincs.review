---
id: "IMP-famb-c"
type: "implementation"
title: "Family B implementation in C (shrincs-c)"
summary: "An experimental C library for family-B SHRINCS by Blockstream Research: address, hash, WOTS+C, XMSS, UXMSS and PORS+FP modules with an example program and a Makefile. No license file, so nothing may be copied from it. Separate lane."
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
  - pin: "PIN-R1-famB-c"
    path: "."
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/tree/345b0a64ce8d00c16c35952375dea6d13ec48c85/"
links:
  - type: "cites"
    target: "PIN-R1-famB-c"
    note: "the pin of this implementation"
  - type: "implements"
    target: "SPC-famb-spec-overview"
license: "MIT"
---

# Family B implementation in C (shrincs-c)

- **Repository:** `BlockstreamResearch/shrincs-c` at `345b0a64ce8d00c16c35952375dea6d13ec48c85`. Last commit
  2026-05-19.
- **Contents:** headers and sources for `address`, `hash`, `wots_c`, `xmss`, `uxmss`, `pors_fp` and `shrincs`, plus
  `example_main.c` and a Makefile. The README describes it only as an experimental SHRINCS library in C.
- **Family B** (`CON-shrincs-family-b`): it does not interoperate with the BIP.
- **License:** none recorded, so this repository quotes and copies nothing from it.
- **Use:** the Ledger app (`IMP-famb-ledger`) carries a C SHRINCS implementation of the same module layout.
