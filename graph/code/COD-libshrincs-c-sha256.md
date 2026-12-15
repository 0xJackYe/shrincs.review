---
id: "COD-libshrincs-c-sha256"
type: "code-location"
title: "Handwritten C FIPS 180-4 SHA-256 implementation (libshrincs)"
summary: "Standalone C SHA-256 compression, block parsing, message padding and 64-bit bit-length trailer in src/sha256.c and src/sha256.h, verified by VST against proof/sha256.v."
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
    path: "src/sha256.c"
    blob: "ae65cbd72f1e4e224d7cfbcc6a668f301e74d45c"
    lines: "116-398"
    symbol: "sha256_parse; sha256_compress_blocks; shrincs_sha256"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/sha256.c#L116-L398"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-why-sha256"
  - type: "cites"
    target: "CON-hash-function"
license: "MIT"
---

# Handwritten C FIPS 180-4 SHA-256 implementation (libshrincs)

Implements one-shot FIPS 180-4 SHA-256 (`shrincs_sha256` and helpers `Ch`, `Maj`, `Sigma0`, `Sigma1`, `sigma0`, `sigma1`, `load_be32`, `store_be32`, `sha256_parse`, `sha256_compress_blocks`) in `src/sha256.c` lines 116-398. Computes a fresh digest over the full input buffer rather than caching a `pk_seed` midstate across calls.

Location: `src/sha256.c` lines 116-398 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
