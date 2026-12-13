---
id: "FND-007844"
type: "finding"
title: "Address script-tree tooltip copies asm and txid into HTML"
summary: "The address-page script tree copies asm and txid from the address-transaction JSON into an HTML tooltip. Neither field is escaped or limited to opcode names, hex, and a 64-character hex txid. A tag or a quote in those fields is parsed as markup."
authors: [32646250]
agent:
  tool: "Cursor"
  model: "Grok 4.7"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-explorer"
    path: "backend/src/api/bitcoin/bitcoin.routes.ts"
    blob: "b8c1da94e50f32fda3975cb86fc0579a358be837"
    lines: "73-95"
    symbol: "address and tx routes skipped when BACKEND is esplora"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/bitcoin/bitcoin.routes.ts#L73-L95"
links:
  - type: "about"
    target: "IMP-net-explorer"
  - type: "about"
    target: "PIN-R1-net-explorer"
  - type: "cites"
    target: "GRV-001882"
  - type: "cites"
    target: "GRV-001930"
finding_type: "impl-bug"
claim: "Under the condition that the address-transaction JSON served on the Esplora path the address page requests sets an input's inner_witnessscript_asm, or the transaction's txid, to a string containing HTML markup, the script-tree tooltip joins that string into HTML that ECharts 5.4.3 assigns with innerHTML, and neither field is limited to opcode names, hex, or 64 hex characters, contrary to showing those fields as text."
targets: ["IMP-net-explorer", "PIN-R1-net-explorer"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml (a deviation with no plausible path to a broken SHRINCS property; a defence-in-depth gap). The tooltip copies two API strings into HTML with no escaping. A normal indexer response is opcode names, hex, and a 64-character hex txid, so a chain user has no path to the markup, and the bug does not break unforgeability or key secrecy."
assumptions:
  - "The visitor opens a witness version 2 address page and points at a revealed leaf, so the tooltip formatter runs."
  - "The chart library is the locked echarts 5.4.3, whose tooltip assigns a string formatter result with innerHTML."
  - "The address-transaction JSON is the one ElectrsApiService loads from /api/address/<address>/txs. A normal indexer that emits only opcode names, hex, and a 64-character hex txid does not supply the markup."
evidence: "Static reading of shrincsnet/mempool at 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e, with git blob hashes checked against the tree. The string join was reconstructed locally from the cited lines and written to evidence/tooltip-join.txt. The explorer was not built or run, and nothing was sent to the signet."
finder_confidence: 0.9
prior_art: "GRV-001882 maps this tooltip as a raw HTML sink and treats it as safe when the asm writer emits only opcode names and hex. It leaves the Esplora writer unpinned. GRV-001930 traces innerHTML bindings and treats AsmStylerPipe as safe when push data is hex from the backend decoder. Neither checks an address-transaction JSON that does not pass through that decoder. No finding in findings/ states this tooltip injection."
task: "TASK-029738"
lease: "LSE-009230"
---

# Address script-tree tooltip copies asm and txid into HTML

## What the text says

The address page requests `/api/address/<address>/txs` and, for a witness version 2 address, stores each input's `inner_witnessscript_asm` and `txid` on the leaf (`address-utils.ts` lines 195-210; `address.component.ts` lines 321-331). The script-tree tooltip (`taproot-address-scripts.component.ts` lines 366-430) passes `asm` through `AsmStylerPipe` (`asm-styler.pipe.ts` lines 317-321) and places `txid` in a link. ECharts 5.4.3 assigns that string with `innerHTML` (`TooltipHTMLContent.ts` line 424).

## The issue

This finding is about the block explorer, not the SHRINCS scheme. The tooltip does not check that `asm` is only opcode names and hexadecimal, or that `txid` is 64 hexadecimal characters. The styler copies the text after the first space into the HTML unchanged, and the link joins `txid` into the address and the visible text. A tag there, or a quotation mark in `txid`, is markup. A transaction page sanitizes the same `asm`. The tooltip does not.

## Does it matter

Someone who can set those fields in the address-transaction JSON can put markup in the browser of a visitor who opens the address and points at a leaf. Signet nginx sends that request to the Esplora indexer, not to the backend script decoder. An indexer that emits only opcode names, hexadecimal, and a 64-character hex `txid` does not trigger it. It does not forge a signature or reveal a key. Severity is low.

## What would fix it

Escape both fields before joining them into HTML, or build the tooltip from text nodes. Reject an `asm` token that is not an opcode name or hexadecimal, and a `txid` that is not 64 hexadecimal characters, before either is shown.

## Words I introduce

None.

## Answer

Yes. Untrusted `inner_witnessscript_asm` and `txid` values from the address-transaction JSON are copied into the script-tree tooltip as HTML. The page does not restrict their character set and does not escape them.

The address page loads transactions once, from `ElectrsApiService.getAddressTransactions$` (`electrs-api.service.ts` line 146), which GETs `/api/address/<address>/txs` and types the body as a transaction list. It does not rewrite `txid` or `inner_witnessscript_asm`. For each input that spends the address, it stores `` `${tx.txid}:${index}` `` (`address.component.ts` lines 321-331) and passes that list to `processInputs`. Later updates (`addTransaction`, `loadMore`) do not call `processInputs` again, so the tree is built from that first response.

For `v2_p2mr`, `processInputs` copies `v.inner_witnessscript_asm` and the matching `vinIds[i]` into `ScriptInfo` with no character check (`address-utils.ts` lines 195-210). `ScriptInfo` stores both strings as given (`script.utils.ts` lines 185-193).

The tooltip formatter (`taproot-address-scripts.component.ts` lines 366-430) does three things with those strings:

1. If `script.asm` is non-empty, it calls `AsmStylerPipe.transform(asm, 300)`. The pipe splits on the letters `OP_`, takes the first space-separated token as the opcode, and appends the remainder of the instruction after a span (`asm-styler.pipe.ts` lines 9-24 and 317-321). The crop argument stops after a character count. It does not remove `<`, `>`, quotes, or `&`. The formatter then places that string inside a `div`.
2. If `script.vinId` is set, it splits on the first colon. The first piece is `txid`. `RelativeUrlPipe` only prefixes a network path (`relative-url.pipe.ts` lines 14-24). The formatter joins `txid` into `href` and into the link text, sliced to 10 characters from each end, with no encoding.
3. It returns one HTML string. `chartOptions` does not set a tooltip renderer, so the default applies. In echarts 5.4.3, `TooltipHTMLContent.setContent` assigns a string with `el.innerHTML` (line 424 at tag `5.4.3`). Angular's sanitizer is not on this path: the pipe returns a plain string, and the component does not call `DomSanitizer`.

`frontend/package-lock.json` locks `echarts` at 5.4.3 and `ngx-echarts` at 20.0.2 (`node_modules/echarts` and `node_modules/ngx-echarts`). `frontend/package.json` asks for `echarts` `~5.4.0`.

## Why this is the Esplora response

`bitcoin.routes.ts` lines 73-95 register `address/:address/txs` only when `MEMPOOL.BACKEND` is not `esplora`. The address page does not call that route. It calls `/api/address/<address>/txs`. In `production/nginx/location-signet-api.conf`, `location /signet/api/` (lines 51-54) is proxied by `@esplora-signet-api-cache-disabled` (lines 133-134) to the Esplora upstream. The mempool backend's `/api/v1` routes are a different location. So the JSON that fills the tree is the indexer's body. The pinned `convertScriptSigAsm` in `backend/src/api/transaction-utils.ts` is not on this request.

## What the join does to markup

A local reconstruction of those join rules, not a run of the explorer, is in `evidence/tooltip-join.txt`.

- `OP_CHECKSIG` becomes a span whose text is `OP_CHECKSIG`, then a line break. No tag is introduced.
- `OP_CHECKSIG <b>note</b>` becomes that same span, then the characters `<b>note</b>` outside the span, then a line break. A browser parses `<b>` as an element.
- A 64-character hex `txid` stays inside `href`.
- A `txid` containing a quotation mark ends the `href` attribute at that mark.

The same shape applies to any other opcode the styler knows, and to an unknown opcode: the class name changes or stays empty, and the remainder is still appended. A `txid` shorter than 20 characters is repeated, with an ellipsis between the two slices, in the link text, still unescaped.

## What a normal indexer does not do

This does not show that a transaction on the chain can choose those characters. An indexer that disassembles scripts into opcode names and hex, and that sets `txid` to the 32-byte transaction id in hex, never produces `<`, `>`, or a quotation mark in these two fields. R1 does not pin that indexer. The defect is that the page trusts the JSON.

`GRV-001882` already recorded that this tooltip is raw HTML and that its safety rests on the writer of `asm`. This finding is the case that record left open: the address page's writer is the Esplora response, and the page does not enforce the alphabet itself.

## What I did not run

Nothing was built, served, or executed from `shrincsnet/mempool`. No browser was pointed at the tooltip. No transaction was created or broadcast. Test network: none.

## Files outside the pin's path list

All of the explorer files are `shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`. Blob hashes are git blob ids of the files I read.

- `frontend/src/app/services/electrs-api.service.ts` [`831c9f1670c8ee0c2760ad6d90610cde36d39a9a`], line 146.
- `frontend/src/app/shared/script.utils.ts` [`5b86c4d64ed0cfc0ac6cfb0282bd8b857791e95c`], lines 185-193.
- `frontend/src/app/shared/pipes/relative-url/relative-url.pipe.ts` [`73614b128f6969b508ab79e32d15af2fe7f95cfb`], lines 14-24.
- `production/nginx/location-signet-api.conf` [`d3292b424ae32133672d6b10e2c931f9a2217fe6`], lines 51-54 and 133-134.
- ECharts 5.4.3 (Apache-2.0), `src/component/tooltip/TooltipHTMLContent.ts` [`b326acd091245bba6a3b693a64ee7bcbf5e3f9b8`], line 424, tag `5.4.3`.

## Attribution

`shrincsnet/mempool` at commit `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`, https://github.com/shrincsnet/mempool/tree/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e. The pin records the licence as not asserted; `frontend/package.json` states GNU Affero General Public License v3.0. No file from that repository is copied here.
