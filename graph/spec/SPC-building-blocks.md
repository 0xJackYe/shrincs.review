---
id: "SPC-building-blocks"
type: "spec-section"
title: "SHRINCS.md: Building blocks overview"
summary: "An overview before the definitions, with a plain-text diagram: addresses feed the hash functions and PRFs, which build WOTS+C, WOTS-TW and FORS; WOTS+C builds FXMSS, WOTS-TW and FORS build SLH-DSA (which contains XMSS), and FXMSS and SLH-DSA together make SHRINCS."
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
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "631-655"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L631-L655"
links:
  - type: "part-of"
    target: "SPC-shrincs-md"
  - type: "cites"
    target: "SPC-adrs"
  - type: "cites"
    target: "SPC-hash-and-prf-functions"
  - type: "cites"
    target: "SPC-shrincs-composite"
license: "MIT"
---

# SHRINCS.md: Building blocks overview

An overview before the definitions, with a plain-text diagram: addresses feed the hash functions and PRFs, which build WOTS+C, WOTS-TW and FORS; WOTS+C builds FXMSS, WOTS-TW and FORS build SLH-DSA (which contains XMSS), and FXMSS and SLH-DSA together make SHRINCS.

- Location: `SHRINCS.md` lines 631-655 at R1 (`PIN-R1-bip`, commit `4a01ad55578d`), checked against blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61` on 2026-12-12.
- Changed since R0: none; the section moved by 23 lines (R0 lines 608-632).

- The diagram also gives the order of the sections that follow: addresses (`SPC-adrs`), hash functions and PRFs
  (`SPC-hash-and-prf-functions`), WOTS, FORS, XMSS and FXMSS, SLH-DSA, then the composite (`SPC-shrincs-composite`).
- The stateful and stateless branches share only the address format and the hash and PRF layer. No one-time or
  few-time key is used on both paths.
- The reference implementation follows the same bottom-up order in `impl/shrincs.py`.

This description is our own summary and makes no judgement about correctness. Read the pinned text before relying on it.
