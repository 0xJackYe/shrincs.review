---
id: "SPC-net-node-p2mr-choices"
type: "spec-section"
title: "Choices the SHRINCSNET branch makes where the design post is silent"
summary: "The branch's own answers where the design post is open: P-521 Schnorr with SHA-512 tags, leaf versions 0xc2 and 0xc4, bitmask key types, a sequential hybrid combiner, a mandatory hash type, an empty SHRINCS context, 6000-byte elements, 50 weight per check, and SHRINCS draft f6ec72b."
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
    lines: "271-298"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L271-L298"
links:
  - type: "part-of"
    target: "PIN-R1-net-node"
  - type: "depends-on"
    target: "SPC-net-node-p2mr-pqc-leaf"
  - type: "depends-on"
    target: "SPC-net-node-p2mr-ecc-leaf"
license: "MIT"
---

# Choices the SHRINCSNET branch makes where the design post is silent

Lines 271-298 of `doc/p2mr-pqc.md` list the open questions of the design post and the answer the branch picked for
each, so that other implementations know what is a branch choice and not a requirement of any source.

- **Cryptography.** Schnorr over P-521, carried over from BIP 340 with SHA-512 tagged hashes. SHRINCS from the draft at
  commit `f6ec72b`, signing with an empty context.
- **Encoding.** Leaf versions `0xc2` (PQC) and `0xc4` (ECC). PQC key types are a bitmask (`0x01`, `0x03`, `0x07`). The
  hash type is always present in the PQC leaf. `key_version` is the key type in `0xc2`, and 0 or `0x06` in `0xc4`.
- **Combination.** Hybrid signatures use a sequential combiner, weakest first (`CON-sequential-combiner`). secp256k1
  appears only as the weakest part of a hybrid.
- **Resources.** 6000-byte elements in the PQC leaf, and 50 validation weight per check for every scheme.
- **Tripwire.** Trigger, timing and key derivation (`SPC-net-node-p2mr-tripwire`).
- **One-leaf trees.** Anyone can spend them, labelled "as in BIP 360 0.12"; FND-000287 records that BIP 360 0.13.0
  dropped that rule.
- **Relation to CHECKSIGMUX.** The PQC leaf follows the CHECKSIGMUX conventions (type byte, mandatory hash type,
  `key_version`, 6000-byte elements) with type `0x01` for SHRINCS. It does not define `0x02`, which CHECKSIGMUX's
  companion gives to BIP 340 (`CON-checksigmux`).
