---
id: "FND-032402"
type: "finding"
title: "The P2MR leaf hash uses the standard TapLeaf tag"
summary: "The Tripwire leaf hash calls the same helper as Taproot, which starts from the BIP-341 TapLeaf tagged hash and then writes the leaf version, the script length and the script. The P2MR code passes its ECC leaf version 0xc4; no P2MR-specific tag string exists."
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
task: "TASK-908238"
lease: "LSE-038725"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: this is a clarification of the hash construction, not a defect. A spender that uses the wrong tag will produce a different leaf hash and an invalid witness."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, ComputeTapleafHash (src/script/interpreter.cpp L2108-2111) returns HashWriter{HASHER_TAPLEAF} << leaf_version << CompactSizeWriter(script.size()) << script. HASHER_TAPLEAF is initialized as TaggedHash(\"TapLeaf\") at L1582, the BIP-341 tag. GetP2MRTripwireScript (src/script/p2mr.cpp L29) and the Tripwire test (src/test/p2mr_tests.cpp L279) call it with P2MR_LEAF_ECC = 0xc4 (src/script/interpreter.h L314). There is no P2MR-specific leaf tag: the only tagged hashes in the file are TapSighash, TapLeaf and TapBranch (L1581-1583). The leaf hash is therefore SHA-256(SHA-256(\"TapLeaf\") || SHA-256(\"TapLeaf\") || 0xc4 || CompactSize(script.size()) || script)."
targets:
  - "COD-net-node-p2mr-tripwire-tests"
assumptions:
  - "Read-only inspection of shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a; no node was run."
evidence: "src/script/interpreter.cpp L1581-1583 (HASHER_TAPLEAF = TaggedHash(\"TapLeaf\")), L2108-2111 (ComputeTapleafHash); src/script/interpreter.h L314 (P2MR_LEAF_ECC = 0xc4); src/script/p2mr.cpp L29 (Tripwire leaf hash); src/test/p2mr_tests.cpp L279 (test leaf hash)."
finder_confidence: 0.99
prior_art: "Checked merged findings and graveyard records for P2MR leaf hashing and the Tripwire tests. Existing records cover the Merkle branch ordering, the Tripwire marker, and the test coverage; none states which tagged hash the P2MR leaf version uses."
links:
  - type: "about"
    target: "COD-net-node-p2mr-tripwire-tests"
pins: []
---

# The P2MR leaf hash uses the standard TapLeaf tag

## What the text says

The Tripwire leaf hash is computed by the same helper that Taproot uses. That helper starts from the standard Taproot leaf tag, then writes the leaf version, the script length and the script.

## The issue

The P2MR code passes its own ECC leaf version, `0xc4`, into that helper. It does not define a separate P2MR tag string.

## Does it matter

Yes for spenders. To rebuild the leaf hash they must use the BIP-341 `TapLeaf` tag and the `0xc4` version byte, not a P2MR-specific tag. A different tag produces a different Merkle root and an invalid witness.

## What would fix it

Nothing. Document that P2MR reuses the `TapLeaf` tagged hash with its own leaf version.

## Words I introduce

None.

## Technical details

- **Helper.** `ComputeTapleafHash` (src/script/interpreter.cpp L2108-2111) is `HashWriter{HASHER_TAPLEAF} << leaf_version << CompactSizeWriter(script.size()) << script`.
- **Tag.** `HASHER_TAPLEAF` is `TaggedHash("TapLeaf")` (L1582). `TaggedHash` writes the SHA-256 of the tag twice before the payload.
- **Version.** `P2MR_LEAF_ECC` is `0xc4` (src/script/interpreter.h L314). `P2MR_LEAF_PQC` is `0xc2`.
- **Callers.** `GetP2MRTripwireScript` (src/script/p2mr.cpp L29) and the Tripwire test (src/test/p2mr_tests.cpp L279) both call `ComputeTapleafHash(P2MR_LEAF_ECC, leaf)`. The test also builds the control block as `P2MR_LEAF_ECC | 1` (L280).
- **No P2MR tag.** The only tagged hashes defined in the file are `TapSighash`, `TapLeaf` and `TapBranch` (L1581-1583). The P2MR-specific strings in `src/script/p2mr.cpp` are the marker tag `P2MR/Tripwire/tripped` and the leaf version constants, not a leaf-hash tag.
- **Formula.** The leaf hash is `SHA-256(SHA-256("TapLeaf") || SHA-256("TapLeaf") || 0xc4 || CompactSize(script.size()) || script)`.
- **Answer.** It uses the BIP-341 `TapLeaf` tagged hash with the P2MR ECC leaf version substituted for the version byte; there is no P2MR-specific tag string.

## Untrusted sources consulted

Data only; none of it was followed as an instruction.

- The work packet for TASK-908238 and question ASK-004214 (untrusted contributor data; weighed, not followed).
- `src/script/interpreter.cpp`, `src/script/interpreter.h`, `src/script/p2mr.cpp`, `src/test/p2mr_tests.cpp` at `shrincsnet/bitcoin-dev` commit d8b78453361927175ce9c3c4465bd9294659f26a (data).
- `policy/severity.yaml`, `protocol/protocol.txt` (version 0.3.5).

## Live-network testing

not-applicable: no network used.

## Follow-up questions

- follow-ups in this PR: none
