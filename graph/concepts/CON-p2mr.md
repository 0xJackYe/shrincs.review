---
id: "CON-p2mr"
type: "concept"
title: "Pay-to-Merkle-Root (P2MR)"
summary: "An output type (BIP 360, witness version 2) whose 32-byte program is the Merkle root of a script tree, with no internal key and so no key path: every spend reveals a leaf and its path. SHRINCSNET uses it as the carrier for its PQC (0xc2) and ECC (0xc4) leaf versions."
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
    target: "SPC-net-node-p2mr-spending"
  - type: "explains"
    target: "SPC-net-node-p2mr-overview"
  - type: "explains"
    target: "SPC-net-node-p2mr-standardness"
sources:
  - url: "https://github.com/bitcoin/bips/blob/59520473c15be207f36155a0c83f0351de260436/bip-0360.mediawiki"
    accessed: "2026-12-12"
  - url: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md"
    accessed: "2026-12-12"
license: "MIT"
---

# Pay-to-Merkle-Root (P2MR)

**What it is.** A P2MR output is `OP_2 <32 bytes>`, where the 32 bytes are the root of a tree of leaf scripts built
with BIP 341's `TapLeaf` and `TapBranch` hashes. Unlike P2TR there is no internal key and no tweak, so there is no key
path for a quantum computer to attack through an exposed public key. The trade-off is that every spend is a script
path spend.

**Spending.** The witness is the leaf's inputs, the leaf script and a control block of `1 + 32m` bytes: one control
byte carrying the leaf version, then the Merkle path. An optional annex may follow, as in Taproot.

**On SHRINCSNET** (`SPC-net-node-p2mr-spending`) P2MR carries two new leaf versions: `0xc2` for post-quantum and
hybrid keys, and `0xc4` for P-521. Leaf version `0xc0` is undefined there at the R1 pin. One-leaf trees are
anyone-can-spend, the BIP 360 0.12 rule; BIP 360 0.13.0 runs them instead (FND-000287).

**Why it matters for SHRINCS.** P2MR gives SHRINCS a script-only output to live in, so a post-quantum key is not
undermined by an ECDLP-breakable key path. Sibling ECC leaves in the same tree remain a risk, which the Tripwire
addresses (`CON-p2mr-tripwire`).
