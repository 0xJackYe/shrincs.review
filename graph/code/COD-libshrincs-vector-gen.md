---
id: "COD-libshrincs-vector-gen"
type: "code-location"
title: "WOTS+C reference KAT vector generator and Rocq kernel harness (libshrincs)"
summary: "Developer Python script test/spec/gen_vectors.py generating wots_c.kat from shrincs-bip at 86cfca6 and Rocq VM check test/spec/harness.v running the same KATs against proof/spec.v."
authors: [3104223, 6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-10"
updated: "2026-12-14"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs"
    path: "test/spec/gen_vectors.py"
    blob: "a91f8b6f7d60aff34ea68d4fe578d287e63f5ef5"
    lines: "1-213"
    symbol: "PINNED_COMMIT; gen_vectors"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/test/spec/gen_vectors.py#L1-L213"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "SPC-wots-c"
  - type: "cites"
    target: "SPC-reference-implementation"
license: "MIT"
---

# WOTS+C reference KAT vector generator and Rocq kernel harness (libshrincs)

Generates `test/spec/vectors/wots_c.kat` (blob `b082d3a0`) from `SHRINCS/shrincs-bip` pinned at `PINNED_COMMIT = 86cfca6ddcf79da87cd9a6d0ddc388cf43176b95` (`test/spec/gen_vectors.py` lines 1-213, verified blob `a91f8b6f`), and checks every committed KAT row inside the Rocq kernel VM via `test/spec/harness.v` (`cecb8a15`) so C and `proof/spec.v` agree on the `86cfca6` vectors.

Location: `test/spec/gen_vectors.py` lines 1-213 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
