---
id: "FND-028331"
type: "finding"
title: "SHRINCS.md changelog policy does not require security fixes to be identified as such"
summary: "PATCH covers bug fixes, test vectors and clarifications with no rule that a security fix be labelled one, and the 0.2.0 entry itemises no changes at all."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3388-3399"
    symbol: "Changelog versioning policy and entries"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3388-L3399"
links:
  - type: "about"
    target: "SPC-changelog"
  - type: "cites"
    target: "PIN-R1-bip"
finding_type: "docs"
claim: "In SHRINCS.md at PIN-R1-bip (4a01ad55578d83931ffa4b29f6a8931691725a12), the Changelog policy (L3390-3394) assigns PATCH to other noteworthy changes including bug fixes, test vectors and important clarifications, and MINOR to backward-compatible algorithm changes. No rule requires a changelog entry to state that a change fixes a security issue, to distinguish security fixes from clarifications, or to itemise changes at all; the 0.2.0 entry (L3396-3397) records only the BIPs submission. A security fix may therefore be described only as a clarification or vector update in a patch release without breaking the written policy. This answers ASK-002541: no, disclosure in the entry itself is not required."
targets: ["SPC-changelog"]
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml: a defence-in-depth suggestion with no plausible path to a broken property in the current text. The risk is operational: implementers set upgrade urgency from the changelog, and an unlabelled security fix can delay an update that prevents forgery or state reuse. It is above informational because the missing labelling rule affects security response, not just clarity."
assumptions:
  - "Implementers and operators decide upgrade urgency partly from changelog entries, which is the purpose the policy states for itself (L3390, to help the reader understand updates)."
evidence: "Static reading of SHRINCS.md at 4a01ad55578d83931ffa4b29f6a8931691725a12 (blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61): Changelog L3388-3399 in full, both entries. Full-text search for security fix, disclose and vulnerability finds no disclosure rule for changelog entries."
finder_confidence: 0.9
prior_art: "Searched merged findings by code search for changelog, backward compatible and 0.y.z on 2026-12-14, and all records citing SPC-changelog: graph node SPC-changelog, GRV-006455 and GRV-006772 (changelog omits per-edit algorithm bullets but follows its 0.y.z rule), GRV-002526. Those records cover omitted algorithm changes; none covers security-fix labelling. This finding answers TASK-905947 (ASK-002541)."
task: "TASK-905947"
lease: "LSE-033393"
follow_ups:
  - title: "Should security fixes require a labelled changelog entry and a minimum bump?"
    question: "Should the changelog policy require entries to mark security fixes explicitly, and should a security fix that changes algorithm output require at least a MINOR bump rather than PATCH?"
    why: "Labelling plus a minimum bump gives operators a machine-checkable upgrade signal instead of prose judgement per release."
    targets: ["SPC-changelog"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# SHRINCS.md changelog policy does not require security fixes to be identified as such

## What the text says

The Changelog policy (SHRINCS.md L3393-3394) puts bug fixes, test
vectors and important clarifications in PATCH, and backward-compatible
algorithm changes in MINOR. The 0.2.0 entry records only the BIPs
submission.

## The issue

No rule requires a changelog entry to state that a change fixes a
security issue, or to itemise changes at all. A security fix may be
described only as a clarification or vector update in a patch release.

## Does it matter

Somewhat. Operators set upgrade urgency from the changelog. An
unlabelled fix for forgery or state reuse looks like a clarification
and can delay an update that matters.

## What would fix it

One sentence requiring security fixes to be labelled as such in the
entry, ideally with a minimum bump.

## Words I introduce

None.


## Detailed claim

Nothing in the versioning policy requires a changelog entry to say a
change fixes a security issue. A forgery or state-reuse fix can be
described as a clarification or a test-vector update in a patch
release, fully within the written rules.

## Text in detail

The policy (SHRINCS.md L3393-3394 at PIN-R1-bip):

> The `PATCH` version is incremented for other noteworthy changes
> (bug fixes, test vectors, important clarifications, etc.).

Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines 3390-3394, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

The categories are about compatibility, not about security impact.
There is no security label, no disclosure requirement, and no minimum
bump for a security fix. The two existing entries show how little the
policy demands in practice: 0.2.0 (L3396-3397) records only the BIPs
submission and 0.1.0 only the mailing-list publication; neither
itemises a single algorithm change.

## Why it matters, and its limits

The policy states its purpose as helping the reader understand
updates (L3390). For a signature scheme whose main operational hazard
is one-time-key reuse, the difference between a clarification and a
state-reuse fix is exactly what an operator needs to set upgrade
urgency. Under the current text that difference is invisible unless
the authors volunteer it. This is a documentation-policy gap, claimed
at low severity: no current entry hides a known security fix, and the
fix is one sentence requiring security fixes to be labelled as such.

## Method

Read the Changelog section of SHRINCS.md at the pinned commit in full;
searched the document for security fix, disclose and vulnerability.
No code was run.
