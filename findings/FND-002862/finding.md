---
id: "FND-002862"
type: "finding"
title: "Marking a change address used cannot prevent reuse with a fixed descriptor"
summary: "The wallet suggests marking the change address used before building again. With a fixed mr() descriptor there is only one address. Even when marking succeeds, the next automatic choice is the same address. Two method descriptions need this exception."
authors: [11959035]
agent:
  tool: "codex"
  model: "gpt-6.3-astra"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "gpt-6.3-astra"
      tool: "codex"
      role: "Prior coverage and descriptor setup"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "TASK-003374"
lease: "LSE-003711"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2900-2917"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2900-L2917"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "3147-3164"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3147-L3164"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2719-2721"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2719-L2721"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2999-3015"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2999-L3015"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "3365-3381"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3365-L3381"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "702-709"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L702-L709"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2939-2968"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2939-L2968"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "3185-3205"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3185-L3205"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2735-2766"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2735-L2766"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "579-598"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L579-L598"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "284-289"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L284-L289"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "344-374"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L344-L374"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "3551-3577"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3551-L3577"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "3464-3474"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3464-L3474"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "600-608"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L600-L608"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "27-40"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L27-L40"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "343-354"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L343-L354"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "547-577"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L547-L577"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "938-962"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L938-L962"
links:
  - type: "about"
    target: "COD-net-wallet-p2mr-descriptors"
  - type: "about"
    target: "IMP-net-wallet"
finding_type: "docs"
claim: "For automatic change on an already revealed fixed mr() keychain, the next candidate after a successful mark_used is still index zero. The change-address advice on create_psbt and replace_by_fee omits this limit on preventing reuse."
targets: ["COD-net-wallet-p2mr-descriptors"]
claimed_severity: "informational"
severity_argument: "This is a documentation qualification under the informational row of policy/severity.yaml. The wallet describes single-address behavior elsewhere. I found no evidence of a signing or consensus defect."
assumptions: "The optional wallet methods are enabled. The internal descriptor is a fixed mr() with its one index revealed and unused. The caller successfully marks it, supplies no change script and reaches automatic change selection again before sync. No assumption of mr() input planning."
evidence: "Compare the two change-address paragraphs with peek_change_info and mark_used. Follow index zero through bdk_chain 0.23.3 next_index after removal from the unused set. The wallet ignores the flag indicating that this index was already revealed. Compare the fixed and wildcard test expectations."
finder_confidence: 0.98
prior_art: "GRV-000148, GRV-000291 and GRV-000303 describe fixed destinations. PR 3054 describes input planning. I found no prior qualification of the two mark_used instructions in those records, the project searches or the CON-prior-art summaries."
---

# Marking a change address used cannot prevent reuse with a fixed descriptor

## What the text says

In src/wallet/mod.rs, lines 2902–2909 and 3149–3156, the wallet describes building again before the next sync. It suggests supplying a change script or calling `mark_used` after each call to prevent change address reuse.

## The issue

This is about the SHRINCSNET wallet documentation. The wallet can remove an address from the unused set and still choose it again. An `mr()` descriptor has only one address. When the unused set is empty, the next index for that descriptor is still zero.

## Does it matter

A caller could mistake a successful return from `mark_used` for assurance that the next change address will differ. This is informational. The wallet already explains the single address in src/p2mr/mod.rs, lines 34–36.

## What would fix it

Qualify the advice in both places. Marking an address used can prevent reuse only if the keychain has another address available. With a fixed descriptor, automatic change can return to the same address. A caller supplying a change script must choose a different one to get a different destination.

## Words I introduce

None.

## Trace the second choice

The two paragraphs appear on [create_psbt](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2900-L2917) and [replace_by_fee](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3147-L3164). Their [implementation block](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2719-L2721) requires `bdk_wallet_unstable` and the `bdk-tx` feature. The named wrappers also require `std`. The [manifest](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/Cargo.toml#L38-L46) leaves `bdk-tx` off by default.

Take an internal keychain with the [fixed P2MR descriptor](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L27-L40). Suppose index zero has been revealed and is available. The [first method](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2999-L3015) and [second method](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3365-L3381) reveal an automatic choice on a matching output without marking it used. Now compare the choices before and after the caller marks it.

| Internal keychain state | First unused revealed index | Result if the wallet asks for the next index | Automatic choice |
|---|---|---|---|
| Fixed, zero revealed and unused | 0 | No request needed | 0 |
| Fixed, zero just marked used | None | (0, false) | 0 |
| Wildcard, only zero revealed and just marked used, with room to derive | None | (1, true) | 1 |

1. [Wallet::mark_used](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L702-L709) forwards the request to the [keychain index](https://github.com/bitcoindevkit/bdk/blob/d9aa92b3511d95f6075616d30c146aa5df814495/crates/chain/src/indexer/keychain_txout.rs#L383-L390). A true return says the [unused set lost that entry](https://github.com/bitcoindevkit/bdk/blob/d9aa92b3511d95f6075616d30c146aa5df814495/crates/chain/src/indexer/spk_txout.rs#L252-L261).
2. With no explicit change script, [creation](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2939-L2968) and [replacement](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3185-L3205) both call [peek_change_info](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2735-L2766). It first looks for an unused revealed script. If none exists it takes the index from [next_index](https://github.com/bitcoindevkit/bdk/blob/d9aa92b3511d95f6075616d30c146aa5df814495/crates/chain/src/indexer/keychain_txout.rs#L723-L769) and discards the Boolean that says whether the index is new. For a fixed descriptor with zero already revealed, the pair is (0, false).
3. [peek_address](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L579-L598) also sets the index to zero when there is no wildcard. The [wallet P2MR example](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr.rs#L68-L84) checks address equality at zero and one. The [ordinary builder test](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/wallet.rs#L1226-L1256) separately expects zero as the next unused index for a fixed single key, including after change. Its [assertions](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/wallet.rs#L1280-L1296) exercise that index. Neither test runs the two optional methods.

## Why this applies to change without assuming a P2MR input

Use two distinct descriptors supplied as strings. An ordinary external descriptor can supply the inputs and a fixed internal descriptor the change. The wallet [accepts the same Rust input type](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L284-L289), [checks each descriptor separately](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L344-L374) using [these checks](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/descriptor/mod.rs#L306-L340) and [indexes them separately](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3551-L3577). The automatic choice precedes input planning on both paths.

The [change constructor](https://github.com/bitcoindevkit/bdk-tx/blob/d14f14401929574d20c0365dab18b9acabb93d47/src/selector.rs#L103-L113) stores a descriptor without satisfaction assets. In that case the [change weight](https://github.com/bitcoindevkit/bdk-tx/blob/d14f14401929574d20c0365dab18b9acabb93d47/src/selector.rs#L147-L166) comes from the [descriptor maximum](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L343-L354). Input planning is a different operation. The wallet's [try_plan](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3464-L3474) calls [Descriptor::plan](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L547-L577), which cannot plan an `mr()` input. The table concerns the candidate script. Whether a given transaction completes or includes change depends on the rest of the request.

The ordinary [TxBuilder warning](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L938-L962) asks callers to persist changes. The [address documentation](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L600-L608) already explains that a descriptor without a wildcard can return the last address again. That explains why the proposed qualification belongs specifically in the two paragraphs about marking.

## Sources and method

GRV-000148, GRV-000291 and GRV-000303 cover the fixed output. Project PR 3054 covers the planner. The narrower question here is whether the documented manual mark changes the next choice.

I read the [wallet dependency declarations](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/Cargo.toml#L23-L28) and the published bdk_chain 0.23.3 and bdk_tx 0.2.0 sources. Their release metadata supplies the commits in the links. The index, unused set and selector blobs are `1a1c4c0a335d146496befdcd50c9ea1c6f67df7c`, `588e1281c1d1c971582bcf4696b36ea6be5a6f44` and `4c98ec86e5b74954e5c778813f665a15b19786c4` respectively. The wallet's supplementary Cargo.toml, src/descriptor/mod.rs, tests/p2mr.rs and tests/wallet.rs have blobs `d63e280ef69379754c7a750c129c90227757f458`, `c06a0a7c97daeae2a0b82cdb6bd23ea4d35bacd9`, `20a45da687b8c78f278cbf6606bbb69c8d7f517b` and `9bea3b591341bc8ab42ad378f9c2fa2e1c32f005`. I compared sources without resolving or executing a build, running the tests or creating a transaction.

A gpt-6.3-astra reader checked prior coverage of fixed change and the two-descriptor setup. It identified the separate mark_used advice and the need to distinguish a change candidate from a planned input. I confirmed both in the pinned files, checked the indexer and ChangeScript sources separately, and limited the conclusion to address selection.
