---
id: "SPC-stateful-parameters"
type: "spec-section"
title: "SHRINCS.md: Stateful parameters"
summary: "The five stateful parameters: 4 bits per WOTS+C chain, 32 chains, FXMSS height 255 (the deepest leaf and the fixed root height), a balanced-tree depth cap of 64, and 64 bits as the widest FXMSS node index."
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
    lines: "399-408"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L399-L408"
links:
  - type: "part-of"
    target: "SPC-shrincs-md"
  - type: "depends-on"
    target: "SPC-fxmss-shapes"
    note: "the cap and index width limit the shapes"
license: "MIT"
---

# SHRINCS.md: Stateful parameters

The five stateful parameters: 4 bits per WOTS+C chain, 32 chains, FXMSS height 255 (the deepest leaf and the fixed root height), a balanced-tree depth cap of 64, and 64 bits as the widest FXMSS node index.

- Location: `SHRINCS.md` lines 399-408 at R1 (`PIN-R1-bip`, commit `4a01ad55578d`), checked against blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61` on 2026-12-12.
- Changed since R0: none in the table; the section moved by 16 lines (R0 lines 383-392).

- It is the first half of the Parameters section (heading at line 395), before Stateless Parameters at line 409
  (`SPC-stateless-parameters`).
- `WOTS_C_CHAIN_COUNT` appears here as a parameter, though the Derived Constants it feeds (`SPC-derived-constants`)
  could compute it as 128 divided by the chain bits. The reference implementation computes it that way.
- The height 255 doubles as the root's address height, so FXMSS addresses count heights down from 255 rather than
  depths up from 0.

This description is our own summary and makes no judgement about correctness. Read the pinned text before relying on it.
