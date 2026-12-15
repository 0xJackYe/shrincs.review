---
id: "COD-libshrincs-full-rom-itsr"
type: "code-location"
title: "Classical-ROM Interleaved Target Subset Resilience and numeric bounds (rom/itsr*.v)"
summary: "Classical-ROM reductions and concrete bit-security certificates for FORS interleaved target subset resilience (shrincs_itsr_rom_bound, shrincs_itsr_rom_numeric_bound)."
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
    lines: "340-375"
    symbol: "shrincs_itsr_rom_bound; shrincs_itsr_rom_numeric_bound (proof/internal/ssprove/rom/itsr*.v)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L340-L375"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-slh-dsa"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Classical-ROM Interleaved Target Subset Resilience and numeric bounds (rom/itsr*.v)

Classical-ROM reductions and concrete bit-security certificates for FORS interleaved target subset resilience (shrincs_itsr_rom_bound, shrincs_itsr_rom_numeric_bound). Anchored at `proof/theorem.v` (`L340-375`, blob `710bd04a`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/theorem.v` lines 340-375 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
