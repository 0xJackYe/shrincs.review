---
id: "FND-033241"
type: "finding"
title: "PSBTOperationsDialog::renderTransaction dereferences std::nullopt fee (!*analysis.fee)"
summary: "In bitcoin-dev (src/qt/psbtoperationsdialog.cpp:186,197), renderTransaction checks if (!*analysis.fee) instead of if (!analysis.fee), dereferencing disengaged std::optional<CAmount> on incomplete PSBTs (SIGABRT or stack-garbage fee spoofing), plus unchecked totalAmount int64 overflow."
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
lease: "LSE-039716"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: immediate SIGABRT crash (hardened libc++/libstdc++) or uninitialized-stack fee spoofing in the GUI PSBT signing confirmation dialog when loading any incomplete PSBT, plus false suppression on zero-fee PSBTs and signed CAmount overflow."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, PSBTOperationsDialog::renderTransaction (src/qt/psbtoperationsdialog.cpp:186,197) evaluates !*analysis.fee on std::optional<CAmount> (dereferencing std::nullopt on incomplete PSBTs -> UB/SIGABRT or stack-garbage fee display, and misclassifying 0-sat fee as missing) and sums totalAmount += out.amount without signed int64 overflow checks."
targets:
  - "IMP-net-node"
assumptions:
  - "A user loads any incomplete PSBT (missing witness_utxo/non_witness_utxo on at least one input) or a zero-fee / large-output PSBT in Bitcoin-Qt via File -> Load PSBT."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/qt/psbtoperationsdialog.cpp L178-226 and src/node/psbt.h L33 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for PSBTOperationsDialog and renderTransaction; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/node/psbt.h` (line 33), `PSBTAnalysis::fee` is `std::optional<CAmount>`. In `src/qt/psbtoperationsdialog.cpp` (lines 178–226), `PSBTOperationsDialog::renderTransaction()` accumulates `totalAmount += out.amount;` across all outputs (line 186) and then checks `if (!*analysis.fee)` (line 197) before displaying the transaction fee and total amount in the signing dialog.

## The issue

Line 197 writes `!*analysis.fee` instead of `!analysis.fee`, unconditionally dereferencing `std::optional<CAmount>` before checking whether it is engaged. When a PSBT lacks input UTXO metadata, `AnalyzePSBT()` returns `analysis.fee == std::nullopt`: dereferencing `*analysis.fee` is C++ UB (immediate `SIGABRT` under hardened libc++/libstdc++, or reading uninitialized stack bytes and displaying a bogus fee in non-hardened builds). Conversely, a valid zero-fee PSBT (`*analysis.fee == 0`) evaluates `!*analysis.fee` to `true`, suppressing fee/total display. Line 186 also overflows signed `int64_t` on crafted large-output PSBTs.

## Does it matter

Loading any incomplete PSBT from a file or clipboard in Bitcoin-Qt crashes the wallet GUI (`SIGABRT`) or spoofs the signing dialog's displayed fee with uninitialized stack memory.

## What would fix it

Change line 197 to `if (!analysis.fee)` (or `!analysis.fee.has_value()`) and guard `totalAmount += out.amount` at line 186 with overflow/MoneyRange checks.

## Words I introduce

- **Disengaged optional dereference**: Evaluating `!*opt` instead of `!opt` on `std::optional<CAmount>`, invoking UB when `opt == std::nullopt` and falsely triggering when `*opt == 0`.

## Detailed Analysis

### Code Path

1. `PSBTOperationsDialog::renderTransaction` (`src/qt/psbtoperationsdialog.cpp:186`) sums `totalAmount += out.amount` unchecked.
2. Line 197 evaluates `if (!*analysis.fee)` on `std::optional<CAmount>` (`src/node/psbt.h:33`).
3. On `std::nullopt`, `*analysis.fee` triggers `SIGABRT` (hardened stdlib) or reads uninitialized stack memory.

### Reproduction Steps

1. Open Bitcoin-Qt and load any PSBT missing `witness_utxo`/`non_witness_utxo` on one input via File -> Load PSBT.
2. `renderTransaction()` executes `if (!*analysis.fee)` on `std::nullopt`, crashing or displaying garbage fee values.

