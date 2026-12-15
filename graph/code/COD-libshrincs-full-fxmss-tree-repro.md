---
id: "COD-libshrincs-full-fxmss-tree-repro"
type: "code-location"
title: "Stateful FXMSS Merkle tree authentication, digest binding and reprogramming (fxmss/{tree,digest,repro})"
summary: "FXMSS balanced/unbalanced Merkle tree path reconstruction, message-digest leaf-index binding and oracle reprogramming hops."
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
    lines: "250-560"
    symbol: "FXMSS tree path, digest binding and reprogramming reductions (proof/internal/ssprove/fxmss/{tree,digest,repro})"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/spec.v#L250-L560"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-fxmss-shapes"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Stateful FXMSS Merkle tree authentication, digest binding and reprogramming (fxmss/{tree,digest,repro})

FXMSS balanced/unbalanced Merkle tree path reconstruction, message-digest leaf-index binding and oracle reprogramming hops. Anchored at `proof/spec.v` (`L250-560`, blob `720ac3c1`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/spec.v` lines 250-560 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
