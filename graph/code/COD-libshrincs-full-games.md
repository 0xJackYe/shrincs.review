---
id: "COD-libshrincs-full-games"
type: "code-location"
title: "Full-SHRINCS SSProve security and classical-ROM assumption games (ssprove/shrincs-rom)"
summary: "Public SSProve security games in proof/games.v defining EU-CMA, stateful FXMSS, composite SHRINCS, DSPR, ITSR, TCRX, grinding and single-ROM hash games."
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
    lines: "1-2617"
    symbol: "EU-CMA, SMTCR_rom, SMPRE_rom, SMUD_rom, ITSR_rom, DSPR_game, TCRX_game, grind_rom games"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L1-L2617"
links:
  - type: "part-of"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "SPC-shrincs-composite"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Full-SHRINCS SSProve security and classical-ROM assumption games (ssprove/shrincs-rom)

Public SSProve security games in proof/games.v defining EU-CMA, stateful FXMSS, composite SHRINCS, DSPR, ITSR, TCRX, grinding and single-ROM hash games. Anchored at `proof/games.v` (`L1-2617`, blob `d2114609`) on `PIN-R4-libshrincs-full` (`SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at `8d3798fe60f0`), covering the corresponding internal Rocq/SSProve proof subsystem under `proof/internal/ssprove/` for targeted cross-review and formal verification validation.

Location: `proof/games.v` lines 1-2617 of `SHRINCS/libshrincs` at `8d3798fe60f0` (`PIN-R4-libshrincs-full`; upstream `MIT`). Described in our own words; no upstream code is copied.
