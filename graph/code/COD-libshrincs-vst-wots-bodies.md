---
id: "COD-libshrincs-vst-wots-bodies"
type: "code-location"
title: "VST Clight body proofs and VSU linking for C WOTS+C (libshrincs)"
summary: "VST separation-logic verification of the C WOTS+C translation unit in proof/internal/vst/wots/ and whole-library VSU linking across wots, thash, sha256 and util in link.v."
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
    path: "proof/internal/vst/wots/body_shrincs_wots_c_pubkey_from_sig.v"
    blob: "db2cc4569805e4f5982a46673c126d094af57b78"
    lines: "1-194"
    symbol: "body_shrincs_wots_c_pubkey_from_sig; shrincs_c_vsu"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/wots/body_shrincs_wots_c_pubkey_from_sig.v#L1-L194"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-wots-c"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# VST Clight body proofs and VSU linking for C WOTS+C (libshrincs)

Proves `semax_body` obligations for each C function in `src/wots.c` (`body_shrincs_wots_c_pubkey_from_sig.v`, `body_shrincs_wots_c_sign.v`, `body_shrincs_wots_c_pubkey_gen.v`, `component.v`) and links the `wots`, `thash`, `sha256` and `util` Verified Software Units into `shrincs_c_vsu` (`proof/internal/vst/link.v`) with empty remaining external imports (`nil`).

Location: `proof/internal/vst/wots/body_shrincs_wots_c_pubkey_from_sig.v` lines 1-194 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
