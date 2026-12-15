---
id: "COD-libshrincs-ctgrind-tests"
type: "code-location"
title: "Valgrind ctgrind secret-independence and C WOTS+C test suites (libshrincs)"
summary: "C test harnesses test/ctgrind/ctgrind.c (Valgrind memcheck secret-taint check on sk_seed) and test/wots/wots.c (741-line functional, edge-case and KAT suite)."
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
    path: "test/ctgrind/ctgrind.c"
    blob: "7ae9abb638c85340c4b3ba51caa5119ad1abee8a"
    lines: "1-63"
    symbol: "main (VALGRIND_MAKE_MEM_UNDEFINED sk_seed); test/wots/wots.c"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/test/ctgrind/ctgrind.c#L1-L63"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "SPC-wots-c"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Valgrind ctgrind secret-independence and C WOTS+C test suites (libshrincs)

Marks the 16-byte `sk_seed` undefined under Valgrind `memcheck` (`VALGRIND_MAKE_MEM_UNDEFINED`) and runs `shrincs_wots_c_pubkey_gen` and `shrincs_wots_c_sign` at `(node_height=0, node_index=0, tree_balanced=true, tree_depth=0)` on one fixed public `msg` (`test/ctgrind/ctgrind.c` lines 1-63), paired with the 741-line C unit and KAT test file `test/wots/wots.c` (`c95f5903`).

Location: `test/ctgrind/ctgrind.c` lines 1-63 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
