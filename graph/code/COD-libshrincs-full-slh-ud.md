---
id: "COD-libshrincs-full-slh-ud"
type: "code-location"
title: "Stateless SLH-DSA message sampling and multi-hop undetectability reductions (slh/{sampling,ud})"
summary: "Randomized H_msg_sl index sampling and multi-hop undetectability (SM-UD) reductions for the stateless SLH-DSA branch of SHRINCS."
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
    path: "proof/games.v"
    blob: "d2114609fc00094a2eab11cf29e8e3a1cfc6be03"
    lines: "1-450"
    symbol: "SLH-DSA sampling and undetectability hops (proof/internal/ssprove/slh/{sampling,ud})"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L1-L450"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-slh-dsa"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Stateless SLH-DSA message sampling and multi-hop undetectability reductions (slh/{sampling,ud})

Randomized H_msg_sl index sampling and multi-hop undetectability (SM-UD) reductions for the stateless SLH-DSA branch of SHRINCS. Anchored at `proof/games.v` (`L1-450`, blob `d2114609`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/games.v` lines 1-450 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
