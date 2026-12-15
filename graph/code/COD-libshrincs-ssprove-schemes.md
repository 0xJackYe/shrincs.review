---
id: "COD-libshrincs-ssprove-schemes"
type: "code-location"
title: "Concrete WOTS+C SSProve scheme and ADRS tweak classes (libshrincs)"
summary: "Public SSProve instantiation proof/schemes.v binding proof/games.v to truncated SHA-256, static ADRS classes 16/17/22, grinding tweak/message split and wots_c_scheme."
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
    path: "proof/schemes.v"
    blob: "3965bda9a40308d5d06b6026c1673b57d2472a65"
    lines: "26-134"
    symbol: "wots_c_hash_class; wots_c_pk_class; wots_c_grind_class; grinding_tweak; grinding_message; shrincs_thf; wots_c_scheme"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/schemes.v#L26-L134"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-wots-c"
  - type: "cites"
    target: "SPC-libshrincs-ssprove-tutorial"
  - type: "cites"
    target: "CON-tweakable-hash"
license: "MIT"
---

# Concrete WOTS+C SSProve scheme and ADRS tweak classes (libshrincs)

Instantiates `proof/games.v` at the literal `proof/spec.v` functions in `proof/schemes.v` lines 26-134: defines static address classes `wots_c_hash_class` (type `16`), `wots_c_pk_class` (type `17`) and `wots_c_grind_class` (type `22`), splits the 32-byte digest across `grinding_tweak` (12 bytes) and `grinding_message` (20 bytes + 4 zero bytes + 2-byte counter), defines `wots_c_grind_prp` (constant nibble sum `240`), and packages `wots_c_kots_game`.

Location: `proof/schemes.v` lines 26-134 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
