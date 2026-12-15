---
id: "FND-033343"
type: "finding"
title: "Unsynchronized cross-thread data race & vector corruption in TransactionTablePriv"
summary: "In bitcoin-dev (src/qt/transactiontablemodel.cpp:99-122,255-258,675-721), TransactionTableModel subscribes to core signals before refreshWallet() with no mutex/atomic guarding m_loaded, m_loading, or std::vector vQueueNotifications, causing cross-thread data race, vector UAF, and SIGSEGV."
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
lease: "LSE-039820"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: concurrent std::vector push_back() reallocation vs operator[] iteration and clear() across background validation/rescan threads and the GUI/qt-walletctrl thread causes Heap UAF / SIGSEGV in bitcoin-qt."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, TransactionTableModel (src/qt/transactiontablemodel.cpp:255-258) calls subscribeToCoreSignals() before priv->refreshWallet(), and TransactionTablePriv (L99-103, L110-122, L675-721) accesses plain non-atomic m_loaded, m_loading, and std::vector vQueueNotifications without any mutex across background node/rescan threads and the GUI thread."
targets:
  - "IMP-net-node"
assumptions:
  - "A wallet is loaded or rescanned in bitcoin-qt while transaction or progress notifications arrive from validation/RPC/rescan threads concurrently with refreshWallet() or each other."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/qt/transactiontablemodel.cpp L99-122, L255-258, and L675-721 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for TransactionTablePriv and vQueueNotifications; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/qt/transactiontablemodel.cpp` (lines 255–258), `TransactionTableModel`'s constructor calls `subscribeToCoreSignals()` *before* `priv->refreshWallet(walletModel->wallet())`. Registered callbacks execute synchronously on background validation, RPC, and rescan threads: `handleTransactionChanged` calls `priv->NotifyTransactionChanged()` (lines 675–686, reading non-atomic `m_loaded`/`m_loading` and calling `vQueueNotifications.push_back()`), and `handleShowProgress` writes non-atomic `priv->m_loading` and calls `priv->DispatchNotifications()` (lines 699–708, iterating `vQueueNotifications[i]` and calling `clear()`). Meanwhile, `refreshWallet()` sets `m_loaded = true` (line 120) and calls `DispatchNotifications()` (line 121) on the GUI/`qt-walletctrl` thread.

## The issue

None of `m_loaded`, `m_loading`, or `std::vector<TransactionNotification> vQueueNotifications` is protected by any mutex or atomic. Background threads can call `vQueueNotifications.push_back()` (triggering vector reallocation) concurrently with `DispatchNotifications()` reading `vQueueNotifications[i]` and calling `vQueueNotifications.clear()`.

## Does it matter

Concurrent unsynchronized `std::vector` reallocation, iteration, and `clear()` across threads causes C++ data race UB, heap use-after-free, out-of-bounds reads, and `SIGSEGV` crashes in `bitcoin-qt` during wallet open or rescan.

## What would fix it

Protect `m_loaded`, `m_loading`, and `vQueueNotifications` in `TransactionTablePriv` with a dedicated `Mutex`, holding it across all reads/writes and swapping `vQueueNotifications` into a local vector before invoking Qt meta-calls.

## Words I introduce

- **Unlocked notification-queue race**: Mutating `std::vector vQueueNotifications` from background core signal threads concurrently with `DispatchNotifications()` on the GUI/wallet thread.

## Detailed Analysis

### Code Path

1. `TransactionTableModel` ctor (`src/qt/transactiontablemodel.cpp:255-258`) subscribes to signals before `refreshWallet()`.
2. Background thread runs `NotifyTransactionChanged` (`L683-686`, `vQueueNotifications.push_back()`) while GUI/rescan thread runs `DispatchNotifications` (`L699-708`, `vQueueNotifications[i]` + `clear()`).

### Reproduction Steps

1. Build `bitcoin-qt` with `-fsanitize=thread` and open a wallet while transactions arrive or a rescan emits `ShowProgress` and `NotifyTransactionChanged`.
2. TSan reports a direct data race on `m_loaded`, `m_loading`, and `vQueueNotifications`.

