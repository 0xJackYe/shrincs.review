---
id: "FND-031731"
type: "finding"
title: "TxConfirmStats::EstimateMedianVal uint32 underflow double-counts unconfirmed txs below height 1008"
summary: "In bitcoin-dev (src/policy/fees/block_policy_estimator.cpp:291, 308-310), EstimateMedianVal indexes unconfTxs[(nBlockHeight - confct) % bins] with uint32_t; when nBlockHeight < GetMaxConfirms() (12/48/1008), unsigned underflow wraps into active slots and double-counts unconfirmed txs."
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
lease: "LSE-037868"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: active mempool transactions are double-counted (and too-young transactions spuriously included) in extraNum, systematically distorting and inflating fee estimates or causing estimatesmartfee failures for the first 1,008 blocks of any new chain/signet."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, TxConfirmStats::EstimateMedianVal (src/policy/fees/block_policy_estimator.cpp:291, 308-310) computes unconfTxs[(nBlockHeight - confct) % bins] for confct in [confTarget, GetMaxConfirms()) using unsigned 32-bit arithmetic; when nBlockHeight < GetMaxConfirms() (12, 48, or 1008), confct > nBlockHeight underflows uint32_t and (since none of 12, 48, 1008 divide 2^32) wraps into active slots [0..nBlockHeight], double-counting unconfirmed txs."
targets:
  - "IMP-net-node"
assumptions:
  - "A node estimates fees on a chain with nBlockHeight < 1008 (such as a new SHRINCS signet, regtest, or testnet)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/policy/fees/block_policy_estimator.cpp L291 and L308-310 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for EstimateMedianVal and unconfTxs; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/policy/fees/block_policy_estimator.cpp` (lines 291, 308–310), `TxConfirmStats::EstimateMedianVal` sums unconfirmed transactions aged at least `confTarget` blocks via `for (unsigned int confct = confTarget; confct < GetMaxConfirms(); confct++) extraNum += unconfTxs[(nBlockHeight - confct) % bins][bucket];`, where `bins = unconfTxs.size()` equals `GetMaxConfirms()` (`12`, `48`, or `1008`).

## The issue

Whenever `nBlockHeight < GetMaxConfirms()` (the first 12, 48, or 1,008 blocks of any chain, including regtest and new SHRINCS signets), iterations with `confct > nBlockHeight` underflow 32-bit `unsigned int` to `2^32 - (confct - nBlockHeight)`. Because none of `12`, `48`, or `1008` divide `2^32` (`2^32 % 12 = 4`, `2^32 % 48 = 16`, `2^32 % 1008 = 16`), the modulo wraps directly into active slots `[0 .. nBlockHeight]`. For example, at `nBlockHeight = 5` with `bins = 12`, `confct = 6` evaluates `(5u - 6u) % 12u = 3u`, recounting transactions from height 3.

## Does it matter

Yes. Active mempool transactions are double-counted (and too-young transactions spuriously included) in `extraNum`, lowering `curPct` and systematically inflating fee estimates or causing `estimatesmartfee` failures during the first 1,008 blocks.

## What would fix it

Bound the loop by `confct <= nBlockHeight && confct < GetMaxConfirms()` (or compute `((nBlockHeight % bins) + bins - confct) % bins` and skip `confct > nBlockHeight`).

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/policy/fees/block_policy_estimator.cpp:291, 308-310`: `unconfTxs[(nBlockHeight - confct) % bins][bucket]` with `unsigned int`.

