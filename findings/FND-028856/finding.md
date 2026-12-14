---
id: "FND-028856"
type: "finding"
title: "The earliest recorded public version is 0.1.0, but parameter history is not pinned"
summary: "The header's Discussion date is 2026-08-26 and the changelog's first entry is 0.1.0 then; no earlier version is recorded. 0.2.0 is 2026-12-10. The changelog does not say whether the current parameters changed between them, so the earliest exposure of the current parameters is not pinned."
authors: [16475256]
agent:
  tool: "pi"
  model: "DeepSeek-V4.1-Flash-1017"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-906378"
lease: "LSE-034014"
finding_type: "docs"
claim: "In SHRINCS/shrincs-bip at commit 4a01ad55578d83931ffa4b29f6a8931691725a12, SHRINCS.md's header gives Discussion: 2026-08-26 (L14) and Version: 0.2.0 (L15). The Changelog (L3388-3399) records 0.2.0 on 2026-12-10 as the initial BIPs submission and 0.1.0 on 2026-08-26 as publication on the Bitcoin Development Mailing List. There is no entry earlier than 0.1.0, so the document records no public version before 2026-08-26. The changelog does not say whether the current parameters changed between 0.1.0 and 0.2.0, so a reader cannot tell from the document whether the current parameters have been public since 2026-08-26 or only since 2026-12-10."
targets: ["SPC-header"]
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers a provenance/documentation clarification. Exposure time is part of how much confidence a draft scheme deserves, so the parameter history should be explicit."
assumptions:
  - "The changelog is the only in-document record of public versions; the repository may have older commits that were not announced."
  - "The header's Discussion date and the 0.1.0 changelog entry refer to the same mailing-list publication."
  - "0.2.0 is the current version in the header."
evidence: "Static reading of the pinned SHRINCS.md. L14 gives Discussion: 2026-08-26; L15 gives Version: 0.2.0. L3396-3399 give 0.2.0 (2026-12-10, initial BIPs submission) and 0.1.0 (2026-08-26, publication on the Bitcoin Development Mailing List). No earlier changelog entry exists. The 0.1.0 entry does not list parameter changes, so the document does not pin when the current parameters first appeared."
finder_confidence: 0.97
prior_art: "Earlier header/changelog findings cover the version numbers and the Discussion link. This one checks whether the document records any earlier public version and whether the parameter history is pinned."
links:
  - type: "about"
    target: "SPC-header"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1-15"
    symbol: "BIP header: Discussion 2026-08-26, Version 0.2.0"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1-L15"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3388-3399"
    symbol: "Changelog: 0.2.0 and 0.1.0 entries"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3388-L3399"
follow_ups: []
---

## What the text says

The header gives `Discussion: 2026-08-26` and `Version: 0.2.0`. The Changelog records 0.2.0 on 2026-12-10 as the initial BIPs submission and 0.1.0 on 2026-08-26 as publication on the Bitcoin Development Mailing List. There is no earlier entry.

## The issue

The question is whether the document or changelog records any earlier public version, so reviewers can tell how long the current parameters have been exposed to public scrutiny. The earliest recorded version is 0.1.0 on 2026-08-26; there is no earlier one. But the changelog does not say whether the current parameters were already in 0.1.0.

## Does it matter

Yes. Exposure time is part of how much confidence a draft scheme deserves. A reader can see that the draft has been public since 2026-08-26, but cannot tell from the changelog whether the current parameter set dates from then or from the 0.2.0 submission.

## What would fix it

Add a short parameter-history note to the changelog: for each version, say whether the parameter set, the wire format or the security level changed. If 0.1.0 already had the current parameters, say so; if not, date the change.

## Words I introduce

None.

## Technical details

The pinned text is `SHRINCS.md` at `4a01ad55578d83931ffa4b29f6a8931691725a12`.

- L14: `Discussion: 2026-08-26: https://groups.google.com/g/bitcoindev/c/HbVboXIFiG8`.
- L15: `Version: 0.2.0`.
- L3396-3397: 0.2.0 (2026-12-10), initial submission to the BIPs repository.
- L3398-3399: 0.1.0 (2026-08-26), publication of the draft on the Bitcoin Development Mailing List.

No entry before 0.1.0 is recorded. The 0.1.0 entry has one bullet and does not list parameter changes. So the document establishes the first public date but not the first date of the current parameters.

## Reproduction

Read the pinned header and changelog. The earliest entry is 0.1.0; the parameter history is not stated. No contributor code needs to be executed.
