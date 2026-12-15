---
id: "FND-032688"
type: "finding"
title: "CoinGrinder signed int64 multiplication overflow in weight-bound pruning"
summary: "In bitcoin-dev (src/wallet/coinselection.cpp:531), CoinGrinder computes int64_t{min_tail_weight[curr_tail]} * ceil((total_target - curr_amount) / eff_val) without overflow checks. With small eff_val (e.g. 1 sat) and large target/weight, the product overflows INT64_MAX (C++ UB) and breaks pruning."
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
lease: "LSE-039046"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: signed 64-bit integer overflow (C++ UB / UBSan crash) in CoinGrinder lookahead pruning that wraps negative and defeats the weight-pruning bound during coin selection."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, wallet::CoinGrinder (src/wallet/coinselection.cpp:531) evaluates int64_t{min_tail_weight[curr_tail]} * ((total_target - curr_amount + eff - 1) / eff) without overflow guards; when eff is small (e.g. 1 sat) and total_target - curr_amount and min_tail_weight are large, the product exceeds INT64_MAX (C++ UB), wrapping negative and defeating the branch-and-bound weight pruning check."
targets:
  - "IMP-net-node"
assumptions:
  - "CoinGrinder runs on a large target with a UTXO pool containing a large UTXO (establishing best_selection) plus a small effective-value UTXO group (e.g., 1 sat) whose remaining tail has min_tail_weight large enough that min_tail_weight * ceil(remaining / eff) > INT64_MAX."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/wallet/coinselection.cpp L531 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for CoinGrinder and min_tail_weight; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/wallet/coinselection.cpp` (line 531), `wallet::CoinGrinder()` performs a branch-and-bound lookahead weight-pruning check: `curr_weight + int64_t{min_tail_weight[curr_tail]} * ((total_target - curr_amount + utxo_pool[curr_tail].GetSelectionAmount() - 1) / utxo_pool[curr_tail].GetSelectionAmount()) > best_selection_weight`.

## The issue

The signed 64-bit multiplication `int64_t{min_tail_weight[curr_tail]} * ceil((total_target - curr_amount) / eff_val)` has no overflow guard. When `utxo_pool[curr_tail].GetSelectionAmount()` is small (e.g., `1` satoshi effective value), `total_target - curr_amount` is large (up to `MAX_MONEY = 2.1e15`), and `min_tail_weight[curr_tail]` is large (e.g., `>= 4,393` WU near `MAX_MONEY`, or `>= 10^6` WU for `-avoidpartialspends` grouped `OutputGroup`s or heavy tapscript/P2WSH/PQ inputs with `total_target >= 10^13` sat), the product exceeds `INT64_MAX` (`9.22e18`), triggering signed 64-bit integer overflow (C++ UB) and wrapping negative.

## Does it matter

Signed integer overflow crashes UBSan-instrumented builds and, in production builds, wraps the lower-bound weight estimate to a negative number that fails `> best_selection_weight`, defeating `CoinGrinder`'s branch-and-bound pruning and degrading search performance up to the iteration limit.

## What would fix it

Rewrite the comparison without overflow by dividing the remaining weight budget (`(total_target - curr_amount + eff - 1) / eff > (best_selection_weight - curr_weight) / min_tail_weight[curr_tail]`, guarding `min_tail_weight[curr_tail] > 0`) or using saturating / 128-bit multiplication.

## Words I introduce

- **Lookahead weight-pruning overflow**: Overflowing signed `int64_t` when multiplying `min_tail_weight[curr_tail]` by the minimum number of remaining inputs needed to cover `total_target - curr_amount`.

## Detailed Analysis

### Code Path

1. `CoinGrinder` (`src/wallet/coinselection.cpp:531`) evaluates `int64_t{min_tail_weight[curr_tail]} * ceil((total_target - curr_amount) / eff_val)`.
2. For `eff_val = 1`, `total_target - curr_amount = 10^13`, and `min_tail_weight = 10^6` WU, the product is `10^19 > INT64_MAX (9.223e18)`.
3. Signed `int64_t` overflows (UB) and wraps negative, bypassing the `> best_selection_weight` pruning branch.

### Reproduction Steps

1. Construct a UTXO pool with one large UTXO (establishing `best_selection`) and a `1`-satoshi effective-value `OutputGroup` whose tail `min_tail_weight` satisfies `min_tail_weight * (total_target - curr_amount) > INT64_MAX`.
2. Run `CoinGrinder` with that large target (e.g., under UBSan `-fsanitize=undefined`).
3. Observe signed integer overflow at `src/wallet/coinselection.cpp:531` and pruning-bound bypass.

