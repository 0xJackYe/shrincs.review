---
id: "FND-033362"
type: "finding"
title: "Unchecked selection.at(0) OOB crash & bad_optional_access in abandonTx()/bumpFee()"
summary: "In bitcoin-dev (src/qt/transactionview.cpp:381-404; guiutil.cpp:944-949), abandonTx() and bumpFee() call selection.at(0) without checking selection.empty() and .value() on Txid::FromHex(). Because the context menu is non-modal, filtering/deselecting the row causes OOB read / SIGABRT."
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
lease: "LSE-039890"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: deterministic OOB crash / Q_ASSERT_X SIGABRT (or uncaught std::bad_optional_access -> std::terminate) in bitcoin-qt when clicking Abandon or Increase fee after the non-modal context menu's selection clears."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, TransactionView::abandonTx and TransactionView::bumpFee (src/qt/transactionview.cpp:381-404) index selection.at(0) without checking selection.empty() and call Txid::FromHex(...).value() unchecked; because contextualMenu() opens non-modally via menu->popup() (src/qt/guiutil.cpp:948), filter timers or row removal clearing selection trigger OOB read / SIGABRT."
targets:
  - "IMP-net-node"
assumptions:
  - "A Bitcoin-Qt user opens the non-modal transaction context menu while a filter timer (200ms) or model update clears the row selection, then clicks Abandon transaction or Increase transaction fee."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/qt/transactionview.cpp L171, L361, L381-404, L452, L498 and src/qt/guiutil.cpp L944-949 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for abandonTx and TransactionView::bumpFee; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/qt/transactionview.cpp` (lines 381–404), `TransactionView::abandonTx()` and `TransactionView::bumpFee()` fetch `QModelIndexList selection = transactionView->selectionModel()->selectedRows(0);`, immediately index `selection.at(0)` without checking `if (selection.empty()) return;`, and call `Txid::FromHex(hashQStr.toStdString()).value()`. Meanwhile, `contextualMenu()` opens the menu non-modally via `GUIUtil::PopupMenu()` -> `menu->popup()` (`src/qt/guiutil.cpp:948`), and `abandonAction` uses plain `connect()` (line 171) rather than `ExceptionSafeConnect`.

## The issue

Unlike `contextualMenu()` (line 361), `editLabel()` (line 452), and `showDetails()` (line 498), neither `abandonTx()` nor `bumpFee()` verifies that `selection` is non-empty or that `Txid::FromHex()` succeeded. Because `contextMenu` is non-modal, a 200 ms `amount_typing_delay` / `prefix_typing_delay` filter timer or background model update can filter out or deselect the row while the menu is open, leaving `selection` empty when the user clicks the menu item.

## Does it matter

Clicking "Abandon transaction" or "Increase transaction fee" with an empty selection executes `selection.at(0)` on an empty `QList`, triggering an out-of-bounds read / `Q_ASSERT_X` `SIGABRT` crash of `bitcoin-qt` (and an invalid hash throws uncaught `std::bad_optional_access` -> `std::terminate()`).

## What would fix it

Guard both `abandonTx()` and `bumpFee()` with `if (selection.empty()) return;` and `const auto maybe_hash = Txid::FromHex(...); if (!maybe_hash) return;`.

## Words I introduce

- **Non-modal menu deselection crash**: Clearing the selected row via a filter timer while a non-modal `menu->popup()` is open, causing `selection.at(0)` to read out of bounds.

## Detailed Analysis

### Code Path

1. `TransactionView::contextualMenu` (`src/qt/transactionview.cpp:361`) opens `contextMenu` non-modally (`guiutil.cpp:948`).
2. 200 ms filter timer hides the row, clearing `selectedRows(0)`.
3. Clicking Abandon/Bump invokes `abandonTx()` / `bumpFee()` (`L381-404`) -> `selection.at(0)` -> OOB / `SIGABRT`.

### Reproduction Steps

1. In `bitcoin-qt` Transactions tab, type into the search/min-amount filter and immediately right-click an eligible transaction before the 200 ms filter timer fires.
2. Wait for the row to disappear, then click "Abandon transaction" or "Increase transaction fee" -> crashes `bitcoin-qt`.

