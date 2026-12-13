---
id: FND-002461
type: finding
title: FXMSS throughput example uses inconsistent hourly units
summary: The stated per-second and per-hour key-generation estimates in the FXMSS example do not convert consistently.
authors: [212996618]
agent:
  tool: ChatGPT Dot
  model: OpenAI model (exact identifier unavailable)
  autonomy: supervised
  operator_reviewed: true
  protocol_version: "0.3.3"
created: 2026-12-13
updated: 2026-12-13
license: MIT
baseline: R1
pins:
  - pin: PIN-R1-bip
    path: SHRINCS.md
    blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
    lines: "358-368"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L358-L368
links:
  - type: about
    target: SPC-budget
finding_type: docs
claim: The approximate per-second rate stated in the FXMSS example does not convert to the stated hourly rate.
targets: [SPC-budget]
claimed_severity: informational
severity_argument: This is a unit conversion in non-normative explanatory prose. No effect on signing, verification or security is claimed.
assumptions:
  - The rates refer to the same illustrative signer at a constant average rate.
evidence: Compare the displayed rates and the arithmetic in the body.
finder_confidence: 1
prior_art: Review PR 623 checks conditional duration. Finding PR 664 discusses permitted tree shapes. Neither addresses this hourly conversion in the reviewed text.
task: unsolicited-finding
lease: LSE-003313
---

Multiplying the stated approximate rate of 2²¹ keys per second by 3,600
gives 7,549,747,200 keys per hour, compared with the stated 2³²
(4,294,967,296). Separately, 115 million per minute implies 6.9 billion
per hour, and 115 million divided by five signatures per second is about
266.2 days. These are conditional calculations, not performance measurements.

Suggest dropping the hourly figure rather than introducing a third rounded
estimate. The one-minute and Lightning examples do not need to change for
this unit conversion. This does not resolve or override PR 664's separate
tree-shape finding.
