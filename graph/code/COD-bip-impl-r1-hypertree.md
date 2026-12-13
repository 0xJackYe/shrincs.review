---
id: "COD-bip-impl-r1-hypertree"
type: "code-location"
title: "Reference hypertree sign and verify at R1"
summary: "hypertree_sign signs a 16-byte value with five XMSS layers, each signing the root recovered from the layer below and taking its next leaf and tree from the low 9 and remaining bits of the tree index; hypertree_verify repeats the recovery and compares the top root with sl_root."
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
    lines: "1128-1201"
    symbol: "hypertree_sign, hypertree_verify"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1128-L1201"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-hypertree"
  - type: "depends-on"
    target: "COD-bip-impl-r1-xmss"
license: "MIT"
---

# Reference hypertree sign and verify at R1

- **Entry checks.** Both functions assert that the tree index fits in 36 bits (9 × 4 layers below the top) and the
  leaf index in 9 bits.
- **Signing (L1130-1164).** For layers 0 to 4: sign the current value with the XMSS tree at that layer and index,
  recover that tree's root as the next value, then take the next leaf from the low 9 bits of the tree index and shift
  it right by 9. Five 704-byte layers give 3,520 bytes.
- **Verification (L1166-1201).** Walks the five slices the same way and returns whether the last root equals
  `sl_root`. Byte equality, not constant time, which the file's header acknowledges.
- **Root linkage.** `shrincs_keygen` computes `sl_root` as the top layer's (layer 4, tree 0) XMSS root, so both
  functions end at the stored root.

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
