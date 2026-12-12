---
id: "SPC-net-node-p2mr-signet"
type: "spec-section"
title: "Running a SHRINCSNET-style signet: activation and test Tripwire key"
summary: "P2MR is a buried deployment that activates nowhere by default. A signet sets the height on every node with testactivationheight, and can replace the Tripwire key with one it holds through testp2mrtripwirekey; both change consensus, so all nodes must agree. A demo script spends every key type."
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
    lines: "222-256"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L222-L256"
links:
  - type: "part-of"
    target: "PIN-R1-net-node"
  - type: "depends-on"
    target: "SPC-net-node-p2mr-tripwire"
license: "MIT"
---

# Running a SHRINCSNET-style signet: activation and test Tripwire key

Lines 222-256 of `doc/p2mr-pqc.md` explain how to run a network with these rules.

- **Activation.** `p2mr` is a buried deployment at no height on any network. Each node sets it, for example with
  `testactivationheight=p2mr@1`. Nodes without the option, or without the branch, do not enforce the rules and follow
  the chain only while miners do, which is what makes it a soft fork.
- **Observability.** `getdeploymentinfo` shows the deployment and the `P2MR` flag. `P2MR_ECC_DISABLED` joins the
  mempool and block flags once the Tripwire trips.
- **Test Tripwire key.** `testp2mrtripwirekey` replaces the Tripwire's key with one whose secret the operator holds,
  so the Tripwire can be tripped on purpose. It changes consensus, so it must be set on every node or none.
- **Demo.** `contrib/p2mr/demo.py` pays a P2MR output from the node's wallet and spends it through each key type,
  using the test framework's signers.
