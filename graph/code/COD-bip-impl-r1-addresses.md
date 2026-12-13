---
id: "COD-bip-impl-r1-addresses"
type: "code-location"
title: "Reference 22-byte addresses at R1: one class per address type"
summary: "Each address type is a frozen class over a common height byte and 8-byte index; pack writes height, index, type byte and three 4-byte words. WOTS+C PRF addresses fold tree shape and depth into the first word; the WOTS+C public-key, grinding and FXMSS-tree addresses carry no payload."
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
    lines: "253-367"
    symbol: "Address and its twelve subclasses"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L253-L367"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-adrs"
  - type: "depends-on"
    target: "COD-bip-impl-r1-parameters"
license: "MIT"
---

# Reference 22-byte addresses at R1: one class per address type

- **Common prefix (L255-282).** `height` (1 byte) and `index` (8 bytes): hypertree layer and XMSS tree on the
  stateless path, FXMSS node height and index on the stateful path. `pack` appends the type byte and three big-endian
  32-bit words, 22 bytes in total.
- **Stateless types (L284-333).** WOTS-TW hash (keypair, chain, hash step), WOTS-TW PRF (keypair, chain), WOTS-TW
  public key (keypair), XMSS tree (tree height and index in words two and three), FORS tree (keypair, height,
  forest-wide index), FORS roots (keypair) and FORS PRF (keypair and leaf index, word two left zero).
- **Stateful types (L335-367).**
  - WOTS+C hash: chain and step.
  - WOTS+C PRF: puts the shape in the top byte and the depth in the next byte of word one, so the same seed derives
    different chain secrets for different FXMSS structures.
  - WOTS+C public key, WOTS+C grind and FXMSS tree: no payload. They are told apart only by height, index and type.
- **Width.** The layer is one byte where FIPS 205 uses four, and the type values are those listed in
  `COD-bip-impl-r1-parameters`.

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
