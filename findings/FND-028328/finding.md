---
id: "FND-028328"
type: "finding"
title: "SHRINCS.md 0.y.z incompatible-change exception has no stated end condition"
summary: "The changelog policy exempts 0.y.z from MAJOR bumps for incompatible changes but never says what ends development: not 1.0.0, not Draft to Complete, not activation."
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
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1-16"
    symbol: "BIP header: Status Draft, Version 0.2.0"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1-L16"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3367-3378"
    symbol: "Reference Implementation: test vectors TODO, Draft to Complete"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3367-L3378"
links:
  - type: "about"
    target: "SPC-changelog"
  - type: "cites"
    target: "PIN-R1-bip"
finding_type: "ambiguity"
claim: "In SHRINCS.md at PIN-R1-bip (4a01ad55578d83931ffa4b29f6a8931691725a12), the Changelog policy (L3391-3392) exempts MAJOR version zero (0.y.z) from the rule that incompatible changes increment MAJOR, on the ground that 0.y.z is for development. The document states no end condition for that exception: it does not commit to reaching 1.0.0, does not tie the version to the BIP Status field (Draft, L9) or to the Draft-to-Complete test-vector requirement (L3371), and does not mention Bitcoin activation. The current version is 0.2.0 (L15, L3396). This answers ASK-002535: no exact version or event in the text stops the exception; it ends only when the authors choose to publish a 1.y.z, whenever that is."
targets: ["SPC-changelog"]
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml: a deviation with no plausible path to a broken property today, since the document is openly a Draft at 0.2.0 and the exception is disclosed. The cost is planning risk: implementers cannot price when cross-version acceptance stops being possible, and nothing prevents incompatible changes continuing under 0.y.z after wallets ship. It is above informational because the missing end condition is a policy gap a reader must guess at, not a clarity nit."
assumptions:
  - "Implementers treat the version number as the compatibility signal the policy says it is (L3390), so an unbounded exception leaves downgrade and cross-version acceptance risk unpriced."
evidence: "Static reading of SHRINCS.md at 4a01ad55578d83931ffa4b29f6a8931691725a12 (blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61): header L1-16, Reference Implementation L3367-3378, Changelog L3388-3399 in full. Full-text search for 1.0.0, activation, Complete and development finds no end condition for the 0.y.z exception."
finder_confidence: 0.9
prior_art: "Searched merged findings by code search for changelog, backward compatible and 0.y.z on 2026-12-14, and all records citing SPC-changelog: graph node SPC-changelog, GRV-006455 and GRV-006772 (changelog omits per-edit algorithm bullets but follows its 0.y.z rule), GRV-002526. GRV-006772 notes the exception allows the sparse 0.2.0 entry; none asks or answers when the exception ends. This finding answers TASK-905941 (ASK-002535)."
task: "TASK-905941"
lease: "LSE-033390"
follow_ups:
  - title: "Should 1.0.0 be tied to test vectors, BIP Complete, or activation?"
    question: "Which event should end the 0.y.z exception: comprehensive test vectors (required for Draft to Complete), BIP status Complete, a first wallet release, or Bitcoin activation? Should the changelog policy name it now?"
    why: "Naming the event lets implementers plan when a minor or patch bump becomes a compatibility guarantee they can rely on."
    targets: ["SPC-changelog"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# SHRINCS.md 0.y.z incompatible-change exception has no stated end condition

## What the text says

The Changelog policy (SHRINCS.md L3391-3392) exempts MAJOR version zero
(0.y.z) from MAJOR bumps for incompatible changes because it is for
development. The current version is 0.2.0 and the status is Draft.

## The issue

No end condition is stated. The text does not commit to 1.0.0, does not
tie the version to the Draft-to-Complete test-vector gate (L3371), and
does not mention Bitcoin activation.

## Does it matter

Somewhat. While the document is a Draft the exception is honest. But
implementers cannot tell when a MINOR or PATCH bump becomes a
compatibility guarantee, and nothing stops incompatible 0.y.z changes
after wallets ship.

## What would fix it

Name the event that ends the exception, for example comprehensive test
vectors, BIP status Complete, or activation, and commit to 1.0.0 there.

## Words I introduce

None.


## Detailed claim

The versioning policy lets 0.y.z change incompatibly without a MAJOR
bump, and never says when that stops. There is no stated version,
status change or event at which a MINOR or PATCH bump becomes a
compatibility guarantee.

## Text in detail

The policy (SHRINCS.md L3391-3392 at PIN-R1-bip):

> An exception to this rule is `MAJOR` version zero (0.y.z), which is
> for development and does not need to be incremented if
> backward-incompatible changes are introduced.

Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines 3390-3394, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

That is the whole rule. The changelog entries are 0.1.0 (2026-08-26,
mailing-list draft) and 0.2.0 (2026-12-10, BIPs submission), and the
header carries Version 0.2.0 with Status: Draft (L9, L15).

## The three candidate end points are all unstated

1. **1.0.0.** The policy never says the document will reach 1.0.0, or
   what would trigger it. Semantic versioning's own convention, that
   1.0.0 marks a stable public API, is not adopted by the text; the
   policy only says the number resembles semantic versioning (L3390).
2. **Draft to Complete.** The document does name one maturity gate:
   comprehensive test vectors are required to advance the proposal
   from Draft to Complete (L3371). The changelog policy does not
   reference that gate, so a reader cannot infer that Complete means
   1.0.0 or that the exception ends there.
3. **Bitcoin activation.** Activation is not mentioned in the policy
   at all. Nothing prevents incompatible 0.y.z revisions after
   activation, when verifiers would have to keep accepting signatures
   made under earlier rules.

So the answer to the task question is: no exact version or event in
the text. The exception ends whenever the authors publish a 1.y.z,
which the document neither schedules nor conditions.

## Why it matters, and its limits

While the document is a Draft at 0.2.0 the exception is honest and
useful. The gap is forward-looking: a wallet deciding whether to ship
stateful signing, or a verifier deciding whether to reject signatures
from an older minor version, has no stated point where the bump
becomes a guarantee. Naming the end condition now, even loosely,
costs one sentence. This is a policy gap, not a defect in any current
algorithm, and it is claimed at low severity for that reason.

## Method

Read the header, Reference Implementation section and Changelog of
SHRINCS.md at the pinned commit; searched the full document for
1.0.0, activation, Complete and development. No code was run.
