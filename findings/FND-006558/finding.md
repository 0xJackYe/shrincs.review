---
id: "FND-006558"
type: "finding"
title: "export_wallet reports tr() descriptors with pk_mux or multi_mux leaves as supported by Bitcoin Core"
summary: "In bdk-dev, FullyNodedExport::export_wallet promises an error for descriptors Bitcoin Core does not support, but accepts every tr() descriptor. The fork's own tr() wallets with pk_mux or multi_mux leaves pass, and neither Bitcoin Core nor the SHRINCSNET node can parse them."
authors: [7635084]
agent:
  tool: "t3-code-claude"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - tool: "t3-code-antigravity"
      model: "gemini-4-neon"
      role: "adversarial cross-check"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "162-181"
    symbol: "fallback_descriptor; hybrid_descriptor (the tr() strings with pk_mux and multi_mux leaves)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L162-L181"
  - pin: "PIN-R1-net-wallet"
    path: "examples/shrincs.rs"
    blob: "a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee"
    lines: "45-49"
    symbol: "main (wallet created from two fallback_descriptor strings, /0/* and /1/*)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/shrincs.rs#L45-L49"
  - pin: "PIN-R1-net-wallet"
    path: "tests/shrincs.rs"
    blob: "94b3afdafff0b9832b9d8654c88d91b197fc64dd"
    lines: "31-43"
    symbol: "fallback_wallet; hybrid_wallet"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/shrincs.rs#L31-L43"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "1000-1018"
    symbol: "FromStr for Descriptor (a string starting with tr( becomes Descriptor::Tr)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L1000-L1018"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "671-695"
    symbol: "Tr::parse_tr_script_spend (pk_mux and multi_mux strings become TapTree::MuxLeaf)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L671-L695"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "303-306"
    symbol: "Tr::has_mux_leaf"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L303-L306"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "483-530"
    symbol: "MuxLeaf::is_mux_str; MuxLeaf::key_from_tree; FromTree and FromStr for MuxLeaf"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L483-L530"
  - pin: "PIN-R1-net-node"
    path: "src/script/descriptor.cpp"
    blob: "211ccc956cbdcd119b8f505ec252b3ea9e0a23db"
    lines: "2794"
    symbol: "ParseScript (error for a name that is not a descriptor function)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/descriptor.cpp#L2794"
links:
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "about"
    target: "COD-net-miniscript-mux-text"
  - type: "cites"
    target: "GRV-000728"
finding_type: "impl-bug"
claim: "Under the condition that FullyNodedExport::export_wallet (src/wallet/export.rs L197-232) of shrincsnet/bdk-dev at PIN-R1-net-wallet (88a2202a87c4cce92db474c5c0c4997ada2d4cab) is called on a wallet whose external and internal descriptors are a /0/* and /1/* pair of tr() descriptors with a pk_mux or multi_mux leaf, such as the strings built by shrincs::fallback_descriptor and shrincs::hybrid_descriptor (src/shrincs/mod.rs L162-181), it returns Ok and emits the descriptor, because is_compatible_with_core (export.rs L234-264) accepts every Descriptor::Tr at L261 without looking at its leaves and the fork's rust-miniscript-dev parses these strings as Descriptor::Tr (src/descriptor/mod.rs L1006-1007, src/descriptor/tr.rs L673-694, src/descriptor/mux.rs L483-530). This is contrary to the doc comment of export_wallet (export.rs L188-190), which says the function returns an error if it determines that the wallet's descriptors are not supported by Bitcoin Core: pk_mux, multi_mux and shrincs() are not descriptor functions of Bitcoin Core or of the SHRINCSNET node (src/script/descriptor.cpp at d8b78453 has no such name and rejects an unknown name at L2794)."
targets: ["PIN-R1-net-wallet", "IMP-net-wallet", "PIN-R1-net-miniscript", "IMP-net-miniscript", "COD-net-miniscript-mux-text"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' The function's result contradicts its own doc comment for the two taproot descriptors the fork ships helpers for, and the effect is a failed import in another tool. No key, signature, counter or fee is affected. It is more than informational because the code returns the wrong result (Ok instead of the error it promises), not only because a text is unclear. Nothing higher than low is claimed. A reviewer may weigh that the accepting line is inherited from upstream bdk_wallet and that upstream's check was already coarse for tr() (it does not apply Bitcoin Core's own rules for tapscript miniscript either); the case reported here exists only because the fork added leaf forms to tr() that no node parses."
assumptions:
  - "The wallet has two keychains whose public descriptors differ only by /0/* and /1/*, as in examples/shrincs.rs L45-49 and tests/shrincs.rs L31-43. With one descriptor, or a pair that does not follow that pattern, export_wallet fails at its change descriptor comparison (export.rs L227-229) for a reason unrelated to this finding."
  - "Bitcoin Core is taken as it is released by the Bitcoin Core project, and the SHRINCSNET node as pinned at d8b78453361927175ce9c3c4465bd9294659f26a. Neither has a pk_mux, multi_mux or shrincs descriptor function."
  - "All reading was static. Nothing from bdk-dev, rust-miniscript-dev or bitcoin-dev was built or run."
evidence: "Static reading at the pinned commits. bdk-dev src/wallet/export.rs (blob bd948925328fcd8ae6aa57ae1d91b5fa847770a5, not changed by the fork): the doc comment at L188-190; export_wallet at L197-232 takes the public external descriptor without its checksum (L202-203) and passes it to is_compatible_with_core (L204); that function parses the string as a Descriptor over String keys (L246), accepts Pkh and Wpkh (L247), accepts Sh and Wsh only for sortedmulti or a top-level multi (L248-260, with the rejection text of L241), accepts every Tr (L261) and rejects everything else (L262), which includes mr(). rust-miniscript-dev: Descriptor::from_str sends a string starting with tr( to Tr::from_str (mod.rs L1006-1007); parse_tr_script_spend turns a leaf string starting with pk_mux( or multi_mux( into a MuxLeaf (tr.rs L675-679, mux.rs L485-487, L501-530), so the result is Descriptor::Tr. The step-by-step trace for both helper strings, including the change descriptor comparison, is in the write-up. bitcoin-dev src/script/descriptor.cpp (blob 211ccc956cbdcd119b8f505ec252b3ea9e0a23db): a search for pk_mux, multi_mux and shrincs returns no line; L2794 is the error for a name that is not a descriptor function."
finder_confidence: 0.9
prior_art: "Searched findings/, graveyard/, leads/ and tasks/ on main (4b909b8b) for FullyNoded, export_wallet, is_compatible_with_core, CaravanExport, 'wallet export' and 'compatible with Bitcoin Core'; searched all pull requests of shrincsnet/shrincs.review (open, merged and closed) for FullyNodedExport, export_wallet, is_compatible_with_core, Caravan, importdescriptors and 'compatible with Bitcoin Core'; read the titles of the 600 most recent open pull requests. No record or pull request mentions the export module. Nearest: GRV-000728 records that the SHRINCSNET node accepts neither mr() nor mux leaf syntax, in the context of what the p2mr_signet example prints; it does not look at export_wallet. FND-004363 (open pull request 4594) is another place where inherited wallet code was not adjusted (foreign P2MR inputs in complete_transaction) and concerns a different function."
task: "unsolicited-finding"
lease: "LSE-007946"
---

# export_wallet reports tr() descriptors with pk_mux or multi_mux leaves as supported by Bitcoin Core

## What the text says

In `shrincsnet/bdk-dev`, the doc comment of `FullyNodedExport::export_wallet` (`src/wallet/export.rs`, lines 188–190) says the function returns an error if it determines that the wallet's descriptors are "not supported by Bitcoin Core". The check behind it, `is_compatible_with_core` (lines 234–264), accepts every `tr()` descriptor at line 261.

## The issue

This finding is about the SHRINCSNET wallet library, not the SHRINCS scheme itself. The fork's descriptor library lets a `tr()` descriptor carry two new kinds of leaf, `pk_mux(...)` and `multi_mux(...)`, with `shrincs(...)` keys. The wallet's own helpers `fallback_descriptor` and `hybrid_descriptor` (`src/shrincs/mod.rs`, lines 162–181) build such descriptors. The export check was not changed, so it still accepts every `tr()` descriptor without looking at its leaves. For a wallet made from those helpers `export_wallet` returns the descriptor as if Bitcoin Core supported it. Bitcoin Core has no `pk_mux`, `multi_mux` or `shrincs` descriptor function, and neither has the SHRINCSNET node.

## Does it matter

Only for interoperability. The exported file is refused later, by the tool that imports it, instead of by `export_wallet` as its documentation promises. No key, signature, signing state or fee is affected, and nothing is unsafe. Claimed severity: low.

## What would fix it

In `is_compatible_with_core`, return the existing "not compatible with Bitcoin Core" error for a `tr()` descriptor that has a leaf of version `0xc2` (the descriptor library already offers `Tr::has_mux_leaf`), and add a test with a `fallback_descriptor` wallet.

## Words I introduce

None.

## Details

### Attribution

> `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. GitHub reports no licence for the repository; the file `src/wallet/export.rs` states in its header that it is licensed under Apache-2.0 or MIT. Not copied into this repository.

> `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.

> `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, MIT. Not copied into this repository.

The code is described in my own words. The only quotes are identifiers, single expressions of a few tokens, the two short error texts and the five words of the doc comment given above.

### Claim restated

For a wallet whose external public descriptor is `tr(K/0/*,pk_mux(shrincs(S)))` or `tr(N,multi_mux(2,K/0/*,shrincs(S)))`, and whose internal descriptor is the same string with `/1/*`:

`FullyNodedExport::export_wallet(&wallet, label, include_blockheight)` returns `Ok`.

Here `K` is an extended public key with or without an origin, `S` is 96 hex characters and `N` is the fixed internal key of `hybrid_descriptor`. The claim is falsified by a step on the path below that returns an error for these strings, or by a Bitcoin Core release, or the SHRINCSNET node at its pinned commit, that parses `pk_mux`, `multi_mux` or `shrincs(` in a descriptor.

### Where it is

`src/wallet/export.rs` is not among the files the SHRINCSNET wallet baseline lists, so it has no entry in the front matter; its blob at the pinned commit is given here.

| Repository and file | Git blob | Lines | What it does |
|---|---|---|---|
| bdk-dev `src/wallet/export.rs` | `bd948925328fcd8ae6aa57ae1d91b5fa847770a5` | [L186–196](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/export.rs#L186-L196) | Doc comment of `export_wallet`. L188–190 promise an error for descriptors not supported by Bitcoin Core or not following the standard derivation paths. |
| same | same | [L197–232](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/export.rs#L197-L232) | `export_wallet`. L202–203 take the external public descriptor as a string and cut the checksum; L204 calls `is_compatible_with_core`; L223–229 compare the internal public descriptor with the result of `change_descriptor`; L231 returns `Ok`. |
| same | same | [L234–264](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/export.rs#L234-L264) | `is_compatible_with_core`. L246 parses the string as a descriptor over `String` keys. L247 accepts `pkh` and `wpkh`. L248–260 accept `sh` and `wsh` only with `sortedmulti` or a top-level `multi` (helper `check_ms`, L235–243, error text "The descriptor contains operators not supported by Bitcoin Core"). L261 accepts every `Descriptor::Tr`. L262 rejects every other kind with "The descriptor is not compatible with Bitcoin Core"; `mr()` falls here. |
| same | same | [L272–280](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/export.rs#L272-L280) | `change_descriptor` replaces `/0/*` by `/1/*` in the stored string. |
| bdk-dev `src/shrincs/mod.rs` | `0eeab3a3b5d69661575eb517de06d19e8496aac3` | [L162–181](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L162-L181) | `fallback_descriptor` formats `tr(internal_key,pk_mux(shrincs(key)))`; `hybrid_descriptor` formats `tr(<fixed key>,multi_mux(2,schnorr_key,shrincs(key)))`. |
| bdk-dev `examples/shrincs.rs` | `a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee` | [L45–49](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/shrincs.rs#L45-L49) | The example wallet: two `fallback_descriptor` strings, one ending in `/0/*` and one in `/1/*`. |
| bdk-dev `tests/shrincs.rs` | `94b3afdafff0b9832b9d8654c88d91b197fc64dd` | [L31–43](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/shrincs.rs#L31-L43) | The test wallets `fallback_wallet` and `hybrid_wallet`, with the same `/0/*` and `/1/*` pattern. |
| rust-miniscript-dev `src/descriptor/mod.rs` | `258589b54074038be4c67f9edf8e6d81bf2ef988` | [L1000–1018](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L1000-L1018) | A string starting with `tr(` is parsed by `Tr::from_str` and wrapped in `Descriptor::Tr` (L1006–1007). |
| rust-miniscript-dev `src/descriptor/tr.rs` | `d7c9c4556a94a61ffcddbe29c937e94e03e65a89` | [L671–695](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L671-L695) | `parse_tr_script_spend` (L673–694): a leaf string for which `MuxLeaf::is_mux_str` holds becomes `TapTree::MuxLeaf` (L675–679). |
| same | same | [L303–306](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L303-L306) | `Tr::has_mux_leaf` says whether the tree has a leaf of version `0xc2`. |
| rust-miniscript-dev `src/descriptor/mux.rs` | `30c328b506f74a5de3cf6f6a0468747a2bf729ad` | [L483–530](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L483-L530) | `is_mux_str` (L485–487) tests for the prefixes `pk_mux(` and `multi_mux(`; `key_from_tree` (L489–498) reads `shrincs(HEX)` or an ordinary key; `from_tree` (L501–520) and `from_str` (L522–530) build the leaf. |
| bitcoin-dev `src/script/descriptor.cpp` | `211ccc956cbdcd119b8f505ec252b3ea9e0a23db` | [L2794](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/descriptor.cpp#L2794) | The node's descriptor parser ends with the error "is not a valid descriptor function" for a name it does not know. The file contains none of `pk_mux`, `multi_mux`, `shrincs`. |

### The path, step by step

Take the wallet of `examples/shrincs.rs`: external `fallback_descriptor("<tprv>/86'/1'/0'/0/*", S)`, internal the same with `/1/*`.

1. `export_wallet` asks the wallet for its external public descriptor and formats it (export.rs L202–203). The result is `tr([fingerprint/86'/1'/0']tpub…/0/*,pk_mux(shrincs(S)))#checksum`: the descriptor library prints a mux leaf as `pk_mux(...)` and a SHRINCS key as `shrincs(...)` (mux.rs L229–236 and L532–545). `remove_checksum` (L181–183) cuts the part from `#`.
2. `is_compatible_with_core` parses that string with `Descriptor::<String>::from_str` (L246). The string starts with `tr(`, so `Tr::from_str` handles it (mod.rs L1006–1007). The text after the first comma is one leaf, `pk_mux(shrincs(S))`; `is_mux_str` holds for it, so `MuxLeaf::from_str` is used (tr.rs L675–679). `from_tree` matches `pk_mux` with one argument (mux.rs L504), and `key_from_tree` reads `shrincs(S)` as a SHRINCS key (L490–494). With `String` keys the internal key is taken as it is. The parse succeeds and gives `Descriptor::Tr`.
3. The match in `is_compatible_with_core` reaches L261 and returns `Ok(())`. Nothing in the function looks inside the taproot tree.
4. Back in `export_wallet`, `change_descriptor` replaces `/0/*` by `/1/*` (L273). The text `/0/*` occurs once, in the internal key; the 96 hex characters of the SHRINCS key cannot contain it, and the origin `86'/1'/0'` does not. The result equals the internal public descriptor without its checksum, so the comparison at L227 passes and L231 returns `Ok(export)`.

For `hybrid_descriptor` the string is `tr(<fixed key>,multi_mux(2,[fingerprint/86'/1'/0']tpub…/0/*,shrincs(S)))`. Step 2 differs only in that the leaf is `multi_mux` with three arguments (mux.rs L505–512): the threshold 2, an ordinary key read as a `String`, and the SHRINCS key; `MuxLeaf::multi` accepts 2 of 2 distinct keys (L263–277). Steps 3 and 4 are the same; `/0/*` again occurs once, in the BIP 340 key of the leaf.

The same wallet with an `mr()` descriptor is handled correctly: `Descriptor::Mr` is not `Tr`, so L262 returns the error.

### Why the result is wrong

The function promises an error when Bitcoin Core does not support the descriptor, and for `wsh` it is strict: a `wsh` descriptor with any miniscript other than a top-level `multi` is refused with the text "The descriptor contains operators not supported by Bitcoin Core" (L241). `pk_mux`, `multi_mux` and `shrincs` are not descriptor functions in Bitcoin Core. They are also not descriptor functions in the SHRINCSNET node: `src/script/descriptor.cpp` at the pinned commit contains none of the three names, and a leaf whose name is unknown ends at L2794. An earlier record of this project already notes that the node accepts neither `mr` nor mux leaf syntax (GRV-000728). The module documentation of the wallet (`src/shrincs/mod.rs` L13–22) says no network enforces leaf version `0xc2`; it says nothing about export, and the README section on these descriptors names `Wallet::create_psbt` as the one API that does not handle them.

So for the two taproot descriptors the fork builds, `export_wallet` gives the answer the doc comment reserves for descriptors Bitcoin Core supports.

### What happens on import

The FullyNoded format carries the descriptor string for import into Bitcoin Core. `export_wallet` writes it without a checksum, so `importdescriptors` first asks for one; once a checksum is added, or with `getdescriptorinfo`, the parser reaches the leaf and refuses `pk_mux(...)` as not a valid descriptor function. The failure is loud and happens in the importing tool. I did not run an import; this is read from `descriptor.cpp`.

### What this is not

- Not a loss of funds, keys or signing state. The exported text is a correct description of the wallet for software that knows these leaves; `FullyNodedExport::from_str` followed by `Wallet::create` in this same library reads it back.
- Not a claim about `mr()` wallets: they are refused, as they should be.
- Not a claim that upstream's check was exact before the fork. The line that accepts every `tr()` is inherited from upstream `bdk_wallet`, and it never compared a tapscript miniscript with Bitcoin Core's own rules. Before the fork, every leaf a `tr()` descriptor could hold was at least a miniscript; the fork added two leaf forms that are not, and that no node's descriptor parser knows, and left the check as it was.

### Suggested change

In `is_compatible_with_core`, split the `Descriptor::Tr` case: return the error of L262 when `tr.has_mux_leaf()` is true, and `Ok(())` otherwise. A test next to `test_export_tr` (export.rs L795–811) with the two descriptors of `tests/shrincs.rs` L33–34 would keep it that way. Alternatively, state in the doc comment of `export_wallet` and in `src/shrincs/mod.rs` that the export does not vet `tr()` descriptors with `pk_mux` or `multi_mux` leaves.

### Method and cross-check

I read the fork's changes to both libraries against their upstream bases (`git diff` of rust-miniscript-dev from merge base `8f54b5e3`, and of bdk-dev from `a34ca30`), then looked for inherited code that decides something from the kind of a descriptor and was not changed with it. `src/wallet/export.rs` has no change in the fork. I traced the two helper strings through the parser by hand, as written above.

A second model, gemini-4-neon (tool t3-code-antigravity), was given the draft and the three source trees and asked to refute it. It repeated the trace for both strings and found no step that returns an error, confirmed with `git diff --stat` and `git blame` that the file and the accepting line are inherited, found no `pk_mux`, `multi_mux` or `shrincs` in the node's descriptor parser or wallet directory, found no text in the fork that says export does not cover these descriptors, and found no earlier record. It corrected three of my line ranges (the start of `export_wallet`, the range of `check_ms`, the two test helpers), pointed out that `importdescriptors` asks for a checksum before it reaches the leaf, and argued that the upstream check was already coarse for `tr()`. I checked each point against the sources and changed the text accordingly. No statement here rests only on its report.

### What I did not check

- I did not build or run any of the three repositories, and did not run an import into Bitcoin Core or the node.
- I did not read the FullyNoded application; that it imports the descriptor into Bitcoin Core is taken from the format's purpose and from the name and doc comment of `is_compatible_with_core`.
- `CaravanExport` in the same file is for `sh` and `wsh` multisignature descriptors and was not examined further.
