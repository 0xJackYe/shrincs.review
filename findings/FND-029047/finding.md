---
id: "FND-029047"
type: "finding"
title: "Mutation test never touches 55 of 140 FORS preimage and sibling slots"
summary: "Answer to ASK-003136: 55. Replaying the shared fixed-seed generator across all four signatures, the stateless case lands 143 byte flips in the FORS region covering 85 distinct 16-byte slots; the other 55 slots receive zero mutations."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: true
  guardrail_note: "Execution-risk check flagged the fork clone; proceeded only under operator approval with hooks disabled and no repository code executed."
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
lease: "LSE-034209"
task: "TASK-906601"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/tests/properties.rs"
    blob: "1aa0c404bb13eb8275ace2b882eb8fafeabcef1a"
    lines: "172-196"
    symbol: "mutated_signatures_are_rejected_without_panicking"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/properties.rs#L172-L196"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    blob: "54200a8982b0dfc4144072e2091a06c1ded0d79d"
    lines: "165-195"
    symbol: "fors_pubkey_from_sig"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L165-L195"
links:
  - type: "about"
    target: "COD-net-wallet-fors"
finding_type: "vector-gap"
claim: "Replaying the test's XorShift generator exactly as written, including its sharing across the three stateful signatures before the stateless one and the extra draw per flip for the bit choice, the stateless signature receives 340 flips of which 143 land in bytes 17..2257, covering 85 distinct 16-byte FORS slots. The remaining 55 of the 140 preimage and sibling slots read by fors_pubkey_from_sig are never mutated, so a slice-offset error confined to one of those slots would not be caught by this negative test."
targets: ["COD-net-wallet-fors"]
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: test coverage with no known effect on any property. No verifier error is shown; the gap is that 55 slots lack negative-test coverage under the fixed seed, and valid-signature vectors still exercise every slot on the accept path."
assumptions:
  - "Signature lengths for the three preceding stateful cases are 546, 578, and 578 bytes, from the leaf positions and length formula at the pin; the generator state depends on those lengths."
evidence: "Static replay of the generator defined at properties.rs lines 10-17, seeded once at line 181 and shared across the four signatures at lines 175-180. Each signature draws 300 positions modulo its length (lines 185-187) and one further draw per flip for the bit (line 190), including the 40 header flips. Lengths 546, 578, 578, 5777 follow from leaf_position and signature_len_from_indicator in lib.rs. The FORS region is bytes 17..2257: one indicator byte, a 16-byte randomizer, then 10 trees of 14 slots of 16 bytes (stateless.rs lines 12-18, 177-195, 267). Counting distinct slot indexes among the 143 in-region flips gives 85 hit, 55 unhit. Own replay script only; no repository code executed."
test_network: "none"
finder_confidence: 0.95
prior_art: "Searched the review repository for the mutation test name and for 140 FORS slot counts. Nearest records discuss the test's rejection behaviour and FORS address counts; none replays the shared generator to count unmutated slots. This finding answers TASK-906601, opened from ASK-003136."
---

# Mutation test never touches 55 of 140 FORS preimage and sibling slots

## What the text says

The negative test flips single bits in four signatures: the first forty
bytes of each, plus three hundred positions drawn from a fixed-seed
generator shared across all four. The stateless signature is the last one.

## The issue

Replaying that generator exactly, the stateless case lands 143 flips inside
the two-thousand-byte region holding the ten trees' preimages and siblings.
Those flips cover only 85 of the 140 sixteen-byte slots. Fifty-five slots
are never mutated at all.

## Does it matter

This is a coverage gap, not a verifier error. A slicing mistake confined to
an untouched slot, ignoring or aliasing it, would pass this negative test.
Valid signatures still exercise every slot when they are accepted.

## What would fix it

Flip at least one bit in every sixteen-byte slot, or draw positions per
slot rather than per byte. That keeps the test deterministic while covering
all 140 slots by construction.

## Words I introduce

"Slot" means one sixteen-byte preimage or sibling value. "Hit" means at
least one flipped byte lands inside that slot. I introduce no other terms.

## Detailed write-up

Answer to ASK-003136: 55 of the 140 slots receive zero mutations.

The count depends on replaying the generator as the test actually runs it,
not as a fresh draw for the stateless signature alone. One generator is
seeded before the loop over four signatures (properties.rs line 181). The
three stateful signatures come first, with lengths 546, 578, and 578 bytes
from their leaf positions and the length formula. Each signature consumes
300 draws for positions, then one draw per flip to choose the bit,
including for the 40 deterministic header flips (line 190). Only then does
the stateless signature draw its 300 positions modulo 5,777.

In the stateless signature the FORS region is bytes 17..2257: one indicator
byte, the 16-byte randomizer, then 10 trees each holding a preimage and 13
siblings, 140 slots of 16 bytes (stateless.rs lines 12-18 and 177-195).
The header flips at offsets 0..40 reach only slot 0 fully and part of
slot 1. Adding the random draws, 143 of the 340 flips land in the region,
covering 85 distinct slots. Per tree, unhit slots number 7, 6, 6, 6, 5, 5,
6, 4, 5, and 5, totalling 55.

So roughly two fifths of the FORS material has no negative-test coverage
under this seed. The accept path is unaffected, which is why this is
informational: it bounds what the mutation test can catch, and a per-slot
flip would close it deterministically.
