---
id: "IMP-net-explorer"
type: "implementation"
title: "SHRINCSNET explorer (mempool fork, inventory only)"
summary: "The mempool v3.3.2 fork behind mempool.shrincsnet.com. It labels P2MR outputs, decodes P2MR spends (leaf version, keys, signature kind and size), draws revealed script trees, relays the Tripwire state and mirrors the node's relay policy. It does not verify signatures. Inventory only."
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
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md"
links:
  - type: "cites"
    target: "PIN-R1-net-explorer"
    note: "the pin of this implementation"
  - type: "implements"
    target: "SPC-net-explorer-p2mr"
  - type: "cites"
    target: "IMP-net-node"
    note: "the node whose rules it displays"
license: "MIT"
---

# SHRINCSNET explorer (mempool fork, inventory only)

- **Repository:** `shrincsnet/mempool`, branch `26-12-08-p2mr-shrincs-p521`, at
  `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`, on mempool v3.3.2. The review lists it as inventory only, not a review
  target.
- **What it adds:** see `SPC-net-explorer-p2mr`. P2MR is a recognised output type with `tb1z`/`bc1z` addresses. A P2MR
  spend panel decodes the witness. Transactions get P2MR, PQC and ECC badges. Address pages draw the script tree, and a
  Tripwire endpoint relays the node's `getp2mrtripwireinfo`.
- **Pinned paths:** `P2MR.md`, `frontend/src/app/shared/p2mr.utils.ts`, `backend/src/api/bitcoin/bitcoin.routes.ts`
  and `backend/src/api/transaction-utils.ts`.
- **Gap seen while mapping:** its document lists SHRINCS (`0x01`), SHRINCS + P-521 (`0x03`) and 66-byte P-521 keys.
  It does not mention the secp256k1 hybrids (`0x07`, and 98-byte ECC keys) that the node added on 8 December
  (`IMP-net-node`). Whether the decoder handles them was not checked.
