---
id: "COD-libshrincs-ssprove-reductions"
type: "code-location"
title: "SSProve WOTS+C six-game reduction and spec adapter proofs (libshrincs)"
summary: "Internal SSProve reduction modules in proof/internal/ssprove/ connecting wots_c_kots_game to PRF, SM-UD, S-TCR-P, SM-TCR and SM-PRE via R_prf, R_ud, R_grind, R_compress, R_chain_tcr and R_chain_pre."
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
    path: "proof/internal/ssprove/wots/security.v"
    blob: "c4393399c7a7329258c4769c6e3921b9702c1d4b"
    lines: "1-140"
    symbol: "wots_c_verify_sign; wots_c_secure_kots"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/wots/security.v#L1-L140"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "SPC-libshrincs-ssprove-tutorial"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# SSProve WOTS+C six-game reduction and spec adapter proofs (libshrincs)

Bridges the abstract WOTS+C game-hopping sequence (`proof/internal/ssprove/wots/hop/*` and `games.v`) to the concrete `proof/spec.v` algorithms via `proof/internal/ssprove/hash.v`, `wots/instance.v` (298 lines) and `wots/security.v` (140 lines), exporting `wots_c_verify_sign` and `wots_c_secure_kots` to `proof/theorem.v`.

Location: `proof/internal/ssprove/wots/security.v` lines 1-140 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
