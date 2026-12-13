---
id: "COD-bip-impl-r1-xmss"
type: "code-location"
title: "Reference stateless XMSS at R1: node, sign and root recovery"
summary: "xmss_node computes a node of a height-9 XMSS tree recursively from WOTS-TW public keys; xmss_sign appends the 9 siblings of a leaf to its WOTS-TW signature; xmss_pubkey_from_sig recovers the root, using each index bit to choose left or right."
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
    lines: "1000-1125"
    symbol: "xmss_node, xmss_sign, xmss_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1000-L1125"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-xmss"
  - type: "depends-on"
    target: "COD-bip-impl-r1-wots-tw"
license: "MIT"
---

# Reference stateless XMSS at R1: node, sign and root recovery

- **`xmss_node` (L1002-1042).** Asserts the height is at most 9 and the index fits that height. At height 0 it
  returns the WOTS-TW public key of that keypair; otherwise it hashes its two children with `H` under an XMSS tree
  address carrying the node's height and index.
- **`xmss_sign` (L1044-1082).** Signs with the leaf's WOTS-TW key, then computes the 9 siblings by flipping the
  lowest bit of the shifted leaf index at each height. Signature: 560 + 144 = 704 bytes.
- **`xmss_pubkey_from_sig` (L1084-1125).** Recovers the WOTS-TW key, then climbs: an odd index bit puts the sibling
  on the left, an even one on the right, and each parent's address uses height `k + 1` and the index shifted right
  by `k + 1`.
- **Cost.** Each signature recomputes every sibling subtree from scratch, so signing one XMSS layer regenerates the
  other 511 WOTS-TW keys of the tree (the stateless cost model in `impl/meta/stateless_params.py` counts the same).

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
