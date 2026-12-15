---
id: "COD-libshrincs-full-fxmss-core"
type: "code-location"
title: "Stateful FXMSS SSProve model, paired bridges, PRF and bound aggregation (fxmss/*)"
summary: "Stateful FXMSS SSProve scheme, paired-game bridges, leaf PRF key derivation, guard predicates and shrincs_fxmss_correct_and_secure theorem driver."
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
    lines: "100-184"
    symbol: "shrincs_fxmss_correct_and_secure (proof/internal/ssprove/fxmss/{model,paired,bridge,prf,bound})"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L100-L184"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-fxmss-shapes"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Stateful FXMSS SSProve model, paired bridges, PRF and bound aggregation (fxmss/*)

Stateful FXMSS SSProve scheme, paired-game bridges, leaf PRF key derivation, guard predicates and shrincs_fxmss_correct_and_secure theorem driver. Anchored at `proof/theorem.v` (`L100-184`, blob `710bd04a`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/theorem.v` lines 100-184 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
