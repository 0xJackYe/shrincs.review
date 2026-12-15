---
id: "COD-libshrincs-c-util"
type: "code-location"
title: "Self-contained C memory and panic primitives for VST (libshrincs)"
summary: "Minimal C implementations of shrincs_memcpy, shrincs_memset and shrincs_panic in src/util.c avoiding unverified libc external specifications inside CompCert Clight."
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
    path: "src/util.c"
    blob: "f6107ddd86f0f04e1a2bebceb5ed631e1ca619de"
    lines: "1-35"
    symbol: "shrincs_memcpy; shrincs_memset; shrincs_panic"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/util.c#L1-L35"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Self-contained C memory and panic primitives for VST (libshrincs)

Provides byte-loop implementations of `shrincs_memcpy`, `shrincs_memset` and `shrincs_panic` (`src/util.c` lines 1-35 and `src/util.h`) so VST verifies every memory operation directly as Clight code without axiomatizing standard-library `memcpy` or `memset`. Note that `shrincs_memset` is not a volatile/barrier wipe for dead-store-resistant secret zeroization under optimizing compilers.

Location: `src/util.c` lines 1-35 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
