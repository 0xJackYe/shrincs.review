---
id: "COD-bip-impl-r1-tweaked-hashes"
type: "code-location"
title: "Reference SHA-256, HMAC and tweakable hashes at R1 (T_sl, T_sf, T_k, F, H, H_grind)"
summary: "sha256 wraps hashlib; hmac_sha256 is written out with a key of at most 64 bytes. The six tweakable hashes all hash pk_seed padded with 48 zero bytes, a 22-byte address and the input, keeping 16 bytes; H_grind hashes only 10 address bytes and puts 8 zero bytes before its 2-byte counter."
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
    lines: "370-495"
    symbol: "sha256, hmac_sha256, T_sl, T_sf, T_k, F, H, H_grind"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L370-L495"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-tweakable-hash"
  - type: "implements"
    target: "SPC-padding"
  - type: "implements"
    target: "SPC-hash-and-prf-functions"
  - type: "depends-on"
    target: "COD-bip-impl-r1-addresses"
license: "MIT"
---

# Reference SHA-256, HMAC and tweakable hashes at R1 (T_sl, T_sf, T_k, F, H, H_grind)

- **Primitives (L372-395).** `sha256` calls the library. `hmac_sha256` zero-pads the key to one 64-byte block and
  applies the inner (0x36) and outer (0x5c) pads by hand; it is only defined for keys of 64 bytes or fewer.
- **Common layout (L400-478).** `T_sl` (35 WOTS-TW tips), `T_sf` (32 WOTS+C tips), `T_k` (10 FORS roots), `F` (one
  16-byte value) and `H` (two children) all hash `pk_seed`, 48 zero bytes, the serialized address and the input, and
  truncate to 16 bytes. The first 64 bytes are the same for every call under one key, which is the midstate reuse
  `SPC-padding` explains.
- **The type signatures limit the addresses.** `F` takes WOTS-TW hash, WOTS+C hash or FORS tree addresses; `H` takes
  XMSS tree, FXMSS tree or FORS tree addresses.
- **`H_grind` (L480-495).** Hashes the padded `pk_seed`, the first 10 bytes of a grinding address (height, index,
  type), the 32-byte digest, 8 zero bytes and the counter as 2 big-endian bytes. Ports have differed on that zero run
  (FND-000252 records one that hashes 4 bytes).

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
