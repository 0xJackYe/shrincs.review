---
id: "FND-002005"
type: "finding"
title: "Mixed 0xc0 and 0xc2 tr() trees collapse TapTree::lift to Policy::Trivial, erasing sibling 0xc0 timelocks and bypassing bdk-dev's SpendingPolicyRequired guard"
summary: "Yes, tr() mixes 0xc0 Tapscript and 0xc2 pk_mux/multi_mux leaves in rust-miniscript-dev and bdk-dev, but TapTree::lift collapses mixed trees with SHRINCS-satisfiable 0xc2 leaves to Policy::Trivial, erasing sibling 0xc0 timelocks and bypassing bdk-dev's SpendingPolicyRequired guard."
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
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "818-860"
    symbol: "Liftable for TapTree and Tr"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L818-L860"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "313-358"
    symbol: "Tr::spend_info; Tr::sanity_check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L313-L358"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "673-694"
    symbol: "Tr::parse_tr_script_spend"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L673-L694"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "483-520"
    symbol: "MuxLeaf::is_mux_str; MuxLeaf::from_tree"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L483-L520"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1135-1218"
    symbol: "update_item_with_descriptor_helper"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1135-L1218"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "63-120"
    symbol: "construct_tap_witness"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L63-L120"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1162-1181"
    symbol: "Wallet::create_tx"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1162-L1181"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "138-168"
    symbol: "timelock_condition"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L138-L168"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "29-55"
    symbol: "input_mux_leaves"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L29-L55"
  - pin: "PIN-R1-net-node"
    path: "src/script/descriptor.cpp"
    blob: "211ccc956cbdcd119b8f505ec252b3ea9e0a23db"
    lines: "1537-1552"
    symbol: "TRDescriptor::MakeScripts"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/descriptor.cpp#L1537-L1552"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2225-2241"
    symbol: "VerifyWitnessProgram (Taproot v1)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2225-L2241"
links:
  - type: "about"
    target: "COD-net-miniscript-psbt-tree"
  - type: "about"
    target: "COD-net-miniscript-mux-leaf"
  - type: "about"
    target: "COD-net-miniscript-psbt-mux"
  - type: "about"
    target: "COD-net-wallet-psbt"
  - type: "about"
    target: "CON-checksigmux"
finding_type: "impl-bug"
claim: "Under the condition that a tr() descriptor mixes a timelocked 0xc0 Tapscript leaf (using older() or after()) with a 0xc2 MuxLeaf that can be satisfied by SHRINCS keys alone (count(MuxKey::Shrincs) >= k, e.g. pk_mux(shrincs(S)) or multi_mux(1, K, shrincs(S))), rust-miniscript-dev at PIN-R1-net-miniscript (5365f5e) maps every MuxKey::Shrincs to Policy::Trivial in TapTree::lift (src/descriptor/tr.rs L829-846) and normalizes the tree (src/policy/semantic.rs L359-420), which reduces or(<0xc0_leaf>, Trivial) to Policy::Trivial and erases every sibling 0xc0 leaf and its timelocks from TapTree::lift() and Tr::lift(). This contradicts tr.rs L826-828's stated invariant that lifting does not hide spending paths, and silently bypasses bdk-dev's timelock safety guard at PIN-R1-net-wallet (88a2202): Wallet::create_tx (src/wallet/mod.rs L1172-1178) runs timelock_condition(&descriptor.lift()) (src/wallet/tx_builder.rs L138-168), sees or(Key(internal), Trivial) with no timelocks, and succeeds with Condition::default() (nSequence = 0xfffffffd, nLockTime = tip height) instead of returning CreateTxError::SpendingPolicyRequired. Consequently, a wallet spending the timelocked 0xc0 leaf receives a PSBT that Psbt::sign signs but Wallet::finalize_psbt rejects with CouldNotSatisfy, whereas both pure-0xc0 tr() descriptors and mixed tr() descriptors with 2-of-2 hybrid multi_mux(2, K, shrincs(S)) leaves return CreateTxError::SpendingPolicyRequired."
targets: ["COD-net-miniscript-psbt-tree", "COD-net-miniscript-mux-leaf", "COD-net-miniscript-psbt-mux", "COD-net-wallet-psbt", "CON-checksigmux", "PIN-R1-net-miniscript", "PIN-R1-net-wallet"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.'). Unforgeability, key secrecy, and consensus validity remain intact: no invalid transaction is mined, no signature is leaked, and a caller who explicitly passes TxBuilder::condition(...) can still build and finalize a valid timelocked 0xc0 spend. Not informational: this is a concrete functional defect across rust-miniscript-dev and bdk-dev that contradicts tr.rs L826-828's documented invariant, breaks parity between sibling-leaf combinations (erasing timelocks for pk_mux(shrincs) and multi_mux(1, K, shrincs) while keeping them for pk(K), pk_mux(K), and multi_mux(2, K, shrincs)), silently bypasses CreateTxError::SpendingPolicyRequired, and leaves signers with an unfinalizable PSBT after Psbt::sign. Not medium: no security margin or consensus property fails, and callers have an explicit workaround via TxBuilder::condition."
assumptions:
  - "A wallet or descriptor tool uses a mixed tr() descriptor combining at least one timelocked 0xc0 Tapscript leaf (older() or after()) and at least one 0xc2 MuxLeaf with count(MuxKey::Shrincs) >= k (such as pk_mux(shrincs(S)), multi_mux(1, K, shrincs(S)), or multi_mux(2, shrincs(S1), shrincs(S2)))."
  - "The bdk-dev caller relies on Wallet::build_tx() without passing an explicit TxBuilder::condition(...), expecting BDK's automatic timelock_condition check to reject ambiguous timelocked descriptors with CreateTxError::SpendingPolicyRequired."
evidence: "Static code audit plus live Rust integration tests executed via cargo test against clean pinned checkouts of shrincsnet/rust-miniscript-dev (5365f5e14b8cd98ed564e226441faf93ed03565c, PIN-R1-net-miniscript) and shrincsnet/bdk-dev (88a2202a87c4cce92db474c5c0c4997ada2d4cab, PIN-R1-net-wallet, patched to local 5365f5e), plus a local regtest check against shrincsnet/bitcoin-dev (d8b78453361927175ce9c3c4465bd9294659f26a, PIN-R1-net-node) for descriptor RPC support. Verified concretely: (1) In rust-miniscript-dev, TapTree::lift() on tr(NUMS,{and_v(v:pk(K1),older(144)),pk_mux(shrincs(S))}) returns Policy::Trivial and Tr::lift() returns or(pk(NUMS),TRIVIAL()), completely erasing older(144) and pk(K1), whereas pure-0xc0 tr(NUMS,{and_v(v:pk(K1),older(144)),pk(K2)}) and hybrid tr(NUMS,{and_v(v:pk(K1),older(144)),multi_mux(2,K2,shrincs(S))}) both retain and(pk(K1),older(144)). (2) In bdk-dev, Wallet::build_tx().finish() returns Err(CreateTxError::SpendingPolicyRequired(External)) on both pure-0xc0 tr(NUMS,{and_v(v:pk(K1),older(144)),pk(K2)}) and hybrid tr(NUMS,{and_v(v:pk(K1),older(144)),multi_mux(2,K2,shrincs(S))}), but silently returns Ok(psbt) with nSequence = 0xfffffffd (no CSV) on tr(NUMS,{and_v(v:pk(K1),older(144)),pk_mux(shrincs(S))}) and with nLockTime = 2000 (< 900000) on tr(NUMS,{and_v(v:pk(K1),after(900000)),multi_mux(1,K2,shrincs(S))}); after Psbt::sign signs the 0xc0 leaf, Wallet::finalize_psbt returns Ok(false). (3) All non-lift mixed-tree paths were also verified live: mixed parsing (pk_mux/multi_mux; literal mux() rejected), spend_info(), update_input_with_descriptor (both leaf orders with a shared x-only key in 0xc0 and 0xc2), update_output_with_descriptor PSBT round-trip (tap_tree preserves [0xc0, 0xc2]), Psbt::sign + sign_mux_schnorr + ShrincsSigner::sign_psbt, Wallet::finalize_psbt, PsbtExt::finalize_mut, and Plan for 0xc0 leaves. (4) On PIN-R1-net-node regtest, bitcoin-cli getdescriptorinfo rejects pk_mux(...) with error code -5 ('not a valid descriptor function'), confirming TRDescriptor::MakeScripts (descriptor.cpp L1542) supports 0xc0 only."
finder_confidence: 0.95
prior_art: "Checked findings/, graveyard/, coverage/, open PRs, and CON-prior-art-* nodes. GRV-000009 and GRV-000132 cover P2TR 0xc2 being unexecuted in PIN-R1-net-node consensus and only enforced under P2MR. FND-001018 and FND-001306 cover empty/malformed proprietary PSBT signatures in MuxLeaf::satisfy and MrLeaf::satisfy. FND-001019 covers Tr::max_weight_to_satisfy underestimating 251-key multi_mux by 2 WU. GRV-000284 covers plan.rs skipping 0xc2 leaves and FND-000250 covers SIGHASH_DEFAULT encoding in mux.rs. Both FND-001306 and GRV-000281 noted that TapTree::lift maps MuxKey::Shrincs to Policy::Trivial and raised open follow-up questions asking whether bdk-dev calls lift() on such descriptors, without checking Wallet::create_tx or timelock_condition; no existing finding, graveyard entry, or open PR records this sibling-timelock erasure or the bdk-dev SpendingPolicyRequired bypass."
task: "TASK-003421"
lease: "LSE-002859"
follow_ups:
  - title: "Does MuxLeaf omitting Tap::check_pk let uncompressed SEC1 keys through bdk-dev wallet creation and descriptor export?"
    question: "At PIN-R1-net-miniscript, Tr::new (src/descriptor/tr.rs L262) and 0xc0 Miniscript<Pk, Tap> leaves call Tap::check_pk and reject uncompressed 65-byte SEC1 public keys (04...), but MuxLeaf::single, MuxLeaf::multi, and MuxLeaf::from_tree (src/descriptor/mux.rs L258-277, L489-520) never call Tap::check_pk, so tr(NUMS,{pk(K1),pk_mux(04...)}) passes Descriptor::from_str, sanity_check(), derived_descriptor(), and bdk-dev's IntoWalletDescriptor. Do bdk-dev's Wallet::create, WalletExport, and PSBT signers accept uncompressed SEC1 keys inside 0xc2 leaves, and does that break BIP 386 interoperability or key matching?"
    why: "BIP 386 and Miniscript's Tap context forbid uncompressed public keys in tr() descriptors. Allowing 04... keys inside pk_mux/multi_mux silently strips parity and compression via to_x_only_pubkey(), creating an undocumented descriptor-validity split between 0xc0 and 0xc2 leaves inside the same tr() tree."
    targets: ["COD-net-miniscript-mux-leaf", "COD-net-miniscript-psbt-tree", "PIN-R1-net-miniscript", "PIN-R1-net-wallet"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does PsbtExt::sighash_msg silently return a BIP 342 key_version 0x00 digest for a 0xc2 tr() TapLeafHash?"
    question: "In rust-miniscript-dev at PIN-R1-net-miniscript (src/psbt/mod.rs L830-865), PsbtExt::sighash_msg branches on inp_spk.is_p2tr() and calls taproot_script_spend_signature_hash(idx, &prevouts, leaf_hash, hash_ty) without checking input.tap_scripts for the leaf version. When a caller passes the TapLeafHash of a 0xc2 MuxLeaf from a mixed tr() input, does sighash_msg silently emit a BIP 342 key_version=0x00 digest instead of rejecting 0xc2, and do any downstream signers use sighash_msg on mixed tr() inputs?"
    why: "CHECKSIGMUX requires key_version = 0x01 for SHRINCS and key_version = 0x02 for BIP 340 under leaf version 0xc2. A signer that enumerates input.tap_scripts and hashes via PsbtExt::sighash_msg would silently produce invalid signatures and, for stateful SHRINCS keys, waste one-time counters."
    targets: ["COD-net-miniscript-psbt-tree", "COD-net-miniscript-mux-leaf", "CON-checksigmux", "PIN-R1-net-miniscript"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Mixed 0xc0 and 0xc2 `tr()` trees collapse `TapTree::lift` to `Policy::Trivial`, erasing sibling 0xc0 timelocks and bypassing `bdk-dev`'s `SpendingPolicyRequired` guard

## Answer to `TASK-003421`

**Yes** in the descriptor and wallet crates (`rust-miniscript-dev` at `PIN-R1-net-miniscript` and `bdk-dev` at `PIN-R1-net-wallet`), with one syntax correction and one concrete defect discovered during the audit; **no** in the node's descriptor parser or P2TR consensus execution (`bitcoin-dev` at `PIN-R1-net-node`).

| Layer (R1 pin) | Can one `tr()` tree mix `0xc0` and `0xc2` leaves? | Verified behaviour |
|---|---|---|
| `PIN-R1-net-miniscript` (`5365f5e`) | **Yes** (syntax is `pk_mux(...)` / `multi_mux(...)`, not `mux(...)`) | `TapTree` has variants `Leaf(Arc<Miniscript<Pk, Tap>>)` (`0xc0`) and `MuxLeaf(Arc<MuxLeaf<Pk>>)` (`0xc2`), freely combinable via `TapTree::Tree` (`src/descriptor/tr.rs` L35–53, L673–694). Literal `mux(...)` is rejected because `MuxLeaf::is_mux_str` matches only `pk_mux(` and `multi_mux(` (`src/descriptor/mux.rs` L485–487). `spend_info()`, `update_input_with_descriptor`, `update_output_with_descriptor`, `Tr::get_satisfaction`, and `PsbtExt::finalize_mut` all handle mixed trees. **Defect found:** `TapTree::lift()` collapses the entire tree to `Policy::Trivial` whenever a `0xc2` leaf is SHRINCS-satisfiable, erasing sibling `0xc0` timelocks. (Separately, `MuxLeaf` never calls `Tap::check_pk`, allowing uncompressed `04...` keys where `Tr::new` and `0xc0` leaves reject them; recorded as a follow-up.) |
| `PIN-R1-net-wallet` (`88a2202`) | **Yes** via string descriptors (not via the `descriptor!` macro) | `Wallet` receives, syncs, builds PSBTs (populating both `0xc0` and `0xc2` in `input.tap_scripts` and change `output.tap_tree`), signs `0xc0` via `Psbt::sign` without touching `0xc2`, signs `0xc2` via `sign_mux_schnorr` + `ShrincsSigner::sign_psbt` (even when the same BIP 340 x-only key appears in both leaves), and finalizes either branch via `Wallet::finalize_psbt`. **Defect found:** `Wallet::create_tx` silently bypasses `CreateTxError::SpendingPolicyRequired` when a timelocked `0xc0` leaf shares a tree with a SHRINCS-satisfiable `0xc2` leaf. Note also `src/descriptor/dsl.rs` L335 wraps macro leaves only in `TapTree::Leaf`. |
| `PIN-R1-net-node` (`d8b7845`) | **No** in descriptor RPCs; **unexecuted** `0xc2` in P2TR consensus | `TRDescriptor::MakeScripts` (`src/script/descriptor.cpp` L1542) hardcodes `TAPROOT_LEAF_TAPSCRIPT` (`0xc0`), and `getdescriptorinfo` rejects `pk_mux(...)` with code `-5`. In consensus (`src/script/interpreter.cpp` L2225–2241), witness v1 Taproot executes only `0xc0`; a `0xc2` leaf in a P2TR tree is an unknown leaf version (rejected as non-standard in mempool, valid without script execution in blocks), whereas `0xc2` is executed only under witness v2 P2MR (`L2278–2284`). Already recorded in `GRV-000009` and `GRV-000132`. |
| `PIN-R1-csm` (`81bcdb21`) | **Yes** by draft design | CHECKSIGMUX defines `0xc2` as a Tapscript leaf version alongside `0xc0` under BIP 341 (`CON-checksigmux`), separated by the tapleaf hash (`0xc0` vs `0xc2`) and `key_version`. |

## Claim

When a `tr()` descriptor mixes a timelocked `0xc0` Tapscript leaf (`older(...)` or `after(...)`) with a `0xc2` `MuxLeaf` whose SHRINCS key count is at least its threshold `k` (such as `pk_mux(shrincs(S))`, `multi_mux(1, K, shrincs(S))`, or `multi_mux(2, shrincs(S1), shrincs(S2))`):

1. **`rust-miniscript-dev` (`PIN-R1-net-miniscript`, `5365f5e`) erases all sibling `0xc0` leaves and timelocks during lifting.**
   In `TapTree::lift` (`src/descriptor/tr.rs` L818–848), `lift_helper` maps every `MuxKey::Shrincs(..)` to `Policy::Trivial` (L835), wraps sibling subtrees in `Threshold::or` (`k = 1`, L822–824), and calls `pol.normalized()` (L846).
   In `Policy::normalized` (`src/policy/semantic.rs` L359–420), `trivial_count` is subtracted from `thresh.k()` via `let m = thresh.k().saturating_sub(trivial_count);` (L378), and whenever `m == 0` (L405–406) the entire `Policy::Thresh` is replaced by `Policy::Trivial`, discarding all remaining children in `ret_subs`.
   - First, any `MuxLeaf` with `count(Shrincs) >= k` reduces to `Policy::Trivial`.
   - Next, every enclosing `TapTree::Tree` `or(..., Trivial)` reduces to `Policy::Trivial`, discarding every sibling `0xc0` leaf's keys, hashlocks, and `Older`/`After` timelocks.
   - `Tr::lift` (`src/descriptor/tr.rs` L850–860) then returns `or(Key(internal_key), Policy::Trivial)`.
   - This directly contradicts the inline rationale at `src/descriptor/tr.rs` L826–828, which asserts that lifting SHRINCS keys as trivial overstates who can spend rather than hiding a spending path. Because `TapTree::lift` normalizes over the `or`, the `0xc0` timelocked spending path and its locktime constraints are hidden from callers inspecting the lifted policy.

2. **`bdk-dev` (`PIN-R1-net-wallet`, `88a2202`) silently bypasses `CreateTxError::SpendingPolicyRequired` and builds unfinalizable PSBTs for the `0xc0` branch.**
   In `Wallet::create_tx` (`src/wallet/mod.rs` L1162–1181), when the caller does not pass an explicit `TxBuilder::condition(...)`, BDK calls `descriptor.lift()` and passes the result to `timelock_condition(&policy)` (`src/wallet/tx_builder.rs` L138–168). For an `or` threshold, `timelock_condition` returns `None` (triggering `CreateTxError::SpendingPolicyRequired(keychain)`) whenever any branch carries a non-null CSV or CLTV requirement, forcing the caller to select the intended spending condition explicitly.
   Because `Policy::Trivial` evaluates to `Some(Condition::default())` (`is_null() == true`, `tx_builder.rs` L165–167), `timelock_condition` on `or(Key(internal_key), Trivial)` returns `Some(Condition::default())` (`csv: None, timelock: None`). `Wallet::build_tx().finish()` therefore succeeds silently with `nSequence = Sequence::ENABLE_RBF_NO_LOCKTIME` (`0xfffffffd`) and `nLockTime = current_height`, instead of returning `CreateTxError::SpendingPolicyRequired`. If the caller then signs the sibling `0xc0` timelocked leaf with `Psbt::sign`, `Wallet::finalize_psbt` returns `Ok(false)` (`FinalizeInputOutcome::CouldNotSatisfy`) because `PsbtInputSatisfier::check_older` / `check_after` rejects the transaction's sequence/locktime.

## Verified Matrix of Mixed `0xc0` + `0xc2` Paths

To answer `TASK-003421` thoroughly, every lifecycle stage of a mixed `tr()` descriptor was audited in source and tested live with `cargo test` against `PIN-R1-net-miniscript` (`5365f5e`) and `PIN-R1-net-wallet` (`88a2202`):

1. **Parsing & round-trip:** `tr(NUMS,{pk(K1),pk_mux(shrincs(S))})` and `tr(XPUB/0/*,{pk(XPUB/1/*),multi_mux(2,XPUB/1/*,shrincs(S))})` parse, pass `sanity_check()`, and round-trip with checksums. Literal `mux(...)` fails as expected.
2. **Merkle root & control blocks:** `Tr::spend_info()` (`tr.rs` L332–343) uses `iter_leaves()` (not `iter_scripts()`) and calls `add_leaf_with_ver(depth, leaf.encode(), leaf.leaf_version())`, assigning `0xc0` to `TapLeaf::Miniscript` and `0xc2` to `TapLeaf::Mux`.
3. **PSBT input & output update (including shared keys in both leaf orders):**
   - Tested both `{pk(XPUB/1/*), multi_mux(2, XPUB/1/*, shrincs(S))}` (`0xc0` first) and `{multi_mux(2, XPUB/1/*, shrincs(S)), pk(XPUB/1/*)}` (`0xc2` first).
   - `update_input_with_descriptor` (`src/psbt/mod.rs` L1135–1198) inserts both `(cb_c0, (script_c0, 0xc0))` and `(cb_c2, (script_c2, 0xc2))` into `input.tap_scripts` with no version collision.
   - For the shared BIP 340 x-only key, `input.tap_key_origins` records **only** `[lh_c0]` (never `lh_c2`) in both leaf orders, preventing `Psbt::sign` from signing the `0xc2` leaf with `key_version = 0x00`.
   - `update_output_with_descriptor` (`src/psbt/mod.rs` L1208–1218) writes `output.tap_tree` with both `0xc0` and `0xc2` leaves, which survives `Psbt::serialize` / `Psbt::deserialize` intact (`[192, 194]`).
4. **Signing & finalization in `rust-miniscript-dev` and `bdk-dev`:**
   - `Psbt::sign` signs only the `0xc0` leaf (and key path if present).
   - `shrincs::sign_mux_schnorr` signs only the `0xc2` BIP 340 key with `key_version = 0x02`, and `ShrincsSigner::sign_psbt` signs the `0xc2` SHRINCS key under `proprietary["shrincs", 0x00, pk || lh_c2]`.
   - When the same x-only key signs both `0xc0` and `0xc2`, both entries coexist cleanly in `tap_script_sigs` (keyed by distinct `TapLeafHash` values).
   - `Wallet::finalize_psbt` (`Tr::get_satisfaction` / `pick_satisfaction`) and `PsbtExt::finalize_mut` (`construct_tap_witness`) finalize either branch depending on available signatures (picking the smaller witness when both are signed). On `0xc0` spends, `mux_spend_commitment_check` (`finalizer.rs` L347–367) returns `None`, so `interpreter_inp_check` runs the full Miniscript `Interpreter` including BIP 340 signature verification.
5. **Planning (`src/plan.rs`):** `def.plan(&assets)` succeeds for `0xc0` leaves and produces the exact control block committing to the `0xc2` sibling, while returning `Err` when only `0xc2` assets are supplied (as documented on `tr.rs` L580 and noted in `GRV-000284`).
6. **Timelock lifting & BDK `SpendingPolicyRequired` contrast (the defect):**

| Descriptor (`NUMS` internal key) | `TapTree::lift()` | `Wallet::build_tx().finish()` (no `.condition`) |
|---|---|---|
| `tr(NUMS,{and_v(v:pk(K1),older(144)),pk(K2)})` | `or(and(pk(K1),older(144)),pk(K2))` | `Err(SpendingPolicyRequired(External))` |
| `tr(NUMS,{and_v(v:pk(K1),older(144)),multi_mux(2,K2,shrincs(S))})` | `or(and(pk(K1),older(144)),pk(K2))` | `Err(SpendingPolicyRequired(External))` |
| `tr(NUMS,{and_v(v:pk(K1),older(144)),pk_mux(shrincs(S))})` | `Policy::Trivial` (erases `older(144)`) | `Ok(psbt)` (`nSequence = 0xfffffffd`); `0xc0` finalize fails |
| `tr(NUMS,{and_v(v:pk(K1),after(900000)),multi_mux(1,K2,shrincs(S))})` | `Policy::Trivial` (erases `after(900000)`) | `Ok(psbt)` (`nLockTime = 2000`); `0xc0` finalize fails |

## Reproduction

1. Check out `shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c` and `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (pointing `[patch.crates-io].miniscript` to the pinned `5365f5e` checkout).
2. In `rust-miniscript-dev`, parse `tr(NUMS,{and_v(v:pk(K1),older(144)),pk_mux(shrincs(S))})` and inspect `tr.tap_tree().as_ref().unwrap().lift().unwrap()` -> equals `Policy::Trivial`; `desc.lift().unwrap()` -> `or(pk(NUMS),TRIVIAL())`.
3. In `bdk-dev`, fund a wallet with `tr(NUMS,{and_v(v:pk(TPRV/86'/1'/0'/0/*),older(144)),pk_mux(shrincs(pk))})` (and analogously with `after(900000)` + `multi_mux(1, ..., shrincs(pk))`), call `wallet.build_tx().add_recipient(...).finish()` with no `.condition(...)`:
   - Observe `Ok(psbt)` with `nSequence = Sequence(0xfffffffd)` (or `nLockTime = 2000`), whereas replacing `pk_mux(shrincs(pk))` with `pk(...)` or `multi_mux(2, ..., shrincs(pk))` returns `Err(CreateTxError::SpendingPolicyRequired(KeychainKind::External))`.
   - Sign `psbt` with `psbt.sign(&master, &secp)` (adds 1 `tap_script_sigs` entry for the `0xc0` leaf) and call `wallet.finalize_psbt(&mut psbt)` -> returns `Ok(false)`.
4. On `shrincsnet/bitcoin-dev` (`d8b78453361927175ce9c3c4465bd9294659f26a`) in regtest, run `bitcoin-cli -regtest getdescriptorinfo "tr(50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0,{pk(c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5),pk_mux(shrincs(11...11))})"` -> exits with error code `-5` (`not a valid descriptor function`).

## Suggested fix

- In `rust-miniscript-dev` (`src/descriptor/tr.rs`), either avoid collapsing sibling `TapTree` branches during `TapTree::lift` (for instance, by introducing an opaque non-trivial foreign-key policy atom rather than `Policy::Trivial` for `MuxKey::Shrincs`), or skip `Policy::Trivial` collapse across `TapTree::Tree` when inspecting timelock structure.
- In `bdk-dev` (`src/wallet/mod.rs` L1172–1178 / `src/wallet/tx_builder.rs` L138–168), inspect each `0xc0` leaf of `Descriptor::Tr` directly (via `tr.iter_scripts()`) when deriving `timelock_condition` rather than relying on `TapTree::lift()`'s normalized policy, so a sibling `0xc2` SHRINCS leaf can never mask a `0xc0` `older()` or `after()` timelock.

## Attribution

- `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.
- `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/wallet/mod.rs` lines 1162–1181, `src/wallet/tx_builder.rs` lines 138–168, and `src/shrincs/signer.rs` lines 29–55, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub. Not copied into this repository.
- `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023).
