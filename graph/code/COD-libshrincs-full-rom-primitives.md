---
id: "COD-libshrincs-full-rom-primitives"
type: "code-location"
title: "Classical-ROM standalone SM-TCR, SM-PRE, SM-UD, PRFs and TCRX bounds (rom/*)"
summary: "Standalone classical-ROM reductions for multi-target SM-TCR, SM-PRE, SM-UD, PRF key derivation and TCRX cross-target collision bounds."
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
    lines: "275-350"
    symbol: "shrincs_smtcr_rom_bound; shrincs_smpre_rom_bound; shrincs_smud_rom_bound; shrincs_prfs_rom_bound; shrincs_tcrx_rom_bound"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L275-L350"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-tweakable-hash"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Classical-ROM standalone SM-TCR, SM-PRE, SM-UD, PRFs and TCRX bounds (rom/*)

Standalone classical-ROM reductions for multi-target SM-TCR, SM-PRE, SM-UD, PRF key derivation and TCRX cross-target collision bounds. Anchored at `proof/theorem.v` (`L275-350`, blob `710bd04a`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/theorem.v` lines 275-350 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
