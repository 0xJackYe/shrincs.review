---
id: "FND-028529"
type: "finding"
title: "Rue verifier pads the grinding counter with 4 zero bytes; the current specification uses 8"
summary: "The Rue verifier's stateful path hashes the grinding counter after 4 zero bytes, matching the old specification revision it declares. The current pinned specification uses 8 zero bytes, so the two derive unrelated WOTS+C index sets and disagree on stateful signature validity."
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
  - pin: "PIN-R1-impl-rue"
    path: "puzzles/shrincs.rue"
    lines: "1-9"
    symbol: "module header"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/puzzles/shrincs.rue#L1-L9"
  - pin: "PIN-R1-impl-rue"
    path: "puzzles/shrincs.rue"
    lines: "115-144"
    symbol: "stateful"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/puzzles/shrincs.rue#L115-L144"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "994-1022"
    symbol: "H_grind"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L994-L1022"
links:
  - type: "about"
    target: "COD-rue-puzzle-wots"
  - type: "about"
    target: "SPC-h-grind"
finding_type: "discrepancy"
claim: "Under the current pinned specification, a stateful signature's WOTS+C index set is derived by hashing the grinding counter after 8 zero bytes. The Rue verifier at its pinned commit hashes the counter after 4 zero bytes, so for the same digest, leaf and counter it derives an unrelated index set and rejects stateful signatures that are valid under the current specification, while accepting the index sets of the older revision it declares."
targets: ["COD-rue-puzzle-wots", "SPC-h-grind"]
claimed_severity: "medium"
severity_argument: "Policy severity.yaml medium row: a discrepancy that can plausibly make independent implementations disagree on validity. Here the disagreement is deterministic and covers the whole stateful path, not an edge case: every current-specification stateful signature is checked against the wrong index set. The stateless path is unaffected and the verifier declares its old revision, which is why this is not claimed higher."
assumptions:
  - "The current specification is the R1 pinned text at commit 4a01ad55578d83931ffa4b29f6a8931691725a12."
  - "The comparison is about validity decisions, not about either padding choice being cryptographically weaker."
evidence: "Rue puzzles/shrincs.rue line 131 builds the grinding hash input as seed||zeros(48)||leaf||0x16||digest||0x00000000||counter (4 zero bytes) and truncates to 16 bytes. Current SHRINCS.md lines 1011-1012 define the same hash with zeros(8) before the 2-byte counter. The 4-byte form matches the specification at the revision the Rue header declares (a5891ec5, line 1), whose H_grind used zeros(4). The other checked decisions match the current text: 16-byte truncation of tweakable hashes, checksum maximum 480 with three checksum chains, the 22-byte address layout and type values, 15-minus-digit chain completion, and constant sum 240."
finder_confidence: 0.97
prior_art: "Searched the review repository for records on the Rue WOTS helpers and grinding padding. Existing records cover the checksum chain count and digit order, chain index placement in the address payload, and length bounds; none identifies the grinding-counter padding difference. The baseline pin record notes the verifier's old specification window in general terms without naming this change."
task: "TASK-906126"
lease: "LSE-033612"
---

# Rue verifier pads the grinding counter with 4 zero bytes; the current specification uses 8

## What the text says

The Rue verifier says it follows an older revision of the specification. In its stateful path it puts four zero bytes before the grinding counter when it hashes. The current specification puts eight zero bytes there.

## The issue

The two hash inputs differ, so they give unrelated index sets. A stateful signature made under the current specification is checked by this verifier against the wrong index set and rejected. A signature made under the older padding is accepted by this verifier and rejected under the current text.

## Does it matter

Yes for anyone using this verifier to decide whether stateful signatures are valid under the current specification: it gives the wrong answer for the whole stateful path. The stateless path does not use this hash and is unaffected.

## What would fix it

Put eight zero bytes before the counter in the Rue stateful path, and update the declared specification revision.

## Words I introduce

None.

## Detailed write-up

This answers `ASK-002694`: yes, the pinned revision has drifted from the
verifier's behaviour in one validity-deciding place, while the other named
decisions still match.

## The drift

The Rue verifier declares its pin in the header of `puzzles/shrincs.rue`
(line 1, at `PIN-R1-impl-rue` commit
`fd732341731364bc2963dcf75276d983432d0a45`): specification revision
`a5891ec5`. Its stateful path derives the WOTS+C index set at line 131 by
hashing the seed block, the leaf address prefix, the grind type byte, the
message digest, **four** zero bytes, and the two-byte counter, then
truncating to 16 bytes.

The current pinned specification (`PIN-R1-bip`, `SHRINCS.md` lines
994-1022) defines the same grinding hash with **eight** zero bytes before
the counter, so the counter sits at a different offset in a longer input.
The four-byte form is exactly what the specification said at the revision
the verifier declares; the padding was widened after that revision, and
the verifier was not updated.

Because the hash inputs differ, the derived index sets are unrelated. A
stateful signature produced under the current specification carries a
counter chosen so the current hash yields a constant-sum index set; the
Rue verifier recomputes a different set from that counter, completes the
chains from the wrong indexes, and the recovered root does not match, so
it rejects. Symmetrically, a signature ground under the old padding
satisfies the Rue verifier and is rejected under the current text. The
disagreement covers the whole stateful path; the stateless path does not
use the grinding hash and is unaffected by this difference.

## What still matches

The other decisions the question names agree with the current text:

- Hash truncation: tweakable hashes are truncated to the first 16 bytes
  on both sides.
- WOTS checksum: maximum 480 over 32 message digits, encoded into three
  further chain indexes, most significant digit first; the stateful
  constant sum is 240 on both sides.
- Address layout: 22 bytes, height or layer, eight-byte index, type byte,
  then three four-byte payload words, with the same type values.
- Chain step count: a chain revealed at digit `d` is completed with
  `15 - d` further steps, each step tweaked by its step index.

## What would fix it

Change the four zero bytes before the counter in the Rue stateful path to
eight, and update the declared specification revision. Until then, the
verifier should not be treated as deciding stateful validity under the
current specification.

Static inspection only; nothing was built or executed.
