---
id: "COD-libshrincs-rocq-spec"
type: "code-location"
title: "Shared literal Rocq WOTS+C specification at BIP commit 86cfca6 (libshrincs)"
summary: "Public Rocq specification proof/spec.v transcribing WOTS+C constants, 22-byte Address packing, T_sf, F, 4-byte-padded H_grind, PRF, keygen, sign and pubkey_from_sig."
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
    path: "proof/spec.v"
    blob: "448f38ad3e399b423066553b7f4d096eaab8f8c9"
    lines: "42-230"
    symbol: "base_2b; Address; to_bytes; T_sf; F; H_grind; PRF; wots_c_pubkey_gen; wots_c_sign; wots_c_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/spec.v#L42-L230"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-wots-c"
  - type: "implements"
    target: "SPC-adrs"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Shared literal Rocq WOTS+C specification at BIP commit 86cfca6 (libshrincs)

The shared 230-line Rocq functional specification (`proof/spec.v`) where the VST C-refinement proof and the SSProve security reduction meet. Imports no `Shrincs.internal` module (enforced by `proof/audit/check.sh`). Transcribes the WOTS+C slice of `impl/shrincs.py` at `SHRINCS/shrincs-bip` commit `86cfca6ddcf79da87cd9a6d0ddc388cf43176b95`, including 4-byte zero padding in `H_grind` (`zeros 4`) and option-returning `for_first` counter search.

Location: `proof/spec.v` lines 42-230 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
