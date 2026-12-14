---
id: "FND-031206"
type: "finding"
title: "SelectCoins and CreateTransactionInternal bypass max_tx_weight and TRUC weight caps on pre-selected inputs"
summary: "In shrincsnet/bitcoin-dev, FetchSelectedInputs, SelectCoins, and CreateTransactionInternal skip m_max_tx_weight and TRUC_CHILD_MAX_WEIGHT enforcement on pre-selected inputs, emitting unrelayable v3 transactions/PSBTs that fail SingleTRUCChecks."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-036915"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row and in_launch_scope bitcoin-state-reuse scope of policy/severity.yaml (wallet transaction construction emitting unrelayable v3 transactions/PSBTs that force re-signing rounds with stateful SHRINCS signatures or commit unbroadcastable spends to the wallet): FetchSelectedInputs, SelectCoins, and CreateTransactionInternal fail to enforce coin_control.m_max_tx_weight, TRUC_MAX_WEIGHT (40,000 WU), and TRUC_CHILD_MAX_WEIGHT (4,000 WU) whenever pre-selected inputs are supplied. Because a single stateless SHRINCS 0xc2 P2MR input weighs ~6,000–6,400 WU (> TRUC_CHILD_MAX_WEIGHT) and seven such inputs exceed TRUC_MAX_WEIGHT (40,000 WU), send, walletcreatefundedpsbt, and fundrawtransaction silently produce v3 transactions/PSBTs that consume change keypool entries, lock UTXOs, commit unbroadcastable spends to mapWallet (in send with add_to_wallet=true), or cause external P2MR signers to burn one-time stateful FXMSS leaves before mempool rejection in SingleTRUCChecks."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R1-net-node), FundTransaction (src/wallet/rpc/spend.cpp L672-680, blob c179e14f704f17a43e65431c5ecabfd715a894ea) sets coinControl.m_max_tx_weight from options.max_tx_weight and caps it to TRUC_MAX_WEIGHT (40,000 WU, src/policy/truc_policy.h L30-34, blob fb1d718bfeb85a5d64a01c5266633bd9fd149cf5) for version 3 transactions, and CreateTransactionInternal copies it to coin_selection_params.m_max_tx_weight (src/wallet/spend.cpp L1077, blob cf5be440f73291914b20c5de9303b81c2d0e74f9). Four coupled defects bypass this cap on pre-selected inputs: (1) FetchSelectedInputs (spend.cpp L277-298) checks TRUC version matching for unconfirmed wallet inputs (L283-289) but never lowers m_max_tx_weight to TRUC_CHILD_MAX_WEIGHT (4,000 WU) and skips TRUC depth/version checks for external inputs (L290-298); (2) SelectCoins (spend.cpp L829-835) returns SelectionResult(MANUAL) whenever pre-selected inputs alone cover selection_target <= 0 with zero weight check, completely bypassing options.max_tx_weight, TRUC_MAX_WEIGHT, and TRUC_CHILD_MAX_WEIGHT; (3) when auto-selected inputs are merged with pre-selected inputs (spend.cpp L845-865), AutomaticCoinSelection (L951-959) only lowers m_max_tx_weight to TRUC_CHILD_MAX_WEIGHT on its local copy updated_selection_params, so SelectCoins L859-864 compares merged input weight against the unmodified coin_selection_params.m_max_tx_weight and also omits change_output_size * WITNESS_SCALE_FACTOR; and (4) CreateTransactionInternal's final size check (spend.cpp L1414-1418) compares only against hardcoded MAX_STANDARD_TX_WEIGHT (400,000 WU, src/policy/policy.h L38) instead of coin_selection_params.m_max_tx_weight or TRUC_CHILD_MAX_WEIGHT (and checkChainLimits at L1426 only checks cluster limits via CTxMemPool::CheckPolicyLimits), allowing CreateTransactionInternal to burn a change keypool entry (L1434) and emit an unrelayable transaction/PSBT rejected by SingleTRUCChecks (src/policy/truc_policy.cpp L200-227, invoked from src/validation.cpp L954)."
targets:
  - "PIN-R1-net-node"
  - "IMP-net-node"
  - "COD-net-node-p2mr-output-policy"
assumptions:
  - "A caller invokes send, walletcreatefundedpsbt, or fundrawtransaction with version=3 (TRUC) or a custom options.max_tx_weight below MAX_STANDARD_TX_WEIGHT, supplying pre-selected inputs (wallet or external P2MR inputs with accurate input_weights)."
  - "For TRUC child or parent violation, either an unconfirmed v3 input is spent with total weight > 4,000 WU (e.g., a single ~6,000+ WU stateless SHRINCS 0xc2 P2MR input or combined preset + auto/change inputs), or pre-selected inputs cover the target with total weight > 40,000 WU (e.g., >=7 stateless 0xc2 P2MR inputs) or > options.max_tx_weight."
  - "Static source audit of shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a; no upstream C++ binaries were compiled or executed."
evidence: "Direct static C++ source trace at shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a across pinned files src/policy/policy.h (blob a852f6290f7189660cb31a3e8ad2690700d4e897, L37-39), src/validation.cpp (blob eba2764918c84faf84d79da5546a1df8e25420a5, L952-968), src/crypto/shrincs.h (blob 16941605aee7d1070b8108bc58901f2144aadc83, L24-32), and doc/p2mr-pqc.md (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea, L101-151), together with supporting first-party files src/wallet/spend.cpp (blob cf5be440f73291914b20c5de9303b81c2d0e74f9, L265-314, L811-867, L950-969, L1072-1087, L1413-1439), src/wallet/rpc/spend.cpp (blob c179e14f704f17a43e65431c5ecabfd715a894ea, L672-689, L1281-1299), src/policy/truc_policy.h (blob fb1d718bfeb85a5d64a01c5266633bd9fd149cf5, L20-36), and src/policy/truc_policy.cpp (blob 2ecb763e6c30efc029b991766e4fffa3a61fc6a5, L197-228)."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard entries, and open PRs on shrincsnet/shrincs.review (preflight_035.py pre-claim verdict NOVEL, max_score 3.9, 0 graveyard symbol hits). Distinct from FND-030620 (which addressed fundrawtransaction ignoring already-populated txin.scriptWitness bytes in GetSignedTxinWeight and the !sign MAX_STANDARD_TX_WEIGHT guard); here, even when input weights are supplied accurately or belong to solvable wallet inputs, FetchSelectedInputs, SelectCoins (manual and preset+auto paths), and CreateTransactionInternal bypass m_max_tx_weight, TRUC_MAX_WEIGHT, and TRUC_CHILD_MAX_WEIGHT. Also distinct from FND-029897 (psbtbumpfee signature-growth headroom)."
pins:
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "37-39"
    symbol: "MAX_STANDARD_TX_WEIGHT (400,000 WU hardcoded in CreateTransactionInternal L1414-1415 instead of m_max_tx_weight / TRUC limits)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L37-L39"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "952-968"
    symbol: "MemPoolAccept::PreChecks (invokes SingleTRUCChecks rejecting v3 transactions > 10,000 vB or v3 children > 1,000 vB)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L952-L968"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.h"
    blob: "16941605aee7d1070b8108bc58901f2144aadc83"
    lines: "24-32"
    symbol: "STATEFUL_SIGNATURE_SIZE_MIN (548), STATEFUL_SIGNATURE_SIZE_MAX (4619), and STATELESS_SIGNATURE_SIZE (5777)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.h#L24-L32"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "101-151"
    symbol: "P2MR 0xc2 leaf signature sizes (549..5,974 bytes across stateful and stateless SHRINCS modes)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L101-L151"
links:
  - type: "about"
    target: "PIN-R1-net-node"
  - type: "about"
    target: "IMP-net-node"
  - type: "about"
    target: "COD-net-node-p2mr-output-policy"
  - type: "cites"
    target: "FND-030620"
---

## What the text says

In `shrincsnet/bitcoin-dev`, `FundTransaction` (`src/wallet/rpc/spend.cpp`, lines 672–680) sets `coinControl.m_max_tx_weight` from `options.max_tx_weight` and caps version-3 (TRUC) transactions at `TRUC_MAX_WEIGHT` (40,000 WU). `CreateTransactionInternal` copies this limit to `coin_selection_params.m_max_tx_weight` (`src/wallet/spend.cpp`, line 1077), while mempool acceptance enforces `TRUC_MAX_VSIZE` (10,000 vB) and `TRUC_CHILD_MAX_VSIZE` (1,000 vB) via `SingleTRUCChecks` (`src/validation.cpp`, line 954).

## The issue

This finding is about the `shrincsnet/bitcoin-dev` node wallet, not the SHRINCS signature scheme itself. When pre-selected inputs are supplied, four wallet checks drop the weight cap: `FetchSelectedInputs` (lines 277–298) never lowers `m_max_tx_weight` to `TRUC_CHILD_MAX_WEIGHT` (4,000 WU) for unconfirmed v3 inputs; `SelectCoins` (lines 829–835) skips weight checking completely when pre-selected inputs cover the target; `SelectCoins` (lines 859–864) checks merged preset-plus-auto weight against the unmodified cap without change output weight; and `CreateTransactionInternal` (lines 1414–1418) hardcodes `MAX_STANDARD_TX_WEIGHT` (400,000 WU) instead of `m_max_tx_weight`.

## Does it matter

Yes. Because one stateless SHRINCS `0xc2` P2MR input weighs ~6,000+ WU (exceeding `TRUC_CHILD_MAX_WEIGHT`) and seven exceed `TRUC_MAX_WEIGHT`, `send`, `walletcreatefundedpsbt`, and `fundrawtransaction` emit unrelayable v3 transactions or PSBTs, burning change keypool keys, committing unbroadcastable spends to the wallet, and risking wasted one-time stateful FXMSS signatures before mempool rejection.

## What would fix it

Propagate an effective `max_tx_weight` (lowered to `TRUC_CHILD_MAX_WEIGHT` whenever any pre-selected or auto-selected input is an unconfirmed v3 spend) through `FetchSelectedInputs`, both `SelectCoins` return paths (including change output weight), and the final `CreateTransactionInternal` size check at lines 1414–1418.

## Words I introduce

- **TRUC**: Topologically Restricted Until Confirmation (BIP 431), Bitcoin Core version-3 transaction relay policy capping parent transactions at 10,000 vB (`TRUC_MAX_WEIGHT = 40,000` WU) and unconfirmed children at 1,000 vB (`TRUC_CHILD_MAX_WEIGHT = 4,000` WU).
- **P2MR**: Pay-to-Merkle-Root, the witness version 2 output type (`OP_2 <32-byte Merkle root>`) deployed in `shrincsnet/bitcoin-dev`.
- **SHRINCS**: Stateful Hash-based Post-Quantum Hybrid Signatures combining stateful FXMSS with a stateless SLH-DSA fallback.
- **FXMSS**: Fixed-height eXtended Merkle Signature Scheme, the stateful hypertree component of SHRINCS whose one-time leaves must not be reused.
- **PSBT**: Partially Signed Bitcoin Transaction (BIP 174).
- **WU**: Witness weight units under BIP 141 (`4 * base_bytes + witness_bytes`).
- **UTXO**: Unspent Transaction Output.

---

## Detailed technical analysis

### 1. Weight-cap setup in `FundTransaction` and `CreateTransactionInternal`

At `shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R1-net-node`), `send`, `walletcreatefundedpsbt`, and `fundrawtransaction` all flow through `FundTransaction` (`src/wallet/rpc/spend.cpp`, blob `c179e14f704f17a43e65431c5ecabfd715a894ea`, lines 672–689):

```cpp
if (options.exists("max_tx_weight")) {
    coinControl.m_max_tx_weight = options["max_tx_weight"].getInt<int>();
}

if (tx.version == TRUC_VERSION) {
    if (!coinControl.m_max_tx_weight.has_value() || coinControl.m_max_tx_weight.value() > TRUC_MAX_WEIGHT) {
        coinControl.m_max_tx_weight = TRUC_MAX_WEIGHT;
    }
}
```

Inside `CreateTransactionInternal` (`src/wallet/spend.cpp`, blob `cf5be440f73291914b20c5de9303b81c2d0e74f9`, lines 1072–1082), `coin_control.m_max_tx_weight` is validated to lie in `[MIN_STANDARD_TX_NONWITNESS_SIZE * 4, MAX_STANDARD_TX_WEIGHT]` and stored on `coin_selection_params.m_max_tx_weight`. The mempool enforces BIP 431 limits via `SingleTRUCChecks` (`src/policy/truc_policy.cpp`, blob `2ecb763e6c30efc029b991766e4fffa3a61fc6a5`, lines 200–227, invoked in `MemPoolAccept::PreChecks` at `src/validation.cpp`, blob `eba2764918c84faf84d79da5546a1df8e25420a5`, line 954), rejecting any version-3 transaction with `vsize > TRUC_MAX_VSIZE` (`10,000` vB / `40,000` WU) or any version-3 child with an unconfirmed parent and `vsize > TRUC_CHILD_MAX_VSIZE` (`1,000` vB / `4,000` WU).

### 2. Four coupled bypasses on pre-selected inputs

1. **`FetchSelectedInputs` never tightens `m_max_tx_weight` to `TRUC_CHILD_MAX_WEIGHT` (`src/wallet/spend.cpp` L277–298):**
   - For wallet-owned pre-selected inputs (`L277–289`), `FetchSelectedInputs` checks `wallet.GetTxDepthInMainChain(parent_tx) == 0` and rejects v3/non-v3 version mismatches (`L283–288`), confirming it explicitly knows when a pre-selected input spends an unconfirmed TRUC parent.
   - However, `coin_selection_params` is passed by `const&`, so `FetchSelectedInputs` cannot and does not lower `m_max_tx_weight` to `TRUC_CHILD_MAX_WEIGHT` (`4,000` WU).
   - For external pre-selected inputs (`L290–298`, such as externally held P2MR UTXOs funded via `walletcreatefundedpsbt` or `fundrawtransaction`), `FetchSelectedInputs` does not query mempool ancestry or parent version at all.

2. **`SelectCoins` skips weight checks completely on the `MANUAL` path (`src/wallet/spend.cpp` L829–835):**
   ```cpp
   // Return if we can cover the target only with the preset inputs
   if (selection_target <= 0) {
       SelectionResult result(nTargetValue, SelectionAlgorithm::MANUAL);
       result.AddInputs(preset_coin_set, coin_selection_params.m_subtract_fee_outputs);
       result.RecalculateWaste(coin_selection_params.min_viable_change, coin_selection_params.m_cost_of_change, coin_selection_params.m_change_fee);
       return result;
   }
   ```
   - Whenever pre-selected inputs alone cover `nTargetValue` — including every `send` call with `options.inputs` (where `coin_control.m_allow_other_inputs` defaults to `false` at `src/wallet/rpc/spend.cpp` L1286), and any `walletcreatefundedpsbt` or `fundrawtransaction` call whose pre-selected inputs cover the target — `SelectCoins` returns immediately without checking `result.GetWeight()` against `coin_selection_params.m_max_tx_weight`!
   - Thus a caller passing `options.max_tx_weight = 5000`, or `version = 3` (`TRUC_MAX_WEIGHT = 40,000` WU), or spending an unconfirmed v3 parent (`TRUC_CHILD_MAX_WEIGHT = 4,000` WU), bypasses coin-selection weight enforcement entirely.

3. **`SelectCoins` preset+auto merge ignores `TRUC_CHILD_MAX_WEIGHT` and change output weight (`src/wallet/spend.cpp` L845–865, L951–959):**
   - When `selection_target > 0`, `AutomaticCoinSelection` (L951–959) creates a *local copy* `CoinSelectionParams updated_selection_params = coin_selection_params;` and lowers `updated_selection_params.m_max_tx_weight = TRUC_CHILD_MAX_WEIGHT;` when a filter includes unconfirmed (`conf_mine == 0 || conf_theirs == 0`) v3 coins.
   - Inside `AttemptSelection` (L739), `max_inputs_weight` bounds only the *auto-selected* inputs' weight, unaware of `pre_set_inputs` weight.
   - When `AutomaticCoinSelection` returns to `SelectCoins`, lines 859–864 execute:
     ```cpp
     // Verify we haven't exceeded the maximum allowed weight
     int max_inputs_weight = coin_selection_params.m_max_tx_weight.value_or(MAX_STANDARD_TX_WEIGHT) - (coin_selection_params.tx_noinputs_size * WITNESS_SCALE_FACTOR);
     if (op_selection_result->GetWeight() > max_inputs_weight) {
         return util::Error{...};
     }
     ```
   - `coin_selection_params.m_max_tx_weight` is still the **unmodified** `40,000` WU (not `4,000` WU `TRUC_CHILD_MAX_WEIGHT`), so combining a pre-selected input with an unconfirmed v3 auto-selected input (or vice versa) passes line 861 up to `40,000` WU even though `SingleTRUCChecks` enforces `4,000` WU!
   - Even for confirmed v3 or custom `max_tx_weight` transactions, `max_inputs_weight` subtracts only `tx_noinputs_size * WITNESS_SCALE_FACTOR`, omitting `change_output_size * WITNESS_SCALE_FACTOR` (~124–172 WU for P2WPKH/P2TR/P2MR change) when `result.GetChange(...) > 0` adds a change output at L1258–1265.

4. **`CreateTransactionInternal` hardcodes `MAX_STANDARD_TX_WEIGHT` (`src/wallet/spend.cpp` L1413–1435):**
   ```cpp
   // Limit size
   if ((sign && GetTransactionWeight(*tx) > MAX_STANDARD_TX_WEIGHT) ||
       (!sign && tx_sizes.weight > MAX_STANDARD_TX_WEIGHT))
   {
       return util::Error{_("Transaction too large")};
   }
   ```
   - Lines 1414–1415 check only `MAX_STANDARD_TX_WEIGHT` (`400,000` WU), never `*coin_selection_params.m_max_tx_weight` (`40,000` WU for TRUC or caller's `options.max_tx_weight`) and never `TRUC_CHILD_MAX_WEIGHT` (`4,000` WU when any input spends an unconfirmed v3 tx).
   - The subsequent `wallet.chain().checkChainLimits(tx)` call (L1426 -> `src/node/interfaces.cpp` L733–740 -> `CTxMemPool::CheckPolicyLimits` in `src/txmempool.cpp` L848–857) checks only cluster count/size limits (`CheckMemPoolPolicyLimits`), not BIP 431 TRUC weight limits or `max_tx_weight`.
   - `CreateTransactionInternal` then calls `reservedest.KeepDestination()` (L1434, permanently consuming a change keypool address) and returns success.

### 3. Concrete P2MR / SHRINCS impact

Under `PIN-R1-net-node` (`doc/p2mr-pqc.md` L101–151, `src/crypto/shrincs.h` L24–32), a `0xc2` P2MR stateless SLH-DSA signature is 5,778–5,974 bytes (total input weight ~6,064–6,260 WU, ~1,516–1,565 vB), and even a deep stateful FXMSS signature reaches 4,620 bytes (~4,906 WU, ~1,227 vB):

- **Scenario A (v3 child exceeding `TRUC_CHILD_MAX_WEIGHT = 4,000` WU):** Spending a single unconfirmed v3 P2MR output via `walletcreatefundedpsbt` or `fundrawtransaction` with `version=3` and accurate `weight=6064` (or spending an unconfirmed v3 wallet input with `send` + `options.inputs` + `version=3` alongside additional inputs totaling > 4,000 WU) succeeds in `CreateTransactionInternal` (because `6,064 <= 400,000`), burns a change address, and emits a v3 PSBT/tx that `SingleTRUCChecks` (`src/policy/truc_policy.cpp` L223–227) unconditionally rejects (`version=3 child tx ... is too big: > 1000 virtual bytes`).
- **Scenario B (v3 parent exceeding `TRUC_MAX_WEIGHT = 40,000` WU):** Consolidating 7 confirmed P2MR inputs (`7 * 6,064 = 42,448` WU > `40,000` WU) via `walletcreatefundedpsbt`, `fundrawtransaction`, or `send` (`version=3`, pre-selected `inputs`) takes `SelectCoins` `MANUAL` (L830–835) with zero weight check and passes L1414 (`42,448 <= 400,000`), emitting a v3 transaction/PSBT rejected by `SingleTRUCChecks` (`L200–204`, `> 10000 virtual bytes`).
- **Scenario C (custom `options.max_tx_weight` bypassed):** Any caller specifying `options.max_tx_weight` (for example, to stay within a hardware signer's buffer or relay policy cap) with pre-selected inputs sees the constraint silently ignored on the `MANUAL` path and at L1414–1418.
- **Wallet & stateful-signature damage:** In `send` with `add_to_wallet=true` (default), `FinishTransaction` commits the unbroadcastable transaction to `mapWallet` before `broadcastTransaction` fails on `TRUC-violation`, locking the wallet's UTXOs in a stuck unconfirmed spend until manually abandoned. In `walletcreatefundedpsbt` / `fundrawtransaction`, an external SHRINCS signer signing the emitted unrelayable v3 PSBT advances and burns one-time stateful FXMSS leaves before discovering mempool rejection.

### 4. Defensive fix

1. Compute an explicit `effective_max_tx_weight = *coin_selection_params.m_max_tx_weight` in `CreateTransactionInternal`. When `coin_control.m_version == TRUC_VERSION`, lower `effective_max_tx_weight` to `std::min(effective_max_tx_weight, int(TRUC_CHILD_MAX_WEIGHT))` whenever any pre-selected input (wallet or mempool-present external) or auto-selected input has `depth == 0`.
2. In `SelectCoins`, enforce `result.GetWeight() + (has_change ? change_output_size * WITNESS_SCALE_FACTOR : 0) <= effective_max_tx_weight - tx_noinputs_size * WITNESS_SCALE_FACTOR` on **both** the `MANUAL` return path (L829–835) and the merged preset+auto path (L859–864).
3. In `CreateTransactionInternal` (L1414–1418), replace the hardcoded `MAX_STANDARD_TX_WEIGHT` bound with `effective_max_tx_weight` (which is already bounded `<= MAX_STANDARD_TX_WEIGHT`), preventing keypool burn, wallet commits, or unrelayable PSBT emission.
