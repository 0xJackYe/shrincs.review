---
id: "COD-bip-impl-r1-prfs-and-message-hashes"
type: "code-location"
title: "Reference PRF, message hashes and message PRFs at R1"
summary: "PRF hashes padded pk_seed, an address and sk_seed. H_msg_sl and H_msg_sf hash R and pk_seed around an inner digest, closing with 4 zero bytes or the 9-byte leaf. PRF_msg_sl is HMAC keyed by sk_prf over opt_rand and M; PRF_msg_sf pads sk_prf with 48 0xFF bytes and adds pk_seed and the leaf."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "497-606"
    symbol: "PRF, H_msg_sl, H_msg_sf, PRF_msg_sl, PRF_msg_sf"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L497-L606"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-prfs"
  - type: "implements"
    target: "SPC-message-digests"
  - type: "depends-on"
    target: "COD-bip-impl-r1-tweaked-hashes"
license: "MIT"
---

# Reference PRF, message hashes and message PRFs at R1

- **`PRF` (L497-513).** Same layout as the tweakable hashes with `sk_seed` as the input. Used for WOTS-TW, WOTS+C and
  FORS secrets.
- **`H_msg_sl` (L515-533).** An inner SHA-256 over `R`, `pk_seed`, `sl_root` and the message, then an outer SHA-256
  over `R`, `pk_seed`, the inner digest and 4 zero bytes. Here `pk_seed` is not padded. The 32-byte output is read by
  `slh_dsa_digest_message` (L1579).
- **`H_msg_sf` (L535-561).** Same two-level shape with `sf_root`. The 9-byte leaf encoding (height byte, 8-byte
  index) goes into both the inner hash and the end of the outer hash, which binds the digest to the leaf.
- **`PRF_msg_sl` (L563-581).** HMAC with `sk_prf` as key over `opt_rand` and the message. Passing `pk_seed` as
  `opt_rand` gives the deterministic variant; fresh randomness gives the hedged one.
- **`PRF_msg_sf` (L583-606).** HMAC whose key is `sk_prf` followed by 48 bytes of 0xFF. The message is `pk_seed`, the
  leaf encoding and the message. The stateless key is zero-padded inside the HMAC, so the two message PRFs use
  different 64-byte key blocks even though both start from `sk_prf`.

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
