---
id: "FND-021533"
type: "finding"
title: "bdk-dev TxBuilder::add_utxos retains the first duplicate outpoint instead of the final insertion"
summary: "In shrincsnet/bdk-dev src/wallet/tx_builder.rs:397-436, TxBuilder::add_utxos documents that only the final insertion takes effect for duplicate outpoints, but deduplicates forward with visited.insert(op), keeping the first occurrence and diverging from sequential add_utxo."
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
      role: "Wave 69 Sniper B Pinned-Paths Wallet & Miniscript Audit 2"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-024639"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low severity under policy/severity.yaml: a behavioral deviation from the documented deduplication contract and sequential add_utxo ordering under TxOrdering::Untouched, without affecting cryptographic security."
targets:
  - "IMP-net-wallet"
assumptions:
  - "Caller invokes TxBuilder::add_utxos with a slice containing a repeated OutPoint (for example &[op0, op1, op0]) and relies on TxOrdering::Untouched or documented last-write-wins ordering."
evidence: "Static verification of src/wallet/tx_builder.rs lines 397-436 in shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab."
finder_confidence: 0.90
prior_art: "Checked all PIN-R1-net-wallet findings and GitHub PRs; no prior finding covers TxBuilder::add_utxos forward visited.insert(op) deduplication."
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "397-436"
    symbol: "TxBuilder::add_utxos"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L397-L436"
links:
  - type: "about"
    target: "IMP-net-wallet"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, TxBuilder::add_utxos (src/wallet/tx_builder.rs:397-436) documents that if a UTXO is inserted multiple times, only the final insertion will take effect, yet deduplicates outpoints in forward order using visited.insert(op) (lines 407-412). As a result, add_utxos(&[op0, op1, op0]) retains the first occurrence ([op0, op1]) instead of the final insertion ([op1, op0]), diverging from sequential add_utxo calls under TxOrdering::Untouched."
---

## What the text says

In `bdk-dev`, `TxBuilder::add_utxos` (`src/wallet/tx_builder.rs` lines 397–436) states in its doc comment (line 397) that if a UTXO is inserted multiple times, only the final insertion will take effect.

## The issue

Lines 407–412 deduplicate the `outpoints` slice in forward order with `outpoints.iter().filter(|&&op| visited.insert(op))`. Because `HashSet::insert` returns `true` only on the first encounter and `false` on later encounters, `add_utxos` keeps the first occurrence of any duplicated `OutPoint` and drops later ones. Passing `&[op0, op1, op0]` yields input order `[op0, op1]` instead of `[op1, op0]`, contradicting both the doc comment and the behavior of sequential `add_utxo` calls.

## Does it matter

Low severity. Under `TxOrdering::Untouched` (where input ordering is preserved for deterministic PSBT/transaction construction), callers passing duplicate outpoints to `add_utxos` get the wrong input order compared to sequential `add_utxo` calls and the documented contract.

## What would fix it

Deduplicate in reverse order (collecting the last occurrence of each outpoint and reversing back) or remove prior occurrences as each outpoint is inserted so the final insertion determines the retained position.

## Words I introduce

None.

## Detailed Technical Analysis

In `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`), `src/wallet/tx_builder.rs:397-436`:
- Line 397 documents last-insertion-wins semantics.
- Lines 407–412 filter `outpoints.iter()` with `visited.insert(op)`, which implements first-insertion-wins instead.

## Method

A research subagent (`antigravity` using `gemini-4-neon-medium`) audited `src/wallet/tx_builder.rs` in `shrincsnet/bdk-dev` and cross-checked all existing findings; the primary agent verified the cited line range and checked prior work.
