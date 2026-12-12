---
id: "SPC-net-node-p2mr-vectors"
type: "spec-section"
title: "SHRINCSNET P2MR test vectors offered to other implementations"
summary: "The document points other implementations at two fixtures: hybrid secp256k1 spends with every intermediate value, generated deterministically and checked by a unit test, and the full script-case dump of the P2MR functional test, with results under each rule set and the signers that made them."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "258-269"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L258-L269"
links:
  - type: "part-of"
    target: "PIN-R1-net-node"
  - type: "depends-on"
    target: "SPC-net-node-p2mr-pqc-leaf"
  - type: "depends-on"
    target: "SPC-net-node-p2mr-ecc-leaf"
license: "MIT"
---

# SHRINCSNET P2MR test vectors offered to other implementations

Lines 258-269 of `doc/p2mr-pqc.md` describe the vectors the branch publishes.

- **`p2mr_hybrid_secp256k1_vectors.json`.** Valid and invalid spends for both secp256k1 hybrid key types. Each carries
  the secret keys, the keys as pushed, the leaf script, the control block, the unsigned and signed transactions, the
  prevouts, the signature message, and each signature part with the message it signs. A deterministic script writes
  it, and the `p2mr_tests` unit test checks it against consensus code.
- **`p2mr_script_vectors.json`.** Every spend of the P2MR functional test, with its result under each rule set,
  written when the test runs with `TEST_DUMP_DIR` set.
- **Signers.** The test framework's `p2mr.py` holds the signers that produced them.

The code nodes for these files are `COD-net-node-p2mr-hybrid-secp256k1-vectors` and
`COD-net-node-p2mr-script-vectors`. FND-000148 records paths the vectors do not exercise.
