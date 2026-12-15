---
id: "COD-libshrincs-ssprove-games"
type: "code-location"
title: "Public SSProve security games KOTS_vc_game and five hash/PRF games (libshrincs)"
summary: "Public 559-line SSProve game definitions in proof/games.v defining SMTCR_game, SMPRE_game, SMUD_game, STCRP_game, PRF_game, KOTS_vc_game and tcr_budget."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/games.v"
    blob: "2b9eb9eaeddd73d51594115f2a333663c618e7ac"
    lines: "29-559"
    symbol: "SMTCR_game; SMPRE_game; SMUD_game; STCRP_game; PRF_game; KOTS_vc_game; tcr_budget"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/games.v#L29-L559"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "SPC-libshrincs-ssprove-tutorial"
  - type: "cites"
    target: "CON-sm-ud"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Public SSProve security games KOTS_vc_game and five hash/PRF games (libshrincs)

Defines the entire cryptographic security model and assumption surface of `PIN-R4-libshrincs` in `proof/games.v` lines 29-559: multi-target collision resistance (`SMTCR_game`), multi-target preimage resistance (`SMPRE_game`), multi-target undetectability (`SMUD_game`), bounded target collision resistance with predicate (`STCRP_game`, with **no `EVAL` oracle**), `PRF_game`, and known-message one-time unforgeability (`KOTS_vc_game`, where `COMMIT` precedes key generation and aborts on signing failure). Every oracle boundary here is load-bearing against vacuous-assumption bugs.

Location: `proof/games.v` lines 29-559 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
