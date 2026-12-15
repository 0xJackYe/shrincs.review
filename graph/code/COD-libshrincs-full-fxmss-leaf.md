---
id: "COD-libshrincs-full-fxmss-leaf"
type: "code-location"
title: "Stateful FXMSS multi-leaf WOTS+C chain PRE, TCR, compress and grind hops (fxmss/leaf/*)"
summary: "Multi-leaf WOTS+C game-hopping reductions inside stateful FXMSS covering chain preimage, chain TCR, T_sf compression and per-leaf grinding."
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
    lines: "400-1199"
    symbol: "FXMSS leaf WOTS+C reductions (proof/internal/ssprove/fxmss/leaf/*)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L400-L1199"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-wots-c"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Stateful FXMSS multi-leaf WOTS+C chain PRE, TCR, compress and grind hops (fxmss/leaf/*)

Multi-leaf WOTS+C game-hopping reductions inside stateful FXMSS covering chain preimage, chain TCR, T_sf compression and per-leaf grinding. Anchored at `proof/games.v` (`L400-1199`, blob `d2114609`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/games.v` lines 400-1199 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
