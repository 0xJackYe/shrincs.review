---
id: "SPC-net-node-p2mr-ecc-leaf"
type: "spec-section"
title: "SHRINCSNET ECC leaf version 0xc4: P-521 and P-521+secp256k1 keys"
summary: "Leaf version 0xc4 is BIP 342 with P-521 in place of secp256k1. A 66-byte key is P-521 (key_version 0); a 98-byte key adds an x-only secp256k1 key (key_version 0x06), signed weakest first. Other sizes are unknown types. Elements stay at 520 bytes, and no key here is post-quantum."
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
    lines: "142-165"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L142-L165"
links:
  - type: "part-of"
    target: "PIN-R1-net-node"
  - type: "depends-on"
    target: "SPC-net-node-p2mr-spending"
  - type: "depends-on"
    target: "SPC-net-node-p521-schnorr"
license: "MIT"
---

# SHRINCSNET ECC leaf version 0xc4: P-521 and P-521+secp256k1 keys

Lines 142-165 of `doc/p2mr-pqc.md` define the ECC leaf version.

- **Key types by size, as in BIP 342.** 66 bytes is an x-only P-521 key; 98 bytes is a P-521 key followed by an
  x-only secp256k1 key. Any other non-zero size is an unknown type.
- **Signatures.** 132 bytes for P-521, and 196 for the hybrid: a BIP 340 signature of the message, then a P-521
  signature of the message followed by that BIP 340 signature. Either may carry one extra hash type byte, which must
  not be `0x00`, as in BIP 342.
- **`key_version`.** 0 for 66-byte keys and `0x06` (the P-521 and secp256k1 bits) for 98-byte keys, so a signature
  never transfers between the two forms.
- **Limits.** Stack elements stay at 520 bytes. Relay policy caps them at 197 (`SPC-net-node-p2mr-standardness`).
- **Design intent.** No key here is post-quantum, and no PQC key is P-521 alone, so the Tripwire can turn off every
  ECC-only spending path at once (`SPC-net-node-p2mr-tripwire`). Every output is expected to have a PQC leaf as well.
