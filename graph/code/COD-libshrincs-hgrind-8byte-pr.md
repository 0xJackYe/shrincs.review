---
id: "COD-libshrincs-hgrind-8byte-pr"
type: "code-location"
title: "8-byte H_grind zero-padding port across C, VST and SSProve (libshrincs PR 1)"
summary: "Open upstream pull request branch hgrind-padding updating WOTS+C H_grind padding from 4 zero bytes to 8 zero bytes across src/wots.c, proof/spec.v, VST, SSProve and wots_c.kat."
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
  - pin: "PIN-R4-libshrincs-hgrind"
    path: "src/wots.c"
    blob: "8d81ad3ea14c124067a5d65f4013bf82bd4da92f"
    lines: "70-100"
    symbol: "shrincs_wots_c_h_grind (8-byte zero padding); H_grind"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/db679c5747bb63d21c9f4e6859b92b4729a0b672/src/wots.c#L70-L100"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-tweakable-hash"
  - type: "implements"
    target: "SPC-wots-c"
  - type: "cites"
    target: "PIN-R4-libshrincs-hgrind"
license: "MIT"
---

# 8-byte H_grind zero-padding port across C, VST and SSProve (libshrincs PR 1)

Updates `shrincs_wots_c_h_grind` in `src/wots.c` (lines 70-100, blob `8d81ad3e`), `H_grind` in `proof/spec.v` (`978e2269`), `grinding_message` in `proof/schemes.v` (`9b814b96`), `proof/internal/vst/wots/body_shrincs_wots_c_h_grind.v` (`3039c1a4`) and `test/spec/vectors/wots_c.kat` (`3c579fbd`) on open upstream `SHRINCS/libshrincs PR 1` (`PIN-R4-libshrincs-hgrind`) to use 8 zero bytes before the 2-byte grinding counter.

Location: `src/wots.c` lines 70-100 of `SHRINCS/libshrincs` at `db679c5747bb` (`PIN-R4-libshrincs-hgrind`; upstream `MIT`). Described in our own words; no upstream code is copied.
