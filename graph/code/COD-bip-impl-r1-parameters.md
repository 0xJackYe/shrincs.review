---
id: "COD-bip-impl-r1-parameters"
type: "code-location"
title: "Reference parameters, derived constants and address type values at R1"
summary: "The R1 constants: chain bits 4 on both paths, hypertree 5 layers of height 9, FORS 10 trees of height 13, FXMSS height 255, balanced depth cap 64, 64 index bits; derived sizes such as 35 WOTS-TW chains, constant sum 240 and signatures of 548 to 4619 or 5777 bytes; the 12 address type values."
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
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "99-168"
    symbol: "parameters, derived constants, FXMSS_SHAPE_*, address type flags"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L99-L168"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-stateless-parameters"
  - type: "implements"
    target: "SPC-derived-constants"
  - type: "implements"
    target: "SPC-adrs"
license: "MIT"
---

# Reference parameters, derived constants and address type values at R1

- **Parameters (L100-114).** `WOTS_C_CHAIN_BITS` and `WOTS_TW_CHAIN_BITS` are 4; the hypertree has 5 layers of XMSS
  height 9; FORS has 10 trees of height 13; `FXMSS_HEIGHT` 255, `BXMSS_MAX_DEPTH` 64 and `FXMSS_INDEX_BITS` 64, with an
  assertion that the depth cap fits the index field. The signature budget of 2^40 and 128-bit security are marked
  informational.
- **Derived constants (L117-147).** Computed with formulas rather than written as numbers. Our own evaluation:
  - WOTS-TW: 32 message chains, checksum maximum 480, 3 checksum chains, 35 in all.
  - WOTS+C: 32 chains, constant sum 240.
  - Stateful signatures from 548 bytes (depth 1, one index byte) to 4,619 bytes (depth 255, eight index bytes).
  - Stateless: FORS digest 17 bytes, FORS signature 2,240 bytes, hypertree signature 3,520 bytes, so 5,777 bytes
    with the indicator byte.
- **Size guard (L150).** An assertion that the largest stateful signature is smaller than the stateless one.
- **Shape and address values (L153-168).** Shapes 0 (unbalanced) and 1 (balanced). Address types 0 to 6 on the
  stateless path and 16, 17, 18, 21 and 22 on the stateful path, so the two paths never share a type value.

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
