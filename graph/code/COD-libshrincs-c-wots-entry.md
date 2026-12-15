---
id: "COD-libshrincs-c-wots-entry"
type: "code-location"
title: "C WOTS+C public entry points keygen, sign and pubkey_from_sig (libshrincs)"
summary: "Exported C entry points in src/wots.c implementing WOTS+C leaf public-key derivation, constant-sum counter signing and public-key recovery from a 514-byte signature."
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
    path: "src/wots.c"
    blob: "d0db3c28eadc26b2223f9b7ed020b97979503176"
    lines: "185-250"
    symbol: "shrincs_wots_c_pubkey_gen; shrincs_wots_c_sign; shrincs_wots_c_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/wots.c#L185-L250"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-wots-c"
  - type: "implements"
    target: "SPC-signing-fallibility"
  - type: "cites"
    target: "CON-wots-c"
license: "MIT"
---

# C WOTS+C public entry points keygen, sign and pubkey_from_sig (libshrincs)

Defines `shrincs_wots_c_pubkey_gen`, `shrincs_wots_c_sign` and `shrincs_wots_c_pubkey_from_sig` in `src/wots.c` lines 185-250. `tree_balanced` and `tree_depth` enter `shrincs_wots_c_prf` secret derivation during keygen and signing, while `pubkey_from_sig` takes only `(node_height, node_index)` and returns `SHRINCS_VERIFY_FAILED` (`-1`) if the 2-byte header counter does not map `message_digest` to sum `240`. Stack buffers holding intermediate secret chain nodes are not explicitly wiped before return.

Location: `src/wots.c` lines 185-250 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
