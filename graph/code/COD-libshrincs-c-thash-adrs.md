---
id: "COD-libshrincs-c-thash-adrs"
type: "code-location"
title: "C 22-byte ADRS packing and 64-byte padded tweakable hash (libshrincs)"
summary: "Handwritten C implementation in src/thash.c and src/thash.h serializing 22-byte SHRINCS addresses and hashing pk_seed padded to one 64-byte SHA-256 block before ADRS and message bytes."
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
    path: "src/thash.c"
    blob: "6a8ec13a6345620d144a56056629e4587ce85068"
    lines: "1-76"
    symbol: "shrincs_adrs_pack; shrincs_thash"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/thash.c#L1-L76"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-adrs"
  - type: "implements"
    target: "SPC-tweakable-hash"
  - type: "cites"
    target: "CON-adrs"
license: "MIT"
---

# C 22-byte ADRS packing and 64-byte padded tweakable hash (libshrincs)

Serializes the 22-byte compressed SHRINCS address (`1` byte height, `8` bytes big-endian index, `1` byte type, `12` bytes type-specific payload) in `shrincs_adrs_pack` and computes `SHA-256(pk_seed || zeros(48) || ADRS || M)[:16]` in `shrincs_thash` (`src/thash.c` lines 1-76, paired with `src/thash.h`).

Location: `src/thash.c` lines 1-76 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
