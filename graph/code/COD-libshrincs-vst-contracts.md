---
id: "COD-libshrincs-vst-contracts"
type: "code-location"
title: "Public VST separation-logic C contracts for SHA-256 and WOTS+C (libshrincs)"
summary: "Public VST funspec pre- and postconditions in proof/contracts.v linking C pointer buffers and return statuses of shrincs_sha256 and the three WOTS+C functions to proof/spec.v."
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
    path: "proof/contracts.v"
    blob: "3d8425f81869d0463fffd81a9701141e7155c089"
    lines: "31-166"
    symbol: "spec_sha256; shrincs_wots_c_pubkey_gen_spec; shrincs_wots_c_sign_spec; shrincs_wots_c_pubkey_from_sig_spec"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/contracts.v#L31-L166"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "SPC-wots-c"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Public VST separation-logic C contracts for SHA-256 and WOTS+C (libshrincs)

States the four public VST separation-logic `funspec` contracts (`spec_sha256`, `shrincs_wots_c_pubkey_gen_spec`, `shrincs_wots_c_sign_spec` and `shrincs_wots_c_pubkey_from_sig_spec`) in `proof/contracts.v` lines 31-166. Separation-logic spatial conjunction (`*`) enforces disjoint input/output buffers matching C99 `restrict`, and failure postconditions (`None` in `spec.v`) return `SHRINCS_SIGN_FAILED` or `SHRINCS_VERIFY_FAILED` while leaving output memory as `space_for` (unspecified bytes).

Location: `proof/contracts.v` lines 31-166 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
