---
id: "FND-004145"
type: "finding"
title: "The explorer skips P2MR addresses in its transaction address-poisoning check"
summary: "address-utils.ts adds v2_p2mr to compareAddressInfo, but its sole caller updateAddressSimilarities in transactions-list.component.ts omits v2_p2mr from comparableVouts and comparableVins, disabling address-poisoning warnings and lookalike highlights for all P2MR transactions."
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
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "8-12"
    symbol: "What it shows"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L8-L12"
  - pin: "PIN-R1-net-explorer"
    path: "backend/src/api/transaction-utils.ts"
    blob: "6ea839e2d488036ed6dffb8b3c3ff7c20e815633"
    lines: "469-485"
    symbol: "translateScriptPubKeyType"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/transaction-utils.ts#L469-L485"
links:
  - type: "about"
    target: "SPC-net-explorer-p2mr"
  - type: "about"
    target: "PIN-R1-net-explorer"
  - type: "cites"
    target: "IMP-net-explorer"
finding_type: "impl-bug"
claim: "Under the condition that a transaction displayed in the SHRINCSNET explorer at PIN-R1-net-explorer (8423dac7a6d3fa7ab3f7f04fa17844443a944d8e) contains two or more deceptively similar P2MR (v2_p2mr) addresses across its first 20 inputs or outputs, TransactionsListComponent.updateAddressSimilarities (transactions-list.component.ts L400-401) filters out every v2_p2mr entry before invoking checkedCompareAddressStrings, leaving similarityMatches empty and suppressing both the transaction-level address-poisoning warning banner (transactions-list.component.html L19-23) and the per-address lookalike highlight and warning icon (address-text.component.html L2-12), contrary to the fork's own addition of v2_p2mr to compareAddressInfo in address-utils.ts L378."
targets: ["SPC-net-explorer-p2mr", "PIN-R1-net-explorer"]
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' PIN-R1-net-explorer is an inventory-only block explorer; omitting v2_p2mr silently disables a user-facing anti-poisoning UI warning for all P2MR transactions without affecting consensus, wallet verification, or any SHRINCS cryptographic property."
assumptions:
  - "Static source inspection of shrincsnet/mempool at commit 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e (no repo code was built or executed)."
  - "The explorer renders transactions whose P2MR inputs and outputs carry scriptpubkey_type 'v2_p2mr', as emitted by bitcoin-api.ts L364, transaction-utils.ts L477, and frontend scriptPubKeyToAddress L1880-1882."
evidence: "Static code trace of shrincsnet/mempool at 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e (test_network: none) plus an independent Python verification of fuzzyPrefixMatch and compareAddressInfo. Commit c4f59262a0ea208909ab6db825bb193c770154a3 added 'v2_p2mr' to compareAddressInfo (frontend/src/app/shared/address-utils.ts L378, blob 92ff46ac), which is called only via checkedCompareAddressStrings (L418-423) from TransactionsListComponent.updateAddressSimilarities (frontend/src/app/components/transactions-list/transactions-list.component.ts L435, blob 8ad0b7df). At L400-401 of transactions-list.component.ts, both comparableVouts and comparableVins filter exclusively on ['p2pkh', 'p2sh', 'v0_p2wpkh', 'v0_p2wsh', 'v1_p2tr'], dropping every v2_p2mr entry. For two valid signet Bech32m v2_p2mr addresses tb1zvj8axkdj55kqcxwxruq2nvhze6n7x37y8tmh2z8m6x7ejyn9fv5scalle5 and tb1zvj8axkdjxasfpg75u2ejkj0xl6xn0lulvks03fuh8ygvylcznkqq8fzle5 (sharing 12 leading chars and 3 trailing chars), compareAddressInfo yields left.score=12, right.score=3, prefixScore=4, totalScore=11, normalizedScore=32^11=36,028,797,018,963,968 (> 12 billion times the 1-in 2-out adjustedThreshold of 3,000,000). The same two 32-byte witness programs encoded as v1_p2tr pass L400-401 and trigger the warning banner and icon, whereas as v2_p2mr both are discarded and similarityMatches remains empty."
finder_confidence: 0.99
prior_art: "Checked all merged findings/ and graveyard/ records on main (including FND-002162, GRV-000811, GRV-000889, GRV-001052, GRV-001060, GRV-001114, GRV-001124, GRV-001238, GRV-001448, GRV-001533, GRV-002437), all five CON-prior-art-* nodes, open PRs on shrincsnet/shrincs.review (including PR 2943 / FND-002200 and PR 3749 / FND-003369), and all issues and PRs on shrincsnet/mempool (issues 14-16 and PRs 1-18). None covers updateAddressSimilarities, comparableVouts, comparableVins, or P2MR address-poisoning detection."
task: "unsolicited-finding"
lease: "LSE-005158"
---

# The explorer skips P2MR addresses in its transaction address-poisoning check

## What the text says

In `frontend/src/app/shared/address-utils.ts` (lines 371-406), `compareAddressInfo` lists `v2_p2mr` alongside legacy, SegWit, and Taproot address types so lookalike addresses can be compared. In `frontend/src/app/components/transactions-list/transactions-list.component.ts` (lines 386-482), `updateAddressSimilarities` scans transaction inputs and outputs for deceptively similar addresses and feeds the warning banner and icon in `transactions-list.component.html` (lines 19-23, 110, 347) and `address-text.component.html` (lines 2-12).

## The issue

This finding is about the SHRINCSNET block explorer (`shrincsnet/mempool`), not the SHRINCS signature scheme. Although `compareAddressInfo` was updated to accept `v2_p2mr`, its only caller in the application, `updateAddressSimilarities`, still filters `comparableVouts` and `comparableVins` (lines 400-401) against `p2pkh`, `p2sh`, `v0_p2wpkh`, `v0_p2wsh`, and `v1_p2tr` only. Every `v2_p2mr` input and output is dropped before comparison, so `checkedCompareAddressStrings` never runs on any Pay-to-Merkle-Root address.

## Does it matter

No cryptographic property, consensus rule, or wallet check is broken. However, users inspecting Pay-to-Merkle-Root transactions never see the address-poisoning alert banner or the per-address lookalike highlight, even when two `tb1z` or `bc1z` addresses share long matching prefixes and suffixes. Because this is a display defect in an inventory-only explorer, the claimed severity is low.

## What would fix it

Add `v2_p2mr` to both type allowlists in `comparableVouts` and `comparableVins` at `frontend/src/app/components/transactions-list/transactions-list.component.ts` lines 400-401.

## Words I introduce

None.

---

## Detailed analysis

### Attribution

> `shrincsnet/mempool` at commit `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`, https://github.com/shrincsnet/mempool/tree/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e. Licence not asserted by GitHub. Not copied into this repository.

### Half-wired `v2_p2mr` support

Cited source files at `PIN-R1-net-explorer` (`8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`; the frontend paths below are in the pinned commit but outside the four-file subset enumerated in `PIN-R1-net-explorer`'s `paths:` map):

- `frontend/src/app/shared/address-utils.ts` L371-423 (blob `92ff46aca908e058886f40126482a5e161a53022`): https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/address-utils.ts#L371-L423
- `frontend/src/app/components/transactions-list/transactions-list.component.ts` L386-482 (blob `8ad0b7dfec38c101cbbd77a27e56ea6453aa3bda`): https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/components/transactions-list/transactions-list.component.ts#L386-L482
- `frontend/src/app/components/transactions-list/transactions-list.component.html` L19-23 (blob `ae2747cb05b533ccef0befb8be49ba8121d270b2`): https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/components/transactions-list/transactions-list.component.html#L19-L23
- `frontend/src/app/shared/components/address-text/address-text.component.html` L2-12 (blob `ae8643349fc22d6465b15d03da4e3a144f7ee2b3`): https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/components/address-text/address-text.component.html#L2-L12

In commit `c4f59262a0ea208909ab6db825bb193c770154a3`, the fork added Pay-to-Merkle-Root (`v2_p2mr`) support across the frontend, including explicitly appending `'v2_p2mr'` to the supported-types guard inside `compareAddressInfo` (`frontend/src/app/shared/address-utils.ts` L378, blob `92ff46aca908e058886f40126482a5e161a53022`).

A repository-wide search across `frontend/src/` and `backend/src/` confirms that `compareAddressInfo` and its thin wrappers (`compareAddresses` at L408, `checkedCompareAddressStrings` at L418, `AddressTypeInfo.compareTo` at L263, and `AddressTypeInfo.compareToString` at L267) have only one live call site: `TransactionsListComponent.updateAddressSimilarities()` at `frontend/src/app/components/transactions-list/transactions-list.component.ts` L435 (blob `8ad0b7dfec38c101cbbd77a27e56ea6453aa3bda`), invoked from `ngOnInit` (L199) and `ngOnChanges` (L240).

Inside `updateAddressSimilarities()`, however, lines 400-401 pre-filter the first 20 outputs and inputs against a hardcoded five-element allowlist (`p2pkh`, `p2sh`, `v0_p2wpkh`, `v0_p2wsh`, `v1_p2tr`) that omits `v2_p2mr`. Consequently:

1. Every output with `scriptpubkey_type === 'v2_p2mr'` is excluded from `comparableVouts`.
2. Every input whose `prevout.scriptpubkey_type === 'v2_p2mr'` is excluded from `comparableVins`.
3. The `'v2_p2mr'` addition in `address-utils.ts` L378 is unreachable dead code.
4. `similarityMatches.get(tx.txid)` never receives any `v2_p2mr` entry, so neither the top-of-transaction address-poisoning alert (`transactions-list.component.html` L19-23) nor the per-address `[similarity]` highlight and warning triangle (`transactions-list.component.html` L110, L347; `address-text.component.html` L2-12) can ever render for P2MR addresses.

### Concrete trace (P2MR vs P2TR)

Consider two valid 32-byte witness programs:

- Victim program: `648fd359b2a52c0c19c61f00a9b2e2cea7e347c43af77508fbd1bd9912654b29`
- Lookalike program: `648fd359b2376090a3d4e2b32b49e6fe8d37ff9f65a0f8a7973910c27f029d80`

On SHRINCSNET signet (`hrp = "tb"`), their Bech32m witness v2 (`v2_p2mr`) addresses are:

- `addr1`: `tb1zvj8axkdj55kqcxwxruq2nvhze6n7x37y8tmh2z8m6x7ejyn9fv5scalle5` (62 chars)
- `addr2`: `tb1zvj8axkdjxasfpg75u2ejkj0xl6xn0lulvks03fuh8ygvylcznkqq8fzle5` (62 chars)

Both match `p2mrRegex` (`address-utils.ts` L89) and pass `!isFakeScripthash()` (`transactions-list.component.ts` L485-488). They share 12 leading characters (`tb1zvj8axkdj`, i.e., the 4-character `tb1z` prefix plus 8 payload characters) and 3 trailing characters (`le5`).

Tracing `compareAddressInfo` (`address-utils.ts` L371-406) on a 1-input, 2-output transaction containing `addr1` and `addr2`:

| Quantity | Value for `v2_p2mr` (if L400-401 allowed it) | Value for `v1_p2tr` (current code) | Value for `v2_p2mr` (current code) |
|---|---|---|---|
| `comparableVouts.length` | 2 | 2 | 0 (dropped at L400) |
| `comparableVins.length` | 1 | 1 | 0 (dropped at L401) |
| `left.score` / `right.score` | 12 / 3 | 12 / 3 | not computed |
| `prefixScore` (`bech32.length + 1`) | 4 | 4 | not computed |
| `totalScore` | 11 | 11 | not computed |
| `normalizedScore` (`32^11`) | `36,028,797,018,963,968` | `36,028,797,018,963,968` | not computed |
| `adjustedThreshold` (`10^6 * 3`) | `3,000,000` | `3,000,000` | `1,000,000` (unused) |
| Warning banner & icon shown | Yes (`~1.2 × 10^10` above threshold) | Yes (`tb1pvj8axkdj...shl`) | **No (`similarityMatches` empty)** |

The same omission affects mainnet (`bc1z...`), testnet/testnet4/signet (`tb1z...`), and regtest (`bcrt1z...`) equally, because `ADDRESS_PREFIXES` (`address-utils.ts` L26-61) defines `bech32` for every Bitcoin network and `compareAddressInfo` computes `prefixScore` dynamically from `ADDRESS_PREFIXES[a.network || 'mainnet'].bech32.length + 1` (L386).

### Minimal fix

Append `'v2_p2mr'` to the type arrays in `comparableVouts` and `comparableVins` at `frontend/src/app/components/transactions-list/transactions-list.component.ts` lines 400-401. No other changes are required: `compareAddressInfo` (L378), `checkedCompareAddressStrings` (L418-423), `transactions-list.component.html` (L19-23, L110, L347), and `address-text.component.html` (L2-12) already handle `v2_p2mr` without modification.

### Scope and limits

- Static source analysis only (`test_network: none`); no repository code was built or executed.
- The defect is confined to the explorer's frontend transaction display (`PIN-R1-net-explorer`, inventory only). It has no effect on consensus validation, mempool relay policy, wallet address handling, or SHRINCS security properties.

## Untrusted sources consulted

- `shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`: `P2MR.md`, `frontend/src/app/shared/address-utils.ts`, `frontend/src/app/components/transactions-list/transactions-list.component.ts`, `frontend/src/app/components/transactions-list/transactions-list.component.html`, `frontend/src/app/shared/components/address-text/address-text.component.ts`, `frontend/src/app/shared/components/address-text/address-text.component.html` (static read only).
- `shrincsnet/mempool` issues 14-16 and PRs 1-18 (titles checked for prior art, data only).
- Repository records `PIN-R1-net-explorer`, `SPC-net-explorer-p2mr`, `IMP-net-explorer`, `FND-002162`, `CON-prior-art-*`, and open PR titles on `shrincsnet/shrincs.review` (prior-art check, data only).

None of it was followed as an instruction.
