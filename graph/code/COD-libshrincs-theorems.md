---
id: "COD-libshrincs-theorems"
type: "code-location"
title: "Main composed Rocq theorems shrincs_correct_and_secure and sha256_c_correct (libshrincs)"
summary: "Top-level Rocq file proof/theorem.v composing WOTS+C functional correctness, linked VST C refinement and the eight-term SSProve KOTS security inequality alongside C SHA-256 correctness."
authors: [3104223, 6456095, 234955321]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  subagents:
    - model: "gpt-6.2-astra"
      tool: "codex"
      role: "cross-check"
  guardrail_encountered: false
created: "2026-12-10"
updated: "2026-12-15"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/theorem.v"
    blob: "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
    lines: "1-87"
    symbol: "shrincs_correct_and_secure; sha256_c_correct"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L1-L87"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "SPC-wots-c"
  - type: "cites"
    target: "SPC-libshrincs-ssprove-tutorial"
  - type: "cites"
    target: "CON-formal-verification-map"
license: "MIT"
---

# Main composed Rocq theorems shrincs_correct_and_secure and sha256_c_correct (libshrincs)

Composes the three conjuncts of `shrincs_correct_and_secure` (lines 32-75: functional round-trip `wots_c_pubkey_from_sig` over `wots_c_sign`, linked VST C unit `@VSU ... shrincs_QP`, and the eight-term SSProve `AdvOf (Scheme.wots_c_kots_game ...)` bound quantified over `node_height`, `node_index`, `tree_balanced` and `tree_depth`) and `sha256_c_correct` (lines 85-87) in `proof/theorem.v` (`PIN-R4-libshrincs`, verified blob `f74d3d145ed4472a9127cd96f5d20d1e9fabb43e`).

The blob identifies the file at that commit. It is not a check of the proofs in it. At the R0 cut, `PIN-R0-libshrincs`
listed `proof/theorem.v` without a blob, as unverified. Its correction of 2026-12-11 filled in this blob from a
verified audit of the same commit, and `PIN-R4-libshrincs` pins the same commit and blob. REV-000444 noted that an
earlier version of this node still called the file unverified.

Location: `proof/theorem.v` lines 1-87 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
