---
id: "SPC-net-node-p2mr-overview"
type: "spec-section"
title: "SHRINCSNET P2MR document: scope, sources and status"
summary: "The node's design document introduces a soft fork, active on no network by default, that adds P2MR outputs with a SHRINCS-based PQC leaf version, a P-521 ECC leaf version and a Tripwire. It names its sources, calls itself an unreviewed test-network prototype and requires a signet reset."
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
    lines: "1-28"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L1-L28"
links:
  - type: "part-of"
    target: "PIN-R1-net-node"
license: "MIT"
---

# SHRINCSNET P2MR document: scope, sources and status

The opening section of `doc/p2mr-pqc.md` (lines 1-28) sets out what the branch is and where its rules come from.

- **Scope.** A soft fork that no network activates by default. It adds four things: the P2MR output type (cited as
  BIP 360), a post-quantum leaf version, an ECC leaf version over P-521, and the Tripwire that can switch the ECC leaf
  version off.
- **Sources.** The design is a Delving Bitcoin post of 7 December 2026, as edited on 8 December to add secp256k1 as
  the weakest part of hybrid keys. secp256k1 never appears alone.
- **Signet reset.** Adding the secp256k1 hybrids changed rules from P2MR's activation height (type `0x07` and
  98-byte ECC keys were unknown types before). A signet that ran the earlier rules has to restart from a new genesis
  or challenge.
- **Status.** The post is a sketch. Where it leaves a choice open, the document states the branch's own answer
  (`SPC-net-node-p2mr-choices`). The code is a prototype for test networks that nobody has reviewed.
