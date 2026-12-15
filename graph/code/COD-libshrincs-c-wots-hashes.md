---
id: "COD-libshrincs-c-wots-hashes"
type: "code-location"
title: "C WOTS+C tweakable hash wrappers T_sf, F, H_grind and PRF (libshrincs)"
summary: "Static C wrappers in src/wots.c constructing 22-byte ADRS structures and invoking shrincs_thash for chain tip compression, chain steps, 4-byte-padded counter grinding and secret-seed derivation."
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
    path: "src/wots.c"
    blob: "d0db3c28eadc26b2223f9b7ed020b97979503176"
    lines: "43-116"
    symbol: "shrincs_wots_c_t_sf; shrincs_wots_c_f; shrincs_wots_c_h_grind; shrincs_wots_c_prf"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/wots.c#L43-L116"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-tweakable-hash"
  - type: "implements"
    target: "SPC-adrs"
  - type: "cites"
    target: "CON-tweakable-hash"
license: "MIT"
---

# C WOTS+C tweakable hash wrappers T_sf, F, H_grind and PRF (libshrincs)

Implements the four WOTS+C domain-separated hash calls in `src/wots.c` lines 43-116 (`shrincs_wots_c_t_sf`, `shrincs_wots_c_f`, `shrincs_wots_c_h_grind` and `shrincs_wots_c_prf`). At `PIN-R4-libshrincs` (`main`, targeting spec commit `86cfca6`), `shrincs_wots_c_h_grind` places the first 12 bytes of the 32-byte message digest into three ADRS words and hashes the remaining 20 digest bytes followed by **4 zero bytes** and the 2-byte big-endian counter (whereas R1/R4 `SHRINCS.md` uses 8 zero bytes; compare `COD-libshrincs-hgrind-8byte-pr`).

Location: `src/wots.c` lines 43-116 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
