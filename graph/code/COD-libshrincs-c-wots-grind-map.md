---
id: "COD-libshrincs-c-wots-grind-map"
type: "code-location"
title: "C WOTS+C chain iteration, base_2b mapping and constant-sum grinding (libshrincs)"
summary: "Internal C routines in src/wots.c walking Winternitz hash chains, unpacking 16-byte grinding outputs into 32 four-bit nibbles, checking sum == 240 and searching 65,536 counters."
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
    lines: "117-184"
    symbol: "shrincs_wots_c_chain_iter; shrincs_wots_c_base_2b; shrincs_wots_c_map_digest; shrincs_wots_c_grind_to_constant_sum"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/wots.c#L117-L184"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-wots-chains"
  - type: "implements"
    target: "SPC-base-2b"
  - type: "implements"
    target: "SPC-wots-c"
license: "MIT"
---

# C WOTS+C chain iteration, base_2b mapping and constant-sum grinding (libshrincs)

Implements `shrincs_wots_c_chain_iter`, `shrincs_wots_c_base_2b`, `shrincs_wots_c_map_digest` and `shrincs_wots_c_grind_to_constant_sum` in `src/wots.c` lines 117-184. `grind_to_constant_sum` iterates counter candidates from `0` upward across `COUNTER_COUNT` (`65536`) and stops at the smallest counter whose 32 big-endian nibbles sum to `WOTS_C_CONSTANT_SUM` (`240`); `map_digest` checks the sum on verification without requiring counter minimality.

Location: `src/wots.c` lines 117-184 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
