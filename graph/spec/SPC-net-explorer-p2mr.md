---
id: "SPC-net-explorer-p2mr"
type: "spec-section"
title: "SHRINCSNET explorer: P2MR support and its limits (P2MR.md)"
summary: "The explorer fork's document: P2MR outputs as v2_p2mr, a spend panel that decodes leaf version, keys and signatures (SHRINCS stateful or stateless, P-521), warnings for one-leaf trees, a Tripwire endpoint and node-matching standardness; it reads encodings only and never verifies signatures."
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
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "1-38"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L1-L38"
links:
  - type: "part-of"
    target: "PIN-R1-net-explorer"
  - type: "depends-on"
    target: "SPC-net-node-p2mr-spending"
    note: "the node rules it decodes"
license: "MIT"
---

# SHRINCSNET explorer: P2MR support and its limits (P2MR.md)

`P2MR.md` of the explorer fork (lines 1-38) states what the explorer shows and what it does not.

**Shows**

- **Output type.** `OP_2 <32 bytes>` outputs appear as `v2_p2mr`, shown as P2MR, with `tb1z`/`bc1z` addresses.
- **Spend panel.** It decodes the leaf version (`0xc2` or `0xc4`), the leaf's keys in the `<KEY> OP_CHECKSIG` and
  `OP_CHECKSIGADD` templates, and each signature: P-521 Schnorr, or SHRINCS stateful (with the one-time key's
  position) or stateless, with its size and sighash type. It warns about one-leaf trees, which anyone can spend, and
  undefined leaf versions.
- **Badges and trees.** Transactions get P2MR, PQC and ECC badges, and address pages draw the script tree from the
  revealed leaves.
- **Tripwire.** `GET /api/v1/p2mr/tripwire` relays `getp2mrtripwireinfo`.
- **Standardness.** It follows the node's policy (`SPC-net-node-p2mr-standardness`).

**Does not**

- Verify signatures.
- Adjust difficulty estimates for signets with a non-default block time.
- Report funded and spent totals with the Electrum backend.

The key types it lists are `0x01`, `0x03` and 66-byte P-521. The secp256k1 hybrid types the node added later are not
mentioned.
