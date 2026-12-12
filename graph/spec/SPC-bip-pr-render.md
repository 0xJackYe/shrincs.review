---
id: "SPC-bip-pr-render"
type: "spec-section"
title: "BIP PR 2407 render of SHRINCS.md (bip-XXXX.md)"
summary: "The text submitted to bitcoin/bips as PR 2407: a BIP header (number unassigned, six authors, Draft, Specification, CC0-1.0 OR MIT, Version 0.2.0) over a body identical to SHRINCS.md at R1 apart from ten image paths, with impl/shrincs.py and docs/state.md byte-identical."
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
  - pin: "PIN-R1-bip-pr"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1-15"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1-L15"
links:
  - type: "part-of"
    target: "PIN-R1-bip-pr"
  - type: "cites"
    target: "SPC-shrincs-md"
    note: "the source document it renders"
license: "MIT"
---

# BIP PR 2407 render of SHRINCS.md (bip-XXXX.md)

- **Where:** `SHRINCS/bips`, branch `shrincs-bip`, at `7bfbd444…`, the head of `bitcoin/bips` PR 2407.
- **Header (lines 1-15).** BIP number and assignment still `?`. Six authors: conduition, Ethan Heilman, Mikhail
  Kudinov, Oleksandr Kurbatov, Jonas Nick, remix7531. Status Draft, type Specification, licence CC0-1.0 OR MIT,
  version 0.2.0, with a bitcoin-dev discussion link dated 2026-08-26.
- **Body.** Compared line by line with `SHRINCS.md` at R1 (`PIN-R1-bip`), both 3,447 lines, the only differences are
  ten image references, now prefixed `bip-XXXX/` for the BIPs repository layout. The normative text, pseudocode and
  constants are the same.
- **Companions.** `bip-XXXX/impl/shrincs.py` and `bip-XXXX/docs/state.md` are byte-identical to the R1 copies, by blob.

**Consequence.** Review of `SHRINCS.md` at R1 applies to the submitted BIP unchanged. A later divergence would show
up first as a blob change of `bip-XXXX.md`.
