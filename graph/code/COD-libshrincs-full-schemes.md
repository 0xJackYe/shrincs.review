---
id: "COD-libshrincs-full-schemes"
type: "code-location"
title: "Full-SHRINCS SSProve scheme packagings and oracle interfaces (ssprove/shrincs-rom)"
summary: "Public SSProve scheme wrappers in proof/schemes.v linking proof/spec.v functional definitions to stateful FXMSS, stateless SLH-DSA and composite SHRINCS games."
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
    path: "proof/schemes.v"
    blob: "aace82b5f5212531a8e1a7fa1ea01a98eb7cc055"
    lines: "1-678"
    symbol: "FXMSS, SLH-DSA and composite SHRINCS SSProve scheme packagings"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/schemes.v#L1-L678"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-shrincs-composite"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Full-SHRINCS SSProve scheme packagings and oracle interfaces (ssprove/shrincs-rom)

Public SSProve scheme wrappers in proof/schemes.v linking proof/spec.v functional definitions to stateful FXMSS, stateless SLH-DSA and composite SHRINCS games. Anchored at `proof/schemes.v` (`L1-678`, blob `aace82b5`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/schemes.v` lines 1-678 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
