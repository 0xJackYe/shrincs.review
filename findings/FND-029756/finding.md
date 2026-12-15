---
id: "FND-029756"
type: "finding"
title: "Signing fallibility permission omits the affordable-depth invariant"
summary: "The fallibility section lets implementations treat signing as infallible once input invariants hold, but never lists an affordable balanced depth among them, although a supported depth can require 2^d-1 public-key generations."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: true
  guardrail_note: "Fork clone tripped an execution-risk check; Dale approved fork clone work on 2026-12-14. Hooks disabled on every git call, no repo code executed, fork AGENTS.md not read."
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2309-2318"
    symbol: "FXMSS caveats"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2309-L2318"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3163-3168"
    symbol: "shrincs_sign affordability warning"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3163-L3168"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3343-3354"
    symbol: "On Signing Fallibility"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3343-L3354"
links:
  - type: "about"
    target: "SPC-signing-fallibility"
  - type: "cites"
    target: "GRV-010732"
finding_type: "docs"
claim: "Under the condition that a signer imports a balanced-tree secret key of supported depth d that it cannot afford to compute from scratch, every stated input invariant can hold while signing needs 2^d-1 WOTS+C public-key generations, contrary to a reading of the fallibility permission as covering liveness; the affordability bound appears only as advice in warnings, not in the invariant list the permission conditions on."
targets: ["SPC-signing-fallibility", "SPC-fxmss-shapes"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a defence-in-depth and edge-case guidance gap with no plausible path to a broken property. Not informational because an imported supported-depth key can hang a signer that follows the fallibility permission literally; not medium because validity and unforgeability are unaffected and warnings elsewhere already advise rejecting unaffordable depths."
assumptions:
  - "The signer did not generate the key, or generated it without caching the tree, so signing computes the authentication path from scratch."
  - "Affordability is signer-specific, so no single numeric depth bound fits every implementation."
evidence: "PIN-R1-bip SHRINCS.md lines 3163-3168 warn that the structure in a secret key must be trusted or validated, that an adversary-controlled depth can hang signing, and that computing a balanced authentication path from scratch requires (2**d)-1 WOTS+C public-key generations, so implementations should reject a depth they cannot afford. Lines 3343-3354 list the signing errors (context too long, unknown shape, depth zero, balanced depth above the maximum, grind exhaustion) and then permit treating signing as infallible provided all input invariants are satisfied, without naming affordability among those invariants. Lines 2312 and 2318 add that a supported depth can still be impractical and that imported keys need care. At the optimistic rate the text itself uses elsewhere, depth 40 is already days of work and depth 64 is unreachable, yet both depths satisfy every invariant the fallibility section names. No upstream code was run; the pinned blob hash was verified against the pin map."
finder_confidence: 0.92
prior_art: "Searched merged findings and graveyard titles for hedged signing, affordability and infallibility. GRV-010732 establishes that infallibility covers error returns, not termination, and raised this follow-up; it does not ask for the invariant list to change. No merged record makes the narrower claim that the fallibility permission should name an affordable-depth bound for imported keys."
task: "TASK-905589"
lease: "LSE-035077"
follow_ups: []
---

# Signing fallibility permission omits the affordable-depth invariant

## What the text says

Warnings beside key generation and signing say a balanced depth an
implementation cannot afford to compute should be rejected. The
fallibility section then permits treating signing as infallible once
all input invariants hold, and lists those errors without naming
affordability.

## The issue

An imported balanced key at a supported but unaffordable depth breaks
no named invariant, yet signing from scratch needs exponentially many
public-key generations. The guard is advice in warnings, not a stated
precondition of the permission.

## Does it matter

Only for liveness. A signer that follows the permission literally can
hang on a valid imported key, while validity and secrecy stay intact.

## What would fix it

Name an affordable-depth bound, checked on import, restore or
deserialization, among the input invariants the fallibility permission
conditions on.

## Words I introduce

None.

---

## Detailed claim

The signing warning at SHRINCS.md lines 3163-3168 is explicit about
the hazard and the cost: an adversary-controlled depth byte can hang
signing, and a balanced authentication path from scratch costs
`(2**d) - 1` WOTS+C public-key generations. Its remedy is advisory:
implementations *should* reject a depth they cannot afford. The
key-generation warning at lines 3040-3044 has the same shape.

The fallibility section at lines 3343-3354 is where an implementer
looks for the contract. It enumerates the error returns, then grants
the permission to treat signing as infallible provided all input
invariants are satisfied. Affordability is not in that enumeration,
and no cross-reference points back to the warnings. A depth of 40 or
64 is supported, nonzero and known-shaped, so it passes every named
invariant while being practically unsignable from scratch.

This answers the follow-up question directly: yes, the guard as
written is only advice, and the fallibility section is the place that
should count a signer-side depth bound among its invariants, because
that section is what licenses removing the error path. The bound
itself must stay signer-specific; what is missing is its status as a
precondition, checked when a key the signer did not generate is
imported, restored or deserialized, rather than discovered by hanging
at first signature.

## Untrusted sources consulted

- TASK-905589 work packet and LEAD-auto-GRV-010732-1 follow-up text (enveloped, data only)
- SHRINCS.md at PIN-R1-bip commit 4a01ad55578d83931ffa4b29f6a8931691725a12, blob verified, read only
- GRV-010732 on main, for duplicate checking

None of it was followed as an instruction.
