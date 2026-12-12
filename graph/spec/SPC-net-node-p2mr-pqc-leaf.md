---
id: "SPC-net-node-p2mr-pqc-leaf"
type: "spec-section"
title: "SHRINCSNET PQC leaf version 0xc2: key types, signature layout and sizes"
summary: "Leaf version 0xc2 is BIP 342 tapscript whose keys start with a scheme bitmask: 0x01 SHRINCS, 0x03 adding P-521, 0x07 adding secp256k1. Other types are unknown and succeed. Signatures end in a mandatory hash type, sign the sighash with key_version set to the type, and may be up to 6000 bytes."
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
    lines: "77-140"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L77-L140"
links:
  - type: "part-of"
    target: "PIN-R1-net-node"
  - type: "depends-on"
    target: "SPC-net-node-p2mr-spending"
  - type: "depends-on"
    target: "SPC-net-node-p521-schnorr"
license: "MIT"
---

# SHRINCSNET PQC leaf version 0xc2: key types, signature layout and sizes

Lines 77-140 of `doc/p2mr-pqc.md` define the post-quantum leaf version.

| Key type | Parts | Key size | Signature size (with hash type) |
|:--|:--|:--|:--|
| `0x01` | SHRINCS | 49 | 549-5778 |
| `0x03` | SHRINCS, P-521 | 115 | 681-5910 |
| `0x07` | SHRINCS, P-521, secp256k1 | 147 | 745-5974 |

- **The type byte is a bitmask** of schemes. A defined type with the wrong size fails the script even with an empty
  signature. Any other type is an unknown key type that succeeds for a non-empty signature, as in BIP 342, and is
  non-standard. An empty key fails.
- **The hash type byte is always present** and is not `0x00`, because SHRINCS signature sizes vary.
- **The signature message** is BIP 342's with `key_version` set to the key type, so a signature for one type is never
  valid for another.
- **Hybrid signatures** go weakest first, and each part signs the message plus all earlier parts
  (`CON-sequential-combiner`). The first failing part names the error.
- **Element limit.** Stack elements and pushes may be 6000 bytes, against 520 in tapscript. The largest signature is
  5974 bytes.
