---
id: "COD-libshrincs-full-rom-grind"
type: "code-location"
title: "Classical-ROM zero-penalty WOTS+C and FXMSS grinding reductions (rom/grind*.v)"
summary: "Classical random-oracle reductions proving wots_c_grind_rom_bound and fxmss_grind_rom_bound across adaptive, deferred, shadow and numeric grinding modules."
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
    lines: "280-335"
    symbol: "wots_c_grind_rom_bound; fxmss_grind_rom_bound (proof/internal/ssprove/rom/grind*.v)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L280-L335"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-h-grind"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Classical-ROM zero-penalty WOTS+C and FXMSS grinding reductions (rom/grind*.v)

Classical random-oracle reductions proving wots_c_grind_rom_bound and fxmss_grind_rom_bound across adaptive, deferred, shadow and numeric grinding modules. Anchored at `proof/theorem.v` (`L280-335`, blob `710bd04a`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/theorem.v` lines 280-335 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
