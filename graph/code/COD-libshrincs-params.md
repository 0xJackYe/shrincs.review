---
id: "COD-libshrincs-params"
type: "code-location"
title: "Internal WOTS+C constants and ADRS type codes (libshrincs)"
summary: "Internal C header src/params.h defining 16-byte truncation width N, 4-bit Winternitz chain parameters, target constant sum 240, 16-bit counter bounds and ADRS type codes 16, 17, 21 and 22."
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
    path: "src/params.h"
    blob: "f2aadb630116bc79405bd92a6d8a9b3f71fb57ce"
    lines: "1-30"
    symbol: "N; WOTS_C_CHAIN_BITS; WOTS_C_CHAIN_COUNT; WOTS_C_CONSTANT_SUM; SF_WOTS_C_HASH; SF_WOTS_C_PK; SF_WOTS_C_PRF; SF_WOTS_C_GRIND"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/params.h#L1-L30"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-stateful-parameters"
  - type: "implements"
    target: "SPC-derived-constants"
  - type: "cites"
    target: "SPC-adrs"
license: "MIT"
---

# Internal WOTS+C constants and ADRS type codes (libshrincs)

Centralizes the WOTS+C leaf constants shared across the handwritten C translation units: `N = 16`, `WOTS_C_CHAIN_BITS = 4`, `WOTS_C_CHAIN_COUNT = 32`, `WOTS_C_CHAIN_MAX = 15`, `WOTS_C_CONSTANT_SUM = 240`, `COUNTER_BYTES = 2`, `COUNTER_COUNT = 65536`, and stateful ADRS type identifiers `SF_WOTS_C_HASH = 16`, `SF_WOTS_C_PK = 17`, `SF_WOTS_C_PRF = 21` and `SF_WOTS_C_GRIND = 22`.

Location: `src/params.h` lines 1-30 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
