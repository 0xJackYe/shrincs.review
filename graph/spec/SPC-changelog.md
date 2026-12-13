---
id: "SPC-changelog"
type: "spec-section"
title: "SHRINCS.md: Changelog (new at R1)"
summary: "New at R1: a semantic-versioning policy (MAJOR for incompatible changes, except during 0.y.z; MINOR for backward-compatible changes; PATCH for fixes, vectors and clarifications) and two entries: 0.1.0 on 2026-08-26 and 0.2.0 on 2026-12-10 for the BIP submission."
authors: [274053079, 15256660]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-13"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3388-3399"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3388-L3399"
links:
  - type: "part-of"
    target: "SPC-shrincs-md"
  - type: "cites"
    target: "SPC-bip-pr-render"
    note: "the submission that 0.2.0 records"
license: "MIT"
---

# SHRINCS.md: Changelog (new at R1)

New at R1: a versioning policy that resembles semantic versioning, and two entries.

- Location: `SHRINCS.md` lines 3388-3399 at R1 (`PIN-R1-bip`, commit `4a01ad55578d`, blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`): the heading at 3388, the policy at 3390-3394, the 0.2.0 entry at 3396-3397 and the 0.1.0 entry at 3398-3399. Lines 3400-3401 are blank and `## Copyright` is at 3402. Checked on 2026-12-13. The earlier version of this node pinned 3388-3401, which included the two blank lines.
- Policy: MAJOR for incompatible changes, except that version 0.y.z may change incompatibly without a MAJOR bump; MINOR when an algorithm's inputs or output change compatibly or compatible functionality is added; PATCH for fixes, test vectors and important clarifications.
- 0.1.0 (2026-08-26) is the mailing-list draft; 0.2.0 (2026-12-10) is the BIPs submission, whose header (`SPC-header`, line 14) also says 0.2.0.
- The section and the `Version:` header line were added together in upstream commit `0c9d7fc` (2026-12-10). R0 had neither, so there is no R0 location.
- The 0.2.0 entry lists only the submission. It does not itemise changes made between the two versions, for example the R1 rules on depth-zero trees (`SPC-fxmss-shapes`), on secret keys matching key generation (`SPC-shrincs-keys`) and on typed signing errors (`SPC-signing-fallibility`). Under the 0.y.z exception that is allowed, but a reader comparing implementations by version number cannot tell from 0.2.0 alone which of these rules a port follows.

This description is our own summary and makes no judgement about correctness. Read the pinned text before relying on it.
