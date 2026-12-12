---
id: "SPC-net-node-p2mr-limits"
type: "spec-section"
title: "Stated limits of the SHRINCSNET P2MR branch"
summary: "The document lists what the branch does not do: no review of the new verifiers, no signing, PSBT or descriptor support in the node, P-521 checks about 30 times slower than secp256k1 with no weight adjustment, a slower path without 128-bit integers, a one-coin coinstats mismatch, and no fuzzing."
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
    lines: "300-319"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L300-L319"
links:
  - type: "part-of"
    target: "PIN-R1-net-node"
license: "MIT"
---

# Stated limits of the SHRINCSNET P2MR branch

Lines 300-319 of `doc/p2mr-pqc.md` state the branch's known limits.

- **Unreviewed.** The SHRINCS and P-521 verifiers are new. They were checked only against the SHRINCS draft's
  reference code and an independent Python P-521. SHRINCS has no finished security proof.
- **Verification only.** The node's wallet can pay to a P2MR address, but nothing in the node signs P2MR spends:
  no wallet, descriptor, PSBT or `signrawtransaction` support. The only signers are in the test framework.
- **Cost.** P-521 verification takes about 0.9 ms per signature, some 30 times a secp256k1 Schnorr check. A block full
  of them was estimated, not measured, at 15-20 CPU-seconds. SHRINCS takes about 0.1-0.6 ms. Validation weight
  charges every scheme the same 50 units. Builds without `unsigned __int128` are slower still.
- **Accounting.** After the Tripwire trips, `gettxoutsetinfo` counts the marker coin and the coinstats index does not.
- **Testing.** Fuzz targets and benchmarks do not cover the new code.
