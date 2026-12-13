---
id: "SPC-copyright"
type: "spec-section"
title: "SHRINCS.md: Copyright"
summary: "At R1 one sentence licenses the document under CC0-1.0 or MIT, at the reader's option. R0 named the document and the SHRINCS reference code; R1 drops the reference code from the sentence."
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
    lines: "3402-3404"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3402-L3404"
links:
  - type: "part-of"
    target: "SPC-shrincs-md"
license: "MIT"
---

# Copyright

One sentence: the document is licensed under CC0-1.0 or MIT, at the reader's option.

- Location: `SHRINCS.md` lines 3402-3404 at R1 (`PIN-R1-bip`, commit `4a01ad55578d`, blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`): the heading at 3402 and the sentence at 3404. `## Footnotes` follows at 3407. Checked on 2026-12-13.
- At R0 (blob `0aa1d997043ebfba4ab4db665eab65dbdb66bee3`) the section was lines 3267-3269, with the heading at 3267. The earlier node pointed to line 3269, the sentence, and called the extent unverified.
- The sentence is narrower at R1. At R0 it covered "This document and the SHRINCS reference code"; at R1 it covers "This document" only. The section no longer states a license for the reference code; this node records the change and does not decide how the code is licensed.
- The `License:` header field (`SPC-header`, line 12) is CC0-1.0 OR MIT at both baselines.
- Review track: engineering.

This description is our own summary and makes no judgement about correctness. Read the pinned text before relying on it.
