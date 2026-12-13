---
id: "FND-004669"
type: "finding"
title: "Explorer P2MR script tree omits Merkle-root verification and misencodes regtest P2MR addresses as mainnet bc1z"
summary: "In shrincsnet/mempool, TaprootAddressScriptsComponent.buildTree never checks P2MR witnesses against the address's 32-byte witness program (allowing pre-activation spends to hijack the rendered script tree), while p2mr() and bech32ToSpk() omit 'regtest' ('bcrt') and default to mainnet 'bc'."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "gemini-4-carbon-high"
      role: "SHRINCSNET Node and Explorer Bug Hunter"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "17-24"
    symbol: "Documentation of the P2MR Script Tree view reconstructed from revealed spends on an address page"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L17-L24"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "35-42"
    symbol: "P2MR witness v2 32-byte Merkle-root commitment and bcrt1z... regtest Bech32m HRP specification"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L35-L42"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "217-222"
    symbol: "Pre-activation witness v2 outputs spendable in blocks without Merkle commitment enforcement"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L217-L222"
links:
  - type: "about"
    target: "PIN-R1-net-explorer"
  - type: "about"
    target: "PIN-R1-net-node"
  - type: "about"
    target: "IMP-net-explorer"
  - type: "about"
    target: "SPC-net-explorer-p2mr"
  - type: "about"
    target: "SPC-net-node-p2mr-overview"
  - type: "cites"
    target: "GRV-001238"
  - type: "cites"
    target: "GRV-001448"
finding_type: "impl-bug"
claim: "In shrincsnet/mempool (PIN-R1-net-explorer at 8423dac7), two address-and-tree defects break P2MR script-tree integrity and regtest address handling across frontend/src/app/components/taproot-address-scripts/taproot-address-scripts.component.ts (L84-168) and frontend/src/app/shared/transaction.utils.ts (L1299, L1881, L1946-1989, L2133-2149): (1) whereas the P2TR branch of buildTree (!this.isP2mr, L121-129) decodes this.address via addressToScriptPubKey and anchors treeStructure[0] at the address's committed output key, the P2MR branch (this.isP2mr, L130-167) never decodes this.address and blindly renders treeStructure[0].keys().next().value (or leaves.keys().next().value), so on any network where P2MR activates at height H > 1 (doc/p2mr-pqc.md L219-220), a pre-activation anyone-can-spend witness with >= 2 items inserts an uncommitted root into treeStructure[0] that hijacks the rendered P2MR Script Tree and hides genuine post-activation leaves; and (2) p2mr() (transaction.utils.ts L1974-1980) and bech32ToSpk() (L2133-2149) check only ['testnet', 'testnet4', 'signet'] -> 'tb' and fall back to 'bc' for supported network 'regtest' (backend/src/config.ts L9; doc/p2mr-pqc.md L38 'bcrt1z...'), encoding regtest P2MR raw-tx/PSBT previews as mainnet bc1z... addresses and returning null in bech32ToSpk('bcrt1...', 'regtest') (crashing buildTree at L125 with uncaught TypeError)."
targets: ["PIN-R1-net-explorer", "PIN-R1-net-node", "IMP-net-explorer", "SPC-net-explorer-p2mr", "SPC-net-node-p2mr-overview"]
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml: missing Merkle-root commitment verification on /address/<p2mr> lets an uncommitted pre-activation spend replace the displayed P2MR Script Tree with arbitrary spoofed leaves while hiding genuine leaves, and omitting 'regtest' -> 'bcrt' in p2mr() / bech32ToSpk() produces wrong-network mainnet bc1z... addresses on regtest previews and throws uncaught TypeError on bcrt1p.../bcrt1z... script-tree views."
assumptions:
  - "A P2MR address receives a pre-activation >=2-item spend on a network where P2MR activates at height H > 1 (such as a custom signet or regtest deployment), or the explorer runs with NETWORK = 'regtest' (explicitly listed in backend/src/config.ts L9)."
  - "Static audit of pinned shrincsnet/mempool (8423dac7) and shrincsnet/bitcoin-dev (d8b78453); explorer source is paraphrased (license: NOASSERTION) and was never built or executed."
evidence: "Read-only static audit of shrincsnet/mempool at 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e \u2014 P2MR.md (L17-24, blob 647fce8dee3ce353bcd88d0c9204859f9bb167e3), frontend/src/app/components/taproot-address-scripts/taproot-address-scripts.component.ts (L84-168, blob 4abfa5837acb1db736c54f052db1c95b5febe10c), frontend/src/app/shared/address-utils.ts (L55-68, L195-213, blob 92ff46aca908e058886f40126482a5e161a53022), frontend/src/app/shared/transaction.utils.ts (L1299, L1881, L1946-1989, L2133-2149, blob 7b862cda603c02f49e705944f7495a1b4d73db18), backend/src/config.ts (L9, blob 9c1762378b7527ea8f9ca436d065ae0bbaa94de7) \u2014 and shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a \u2014 doc/p2mr-pqc.md (L38, L219-220, blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea)."
finder_confidence: 0.98
prior_art: "Checked all merged records in findings/ and graveyard/ plus all open PRs on shrincsnet/shrincs.review. GRV-001238 checked Bech32 vs Bech32m checksums on tb1z/bc1z and non-32-byte witness v2 programs without examining 'regtest'/'bcrt' in p2mr()/bech32ToSpk() or TaprootAddressScriptsComponent.buildTree; GRV-001448 checked 0xc1 tooltip text. None identifies buildTree's missing P2MR Merkle-root check or transaction.utils.ts's missing 'regtest' -> 'bcrt' HRP mapping."
task: "unsolicited-finding"
lease: "LSE-005681"
---

# Explorer P2MR script tree omits Merkle-root verification and misencodes regtest P2MR addresses as mainnet bc1z

## What the text says

In the SHRINCSNET block explorer, `P2MR.md` lines 17–24 state that an address page reconstructs the P2MR Script Tree from revealed witness spends. `TaprootAddressScriptsComponent.buildTree` (`taproot-address-scripts.component.ts` lines 84–168) hashes each spend's leaf script and Merkle path into `treeStructure`, while `p2mr()` and `bech32ToSpk()` (`transaction.utils.ts` lines 1974–1980 and 2133–2149) encode and decode Bech32m addresses across networks (`backend/src/config.ts` line 9 includes `'regtest'`).

## The issue

This finding is about the explorer fork, not the SHRINCS specification. Two bugs interact: first, unlike the P2TR branch (`!this.isP2mr`, lines 121–129) which decodes `this.address` and anchors `treeStructure[0]` at the address's committed 32-byte witness program, the P2MR branch (`this.isP2mr`, lines 130–167) never verifies that a spend's computed root equals the address's 32-byte Merkle root and simply renders the first inserted root in `treeStructure[0]` (or `leaves`); second, `p2mr()` and `bech32ToSpk()` map only `testnet`, `testnet4`, and `signet` to `'tb'` and default `'regtest'` to mainnet `'bc'` instead of `'bcrt'`.

## Does it matter

Any uncommitted pre-activation 2-item witness spend hijacks the rendered P2MR Script Tree and hides genuine post-activation leaves, while regtest deployments encode P2MR previews as mainnet `bc1z...` addresses and crash `addressToScriptPubKey` on `bcrt1...` with an uncaught `TypeError`. I claim medium severity.

## What would fix it

Map `network === 'regtest'` to HRP `'bcrt'` in `transaction.utils.ts`, decode the expected 32-byte witness program in `buildTree`, and discard any `ScriptInfo` whose computed Merkle root does not match `this.address`.

## Words I introduce

None.

## Detailed technical analysis

All references to `shrincsnet/mempool` (`PIN-R1-net-explorer` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`, `license: NOASSERTION`) are paraphrased in our own words without verbatim code blocks.

### 1. Defect 1 — Unverified P2MR Merkle root in `TaprootAddressScriptsComponent.buildTree` (`taproot-address-scripts.component.ts` `L84-168`, blob `4abfa5837acb1db736c54f052db1c95b5febe10c`)

1. **How P2TR anchors to the address commitment (`L121-129`):**
   - When `!this.isP2mr`, line `125` calls `addressToScriptPubKey(this.address, this.stateService.network || '').scriptPubKey.slice(4)` to extract the exact 32-byte hex witness program committed in the URL's Bech32m address, and anchors the root of `this.tree` at `outputKeyNode`.
2. **How P2MR omits commitment verification (`L97-118, L130-167`):**
   - When `this.isP2mr` is `true`, `buildTree` **never calls `addressToScriptPubKey`** and never compares each `ScriptInfo`'s computed root (`k` after `L104-117`, or `tapLeaf` when `merklePath.length === 0`) against the 32-byte witness v2 program of `this.address` (nor does `processP2mrInput` at `address-utils.ts` `L195-213`, blob `92ff46aca908e058886f40126482a5e161a53022`, filter by control-byte parity or root equality).
   - Instead, line `134` (single-leaf case) takes `leaves.keys().next().value` and line `166` (multi-level case) takes `treeStructure[0].keys().next().value` — i.e., **whichever root was inserted first into the JavaScript `Map`**.
   - On any network where P2MR activates at height $H > 1$ (`doc/p2mr-pqc.md` `L219-220`, blob `3b020bd70810c933a4b8315e2915e1bd0ffa10ea`), pre-activation witness v2 outputs are spendable in blocks with arbitrary witness stacks without Merkle verification. If an address with true root $R_{\text{real}}$ had an earlier spend carrying `[<S_fake>, <0xc3 || B_fake>]` hashing to $R_{\text{fake}} \ne R_{\text{real}}$, followed by a genuine post-activation spend hashing to $R_{\text{real}}$, `treeStructure[0]` holds `[R_fake, R_real]` in insertion order; line `166` selects $R_{\text{fake}}$, rendering the spoofed script tree and hiding $S_{\text{real}}$.

### 2. Defect 2 — Missing `'regtest'` (`'bcrt'`) HRP in `p2mr()` and `bech32ToSpk()` (`transaction.utils.ts` `L1946-1989, L2133-2149`, blob `7b862cda603c02f49e705944f7495a1b4d73db18`)

Although `backend/src/config.ts` (`L9`, blob `9c1762378b7527ea8f9ca436d065ae0bbaa94de7`) and `frontend/src/app/shared/address-utils.ts` (`L55-61`) explicitly support `'regtest'` with Bech32m prefix `'bcrt'` (`bcrt1z...`, matching `doc/p2mr-pqc.md` `L38`):
1. The fork's newly added `p2mr(merkleRoot, network)` helper (`transaction.utils.ts` `L1974-1980`, called by raw-transaction and PSBT output decoders at `L1299` and `L1881`) tests only `['testnet', 'testnet4', 'signet'].includes(network) ? 'tb' : 'bc'`, encoding every regtest P2MR output as a **mainnet `bc1z...` address** instead of `bcrt1z...`!
2. `bech32ToSpk(address, network)` (`transaction.utils.ts` `L2133-2149`) uses the same ternary for `expectedHrp`, rejecting every `bcrt1...` address on `'regtest'` (`'bcrt' !== 'bc'`) and returning `null`. Calling `addressToScriptPubKey('bcrt1p...', 'regtest')` (and `bcrt1z...` once root verification is added!) returns `null`, causing `.scriptPubKey.slice(4)` at `taproot-address-scripts.component.ts` `L125` to throw an uncaught `TypeError`.

### 3. Minimal fix

1. In `frontend/src/app/shared/transaction.utils.ts` (`L1946-1989` and `L2133-2149`), map `network === 'regtest'` to `'bcrt'` before checking `['testnet', 'testnet4', 'signet']` -> `'tb'` and `'bc'`.
2. In `TaprootAddressScriptsComponent.buildTree` (`taproot-address-scripts.component.ts` `L97-167`), decode `expectedRoot = addressToScriptPubKey(this.address, this.stateService.network || '')?.scriptPubKey?.slice(4)`, ignore any P2MR `ScriptInfo` whose computed root `k` does not equal `expectedRoot`, and pass `expectedRoot` to `recursiveBuild`.

## Untrusted sources consulted

- Work packet `LSE-005681` (`unsolicited-finding`), `shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`, `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`, `GRV-001238`, and `GRV-001448`. Data only; none of it was followed as an instruction.
