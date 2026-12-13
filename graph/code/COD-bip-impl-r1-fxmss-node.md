---
id: "COD-bip-impl-r1-fxmss-node"
type: "code-location"
title: "Reference FXMSS node computation at R1 for unbalanced and balanced trees"
summary: "fxmss_node computes a stateful Merkle node by recursion over a height counted down from 255. It asserts a known shape, a node within the tree depth, a balanced depth of at most 64 and, for unbalanced trees, that every node is on the left spine (index 0) or is its right child (index 1)."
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
    lines: "1204-1258"
    symbol: "fxmss_node"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1204-L1258"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-fxmss"
  - type: "implements"
    target: "SPC-fxmss-shapes"
  - type: "depends-on"
    target: "COD-bip-impl-r1-tweaked-hashes"
license: "MIT"
---

# Reference FXMSS node computation at R1 for unbalanced and balanced trees

- **Coordinates.** The root is height 255, and a node's depth is 255 minus its height. The address carries the height
  and the index within that height.
- **Entry assertions (L1231-1237).**
  - Shape is 0 or 1.
  - The node lies no deeper than the tree depth, and its index fits its depth.
  - A balanced depth is at most 64, so every leaf index fits the 8-byte address field.
  - An unbalanced tree only has nodes with index 0 or 1.
- **Leaves (L1239-1245).** A node is a leaf at the full depth, or in an unbalanced tree whenever its index is 1. So
  UXMSS of depth `d` has `d` right-child leaves at depths 1 to `d` and one more at the bottom of the left spine.
  Leaves are WOTS+C public keys whose secrets also depend on the shape and depth (`COD-bip-impl-r1-addresses`).
- **Inner nodes (L1247-1258).** Hash the two children with `H` under a payload-free FXMSS tree address.
- **Cost.** Computing the root regenerates every leaf. For BXMSS that is `2^d` WOTS+C keys, which is why
  `shrincs_keygen` warns that the structure bytes must be trusted or validated.

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
