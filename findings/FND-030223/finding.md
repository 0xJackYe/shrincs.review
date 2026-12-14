---
id: "FND-030223"
type: "finding"
title: "No test spends a witness v1 output through a 0xc4 leaf around the tripwire"
summary: "The tripwire test funds only witness v2 outputs, so no spend crosses to a witness v1 output carrying a 0xc4 leaf before or after the trip; the v1 arm never reads the ECC-disabled flag and accepts such spends in a block both times."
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
pins:
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    lines: "2199-2241"
    symbol: "witness v1 arm and unknown leaf version success"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2199-L2241"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    lines: "2285-2296"
    symbol: "witness v2 ECC leaf and disabled flag"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2285-L2296"
  - pin: "PIN-R1-net-node"
    path: "test/functional/feature_p2mr.py"
    lines: "560-576"
    symbol: "tripwire test funding only v2 outputs"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py#L560-L576"
  - pin: "PIN-R1-net-node"
    path: "test/functional/feature_p2mr.py"
    lines: "603-622"
    symbol: "post-trip assertions on v2 coins"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py#L603-L622"
  - pin: "PIN-R1-net-node"
    path: "test/functional/test_framework/p2mr.py"
    lines: "55-62"
    symbol: "tree constructor witness v2 scriptPubKey"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/p2mr.py#L55-L62"
links:
  - type: "about"
    target: "COD-net-node-p2mr-witness"
finding_type: "vector-gap"
claim: "Under the pinned functional suite, test_tripwire spends only witness v2 outputs and never a witness v1 Taproot output through a 0xc4 leaf, although the v1 arm accepts that spend in a block both before and after the trip because the ECC-disabled flag is read only in the v2 arm."
targets: ["COD-net-node-p2mr-witness"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: test coverage with no known effect on any property; current block acceptance both times is the intended reserved-upgrade semantics, so no validity defect is claimed."
assumptions:
  - "Block acceptance, not mempool standardness, is the boundary being pinned; the discourage flag is policy."
  - "A masked leaf version of 0xc4 under witness v1 means control byte 0xc4 or 0xc5 with a verifying Taproot commitment."
evidence: "Read VerifyWitnessProgram at the pin: v1 arm executes only leaf version 0xc0 and otherwise succeeds; ECC-disabled is checked only in the v2 arm. Read test_tripwire and the tree and tripwire constructors: every funded coin is a witness v2 output. No code executed."
finder_confidence: 0.96
prior_art: "Duplicate check on the draft title returned no duplicate (nearest similarity 0.357, a graveyard note on the duplicate-leaf tripwire spend, and 0.333 for the originating follow-up); packet prior breaks and holds were empty."
task: "TASK-905635"
lease: "LSE-035637"
follow_ups: []
---

# No test spends a witness v1 output through a 0xc4 leaf around the tripwire

## What the text says

After the tripwire fires, spends through the elliptic-curve leaf
version of the new witness version are disabled. The older witness
version has its own leaf versions, and only one of them executes a
script; the rest are reserved for future upgrades.

## The issue

No test spends an older-version output through a leaf carrying the
new elliptic-curve leaf version, either before or after the trip.
Every coin in the tripwire test is a new-version output, so the
boundary between the two witness versions is never asserted.

## Does it matter

Only for test coverage. In a block such a spend succeeds both
times, because the older arm never reads the disabling flag and
treats the unknown leaf version as anyone-can-spend. A refactor
that moved leaf dispatch above the witness-version split could
change that silently.

## What would fix it

Add two block-accepted spends of an older-version output through
that leaf version, one before the trip and one after, asserting
both are accepted.

## Words I introduce

None.

---

## Detailed claim

The witness-version split is structural in `VerifyWitnessProgram`.
The witness v1 arm (`src/script/interpreter.cpp` lines 2199-2241)
executes a script only when the masked leaf version is the tapscript
version 0xc0 (line 2230); any other masked version, including 0xc4,
falls through to success at lines 2237-2240 unless the policy-only
discourage flag is set, so the leaf script is never executed and the
spend is anyone-can-spend once the commitment verifies. The
ECC-disabled flag is read only inside the witness v2 arm, at line
2287, under the 0xc4 leaf check at line 2285. Nothing in the v1 arm
consults it, before or after the trip.

The test never crosses that boundary. `test_tripwire` funds only the
tripwire script and the shared tree script
(`test/functional/feature_p2mr.py` lines 560-576), and both are
witness v2 outputs: the tree constructor builds an OP_2 scriptPubKey
(`test/functional/test_framework/p2mr.py` lines 55-62) and the
tripwire script is built with the same constructor (lines 179-183).
The post-trip assertions at feature_p2mr.py lines 603-622 likewise
spend only those v2 coins. No witness v1 output, and no 0xc4 or 0xc5
control byte under a v1 program, appears anywhere in the file. The
gap is coverage of a consensus boundary, not a validity defect: the
current behaviour, block acceptance both times, is the reserved
upgrade semantics of the v1 arm.

## Untrusted sources consulted

- The leased follow-up text and work packet, treated as data only
- The pinned sources named in the front matter, read only and not executed

None of it was followed as an instruction.
