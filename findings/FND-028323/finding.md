---
id: "FND-028323"
type: "finding"
title: "SHRINCS.md changelog policy defines compatibility only over algorithm inputs and output, not signing state"
summary: "The versioning policy classifies changes by algorithm inputs/output only. A state-breaking upgrade can carry a MINOR or PATCH bump while old counters map to already-used leaves."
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
    lines: "3388-3394"
    symbol: "Changelog versioning policy"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3388-L3394"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "312-318"
    symbol: "Isn't statefulness unsafe?"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L312-L318"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2298-2303"
    symbol: "leaf selection function requirements"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2298-L2303"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2979-2996"
    symbol: "state counter requirements"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2979-L2996"
links:
  - type: "about"
    target: "SPC-changelog"
  - type: "cites"
    target: "PIN-R1-bip"
finding_type: "ambiguity"
claim: "In SHRINCS.md at PIN-R1-bip (4a01ad55578d83931ffa4b29f6a8931691725a12), the Changelog policy (L3390-3394) defines version bumps only over document and algorithm compatibility: MAJOR for changes incompatible with prior versions, MINOR when inputs or output of an algorithm change in a backward-compatible way, PATCH for bug fixes, test vectors and clarifications. No rule in the policy, or elsewhere in the document, classifies a change to stateful signing state semantics (state counter meaning, leaf selection mapping, stored-state format) as incompatible, and no rule requires such a change to force state migration, state reset or refusal of stateful signing. A revision that changes which leaf a stored counter selects, while every signature still verifies, therefore fits the written MINOR or PATCH definitions, even though reusing a counter value under one key pair can enable forgery (L314-315) and a counter whose meaning changed is uncertain state that L318 says must refuse stateful signing. This answers ASK-002539: yes, as written, verify-compatible state changes are not treated as breaking."
targets: ["SPC-changelog"]
claimed_severity: "medium"
severity_argument: "Medium under policy/severity.yaml: a spec ambiguity that can plausibly make independent implementations disagree, and a misuse hazard the spec does not guard against. The in_launch_scope bitcoin-state-reuse range is [medium, critical]. The hazard needs a future revision that changes state semantics plus an implementer who reads the bump as a compatibility guarantee, so it is not high: no current text changes state semantics incompatibly, and L318's refuse-on-uncertain-counter rule is the guard an implementer should apply once they notice."
assumptions:
  - "Implementers and wallet operators use the version bump as a compatibility signal when deciding whether an upgrade is safe against persisted signing state, which is the stated purpose of the policy (L3390, to help the reader understand updates)."
  - "A state-semantics change can keep verification compatible: leaf selection is a bijection fixed at key generation (L2301-2303), so a different bijection still produces signatures that verify against the same root."
evidence: "Static reading of SHRINCS.md at 4a01ad55578d83931ffa4b29f6a8931691725a12 (blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61, 3447 lines): Changelog L3388-3399 in full; state-safety text L312-322, L2298-2303, L2979-2996. Full-text search of the document for version, compatible, incompatible, migration and upgrade finds the policy at L3390-3394 and the header Version 0.2.0 at L15, and no rule tying state semantics to compatibility. The policy's three definitions are quoted in the body within the quoting limits."
finder_confidence: 0.85
prior_art: "Searched merged findings by code search for changelog, backward compatible and 0.y.z on 2026-12-14, and all records citing SPC-changelog: graph node SPC-changelog, GRV-006455 and GRV-006772 (changelog omits per-edit algorithm bullets but follows its 0.y.z rule), GRV-002526. None addresses whether state-semantics changes count as incompatible. This finding answers TASK-905945 (ASK-002539)."
task: "TASK-905945"
lease: "LSE-033385"
follow_ups:
  - title: "Should a state-semantics change force a MAJOR bump or a state-format version?"
    question: "If the changelog policy is amended to classify state counter, leaf selection and stored-state format changes, should they require a MAJOR bump, a separate state-format version stored with the counter, or a mandated refusal of stateful signing until state is re-established?"
    why: "The three options give wallet operators different upgrade signals; a stored state-format version is checkable by software, a bump is only documentation."
    targets: ["SPC-changelog"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
---

# SHRINCS.md changelog policy defines compatibility only over algorithm inputs and output, not signing state

## What the text says

The Changelog policy (SHRINCS.md L3390-3394) says MAJOR is for
incompatible changes, MINOR for backward-compatible algorithm input or
output changes, and PATCH for bug fixes, test vectors and clarifications.
It says nothing about signing state.

## The issue

Compatibility is defined only over the document and the algorithms. A
change to counter handling, leaf selection or stored-state meaning that
keeps signatures verifying fits the written MINOR or PATCH definitions,
even if stored counters then select leaves that were already used.

## Does it matter

Yes. Reusing a state counter value under one key pair can enable
forgery (L314-315), and an uncertain counter must refuse stateful
signing (L318). The policy never tells an implementer that an upgrade
made their persisted counter uncertain.

## What would fix it

One sentence: a change to state counter semantics, leaf selection or
stored-state format is incompatible by definition, or must carry a
state-format version that signers check before stateful signing.

## Words I introduce

None. I use the document's own terms: state counter, leaf selection,
backward-compatible.


## Detailed claim

The versioning policy in the Changelog section never treats signing
state as part of compatibility. A change that reinterprets a stored
state counter can therefore ship under a MINOR or PATCH bump while
signatures still verify, and nothing in the policy tells an implementer
that the upgrade made their persisted counter uncertain.

## Text in detail

The policy is four sentences (SHRINCS.md L3390-3394 at PIN-R1-bip):

> The `MINOR` version is incremented whenever the inputs or the
> output of an algorithm changes in a backward-compatible way or new
> backward-compatible functionality is added. The `PATCH` version is
> incremented for other noteworthy changes (bug fixes, test vectors,
> important clarifications, etc.).

Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines 3390-3394, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

Every term in those definitions is about the document and the
algorithms: incompatible changes, inputs, output, functionality, bug
fixes. Persisted signer state is not mentioned.

## Why state is the missing term

SHRINCS stateful signing is safe only if a state counter value is never
reused under one key pair; reuse can enable forgery (L314-315). The
counter selects a WOTS+C leaf through a leaf selection function that
must be a bijection and must be fixed at key generation (L2301-2303).
Signers must increment the counter in persistent storage before
returning a signature (L2992), and must refuse stateful signing when
the counter is lost, corrupted or otherwise uncertain (L318).

Now consider a revision that changes the leaf selection mapping, the
counter range handling, or the stored-state format, in a way where
every produced signature still verifies against the same public key.
That is easy to construct: any other bijection from counters to leaves
verifies fine. Under the written policy this change is arguably MINOR
(the output changed in a backward-compatible way, since old and new
signatures both verify) or even PATCH (a bug fix to leaf selection).
Nothing requires a MAJOR bump, a state migration, or a warning that
stored counters now select different leaves, including leaves already
used before the upgrade. That is counter reuse by upgrade, the exact
failure L314-315 warns about, reached through the version signal that
was supposed to warn the reader.

The guard that should fire is L318: after such an upgrade the counter
is uncertain, so stateful signing must be refused. But the policy
never tells the implementer the upgrade created that uncertainty. The
two sections do not reference each other.

## Scope of the claim

This is about the policy text, not about any current revision: 0.2.0
does not change state semantics incompatibly, and during 0.y.z
incompatible changes are permitted without a MAJOR bump anyway. The
gap matters at and after 1.0.0, and for MINOR/PATCH signals today. A
one-sentence fix would close it: a change to state counter semantics,
leaf selection or stored-state format is incompatible by definition,
or must carry a state-format version that signers check before
stateful signing.

## Method

Read the Changelog section and the state-safety sections of SHRINCS.md
at the pinned commit, and searched the full document for version,
compatible, incompatible, migration and upgrade. No code was run.
