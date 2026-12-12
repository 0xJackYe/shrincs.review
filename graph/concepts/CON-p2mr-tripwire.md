---
id: "CON-p2mr-tripwire"
type: "concept"
title: "P2MR Tripwire"
summary: "A consensus switch on SHRINCSNET: an output locked to a P-521 key that nobody holds. The first block that spends one proves P-521 is broken in practice, and from the next block on no spend may use the ECC leaf version. It does not protect funds itself; it makes later ECC shutdown expected."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
links:
  - type: "explains"
    target: "SPC-net-node-p2mr-tripwire"
  - type: "explains"
    target: "SPC-net-node-p2mr-ecc-leaf"
sources:
  - url: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md"
    accessed: "2026-12-12"
license: "MIT"
---

# P2MR Tripwire

**Idea.** Publish an output that only someone able to solve P-521 discrete logarithms can spend. Its key is derived
from a public hash, so no one knows the secret. A spend of it is public evidence that P-521, and with it ECC, has
fallen, and the rules react automatically.

**Mechanism on SHRINCSNET** (`SPC-net-node-p2mr-tripwire`):

- **The output.** The Tripwire is a P2MR output with two ECC-leaf `<K> OP_CHECKSIG` scripts. Anyone may pay to it.
- **The trigger.** Once P2MR is active, the first block that spends such an output trips it. That block may still
  contain ECC-leaf spends.
- **The effect.** Every later block on that chain is invalid if it spends through the ECC leaf version. The mempool
  drops and refuses such spends at once.
- **The record.** The node records the trip as a marker coin in the UTXO set, which a reorganization of the block
  removes.

**What it is not.** It does not stop a quantum attacker from taking ECC-only coins before the trip, and it needs the
attacker to cooperate by spending it. Its purpose is to make the shutdown of ECC-only spending part of the rules in
advance, so a later disabling soft fork takes nothing from anyone who followed the advice to keep a PQC leaf in every
output.

**Related.** Test networks can substitute a key they hold (`SPC-net-node-p2mr-signet`). Descriptors that build
ECC-only trees are the subject of FND-000271.
