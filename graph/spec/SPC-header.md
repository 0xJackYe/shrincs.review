---
id: "SPC-header"
type: "spec-section"
title: "SHRINCS.md: Preamble and header fields"
summary: "BIP preamble at R1: title, six authors, Draft status, Specification type, no assigned number, CC0-1.0 OR MIT, and two lines new at R1: the mailing-list Discussion date and Version 0.2.0."
authors: [6456095, 15256660]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-10"
updated: "2026-12-13"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1-15"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1-L15"
links:
  - type: "part-of"
    target: "SPC-shrincs-md"
license: "MIT"
---

# Preamble and header fields

The BIP preamble, a fenced block of header fields.

- Location: `SHRINCS.md` lines 1-15 at R1 (`PIN-R1-bip`, commit `4a01ad55578d`, blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`), checked on 2026-12-13. Line 1 and line 15 are the fences; line 16 is blank and `## Abstract` starts at line 17.
- Fields: BIP `?`, title, six authors, Status Draft, Type Specification, Assigned `?`, License CC0-1.0 OR MIT.
- New at R1: a `Discussion:` line giving the 2026-08-26 bitcoin-dev thread (line 13) and `Version: 0.2.0` (line 14). The version matches the latest entry of the changelog (`SPC-changelog`).
- At R0 (blob `0aa1d997043ebfba4ab4db665eab65dbdb66bee3`) the block was lines 1-14, without those two lines; line 15 was blank and the abstract started at line 16. The earlier node pinned R0 lines 1-15, which included that blank line.
- Review track: engineering.

This description is our own summary and makes no judgement about correctness. Read the pinned text before relying on it.
