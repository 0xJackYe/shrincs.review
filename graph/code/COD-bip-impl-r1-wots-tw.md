---
id: "COD-bip-impl-r1-wots-tw"
type: "code-location"
title: "Reference WOTS-TW at R1: chain iteration, digest map, keygen, signing and recovery"
summary: "The stateless Winternitz scheme: chain iteration tweaked per step, a map from a 16-byte value to 32 message and 3 checksum digits (with a FIPS 205-style alternative kept as a cross-check), and public-key generation, signing and key recovery compressed with T_sl."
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
    lines: "611-649"
    symbol: "wots_tw_chain_iter"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L611-L649"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "686-823"
    symbol: "wots_tw_message_to_indexes, wots_tw_message_to_indexes_alt, wots_tw_pubkey_gen, wots_tw_sign, wots_tw_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L686-L823"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-wots-tw"
  - type: "implements"
    target: "SPC-wots-chains"
  - type: "depends-on"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "depends-on"
    target: "COD-bip-impl-r1-utilities"
license: "MIT"
---

# Reference WOTS-TW at R1: chain iteration, digest map, keygen, signing and recovery

- **Chain iteration (L611-649).** Applies `F` once per step from `start` to `stop`, each step under a WOTS-TW hash
  address carrying layer, tree, keypair, chain and step. It asserts `start <= stop < 16`. FIPS 205 Algorithm 5 takes a
  step count instead of a stop index; the docstring gives the conversion.
- **Digest map (L686-719).** 32 four-bit digits from `base_2b`, then a checksum of 480 minus their sum written as 3
  digits, most significant first. The `_alt` version follows FIPS 205: it shifts the checksum to a byte boundary
  and splits it again with `base_2b`. It is not called elsewhere in `shrincs.py`; SHRINCS.md shows both, which documents
  that they give the same digits.
- **Key generation (L721-752).** Each of the 35 secrets comes from `PRF`, is iterated 15 steps, and the tips are
  compressed with `T_sl` under the keypair's public-key address.
- **Signing and recovery (L754-823).** Signing iterates each secret up to its digit. Recovery continues each
  signature value from its digit to 15 and compresses. No length check: the caller passes exactly 560 bytes.

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
