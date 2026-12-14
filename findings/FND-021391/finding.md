---
id: "FND-021391"
type: "finding"
title: "Explorer blind-spots P2MR inscriptions across backend flags, frontend flags, and the inline inscription viewer"
summary: "Backend Common.getTransactionFlags, frontend getTransactionFlags, and TransactionsListComponent all check for Ordinals inscription envelopes only on v1_p2tr inputs and skip v2_p2mr, hiding valid P2MR inscriptions from filters, badges, and the viewer."
authors: [51443485]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-explorer"
    path: "frontend/src/app/shared/p2mr.utils.ts"
    blob: "f8d71acfad38f67456efbc75f9d5498c43e27e4b"
    lines: "131-165"
    symbol: "parseP2mr populates taprootInfo.scriptPath.script used by toggleOrdData"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/p2mr.utils.ts#L131-L165"
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "8-24"
    symbol: "Explorer P2MR script-path decoding specification"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L8-L24"
links:
  - type: "about"
    target: "PIN-R1-net-explorer"
  - type: "about"
    target: "IMP-net-explorer"
  - type: "about"
    target: "SPC-net-explorer-p2mr"
finding_type: "impl-bug"
claim: "In shrincsnet/mempool, valid mempool-standard P2MR (v2_p2mr) script-path spends carrying an Ordinals inscription envelope (OP_0 OP_IF OP_PUSHBYTES_3 6f7264 ... OP_ENDIF) are missed across all three explorer layers: (1) backend Common.getTransactionFlags (backend/src/api/common.ts L719-724) omits Common.isInscription on case 'v2_p2mr' (and the prevout-absent fallback Common.inputIsMaybeInscription at L642 rejects every P2MR control block because (2 + 64m - 66) % 64 == 0 sets isNotTaproot = true); (2) frontend getTransactionFlags (frontend/src/app/shared/transaction.utils.ts L920-925) omits the OP_0 OP_IF check on case 'v2_p2mr'; and (3) TransactionsListComponent.ngOnChanges (frontend/src/app/components/transactions-list/transactions-list.component.ts L342-355) checks script.includes('0063036f7264') only inside the v1_p2tr branch even though toggleOrdData (L644) already decodes from taprootInfo.scriptPath.script."
targets: ["PIN-R1-net-explorer", "IMP-net-explorer", "SPC-net-explorer-p2mr"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml (a deviation with no plausible path to a broken property). Consensus and cryptography are unaffected, but valid standard P2MR inscriptions are completely invisible to block Goggles filters, transaction badges, and the inline inscription viewer."
assumptions:
  - "A standard depth >= 1 P2MR transaction spends a script leaf containing an OP_0 OP_IF 0x6f7264 ... OP_ENDIF inscription envelope."
  - "Static audit of shrincsnet/mempool at commit 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e against shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; explorer code is paraphrased only (license: NOASSERTION) and was not executed."
evidence: "Read-only static audit of shrincsnet/mempool at 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e: backend/src/api/common.ts (L602-660, L709-736, blob b2ae18e16b2d931d21c26943e76a2b4bc50d8aa0), frontend/src/app/shared/transaction.utils.ts (L900-926, blob 7b862cda603c02f49e705944f7495a1b4d73db18), frontend/src/app/components/transactions-list/transactions-list.component.ts (L340-362, L642-648, blob 8ad0b7dfec38c101cbbd77a27e56ea6453aa3bda), and shrincsnet/bitcoin-dev src/script/interpreter.cpp (L2278-2292, blob 2f3989308d270872db9e1c869b9084d232eb8925)."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, and open PRs on shrincsnet/shrincs.review. Zero records mention 0063036f7264 or P2MR inscription detection across common.ts, transaction.utils.ts, and transactions-list.component.ts."
follow_ups:
  - title: "Check whether explorer Goggles block filters expose a dedicated P2MR filter option"
    question: "Does the frontend Goggles filter menu expose TransactionFlags.p2mr alongside Taproot and Inscription filters?"
    why: "Flag bits set in common.ts and transaction.utils.ts only help users if the Goggles filter UI wires them up."
    targets: ["PIN-R1-net-explorer"]
task: "unsolicited-finding"
lease: "LSE-024444"
---
## What the text says

The block explorer detects Bitcoin inscription envelopes inside script-path spends so users can filter blocks in Goggles, see an inscription badge on transaction pages, and open the inline inscription viewer. Pay-to-Merkle-Root script-path spends support the exact same script envelope format as Taproot script-path spends.

## The issue

All three inscription detection paths in the explorer check only Taproot inputs and skip Pay-to-Merkle-Root inputs. In the backend transaction-flag builder, the Pay-to-Merkle-Root case never calls the inscription helper, and the fallback check for inputs without previous-output metadata rejects every Pay-to-Merkle-Root control block because its length lacks a thirty-two-byte internal key. The frontend flag builder also skips Pay-to-Merkle-Root inputs, and the transaction list component only checks for the inscription marker bytes inside its Taproot branch even though its viewer already reads the shared parsed script field.

## Does it matter

Consensus validation and key security are unaffected. However, valid, standard Pay-to-Merkle-Root inscriptions never appear under the explorer's Inscription filter, never show the Inscription pill, and never display the inline viewer button.

## What would fix it

Invoke the existing inscription check inside the Pay-to-Merkle-Root branches of both the backend and frontend transaction-flag builders, and run the inscription-marker check for Pay-to-Merkle-Root inputs alongside Taproot inputs in the transaction list component.

## Words I introduce

- **Inscription envelope**: A script pattern wrapped in an unexecuted conditional branch starting with a false push and an opening conditional opcode that embeds arbitrary data.
- **Goggles**: The explorer's visual filter overlay for highlighting transaction categories inside blocks.

## Technical details

### Root cause

In `shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e` (`PIN-R1-net-explorer`, license `NOASSERTION`, paraphrased):
1. `backend/src/api/common.ts` (blob `b2ae18e16b2d931d21c26943e76a2b4bc50d8aa0`, L709-724): `case 'v1_p2tr'` calls `Common.isInscription(vin, flags)`, whereas `case 'v2_p2mr'` sets only `p2mr` and `annex`. In the prevout-absent `else` path (L726-736), `Common.inputIsMaybeInscription` (L642) rejects every P2MR control block because its hex length `2 + 64m` satisfies `(length - 66) % 64 === 0`, tripping the `isNotTaproot` rejection.
2. `frontend/src/app/shared/transaction.utils.ts` (blob `7b862cda603c02f49e705944f7495a1b4d73db18`, L900-925): `case 'v2_p2mr'` omits the `OP_0 OP_IF` check present in `case 'v1_p2tr'`.
3. `frontend/src/app/components/transactions-list/transactions-list.component.ts` (blob `8ad0b7dfec38c101cbbd77a27e56ea6453aa3bda`, L342-355): `v2_p2mr` sets `vin.taprootInfo = parseP2mr(vin.witness)` but skips the `0063036f7264` check performed only under `v1_p2tr`, even though `toggleOrdData` (L644) already reads `tx.vin[index].taprootInfo?.scriptPath?.script`.
