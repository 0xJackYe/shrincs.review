---
id: "COD-libshrincs-full-router-prf"
type: "code-location"
title: "Composite SHRINCS stateful/stateless router and shared-seed PRF isolation (shrincs/{router,prf,guard})"
summary: "Dual-path SHRINCS composite signing/verification router, state-exhaustion fallback, shared pk_seed/sk_prf domain isolation and shrincs_full_correct_and_secure."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "185-266"
    symbol: "shrincs_full_correct_and_secure (proof/internal/ssprove/shrincs/{router,prf,guard})"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L185-L266"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-shrincs-composite"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Composite SHRINCS stateful/stateless router and shared-seed PRF isolation (shrincs/{router,prf,guard})

Dual-path SHRINCS composite signing/verification router, state-exhaustion fallback, shared pk_seed/sk_prf domain isolation and shrincs_full_correct_and_secure. Anchored at `proof/theorem.v` (`L185-266`, blob `710bd04a`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/theorem.v` lines 185-266 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
