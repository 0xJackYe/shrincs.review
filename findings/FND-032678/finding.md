---
id: "FND-032678"
type: "finding"
title: "CWallet::AbandonTransaction aborts bitcoind (SIGABRT) on confirmed/mempool descendant"
summary: "In bitcoin-dev (src/wallet/wallet.cpp:1342-1370), CWallet::AbandonTransaction checks only that the root tx is unconfirmed and not in mempool, then runs assert(!wtx.isConfirmed()) and assert(!wtx.InMempool()) on every descendant in mapTxSpends, aborting bitcoind via SIGABRT."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-039036"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: deterministic SIGABRT crash of bitcoind via legitimate wallet RPCs (importprunedfunds + abandontransaction) when an inactive parent tx has a confirmed or mempool descendant in mapTxSpends."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, CWallet::AbandonTransaction (src/wallet/wallet.cpp:1342-1370) checks GetTxDepthInMainChain(tx) != 0 || tx.InMempool() only for the root tx (L1345) and then asserts !wtx.isConfirmed() (L1351) and !wtx.InMempool() (L1352) on every descendant in mapTxSpends via RecursiveUpdateTxState, crashing with SIGABRT when an inactive parent has a confirmed descendant (e.g. via importprunedfunds)."
targets:
  - "IMP-net-node"
assumptions:
  - "A wallet holds an inactive parent tx T1 (TxStateInactive) and a confirmed child tx T2 spending T1 added as TxStateConfirmed (e.g., via importprunedfunds), and the caller invokes abandontransaction(T1)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/wallet/wallet.cpp L1342-1370 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for AbandonTransaction; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/wallet/wallet.cpp` (lines 1342–1370), `CWallet::AbandonTransaction(CWalletTx& tx)` begins with `if (GetTxDepthInMainChain(tx) != 0 || tx.InMempool()) return false;` (line 1345). It then traverses all descendants in `mapTxSpends` via `RecursiveUpdateTxState()`, whose callback executes `assert(!wtx.isConfirmed());` (line 1351) and `assert(!wtx.InMempool());` (line 1352) on every descendant `wtx`.

## The issue

The wallet does not maintain an invariant that every ancestor in `mapWallet` is confirmed or in-mempool whenever a descendant is confirmed or in-mempool. For example, if a pruned wallet holds an inactive parent transaction `T1` (`TxStateInactive`) and a confirmed child `T2` spending `T1` is added via `importprunedfunds(T2, proof)`, `T2` is stored as `TxStateConfirmed` and linked into `mapTxSpends[T1]` while `T1` remains `TxStateInactive`. Calling `abandontransaction(T1)` passes line 1345 and immediately crashes on line 1351's `assert(!wtx.isConfirmed())`.

## Does it matter

A single legitimate `abandontransaction` RPC call on an inactive parent transaction with a confirmed or mempool descendant deterministically aborts `bitcoind` with `SIGABRT` on assert-enabled builds, instead of cleanly rejecting abandonment with an error.

## What would fix it

Pre-check the descendant graph before mutating state (or return `false` from `try_updating_state` instead of calling `assert`) whenever any descendant is confirmed or in the mempool, rejecting `abandontransaction` cleanly.

## Words I introduce

- **Orphaned-parent confirmed descendant**: A `mapTxSpends` edge from an inactive (`TxStateInactive`) parent transaction to a `TxStateConfirmed` descendant (for example, created by `importprunedfunds`).

## Detailed Analysis

### Code Path

1. `CWallet::AbandonTransaction` (`src/wallet/wallet.cpp:1345`) checks only the root `tx`: `GetTxDepthInMainChain(tx) != 0 || tx.InMempool()`.
2. `RecursiveUpdateTxState` visits descendant `wtx` in `mapTxSpends`.
3. Lines 1351–1352 execute `assert(!wtx.isConfirmed());` and `assert(!wtx.InMempool());`, crashing with `SIGABRT`.

### Reproduction Steps

1. Hold an inactive parent transaction `T1` (`TxStateInactive`) in a pruned wallet.
2. Import a confirmed child transaction `T2` spending `T1` via `importprunedfunds(T2, proof)` (populating `mapTxSpends` without updating `T1`).
3. Call `abandontransaction <txid(T1)>`: passes L1345 and aborts `bitcoind` at L1351 (`SIGABRT`).

