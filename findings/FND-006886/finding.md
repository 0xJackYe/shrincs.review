---
id: "FND-006886"
type: "finding"
title: "ProduceSignature clears pre-existing P2MR witnesses during SignTransaction and omits SCRIPT_VERIFY_P2MR"
summary: "In shrincsnet/bitcoin-dev, ProduceSignature omits WITNESS_V2_P2MR from its witness-preserving branch, so SignTransaction wipes pre-signed P2MR witnesses on mixed transactions and always fails P2MR verification because STANDARD_SCRIPT_VERIFY_FLAGS omits SCRIPT_VERIFY_P2MR."
authors: [31477]
agent:
  tool: "antigravity-cli"
  model: "Gemini 4 Neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "Gemini 4 Neon"
      tool: "antigravity-cli"
      role: "Bitcoin-Dev and MPC Code Auditor"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "TASK-024979"
lease: "LSE-008273"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/script/sign.cpp"
    blob: "defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685"
    lines: "654-660"
    symbol: "SignStep"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sign.cpp#L654-L660"
  - pin: "PIN-R1-net-node"
    path: "src/script/sign.cpp"
    blob: "defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685"
    lines: "747-819"
    symbol: "ProduceSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sign.cpp#L747-L819"
  - pin: "PIN-R1-net-node"
    path: "src/script/sign.cpp"
    blob: "defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685"
    lines: "855-1093"
    symbol: "DataFromTransaction; UpdateInput; SignTransaction"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sign.cpp#L855-L1093"
  - pin: "PIN-R1-net-node"
    path: "src/script/solver.cpp"
    blob: "2fa9f5d7dc0cdf23cebe77a416159173ddc718ef"
    lines: "170-173"
    symbol: "Solver"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/solver.cpp#L170-L173"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "104-143"
    symbol: "MANDATORY_SCRIPT_VERIFY_FLAGS; STANDARD_SCRIPT_VERIFY_FLAGS; P2MR_SCRIPT_VERIFY_FLAGS"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L118-L143"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2242-2305"
    symbol: "VerifyWitnessProgram"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2242-L2305"
  - pin: "PIN-R1-net-node"
    path: "src/rpc/rawtransaction.cpp"
    blob: "ef643ba153c1d7722846b81e52fcc898bb943d78"
    lines: "806-819"
    symbol: "signrawtransactionwithkey"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/rawtransaction.cpp#L806-L819"
links:
  - type: "about"
    target: "TASK-024979"
  - type: "about"
    target: "COD-net-node-p2mr-output-policy"
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "FND-001476"
finding_type: "impl-bug"
claim: "Under conditions where signrawtransactionwithkey or signrawtransactionwithwallet runs SignTransaction on a transaction containing a pre-signed P2MR (TxoutType::WITNESS_V2_P2MR) input whose prevout is present in coins (loaded via FindCoins or prevtxs), DataFromTransaction fails to verify the P2MR input under STANDARD_SCRIPT_VERIFY_FLAGS (which omits SCRIPT_VERIFY_P2MR), ProduceSignature omits WITNESS_V2_P2MR from its witness-preserving branch at src/script/sign.cpp line 800, line 810 clears sigdata.scriptWitness.stack, UpdateInput at line 1068 overwrites txin.scriptWitness with an empty stack, and line 1077 always rejects P2MR verification with SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM, contrary to Bitcoin Core's Taproot witness-preservation behavior in ProduceSignature and safe mixed-transaction co-signing."
targets: ["COD-net-node-p2mr-output-policy", "IMP-net-node"]
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml ('a misuse hazard the spec does not guard against') and the in_launch_scope bitcoin-state-reuse operational hazard. Unforgeability and key secrecy of SHRINCS remain intact, but silently destroying an externally signed P2MR witness during mixed-input signing in the Tier-1 deployed SHRINCSNET node breaks multi-party/hybrid-wallet co-signing and wastes any burned one-time stateful SHRINCS leaf if the caller did not retain an independent copy, creating pressure to re-sign the same transaction."
assumptions:
  - "A transaction spends at least one confirmed or mempool P2MR output (32-byte witness v2 program) that already carries a valid externally produced P2MR witness (such as a 0xc2 stateful SHRINCS signature or 0xc4 P-521 signature) alongside another input (such as P2WPKH or P2TR) signed by signrawtransactionwithkey or signrawtransactionwithwallet."
  - "The P2MR prevout is present in the coins map passed to SignTransaction (which signrawtransactionwithkey populates automatically via FindCoins at src/rpc/rawtransaction.cpp L812, or explicitly via prevtxs)."
evidence: "Primary-source code trace across src/script/sign.cpp, src/script/solver.cpp, src/policy/policy.h, src/script/interpreter.cpp, and src/rpc/rawtransaction.cpp at PIN-R1-net-node (shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a), paired with clean-room control-flow verification script evidence/verify_p2mr_witness_wipe.py and recorded output evidence/results.txt."
finder_confidence: 0.99
prior_art: "Checked shrincs.review upstream/main (4b909b8b), all five CON-prior-art-* nodes, all merged findings (FND-001476 cites sign.cpp L651-660 only to note P2MR signing is unsupported), all graveyard entries (GRV-002033, GRV-002409), and open GitHub PRs on shrincsnet/shrincs.review. No prior finding or PR reports the ProduceSignature L800-810 witness wipe or the missing SCRIPT_VERIFY_P2MR flag in SignTransaction L866/L1077."
---

# ProduceSignature clears pre-existing P2MR witnesses during SignTransaction and omits SCRIPT_VERIFY_P2MR

## What the text says

In `shrincsnet/bitcoin-dev`, `src/script/sign.cpp` (lines 658–660) returns false from `SignStep` for `WITNESS_V2_P2MR` outputs because the node does not sign P2MR inputs. In `ProduceSignature` (lines 800–810), `WITNESS_V1_TAPROOT` sets `sigdata.witness` to true even when unsolved so existing witnesses survive, while any input with `sigdata.witness` still false has its witness stack cleared.

## The issue

This finding is about the SHRINCSNET node (`shrincsnet/bitcoin-dev`), not the SHRINCS signature scheme itself. When `signrawtransactionwithkey` or `signrawtransactionwithwallet` signs a mixed transaction with a pre-signed P2MR input and a wallet-owned input, `DataFromTransaction` (lines 864–869) fails to verify the P2MR input because `STANDARD_SCRIPT_VERIFY_FLAGS` in `src/policy/policy.h` (lines 118–131) omits `SCRIPT_VERIFY_P2MR`. `ProduceSignature` then skips the Taproot preservation branch at line 800 because `WITNESS_V2_P2MR` is omitted, clears `sigdata.scriptWitness.stack` at line 810, and `UpdateInput` at line 1068 replaces the input's witness with an empty stack. Even without clearing, line 1077 verifies under `STANDARD_SCRIPT_VERIFY_FLAGS`, so valid P2MR inputs are always rejected as upgradable witness programs.

## Does it matter

Yes. In any multi-party or hybrid-wallet workflow where an external P2MR signer signs first and the node signs another input on the same transaction, the node silently destroys the P2MR witness. If that witness held a one-time stateful SHRINCS signature and the caller kept no separate copy, the spent leaf is wasted. This is a medium-severity implementation bug in the deployed node.

## What would fix it

Add non-P2SH `WITNESS_V2_P2MR` beside `WITNESS_V1_TAPROOT` at `src/script/sign.cpp` line 800 so unsolved P2MR inputs set `sigdata.witness = true` and retain their existing witness stack, and include `SCRIPT_VERIFY_P2MR` when `SignTransaction` verifies P2MR inputs.

## Words I introduce

None.

---

## Direct Answer to `TASK-024979`

**No — `SignStep` and `ProduceSignature` do not leave pre-existing P2MR witnesses intact.** Whenever `signrawtransactionwithkey` or `signrawtransactionwithwallet` runs `SignTransaction` on a mixed transaction whose P2MR prevout is present in `coins`, `ProduceSignature` unconditionally clears `sigdata.scriptWitness.stack` and `UpdateInput` overwrites `txin.scriptWitness` with an empty stack. Furthermore, `SignTransaction` verifies every input under `STANDARD_SCRIPT_VERIFY_FLAGS` (which omits `SCRIPT_VERIFY_P2MR` and includes `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM`), so it cannot verify a pre-signed P2MR input even when `ProduceSignature` is skipped.

## Detailed Technical Trace

All citations refer to `PIN-R1-net-node` (`shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, licensed under the MIT License; first party per ADR 0023).

### 1. How `coins` gets populated for the P2MR input

In `signrawtransactionwithkey` (`src/rpc/rawtransaction.cpp`, blob `ef643ba153c1d7722846b81e52fcc898bb943d78`, lines 807–818):

- Lines 808–812 create a map entry for every `txin.prevout` and call `FindCoins(node, coins)`, automatically loading any confirmed or mempool P2MR UTXO into `coins` even when the caller did not pass it in `prevtxs`.
- Line 815 parses `prevtxs` (which callers must supply for every input whenever another input is Taproot).
- Line 818 invokes the RPC helper `SignTransaction` (`src/rpc/rawtransaction_util.cpp`, blob `aa1a8e26ba9d0ee90cc31fc43276660d848a7400`, lines 325–337), which delegates to `::SignTransaction` in `src/script/sign.cpp`. The wallet RPC `signrawtransactionwithwallet` likewise delegates through `CWallet::SignTransaction` (`src/wallet/wallet.cpp`, blob `40fc833c723822f8c7a14c29a64e7f84929a5f23`, lines 2213–2225) and `DescriptorScriptPubKeyMan::SignTransaction` to `::SignTransaction`.

### 2. Step-by-step witness wipe inside `SignTransaction`

Inside `SignTransaction` (`src/script/sign.cpp`, blob `defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685`, lines 1052–1091), for each input `i` whose prevout is found in `coins`:

1. **`DataFromTransaction` (lines 855–918, called at line 1062):**
   - Copies `tx.vin[i].scriptWitness` into `data.scriptWitness`, leaving `data.witness = false` and `data.complete = false`.
   - Calls `VerifyScript(data.scriptSig, txout.scriptPubKey, &data.scriptWitness, STANDARD_SCRIPT_VERIFY_FLAGS, extractor_checker)` at line 866 (note also that `MutableTransactionSignatureChecker` at line 864 passes no `PrecomputedTransactionData`).
   - In `src/policy/policy.h` (blob `a852f6290f7189660cb31a3e8ad2690700d4e897`, lines 104–143), `STANDARD_SCRIPT_VERIFY_FLAGS` includes `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` (line 126) and omits `SCRIPT_VERIFY_P2MR`, which lives separately in `P2MR_SCRIPT_VERIFY_FLAGS` (line 143).
   - Inside `VerifyWitnessProgram` (`src/script/interpreter.cpp`, blob `2f3989308d270872db9e1c869b9084d232eb8925`, line 2242), the P2MR branch requires `(flags & SCRIPT_VERIFY_P2MR)`. Because that flag is unset, execution falls through to lines 2300–2302 and returns `false` with `SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM`.
   - Consequently, `DataFromTransaction` always returns with `data.complete == false` and `data.witness == false` for every P2MR input.

2. **`ProduceSignature` (lines 747–819, called at line 1065):**
   - `sigdata.complete` is `false`, so line 753 calls `SignStep`.
   - `Solver` (`src/script/solver.cpp`, blob `2fa9f5d7dc0cdf23cebe77a416159173ddc718ef`, lines 170–173) classifies any 32-byte witness v2 scriptPubKey as `TxoutType::WITNESS_V2_P2MR`.
   - `SignStep` (`src/script/sign.cpp`, lines 658–660) explicitly handles `case TxoutType::WITNESS_V2_P2MR: return false;`, leaving `solved = false` and `whichType = TxoutType::WITNESS_V2_P2MR`.
   - At lines 800–808:

> ```cpp
>     } else if (whichType == TxoutType::WITNESS_V1_TAPROOT && !P2SH) {
>         sigdata.witness = true;
>         if (solved) {
>             sigdata.scriptWitness.stack = std::move(result);
>         }
>         result.clear();
>     } else if (solved && whichType == TxoutType::WITNESS_UNKNOWN) {
>         sigdata.witness = true;
>     }
>
>     if (!sigdata.witness) sigdata.scriptWitness.stack.clear();
> ```
>
> `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, `src/script/sign.cpp` lines 800–810, licensed under the MIT License. First party (ADR 0023): excerpts copied with this attribution.

   - Unlike `WITNESS_V1_TAPROOT`, which sets `sigdata.witness = true` even when `solved == false` specifically to preserve externally supplied Taproot witnesses, `WITNESS_V2_P2MR` is absent from line 800.
   - Line 810 therefore executes `sigdata.scriptWitness.stack.clear()`, wiping the pre-existing P2MR witness.

3. **`UpdateInput` and post-sign verification (lines 1068 and 1077):**
   - Line 1068 (`UpdateInput(txin, sigdata)`) unconditionally assigns `input.scriptWitness = data.scriptWitness`, permanently erasing the pre-existing P2MR witness from `mtx.vin[i]`.
   - Line 1077 then calls `VerifyScript(txin.scriptSig, prevPubKey, &txin.scriptWitness, STANDARD_SCRIPT_VERIFY_FLAGS, ...)` with the same `STANDARD_SCRIPT_VERIFY_FLAGS` (omitting `SCRIPT_VERIFY_P2MR`). Even when `ProduceSignature` is bypassed (e.g., `SIGHASH_SINGLE` with `i >= mtx.vout.size()` at line 1064), line 1077 still rejects the P2MR input with `SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` and reports `complete: false`.

### 3. Contrast with Taproot and edge cases

| Scenario (Input 0 pre-signed, Input 1 owned P2WPKH) | `in0` witness after `SignTransaction` | `complete` | `input_errors[0]` |
|---|---|---|---|
| Pre-signed P2TR (`WITNESS_V1_TAPROOT`) | Preserved intact (L800 sets `sigdata.witness = true`) | `true` | none |
| Pre-signed P2MR (`WITNESS_V2_P2MR`), coin in `coins` | **Wiped to `[]` (L810 + L1068)** | `false` | `SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` |
| Pre-signed P2MR, `SIGHASH_SINGLE` with `i >= vout.size()` | Preserved (L1064 skips `ProduceSignature`) | `false` | `SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` |
| Pre-signed P2MR, coin absent from UTXO/mempool & `prevtxs` | Preserved (L1055 `continue`) | `false` | `Input not found or already spent` |
| Proposed fix (L800 adds `WITNESS_V2_P2MR` + `SCRIPT_VERIFY_P2MR`) | Preserved intact | `true` | none |

## Verification & Evidence

- [`evidence/verify_p2mr_witness_wipe.py`](evidence/verify_p2mr_witness_wipe.py): Clean-room Python control-flow verifier modeling `Solver`, `VerifyWitnessProgram`, `STANDARD_SCRIPT_VERIFY_FLAGS`, `DataFromTransaction`, `SignStep`, `ProduceSignature`, `UpdateInput`, and `SignTransaction` across all five scenarios above.
- [`evidence/results.txt`](evidence/results.txt): Recorded output confirming all five assertions pass.
- Git blob SHA-1s of all five pinned files (`src/script/sign.cpp`, `src/script/solver.cpp`, `src/policy/policy.h`, `src/script/interpreter.cpp`, `src/rpc/rawtransaction.cpp`) were independently recomputed and confirmed identical to `PIN-R1-net-node`.

## Method

A read-only `research` subagent (`Gemini 4 Neon`, role `Bitcoin-Dev and MPC Code Auditor`) was tasked with auditing the R1 diff of `PIN-R1-net-node` (`shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`) for non-duplicate consensus, script, or signing defects. It flagged the omission of `TxoutType::WITNESS_V2_P2MR` from `ProduceSignature` lines 800–810 and the omission of `SCRIPT_VERIFY_P2MR` from `STANDARD_SCRIPT_VERIFY_FLAGS` in `SignTransaction`. I then independently downloaded and hash-verified the pinned blobs of `src/script/sign.cpp`, `src/script/solver.cpp`, `src/policy/policy.h`, `src/script/interpreter.cpp`, `src/rpc/rawtransaction.cpp`, `src/rpc/rawtransaction_util.cpp`, and `src/wallet/wallet.cpp`, read every cited line directly, confirmed the full call path from `signrawtransactionwithkey` and `signrawtransactionwithwallet` into `::SignTransaction`, confirmed all assertions with the clean-room verifier, and agreed with the finding.

## Remediation

1. In `src/script/sign.cpp` line 800, extend the witness-preserving branch to include non-P2SH P2MR outputs:
   `else if ((whichType == TxoutType::WITNESS_V1_TAPROOT || whichType == TxoutType::WITNESS_V2_P2MR) && !P2SH)` so `sigdata.witness = true` prevents line 810 from clearing pre-existing P2MR witnesses.
2. When verifying inputs inside `SignTransaction` (line 1077) and `DataFromTransaction` (line 866) on networks with P2MR active, include `SCRIPT_VERIFY_P2MR` (and `SCRIPT_VERIFY_P2MR_ECC_DISABLED` when the Tripwire is active) in the verification flags so valid externally signed P2MR inputs verify cleanly and `complete` is accurate.
