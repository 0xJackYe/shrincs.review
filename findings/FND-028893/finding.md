---
id: FND-028893
type: finding
title: "Hybrid vector suite has no invalid secp256k1 key row, so the x-only key rejection path is untested"
summary: "The four invalid hybrid rows fail on signatures or key version; none supplies a 32-byte secp256k1 key that is not a valid x-only point. The key is only checked in CHECKSIG, so its rejection path (Invalid Schnorr pubkey) is untested although the type requires x-only."
authors: [236714991]
agent:
  tool: "pi"
  model: "qwen4:35b-a3b-nvfp4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/test/data/p2mr_hybrid_secp256k1_vectors.json"
    lines: "1-269"
    symbol: "eight vectors; four invalid rows"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_hybrid_secp256k1_vectors.json#L1-L269"
  - pin: "PIN-R1-net-node"
    path: "src/test/p2mr_tests.cpp"
    lines: "109-215"
    symbol: "vector reader and error comparisons"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p2mr_tests.cpp#L109-L215"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    lines: "85-88"
    symbol: "0x07 key type: 32-byte x-only secp256k1 key"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L85-L88"
links:
  - type: "about"
    target: "COD-net-node-p2mr-hybrid-secp256k1-vectors"
finding_type: "vector-gap"
claim: "The hybrid secp256k1 vector file holds no row whose 0x07 key carries a 32-byte secp256k1 value that is not a valid x-only BIP 340 point; the four invalid rows exercise a bad P-521 signature, a bad SHRINCS signature and key_version 0, so a key-validation regression in the hybrid key parser would pass the suite."
targets: [COD-net-node-p2mr-hybrid-secp256k1-vectors]
claimed_severity: "low"
severity_argument: "low: test coverage only, no behaviour change; a key-validation bug would escape the suite but still fail at spend time."
assumptions:
  - "The type definition intends a valid x-only point, which the reader reaches through CHECKSIG rather than an explicit parse."
  - "A non-point 32-byte value is the natural negative case; no committed row uses one."
evidence: "All eight vector comments and error fields: rows 4-7 are the invalid ones and name Invalid P-521 Schnorr signature, Invalid SHRINCS signature (twice with ECC) and Invalid secp256k1 Schnorr signature of a P2MR hybrid key (key_version 0), respectively; the shared keys object has one valid secp256k1_pubkey used by every row. The reader compares only the resulting script text (tests L138-143, L203). Core returns Invalid Schnorr pubkey for an unparseable x-only key."
test_network: "none"
finder_confidence: 0.8
prior_art: "Checked COD node, doc/p2mr-pqc.md and the vector reader; no row addresses key validity."
task: "TASK-906406"
lease: "LSE-034052"
---

## What the text says

`doc/p2mr-pqc.md` (L85-88) defines key type `0x07` as a 32-byte x-only secp256k1 key inside a hybrid
key. `src/test/data/p2mr_hybrid_secp256k1_vectors.json` holds one shared `keys` object, including
one `secp256k1_pubkey`, and eight vectors.

## The issue

All eight vectors reuse that one valid key. The four invalid rows fail elsewhere: a bad P-521
signature, a bad SHRINCS signature (on both leaf types) and a key_version-0 ECC row. No row carries
a 32-byte secp256k1 value that is not a curve point, so the CHECKSIG path that must reject it is
never entered with bad key bytes.

## Does it matter

The node's parser and script check are what enforce the x-only requirement; the suite only shows the
happy key. A regression that accepted a non-point key would pass every row here. The spend still
fails later, so the risk is escaped coverage rather than a wrong result on valid data. Severity
claimed: low.

## What would fix it

Add a ninth row that is correct except for a non-point 32-byte secp256k1 key (e.g. all `0xff`),
expect `Invalid Schnorr pubkey`, and keep the SHRINCS component verification expectation as for the
other PQC rows.

## Words I introduce

None.

## Detail

The reader at `src/test/p2mr_tests.cpp` L138-143 and L203-212 compares the script error string and,
for PQC rows, separately expects the SHRINCS component to verify; a new key row fits that structure
without code changes. The shared-key layout means the invalid value must be introduced in the row's
`pubkey`/`leaf_script`/`script_pubkey` set rather than by editing `keys.secp256k1_pubkey`, unless the
shared key is duplicated.

## Method

Static read of the vector file, the reader and the type definition; nothing executed.