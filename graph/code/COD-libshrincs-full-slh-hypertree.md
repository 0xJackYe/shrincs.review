---
id: "COD-libshrincs-full-slh-hypertree"
type: "code-location"
title: "Stateless SLH-DSA hypertree, WOTS+TW layers and EU-CMA bridge (slh/{hypertree,wots,bridge})"
summary: "Multi-layer XMSS hypertree authentication, stateless WOTS+TW layer signing, cross-layer ADRS separation and FORS-to-hypertree EU-CMA composition."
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
    path: "proof/spec.v"
    blob: "720ac3c13c19e078a6d648536f3113fff2d744ad"
    lines: "741-909"
    symbol: "SLH-DSA hypertree, WOTS+TW and EU-CMA composition bridges (proof/internal/ssprove/slh/{hypertree,wots,bridge})"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/spec.v#L741-L909"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-slh-dsa"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Stateless SLH-DSA hypertree, WOTS+TW layers and EU-CMA bridge (slh/{hypertree,wots,bridge})

Multi-layer XMSS hypertree authentication, stateless WOTS+TW layer signing, cross-layer ADRS separation and FORS-to-hypertree EU-CMA composition. Anchored at `proof/spec.v` (`L741-909`, blob `720ac3c1`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/spec.v` lines 741-909 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
