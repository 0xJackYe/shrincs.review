---
id: "CON-sequential-combiner"
type: "concept"
title: "Sequential signature combiner (hybrid keys)"
summary: "Combining schemes in one key: they sign weakest first, each over the message plus every earlier signature. Replacing a part then needs the keys of all stronger schemes, so the hybrid is as strong as its strongest unbroken part. SHRINCSNET uses it for key types 0x03 and 0x07 and 98-byte P-521 keys."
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
    target: "SPC-net-node-p2mr-pqc-leaf"
  - type: "explains"
    target: "SPC-net-node-p2mr-ecc-leaf"
sources:
  - url: "https://delvingbitcoin.org/t/separate-leaf-types-for-ecc-and-pqc-scripts/3288"
    accessed: "2026-12-12"
  - url: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md"
    accessed: "2026-12-12"
license: "MIT"
---

# Sequential signature combiner (hybrid keys)

**Construction.** For schemes S1 (weakest) to Sn (strongest) and message `m`: `σ1 = S1.sign(m)`,
`σ2 = S2.sign(m ‖ σ1)`, and so on to `σn = Sn.sign(m ‖ σ1 ‖ … ‖ σn−1)`. The signature is `σ1 ‖ … ‖ σn`. A verifier
checks every part, usually weakest first, and rejects at the first failure.

**Property.** Every stronger signature covers the weaker signature bytes, so replacing `σi` needs the keys of
`Si+1 … Sn`. An attacker who breaks every scheme but the strongest still cannot forge. A partial break of the strongest
(for SHRINCS, reuse of a one-time leaf) still needs a weaker scheme's key to make a matching earlier part.

**On SHRINCSNET** (`SPC-net-node-p2mr-pqc-leaf`, `SPC-net-node-p2mr-ecc-leaf`):

| Key | Signature |
|:--|:--|
| `0x03` | P-521(`m`) ‖ SHRINCS(`m ‖ e`) |
| `0x07` | BIP340(`m`) ‖ P-521(`m ‖ k`) ‖ SHRINCS(`m ‖ k ‖ e`) |
| 98-byte ECC key | BIP340(`m`) ‖ P-521(`m ‖ k`) |

`m` commits to the key type through `key_version`, so parts cannot move between key types.

**Contrast.** A parallel combiner, where each scheme signs `m` alone, lets an attacker who breaks one scheme swap that
part freely. That is witness malleability; it does not forge.
