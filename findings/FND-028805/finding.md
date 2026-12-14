---
id: "FND-028805"
type: "finding"
title: "The changelog has version rules but no per-change requirement or owner"
summary: "SHRINCS.md's changelog section defines MAJOR/MINOR/PATCH semantics but does not require an entry per change or name an owner. CONTRIBUTING.md does not mention the changelog. The rule is therefore advisory: nothing enforces a new entry, and no maintainer is assigned to keep it current."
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
task: "TASK-906354"
lease: "LSE-033956"
finding_type: "docs"
claim: "In SHRINCS/shrincs-bip at commit 4a01ad55578d83931ffa4b29f6a8931691725a12, SHRINCS.md's Changelog section (L3388-3399) defines a MAJOR.MINOR.PATCH version scheme and lists the 0.2.0 and 0.1.0 entries. It says the version is incremented for incompatible changes, backward-compatible algorithm changes, and noteworthy changes such as bug fixes, test vectors and important clarifications. It does not say that every change must add an entry, and it names no owner or maintainer for the changelog. CONTRIBUTING.md (the repository's contributor guide) lists review, design-discussion, lint/test and templating rules but does not mention the changelog. README.md does not mention it either. The changelog rule is therefore advisory and unowned."
targets: ["SPC-changelog"]
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers a process/documentation clarification. An unowned changelog can fall behind, which matters to readers tracking normative changes."
assumptions:
  - "The changelog is the section in SHRINCS.md; there is no separate CHANGELOG file in the pinned repository root."
  - "CONTRIBUTING.md is the repository's contributor guide at the pinned commit."
  - "The absence of a rule is evidence that the requirement is advisory, not that entries are forbidden."
evidence: "Static reading of the pinned repository files. SHRINCS.md L3388-3399 defines the version scheme and the two existing entries; it does not say 'every change' or name an owner. CONTRIBUTING.md L1-20 covers reviews, design discussion, lint/tests and templating, with no changelog bullet. README.md covers templating, the BIP draft and the warning, with no changelog rule. No contributor code was run."
finder_confidence: 0.97
prior_art: "The changelog section is the only place that describes versioning. Earlier changelog findings cover version numbers and entries, not the process or ownership."
links:
  - type: "about"
    target: "SPC-changelog"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3388-3399"
    symbol: "Changelog: version scheme and existing entries"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3388-L3399"
follow_ups: []
---

## What the text says

The Changelog section defines a `MAJOR.MINOR.PATCH` scheme and lists the 0.2.0 and 0.1.0 entries. It says the version is incremented for incompatible changes, backward-compatible algorithm changes, and noteworthy changes such as bug fixes, test vectors and important clarifications. It does not say that every change must add an entry, and it names no owner.

## The issue

The question is whether there is a stated rule or owner for adding a changelog entry with each change, or whether it is advisory. The text gives version rules but no per-change requirement and no owner; the contributor guide does not mention the changelog.

## Does it matter

Yes. An unowned changelog rarely stays current. Readers use it to track normative changes, so a missing entry can hide a change that matters to implementers.

## What would fix it

Add one sentence to the Changelog or CONTRIBUTING: "Every change that alters the specification, the reference code or the vectors must add a changelog entry, and the maintainers review it in the PR." That names the rule and the owner.

## Words I introduce

None.

## Technical details

The pinned repository is `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`.

- `SHRINCS.md` L3388-3399: the Changelog section. L3390-3394 define the version scheme; L3396-3399 list 0.2.0 and 0.1.0.
- `CONTRIBUTING.md` L1-20: reviews, design discussion, lint/tests and templating. No changelog bullet.
- `README.md`: templating, the BIP draft and the experimental warning. No changelog rule.

There is no separate `CHANGELOG` file in the repository root. The changelog is a section of the specification, and its maintenance is not assigned.

## Reproduction

Read the pinned Changelog, CONTRIBUTING.md and README.md. The version rules are present; the per-change requirement and owner are absent. No contributor code needs to be executed.
