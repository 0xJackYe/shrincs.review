---
id: "COD-net-wallet-last-spend"
type: "code-location"
title: "Signet example single saved spend in last-spend.hex"
summary: "Signet example writes the latest finalized and self-verified transaction hex to <dir>/last-spend.hex with fs::write before broadcast; it is one application file, not wallet graph persistence or an eviction event. SHRINCS counter state stays in the separate FileStateStore."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "185-192"
    symbol: "open_wallet: create_wallet_no_persist"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L185-L192"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "261-336"
    symbol: "Spend: ShrincsSigner + FileStateStore, sign_pqc, finalize, verify, fs::write last-spend.hex, broadcast"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L261-L336"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "311-352"
    symbol: "StateStore for FileStateStore: reserve persists successor before returning counter"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L311-L352"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "depends-on"
    target: "COD-net-wallet-p2mr-pqc"
    note: "Spend signs the P2MR PSBT through sign_pqc."
  - type: "depends-on"
    target: "COD-net-wallet-file-state"
    note: "The example opens FileStateStore in <dir>/shrincs-state for the SHRINCS signer."
  - type: "depends-on"
    target: "COD-net-wallet-psbt"
    note: "The transaction is built and signed as a PSBT before extraction."
license: "MIT"
---

# Signet example single saved spend in last-spend.hex

In `examples/p2mr_signet.rs` the `spend` command runs as an application around the wallet and SHRINCS signer. `Dir` seeds are saved once in `<dir>/wallet` by `Stored::save`; `wallet` itself is created with `create_wallet_no_persist()` (L185-192), so its transaction graph and staged changes are not persisted by this example.

The SHRINCS boundary is separate: `state_dir` is `<dir>/shrincs-state` (L217), and the spend path constructs `ShrincsSigner::new(secret_key, FileStateStore::open(&state_dir)?)` (L269). The counter store is used inside `sign_pqc` (L291-296); the example does not read or persist a SHRINCS counter directly and does not call `take_staged` on the SHRINCS state.

After signing, the example finalizes the PSBT (L311), checks each finalized input with `p2mr::verify_finalized_psbt_input` and checks the leaf version (L314-325), extracts the transaction (L327), then writes one file:

`fs::write(args.dir.join("last-spend.hex"), serialize_hex(&tx))?;` (L334)

and only afterwards calls `client.transaction_broadcast(&tx)` (L335). The file is the application's latest finalized, self-verified spend only: each `spend` overwrites it, it holds no history or eviction state, it is written before broadcast and remains if broadcast fails, and it is unrelated to the wallet's `TxDropped`/`TxReplaced` events or staged graph changes. For a PQC spend the SHRINCS counter is already advanced in `FileStateStore` when the signature is made; writing or keeping `last-spend.hex` neither restores nor records that counter.
