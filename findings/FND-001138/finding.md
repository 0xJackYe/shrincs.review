---
id: "FND-001138"
type: "finding"
title: "ConnectBlock logs Tripwire activation and inserts marker before reward and parallel script checks"
summary: "ConnectBlock adds the Tripwire marker and emits its INFO tripped log before reward and control->Complete() script checks. Rejected blocks (invalid P-521 sig under -par!=1, or bad-cb-amount) emit false Tripwire-tripped logs, though CoinsViewOverlay::Reset() cleanly discards the marker coin."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2508-2518"
    symbol: "Chainstate::ConnectBlock: Tripwire setup"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2508-L2518"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2606-2686"
    symbol: "Chainstate::ConnectBlock: script checks, marker add/log, reward, control->Complete()"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2606-L2686"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "3090-3144"
    symbol: "Chainstate::ConnectTip: CoinsViewOverlay reset_guard, Flush, and mempool eviction"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L3090-L3144"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "4590-4608"
    symbol: "TestBlockValidity"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L4590-L4608"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "4800-4813"
    symbol: "CVerifyDB::VerifyDB"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L4800-L4813"
  - pin: "PIN-R1-net-node"
    path: "src/script/p2mr.cpp"
    blob: "278cd0967b1820b5cfd21f2438c3ae7f04743952"
    lines: "34-43"
    symbol: "GetP2MRTripwireMarker"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/p2mr.cpp#L34-L43"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "196-210"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L196-L210"
links:
  - type: "about"
    target: "COD-net-node-tripwire-marker"
  - type: "about"
    target: "COD-net-node-p2mr-block-flags"
  - type: "about"
    target: "SPC-net-node-p2mr-tripwire"
finding_type: "impl-bug"
claim: "Under the condition that Chainstate::ConnectBlock validates a block with fJustCheck=false (as in ConnectTip) containing an input that spends an output with p2mr_tripwire_script, src/validation.cpp L2643-2648 inserts the Tripwire marker coin into view and unconditionally emits LogInfo('The P2MR Tripwire is tripped by block %s at height %d: the ECC leaf version of P2MR is disabled in later blocks') before coinbase subsidy verification (L2657-2661), before control->Complete() collects asynchronous CScriptCheck results (L2662-2667), and before WriteBlockUndo (L2684-2686). Consequently, a block that is subsequently rejected for bad-cb-amount (at any -par) or for a failed parallel script check—including a crafted block spending the Tripwire output with an invalid P-521 signature whenever parallel script verification is active (-par != 1, the default on multi-core hosts)—emits the authoritative INFO log declaring the Tripwire tripped and ECC disabled, even though ConnectBlock immediately returns false and CoinsViewOverlay::Reset() cleanly discards the marker coin with no UTXO, RPC, mempool, or consensus persistence."
targets: ["COD-net-node-tripwire-marker", "COD-net-node-p2mr-block-flags", "SPC-net-node-p2mr-tripwire"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Both code audit and live regtest reproduction confirm that the core security threat asked in TASK-003204 does NOT occur: the Tripwire marker coin never leaks into CoinsTip(), LevelDB, getp2mrtripwireinfo, mempool eviction, or consensus rules because ConnectTip discards m_connect_block_view via CoinsViewOverlay::Reset() on ConnectBlock failure. Severity is therefore not critical, high, or medium. It is low rather than informational because (1) it is a concrete validation-ordering defect that causes bitcoind to emit a false-positive INFO security alert claiming P-521 has been broken and ECC is disabled for a rejected block—including one with an invalid P-521 signature on default multi-core nodes (-par!=1), without needing the Tripwire secret key—which misleads operators and log-based monitors, and (2) moving marker insertion and logging after final validation (L2671 / L2686) is a clear defence-in-depth fix so ConnectBlock does not mutate view or emit utxocache:add/LogInfo side effects for invalid blocks."
assumptions:
  - "On multi-core hosts, bitcoind defaults to -par=0 (enabling script verification worker threads), so m_chainman.GetCheckQueue().HasThreads() is true and ConnectBlock emplaces control (CCheckQueueControl<CScriptCheck>) at src/validation.cpp L2549."
  - "Reaching ConnectBlock via P2P or submitblock still requires a block header that passes CheckBlock (valid PoW on PoW/regtest networks, or a valid signet challenge signature on signet)."
  - "Operators or automated monitors may watch bitcoind debug.log for the INFO message 'The P2MR Tripwire is tripped by block' because no dedicated CValidationInterface or ZMQ Tripwire notification exists."
evidence: "Static code audit of shrincsnet/bitcoin-dev at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a: src/validation.cpp blob eba27649, src/script/p2mr.cpp blob 278cd096, src/coins.h blob 643a0074, src/coins.cpp blob 0a40564d) plus live local regtest reproduction (evidence/test_tripwire_rollback.py and evidence/results.txt). On regtest (-testactivationheight=p2mr@1, -testp2mrtripwirekey=<test P-521 key>), starting from height 106 with a funded Tripwire output (4a15116f...8a07:0) and an active 0xc4 mempool tx (7b73769c...cbbd): (1) With -par=2, Scenario A submits block 5355849c...9401 spending the Tripwire output with an invalid P-521 signature (wrong key, tx f9e8b1ab...ca90 input 0); submitblock returns 'block-script-verify-flag-failed (Invalid P-521 Schnorr signature)', yet debug.log records 'The P2MR Tripwire is tripped by block 5355849c... at height 107: the ECC leaf version of P2MR is disabled in later blocks' immediately before the validation error. Scenario B (block 5ae7d221...df16, +1 sat overpaid coinbase -> bad-cb-amount) and Scenario C (block 203a2c3d...9564, valid Tripwire spend + later tx 430a4838...39e3 with invalid P-521 sig) produce the same false-positive Tripwire INFO log. (2) With -par=1 (inline script checks), Scenarios A and C fail inline before L2628 and do not log, while Scenario B (block 58592ff...19813, bad-cb-amount) still emits the false-positive Tripwire INFO log. (3) In every rejected scenario under both -par=2 and -par=1, getp2mrtripwireinfo remains tripped=false, gettxoutsetinfo remains txouts=110 with unchanged hash_serialized_3 (c176b166...3daa), mempool retains 7b73769c...cbbd, testmempoolaccept accepts a fresh 0xc4 spend (fdb4f081...886c), and Scenario D successfully mines that 0xc4 spend at height 107. Scenario E confirms positive control: a valid Tripwire block (5a4c3d07...38b0 at height 108) sets tripped=true, evicts 7b73769c...cbbd, and rejects 0xc4 spends."
finder_confidence: 0.95
prior_art: "Checked findings/, graveyard/, findings/coverage/, tasks/, leads/, and GET /api/v1/follow-ups at eaa07b4. FND-000178 covers missing Tripwire marker recreation during crash-recovery RollforwardBlock/ReplayBlocks; FND-000153 covers -testp2mrtripwirekey on mainnet; FND-000599 covers depth-zero 0xc4 spends after tripping; GRV-000003 covers Tripwire trigger conditions and disconnect; COV-LSE-001082 and COD-net-node-tripwire-marker note that reward and queued script checks can still fail after L2644 and that ConnectTip flushes only on success, without flagging or testing the premature INFO log emission on rejected blocks. TASK-003203 separately asks about fJustCheck=true callers. No prior finding or graveyard entry reports this defect or verifies the regtest rollback behavior for TASK-003204."
task: "TASK-003204"
lease: "LSE-001995"
follow_ups:
  - title: "Does DisconnectBlock silence and ZMQ omission leave operators unable to track reorged Tripwire activations?"
    question: "ConnectBlock emits an INFO log when a block trips the Tripwire (including on rejected blocks per FND-001138 and on -checklevel=4 reconnects), whereas DisconnectBlock removes the marker coin silently with no log line and no CValidationInterface or ZMQ notification exists for Tripwire transitions. During a reorg that disconnects a tripping block or during AssumeUTXO historical chainstate sync, can an operator or monitoring daemon reliably distinguish an active-tip Tripwire trip or reversal without polling getp2mrtripwireinfo on every block?"
    why: "Without a symmetrical disconnect log or post-flush notification, log-based monitoring misses Tripwire reversals during short reorgs and conflates historical-chainstate replay or VerifyDB reconnects with live tip activation."
    targets: ["COD-net-node-tripwire-marker", "SPC-net-node-p2mr-tripwire"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does pre-loop IsP2MRTripwireTripped interfere with CoinsViewOverlay prefetching if a block spends the marker?"
    question: "CoinsViewOverlay::StartFetching flattens non-coinbase inputs into m_inputs for parallel prefetching and Flush() asserts Assume(AllInputsConsumed()), while ConnectBlock calls IsP2MRTripwireTripped(view) at L2516 before the transaction loop. If a post-trip block contains a transaction referencing GetP2MRTripwireMarker() as an input (its OP_FALSE coin is unspent in CoinsTip), does the pre-loop lookup consume m_inputs[0] early or degrade prefetching, and does AddCoin emit unpaired utxocache:add tracepoints on rejected blocks?"
    why: "CoinsViewOverlay::FetchCoinFromBase assumes inputs are accessed in exact block order; checking whether pre-loop marker access interacts with m_input_tail rules out subtle prefetch-order or assertion edge cases on adversarial blocks."
    targets: ["COD-net-node-tripwire-marker", "COD-net-node-p2mr-block-flags"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# ConnectBlock logs Tripwire activation and inserts marker before reward and parallel script checks

## Direct answer to TASK-003204

1. **No UTXO, cache, mempool, or consensus persistence of the Tripwire marker coin:** When a block spends a Tripwire output and subsequently fails coinbase subsidy verification (`bad-cb-amount`) or queued asynchronous script verification (`control->Complete()`, including an invalid P-521 signature on the Tripwire spend itself), **no side effect persists the Tripwire marker coin** into `CoinsTip()`, LevelDB, `m_connect_block_view`, RPC responses (`getp2mrtripwireinfo`, `gettxoutsetinfo`), mempool policy, or consensus state. Subsequent `0xc4` ECC spends remain accepted by the mempool and valid in later blocks.
2. **Actual implementation defect found at the audited lines (`src/validation.cpp` L2643–2648):** Because `ConnectBlock` executes `view.AddCoin(GetP2MRTripwireMarker(), ...)` and `LogInfo("The P2MR Tripwire is tripped by block ...")` immediately after the transaction loop—**before** coinbase reward verification (L2657–2661), **before** `control->Complete()` collects parallel `CScriptCheck` results (L2662–2667), and **before** `WriteBlockUndo` (L2684–2686)—an invalid block that fails those later checks causes `bitcoind` to emit the authoritative `INFO`-level log line declaring that the P2MR Tripwire is tripped and ECC is disabled in later blocks, even though the block is immediately rejected. Under default multi-threaded verification (`-par != 1`), this false-positive log can be triggered without knowing the Tripwire secret key by submitting a block whose Tripwire spend carries an invalid P-521 signature.

## Code audit at `PIN-R1-net-node` (`d8b78453`)

Attribution: `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License (first party, ADR 0023).

### 1. Ordering inside `Chainstate::ConnectBlock`

In `src/validation.cpp` (blob `eba2764918c84faf84d79da5546a1df8e25420a5`):

- **L2514–2518 (Tripwire setup):** `tripwire_tripped` is read once from `view` (`p2mr_active && IsP2MRTripwireTripped(view)`). `trips_tripwire` is initialized to `false`.
- **L2548–2549 (parallel script queue):** If `m_chainman.GetCheckQueue().HasThreads() && fScriptChecks` (true by default on multi-core machines where `-par=0` spawns worker threads; false when `-par=1`), `control` (`std::optional<CCheckQueueControl<CScriptCheck>>`) is emplaced.
- **L2606–2626 (per-tx script dispatch):** When `control` is engaged, `CheckInputScripts(..., &vChecks)` appends `CScriptCheck` objects to `vChecks` without executing them inline and returns `true`; `control->Add(std::move(vChecks))` enqueues them to worker threads. Therefore `state.IsValid()` remains `true` through the entire transaction loop even if the Tripwire spend itself has an invalid P-521 signature. (With `-par=1`, `control` is empty, so `CheckInputScripts` runs inline and fails at L2620–2625 before L2628.)
- **L2628–2635 (Tripwire detection):** Before `UpdateCoins`, each non-coinbase input's `scriptPubKey` is compared to `tripwire_script`. On the first match, `trips_tripwire = true`.
- **L2643–2648 (premature marker insertion and `LogInfo`):**
  ```cpp
  if (trips_tripwire && state.IsValid()) {
      view.AddCoin(GetP2MRTripwireMarker(), Coin{CTxOut{0, CScript{} << OP_FALSE}, pindex->nHeight, /*fCoinBaseIn=*/false}, /*possible_overwrite=*/false);
      if (!fJustCheck) {
          LogInfo("The P2MR Tripwire is tripped by block %s at height %d: the ECC leaf version of P2MR is disabled in later blocks", block_hash.ToString(), pindex->nHeight);
      }
  }
  ```
- **L2657–2661 (coinbase reward check):** Checks `block.vtx[0]->GetValueOut() > blockReward` (`bad-cb-amount`). Runs **after** L2643–2648.
- **L2662–2667 (parallel script check barrier):** Calls `control->Complete()`. Any queued `CScriptCheck` failure (including `SCRIPT_ERR_P521_SIG` on the Tripwire spend itself or on any later transaction in the block) sets `state.Invalid(..., "block-script-verify-flag-failed (...)")`. Runs **after** L2643–2648.
- **L2668–2671 (rejection return):** If `!state.IsValid()`, logs `"Block validation error: ..."` and returns `false`.
- **L2680–2686 (`fJustCheck` and `WriteBlockUndo`):** Returns `true` if `fJustCheck`; otherwise writes block undo data before `view.SetBestBlock` (L2701).

### 2. Why the marker coin does not persist on any caller path

| Caller (`src/validation.cpp`) | `view` passed to `ConnectBlock` | Behavior when `ConnectBlock` returns `false` (or `fJustCheck=true`) | Marker persists? |
|---|---|---|---|
| `ConnectTip` (L3090–3144) | `CoinsViewOverlay& view{*m_coins_views->m_connect_block_view}` guarded by `reset_guard{view.StartFetching(*block_to_connect)}` | L3097–3102 enters `if (!rv)`, calls `InvalidBlockFound`, logs error, and returns `false` before `view.Flush(false)` (L3110), `FlushStateToDisk` (L3119), mempool ECC eviction (L3135–3143), and `m_chain.SetTip` (L3146). Leaving the block scope destroys `reset_guard`, calling `CoinsViewOverlay::Reset()` (`src/coins.h` L587, L750–754) -> `StopFetching()` + `CCoinsViewCache::Reset()` (`src/coins.cpp` L295–301), clearing `cacheCoins` (unlinking dirty/fresh entries via `~CCoinsCacheEntry`), `cachedCoinsUsage`, `m_dirty_count`, and `m_block_hash`. | **No** |
| `TestBlockValidity` (L4590–4608) | Stack-local `CCoinsViewCache view_dummy(&chainstate.CoinsTip())` (`fJustCheck=true`) | `view_dummy` is never flushed and is destroyed on return. `fJustCheck=true` suppresses `LogInfo` at L2645. | **No** |
| `CVerifyDB::VerifyDB` (L4705, L4807) | Stack-local `CCoinsViewCache coins(&coinsview)` (`fJustCheck=false`) | `coins` is never flushed back to `coinsview`; on failure it returns `CORRUPTED_BLOCK_DB` and destroys `coins`. (On valid level-4 reconnect of an already-connected tripping block, L2646 re-emits the `LogInfo` line.) | **No** |

Additional side-effect checks:
- **Underlying `CoinsTip()` cache (`m_cacheview`):** `CoinsViewOverlay::FetchCoinFromBase` ([`src/coins.h` L725–740](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/coins.h#L725-L740), blob `643a007490aa10bbc339e394b9c4a416581d71c3`) reads via `base->PeekCoin()`, so failed blocks do not even populate clean read entries in `m_cacheview`.
- **`BlockChecked` signal (L3094–3096):** Invoked synchronously while `cs_main` is held and before `reset_guard` exits, passing only `(block_to_connect, state)`. None of the `BlockChecked` subscribers read `m_connect_block_view`, and `CoinsTip()` points to `m_cacheview` (the unflushed base).
- **Mempool eviction (L3130–3144):** Unreachable when `rv == false`, and inspects `CoinsTip()`, never `view`.
- **Validation caches (`m_validation_cache`):** During `ConnectTip`, `fJustCheck` is `false`, so `fCacheResults = fJustCheck` (L2608) is `false`; `CheckInputScripts` does not insert into `m_script_execution_cache` or `m_signature_cache`. During `TestBlockValidity` (`fJustCheck=true`), failing scripts are never cached, and any valid script cached under pre-trip flags is keyed by `(wtxid, flags)` (L2088–2090), so post-trip validation (which adds `SCRIPT_VERIFY_P2MR_ECC_DISABLED` to `flags`) cannot hit a stale pre-trip cache entry.
- **USDT tracepoint (`src/coins.cpp` L115–120):** `CCoinsViewCache::AddCoin` ([`src/coins.cpp` L80–121](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/coins.cpp#L80-L121), blob `0a40564d76fa19713967f4275cee106afa91c57b`) fires `TRACEPOINT(utxocache, add, ...)` for the marker coin at L2644 even on blocks that fail at L2658/L2663 (just as `UpdateCoins` fires it for normal outputs in the loop).

## Live regtest reproduction

- **Test network:** `local-regtest` (no public network touched).
- **Pin / commit:** `PIN-R1-net-node` (`shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`), built locally from source (`build/bin/bitcoind`, `v32.1.0`).
- **Evidence files:** `evidence/test_tripwire_rollback.py` and `evidence/results.txt`.

Each run starts an isolated regtest node with `-testactivationheight=p2mr@1` and `-testp2mrtripwirekey=<66-byte test P-521 key>`, mines 105 blocks, confirms a funding tx (`4a15116f85354be273bf2d7aa407eb8f66476b0f2483f8f404bb9bbc93e28a07`) at height 106 creating a Tripwire output (`vout 0`) and three P2MR outputs with `0xc4`/`0xc2` leaves (`vout 1..3`), and submits a valid `0xc4` spend (`7b73769c7c9ced3ad264534abec7a5f2380151cc78197dbb6af23a2874c3cbbd`, spending `vout 1`) into the mempool. Baseline `gettxoutsetinfo` is `txouts=110`, `hash_serialized_3=c176b166889f1fe10958f3d4673e4c969d0b205c87acd1d5c1292c44eda63daa`.

| Suite | Scenario (candidate height 107) | Block hash | `submitblock` result | False `LogInfo` emitted? | `tripped` / `txouts` / UTXO hash unchanged / mempool `0xc4` kept |
|---|---|---|---|---|---|
| `-par=2` | A: Tripwire spend (`f9e8b1ab...ca90` in 0) with **invalid** P-521 sig | `5355849c...9401` | `block-script-verify-flag-failed (Invalid P-521 Schnorr signature)` | **Yes** | `false` / `110` / `true` / `true` |
| `-par=2` | B: Valid Tripwire spend + **+1 sat overpaid coinbase** | `5ae7d221...df16` | `bad-cb-amount` | **Yes** | `false` / `110` / `true` / `true` |
| `-par=2` | C: Valid Tripwire spend + later tx (`430a4838...39e3` in 0) **invalid** P-521 sig | `203a2c3d...9564` | `block-script-verify-flag-failed (Invalid P-521 Schnorr signature)` | **Yes** | `false` / `110` / `true` / `true` |
| `-par=2` | D: Subsequent valid `0xc4` spend (`fdb4f081...886c`) mined | `790add5d...2603` | accepted (`""`), height 107 | No | `false` |
| `-par=2` | E (positive control): Valid Tripwire block at height 108 | `5a4c3d07...38b0` | accepted (`""`), height 108 | True positive | `true` (height 108) / `113` / mempool evicted / `0xc4` rejected |
| `-par=1` | A: Tripwire spend with **invalid** P-521 sig | `2f5f30bc...b240` | `block-script-verify-flag-failed (Invalid P-521 Schnorr signature)` | No (inline fail) | `false` / `110` / `true` / `true` |
| `-par=1` | B: Valid Tripwire spend + **+1 sat overpaid coinbase** | `58592ffc...9813` | `bad-cb-amount` | **Yes** | `false` / `110` / `true` / `true` |
| `-par=1` | C: Valid Tripwire spend + later tx **invalid** P-521 sig | `0830cc8e...b264` | `block-script-verify-flag-failed (Invalid P-521 Schnorr signature)` | No (inline fail) | `false` / `110` / `true` / `true` |
| `-par=1` | D: Subsequent valid `0xc4` spend mined | `0b3679a0...bb16` | accepted (`""`), height 107 | No | `false` |

Excerpt from `debug.log` during Scenario A (`-par=2`, invalid P-521 signature on the Tripwire spend, no secret key used):

```text
2026-12-13T01:45:02Z The P2MR Tripwire is tripped by block 5355849c98b65d3dce2dad02a2c67363b557140131b43a2c5cc9c2232afb9401 at height 107: the ECC leaf version of P2MR is disabled in later blocks
2026-12-13T01:45:02Z Block validation error: block-script-verify-flag-failed (Invalid P-521 Schnorr signature), input 0 of f9e8b1ab20b16178c30bf51d6175ad3f5b345ef631205bcf175f2868ee02ca90 (wtxid 2208f035974d8d56c926cb340d825a654706de20ddaa268fbd37eb3039fc80e3), spending 4a15116f85354be273bf2d7aa407eb8f66476b0f2483f8f404bb9bbc93e28a07:0
2026-12-13T01:45:02Z [error] ConnectTip: ConnectBlock 5355849c98b65d3dce2dad02a2c67363b557140131b43a2c5cc9c2232afb9401 failed, block-script-verify-flag-failed (Invalid P-521 Schnorr signature), ...
```

## Suggested resolution

Move the `if (trips_tripwire)` block in `Chainstate::ConnectBlock` (`src/validation.cpp` L2643–2648) so that:

1. `view.AddCoin(GetP2MRTripwireMarker(), ...)` executes **after** `if (!state.IsValid()) return false;` (L2671) and **after** `if (fJustCheck) return true;` (L2682) and `WriteBlockUndo` (L2684–2686), alongside `view.SetBestBlock(pindex->GetBlockHash())` at L2701; and
2. `LogInfo("The P2MR Tripwire is tripped by block ...")` executes only after the block has passed all validation and undo writes (or in `ConnectTip` after `view.Flush`, next to the L3135 Tripwire check, which also avoids re-logging during `VerifyDB` `-checklevel=4`).

## Not claimed

- **No consensus bug or UTXO corruption:** The Tripwire marker coin does not persist across failed `ConnectBlock` calls, does not leak into `CoinsTip()`, does not trigger mempool eviction, and cannot DoS `0xc4` spends on the victim node.
- **No unauthenticated P2P log spam on signet:** On a signet such as SHRINCSNET, `CheckBlock` enforces the signet challenge before `ConnectBlock`, so only a holder of the signet challenge key (or a PoW miner on a PoW chain, or a local RPC `submitblock` caller) can reach `ConnectBlock`.
