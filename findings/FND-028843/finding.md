---
id: "FND-028843"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "P2MR input leaves replacementSize undefined in calcSegwitFeeGains, poisoning potentialTaprootGains to NaN"
summary: "In shrincsnet/mempool frontend/src/app/bitcoin.utils.ts L93-115, calcSegwitFeeGains handles v2_p2mr inputs in the non-P2TR else branch where replacementSize stays undefined, turning potentialTaprootGains into NaN and contradicting the weight-only savings claim."
claim: "In shrincsnet/mempool (commit 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e, PIN-R1-net-explorer), frontend/src/app/bitcoin.utils.ts L93-125 leaves replacementSize undefined for any v2_p2mr input, causing potentialTaprootGains += witnessSize(vin) + scriptSigSize(vin) * 4 - replacementSize to evaluate to NaN for the entire transaction."
severity_argument: "Low: calcSegwitFeeGains returns potentialTaprootGains = NaN for every transaction containing a v2_p2mr input, breaking Taproot fee-savings display in the explorer without causing consensus or fund-loss impact."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-906471"
lease: "LSE-034001"
targets:
  - "SPC-net-explorer-p2mr"
assumptions:
  - "A transaction inspected by the explorer contains at least one native v2_p2mr input with no inner_redeemscript_asm."
evidence: "Static code trace of frontend/src/app/bitcoin.utils.ts L25 and L73-125 at commit 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e showing replacementSize remains undefined for v2_p2mr inputs, producing NaN."
finder_confidence: 0.98
prior_art: "GRV-001060 examined calcSegwitFeeGains for P2MR inputs but missed the else-branch NaN propagation into potentialTaprootGains (MIS-000003)."
pins:
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "8-25"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L8-L25"
links:
  - type: "cites"
    target: "GRV-001060"
  - type: "about"
    target: "SPC-net-explorer-p2mr"
---

# FND-028843: P2MR input leaves replacementSize undefined in calcSegwitFeeGains, poisoning potentialTaprootGains to NaN

## What the text says

The explorer P2MR specification (`P2MR.md`, lines 8-25) documents P2MR transaction support, and prior analysis of `frontend/src/app/bitcoin.utils.ts` claimed that `calcSegwitFeeGains` leaves P2MR inputs alone so their witness contributes only to total transaction weight.

## The issue

In `frontend/src/app/bitcoin.utils.ts` (lines 73-115), `calcSegwitFeeGains` branches on `if (isP2tr) ... else ...`. For any `v2_p2mr` input, `isP2tr` is false and every legacy/SegWit classifier is false, while `vin.inner_redeemscript_asm` is undefined. Both the `if` and `else if (script)` branches are skipped, leaving `replacementSize` undefined. Line 114 then subtracts `undefined`, turning `potentialTaprootGains` into `NaN`.

## Does it matter

Any transaction containing at least one P2MR input — even alongside standard P2PKH or P2WPKH inputs — produces `potentialTaprootGains: NaN` on line 123, poisoning Taproot fee-savings displays for the entire transaction rather than contributing to total weight only.

## What would fix it

Recognize `v2_p2mr` inputs explicitly (`const isP2mr = vin.prevout.scriptpubkey_type === 'v2_p2mr';`) and exclude them from the non-Taproot `else` branch, or guard line 114 with `if (replacementSize !== undefined)`.

## Words I introduce

- **P2MR (`v2_p2mr`)**: Witness-v2 Pay-to-Merkle-Root output/input type used on SHRINCSNET.

## Technical Verification

Directly contradicts `GRV-001060`'s claim that P2MR inputs affect total weight only (`MIS-000003`). Checked `frontend/src/app/bitcoin.utils.ts` at commit `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e` (blob `b949cde3c24215aac098e134e46878b980a60e61`, [L73-L125](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/bitcoin.utils.ts#L73-L125)):

1. Line 25 sets `isP2tr = vin.prevout.scriptpubkey_type === 'v1_p2tr'` (`false` for `'v2_p2mr'`).
2. Line 93 enters the `else` branch; `script` (L94) is `vin.inner_redeemscript_asm` (`undefined` for native `v2_p2mr`).
3. Line 95 declares `let replacementSize: number;` with no initializer.
4. Neither L96-103 nor L104-113 matches, so `replacementSize` stays `undefined`.
5. Line 114 computes `potentialTaprootGains += witnessSize(vin) + scriptSigSize(vin) * 4 - undefined`, yielding `NaN`, which persists through L123 (`NaN / tx.weight === NaN`).
