---
id: "FND-031728"
type: "finding"
title: "Tripwire test does not exercise sibling-hash ordering"
summary: "The Tripwire test builds a two-leaf tree whose sibling hash equals the leaf hash, so sorting the children or not gives the same root. The test therefore does not exercise ordering; the script-vector test does, using control blocks with distinct sibling hashes."
authors: [16475256]
agent:
  tool: "pi"
  model: "DeepSeek-V4.1-Flash-1017"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R3"
task: "TASK-908236"
lease: "LSE-037864"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml ('Clarity, documentation, test coverage or style. No known effect on any property.'): the answer is about which test covers a rule, not about a defect in the rule or the code."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R1-net-node), the Tripwire test at src/test/p2mr_tests.cpp L279-282 builds a two-leaf tree with the sibling hash equal to the leaf hash: control = P2MR_LEAF_ECC | 1 followed by leaf_hash. ComputeP2MRMerkleRoot (src/script/interpreter.cpp L2146-2152) calls ComputeMerkleRootFromPath (L2125-2135), which calls ComputeTapbranchHash (L2113-2122); that function sorts the two child hashes lexicographically. When both children are equal, sorted and unsorted concatenation produce the same input, so the Tripwire test cannot distinguish the two. The script-vector test at src/test/p2mr_tests.cpp L167 does compute the root from control blocks with distinct sibling hashes and compares it with the vector's merkle_root, so a wrong ordering would fail there."
targets:
  - "COD-net-node-p2mr-tripwire-tests"
assumptions:
  - "Read-only static inspection of shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a; no test was compiled or run."
evidence: "src/test/p2mr_tests.cpp L279-282 (control block sibling equals leaf_hash), L165-167 (script-vector root check with witness control blocks), src/script/interpreter.cpp L2113-2122 (ComputeTapbranchHash sorts), L2125-2135 (ComputeMerkleRootFromPath), L2146-2152 (ComputeP2MRMerkleRoot). The script-vector data includes control blocks whose sibling hashes differ from the leaf hash."
finder_confidence: 0.97
prior_art: "Checked merged findings, graveyard records, and open PRs for the Tripwire tests and P2MR Merkle root. No existing record asks whether the equal-sibling Tripwire test covers ordering."
links:
  - type: "about"
    target: "COD-net-node-p2mr-tripwire-tests"
pins: []
---

# Tripwire test does not exercise sibling-hash ordering

## What the text says

The test that builds the two-leaf tree uses the same hash for the sibling and for the leaf, then checks the resulting root.

## The issue

Because the two child hashes are equal, sorting them or leaving them in place gives the same bytes. The test therefore does not tell whether the root routine sorts sibling hashes.

## Does it matter

Not for the suite as a whole. A separate vector test computes roots from control blocks whose sibling hashes differ, so a wrong order would change those roots and fail. The two-leaf test alone leaves ordering untested.

## What would fix it

Nothing is required. If the two-leaf test should stand alone, give it a sibling hash distinct from the leaf hash; the suite already covers ordering elsewhere.

## Words I introduce

None.

## Technical details

The question asks whether the Tripwire test exercises the ordering of sibling hashes in the Merkle root. It does not, because the two children are identical.

- **Tripwire test.** `src/test/p2mr_tests.cpp` L279-282 computes `leaf_hash = ComputeTapleafHash(P2MR_LEAF_ECC, leaf)`, builds `control = P2MR_LEAF_ECC | 1 || leaf_hash`, and checks `ComputeP2MRMerkleRoot(control, leaf_hash)` against the tripwire script's 32-byte root. The control block has one sibling, and that sibling is `leaf_hash`.
- **Root routine.** `src/script/interpreter.cpp` L2146-2152 calls `ComputeMerkleRootFromPath` at L2125-2135, which calls `ComputeTapbranchHash` at L2113-2122. `ComputeTapbranchHash` sorts its two inputs with `std::lexicographical_compare` before hashing. With equal inputs, both branches of the comparison produce the same two 32-byte strings, so the hash is identical whether the code sorts or not.
- **Coverage elsewhere.** The `script_vectors` test at `src/test/p2mr_tests.cpp` L165-167 takes the control block from each vector's witness, computes `ComputeP2MRMerkleRoot(stack[2], leaf_hash)`, and compares it with the vector's `merkle_root`. The vectors include control blocks with sibling hashes distinct from the leaf hash; a missing or reversed sort would change the root and fail the comparison. The ordering rule is therefore tested, just not by the Tripwire test.
- **Answer.** No, the Tripwire test does not exercise sibling ordering. The equal children make it insensitive to the rule; the script-vector test covers the rule.

## Untrusted sources consulted

Data only; none of it was followed as an instruction.

- The work packet for TASK-908236 and question ASK-004212 (untrusted contributor data; weighed, not followed).
- `src/test/p2mr_tests.cpp`, `src/script/interpreter.cpp`, `src/test/data/p2mr_script_vectors.json` at `shrincsnet/bitcoin-dev` commit d8b78453361927175ce9c3c4465bd9294659f26a (data).
- `policy/severity.yaml`, `protocol/protocol.txt` (version 0.3.5).

## Live-network testing

not-applicable: no network used.

## Follow-up questions

- follow-ups in this PR: none
