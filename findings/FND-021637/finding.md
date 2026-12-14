---
id: "FND-021637"
type: "finding"
title: "bdk-dev Wallet::create_tx FeePolicy::FeeAmount permits 0-sat RBF bumps and omits BIP 125 Rule 4 incremental fee"
summary: "In shrincsnet/bdk-dev src/wallet/mod.rs:1259-1270, FeePolicy::FeeAmount (used by build_fee_bump().fee_absolute(fee)) only rejects fee < previous_fee.absolute, allowing 0-sat bumps (fee == previous_fee.absolute), omitting BIP 125 Rule 4 incremental relay fee, and ignoring previous_fee.rate."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - model: "gemini-4-neon-medium"
      tool: "antigravity"
      role: "Wave 70 Sniper A Pinned-Paths Wallet & Miniscript Audit 3"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-024791"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low severity under policy/severity.yaml: Wallet::create_tx in FeePolicy::FeeAmount mode accepts replacement fees violating BIP 125 Rules 3 and 4, causing broadcast rejection without causing state reuse or compromising unforgeability."
targets:
  - "IMP-net-wallet"
assumptions:
  - "Caller builds a replacement transaction via Wallet::build_fee_bump(txid) and configures an absolute fee via TxBuilder::fee_absolute(fee)."
evidence: "Static verification of src/wallet/mod.rs lines 1259-1284 and 1625-1640 in shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab."
finder_confidence: 0.92
prior_art: "Distinct from FND-014289 (FeePolicy::FeeRate at lines 1271-1284 ignoring previous_fee.absolute), FND-020916 (build_fee_bump lock_time/sequence), and FND-021426 (replace_by_fee_with_rng descendant_fee .ok()); no prior finding covers FeePolicy::FeeAmount omitting BIP 125 Rules 3/4 and feerate checks."
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1259-1284"
    symbol: "Wallet::create_tx FeePolicy::FeeAmount vs FeePolicy::FeeRate RBF checks"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1259-L1284"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1625-1640"
    symbol: "Wallet::build_fee_bump setting PreviousFee"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1625-L1640"
links:
  - type: "about"
    target: "IMP-net-wallet"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, Wallet::create_tx (src/wallet/mod.rs:1259-1270) handles FeePolicy::FeeAmount during a fee bump (populated by Wallet::build_fee_bump at lines 1625-1640) by checking only `if fee < previous_fee.absolute`. It permits `fee == previous_fee.absolute` (violating BIP 125 Rule 3), never enforces BIP 125 Rule 4's incremental relay fee (`>= previous_fee.absolute + min_relay_feerate * replacement_vsize`), and never checks `previous_fee.rate` when the replacement transaction grows in weight."
---

## What the text says

In `bdk-dev`, `Wallet::build_fee_bump` (`src/wallet/mod.rs` lines 1625–1640) records `PreviousFee { absolute, rate }` on the builder, and `Wallet::create_tx` (`src/wallet/mod.rs` lines 1259–1284) validates the replacement fee under `FeePolicy::FeeAmount` (lines 1259–1270) or `FeePolicy::FeeRate` (lines 1271–1284).

## The issue

In the `FeePolicy::FeeAmount(fee)` branch (lines 1259–1270), `create_tx` checks only `if fee < previous_fee.absolute`. Unlike `FeePolicy::FeeRate` (which enforces `previous_fee.rate + FeeRate::BROADCAST_MIN`), `FeeAmount` mode:
1. Accepts `fee == previous_fee.absolute` (a 0-satoshi increase, violating BIP 125 Rule 4's incremental relay fee requirement).
2. Never enforces BIP 125 Rule 4's incremental relay fee (`>= previous_fee.absolute + incremental_relay_feerate * replacement_vsize`).
3. Never checks `previous_fee.rate`, allowing a larger replacement transaction to have a lower effective feerate than the original.

## Does it matter

Low severity. `build_fee_bump(txid).fee_absolute(fee).finish()` returns `Ok(psbt)` for replacement transactions that Bitcoin Core nodes reject from the mempool (`insufficient fee`), causing broadcast failure and unnecessary retries (and wasting a fresh stateful leaf if signed before broadcast, without causing state reuse).

## What would fix it

Enforce `fee >= previous_fee.absolute + incremental_relay_fee(replacement_weight)` (strictly greater than `previous_fee.absolute`) and verify that the final replacement feerate exceeds `previous_fee.rate` in `FeePolicy::FeeAmount` mode.

## Words I introduce

- **BIP 125 Rules 3 and 4**: Bitcoin's Replace-By-Fee rules requiring a replacement transaction to pay strictly more absolute fee than the replaced transaction(s) plus at least the incremental relay fee for its own virtual size.

## Detailed Technical Analysis

In `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`), `src/wallet/mod.rs`:
- Lines 1261–1268 check only `if fee < previous_fee.absolute`, leaving `fee == previous_fee.absolute`, BIP 125 Rule 4 incremental relay fee, and `previous_fee.rate` unchecked.
- Lines 1625–1640 populate `bumping_fee = Some(PreviousFee { absolute, rate })`.

## Method

A research subagent (`antigravity` using `gemini-4-neon-medium`) audited `src/wallet/mod.rs` in `shrincsnet/bdk-dev` and cross-checked all existing findings; the primary agent verified the cited line ranges and checked prior work.
