---
id: "SPC-keygen-inputs"
type: "spec-section"
title: "SHRINCS.md: Key generation inputs"
summary: "Key generation takes a 48-byte random seed, split into sk_seed (the core secret), sk_prf (for per-message randomness) and pk_seed (public), and a two-byte FXMSS structure: a shape flag and a depth byte within the FXMSS addressing limits."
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
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "463-475"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L463-L475"
links:
  - type: "part-of"
    target: "SPC-shrincs-md"
  - type: "depends-on"
    target: "SPC-fxmss-shapes"
  - type: "cites"
    target: "SPC-shrincs-keys"
    note: "where the three seeds end up"
license: "MIT"
---

# SHRINCS.md: Key generation inputs

Key generation takes a 48-byte random seed, split into sk_seed (the core secret), sk_prf (for per-message randomness) and pk_seed (public), and a two-byte FXMSS structure: a shape flag and a depth byte within the FXMSS addressing limits.

- Location: `SHRINCS.md` lines 463-475 at R1 (`PIN-R1-bip`, commit `4a01ad55578d`), checked against blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61` on 2026-12-12.
- Changed since R0: none; the section moved by 16 lines (R0 lines 447-459).

- The text says exposing `sk_seed` compromises the keypair. `sk_prf` only feeds the message PRFs (`SPC-prfs`).
  `pk_seed` is public and goes into the public key.
- The structure is called "valid" here and points to the tree-shape and caveat sections for what that means. The
  algorithm itself returns `InvalidFxmssStructure` for an unknown shape, a depth of zero, or a balanced depth above 64
  (`SPC-signing-fallibility`).
- It notes that larger secret-key formats could be faster. The 82-byte format in `SPC-shrincs-keys` instead stores
  both roots and requires them to match the seed (lines 2960-2963).

This description is our own summary and makes no judgement about correctness. Read the pinned text before relying on it.
