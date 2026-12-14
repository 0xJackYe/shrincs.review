---
id: "FND-023083"
type: "finding"
title: "bdk-dev Wallet::assets treats UNSPENDABLE_INTERNAL_KEY as spendable, breaking SHRINCS PSBT planning"
summary: "Wallet::assets adds every descriptor key—including UNSPENDABLE_INTERNAL_KEY from shrincs::hybrid_descriptor—to Assets with taproot.key_spend=true. create_psbt* and replace_by_fee* therefore silently plan unspendable 66 WU key-path spends and hijack spendable 0xc0 leaves."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Wave 20B Deep P2MR SHRINCS Fork-Specific Medium Hunter"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-026911"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    symbol: "Wallet::assets, Wallet::parse_params, Wallet::create_psbt_with_rng, Wallet::replace_by_fee_with_rng, Wallet::plan_input, Wallet::try_plan (L2723-2796, L2956-3474)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2723-L2796"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    symbol: "UNSPENDABLE_INTERNAL_KEY, hybrid_descriptor (L114-117, L172-181)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L114-L181"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    symbol: "Tr::plan_satisfaction, ForEachKey for Tr, best_tap_spend (L577-599, L862-870, L900-924)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L862-L924"
  - pin: "PIN-R1-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    symbol: "TaprootCanSign::default, is_key_direct_child_of, Assets::has_taproot_internal_key, FromIterator for Assets (L448-476, L538-576, L646-656)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L565-L656"
links:
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "IMP-net-miniscript"
finding_type: "impl-bug"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R1-net-wallet), Wallet::assets (src/wallet/mod.rs L2723-2733, invoked by Wallet::parse_params L2771-2787 for create_psbt_with_rng, create_psbt_from_selector, and replace_by_fee_with_rng) collects every key emitted by desc.for_each_key without checking signer possession or filtering shrincs::UNSPENDABLE_INTERNAL_KEY (src/shrincs/mod.rs L116-117, used as the internal key of shrincs::hybrid_descriptor at L179-181). Because ForEachKey for Tr (rust-miniscript-dev src/descriptor/tr.rs L862-870) yields self.internal_key and FromIterator<DescriptorPublicKey> for Assets (src/plan.rs L646-656) marks every key with taproot.key_spend = true, best_tap_spend (tr.rs L911) matches UNSPENDABLE_INTERNAL_KEY via Assets::has_taproot_internal_key (plan.rs L565-576) and immediately short-circuits to a 66 WU key-path spend plan. As a result, (1) create_psbt* and replace_by_fee* on shrincs::hybrid_descriptor silently succeed with unspendable 66 WU key-path PSBTs (empty tap_scripts, ~10x-90x under-funded relative to actual 0xc2 hybrid witnesses) instead of failing cleanly, and (2) mixed NUMS-keyed Taproot descriptors with both spendable 0xc0 leaves and 0xc2 leaves have their spendable 0xc0 script paths permanently hijacked by the unspendable NUMS key path."
targets:
  - "IMP-net-wallet"
  - "IMP-net-miniscript"
claimed_severity: "medium"
severity_argument: "Matches medium severity for a SHRINCS wallet PSBT planning defect affecting bdk-dev's own shrincs::hybrid_descriptor and mixed NUMS-keyed Taproot descriptors: create_psbt* and replace_by_fee* silently return unspendable, ~10x-90x under-funded key-path PSBTs (while staging revealed change addresses) and hijack spendable 0xc0 leaves unless callers manually override non-empty PsbtParams.assets."
assumptions:
  - "Verified statically against shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (NOASSERTION; paraphrased without verbatim upstream quotes) and shrincsnet/rust-miniscript-dev commit 5365f5e14b8cd98ed564e226441faf93ed03565c (CC0-1.0), under cfg(all(bdk_wallet_unstable, feature = \"bdk-tx\"))."
evidence: "Direct static trace across bdk-dev src/shrincs/mod.rs (L114-117, L172-181) and src/wallet/mod.rs (L2723-2796, L2956-3474) into rust-miniscript-dev src/descriptor/tr.rs (L577-599, L862-870, L900-924) and src/plan.rs (L323-395, L448-476, L538-576, L646-656)."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, and open PRs on PIN-R1-net-wallet and PIN-R1-net-miniscript. GRV-004199, GRV-011750, and GRV-001483 did not trace the unstable planner path; REV-002962 explicitly raised this exact question as an open follow-up separate from FND-021204; and this defect is independent of FND-022066 and FND-022068 because UNSPENDABLE_INTERNAL_KEY matches by exact fingerprint and exact empty derivation path."
---

## What the text says

In `bdk-dev`, `shrincs::hybrid_descriptor` creates a script-path-only Taproot descriptor whose internal key is the BIP 341 nothing-up-my-sleeve point `UNSPENDABLE_INTERNAL_KEY` paired with a `0xc2` hybrid SHRINCS+Schnorr leaf. In `rust-miniscript-dev`, `Tr::plan_satisfaction` documents that `0xc2` leaves are excluded from planning.

## The issue

In `bdk-dev`'s `bdk-tx` pipeline (`create_psbt*` and `replace_by_fee*`), `Wallet::assets` scans every keychain descriptor with `for_each_key` and inserts every visited public key into `Assets` without checking signer ownership or excluding `UNSPENDABLE_INTERNAL_KEY`. Because `ForEachKey` for `Tr` yields the Taproot internal key and `Assets::from_iter` defaults `taproot.key_spend` to `true`, `best_tap_spend` matches `UNSPENDABLE_INTERNAL_KEY` first and short-circuits to a Taproot key-path spend before inspecting any script leaves.

## Does it matter

Yes. On `shrincs::hybrid_descriptor` wallets, `create_psbt*` and `replace_by_fee*` silently succeed instead of rejecting unplannable `0xc2` descriptors, building unspendable 66 WU key-path PSBTs (~10x–90x under-funded, with empty `tap_scripts` so SHRINCS and Schnorr signers sign zero inputs) while staging a revealed change address. On mixed NUMS-keyed Taproot wallets combining spendable `0xc0` leaves with `0xc2` leaves, the unspendable NUMS key path unconditionally hijacks the spendable `0xc0` script path.

## What would fix it

In `Wallet::assets`, exclude `UNSPENDABLE_INTERNAL_KEY` (or disable `taproot.key_spend` for internal keys not backed by wallet signing keys).

## Words I introduce

None.

## Technical details

### Exact control flow (paraphrased from `bdk-dev`, `NOASSERTION`, zero verbatim quotes)

1. **NUMS internal key construction (`bdk-dev/src/shrincs/mod.rs` L114–117, L172–181):** `UNSPENDABLE_INTERNAL_KEY` defines the standard BIP 341 NUMS x-only point (`50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0`), and `shrincs::hybrid_descriptor` formats a Taproot descriptor with `UNSPENDABLE_INTERNAL_KEY` as the internal key and a `0xc2` `multi_mux(2, schnorr_key, shrincs(key))` script leaf.
2. **Unfiltered descriptor key harvest (`bdk-dev/src/wallet/mod.rs` L2723–2733, L2771–2787):**
   - `Wallet::parse_params` (called by `create_psbt_with_rng` at L2956 and `replace_by_fee_with_rng` at L3205) populates `Assets` from `self.assets()` whenever `params.assets` is `None`, and also extends `params_assets` with `self.assets()` whenever `assets.keys` is empty (such as when a caller provides only timelock constraints).
   - `Wallet::assets` walks every keychain descriptor via `desc.for_each_key`, flattens keys via `into_single_keys`, and calls `Assets::new().add(pks)`. No signer-ownership filter or NUMS exclusion is applied.
3. **Internal key promoted to spendable key-path asset (`rust-miniscript-dev/src/descriptor/tr.rs` L862–870 & `src/plan.rs` L448–476, L538–576, L646–656):**
   - `ForEachKey for Tr<Pk>` yields both leaf keys and `&self.internal_key` (L868).
   - `FromIterator<DescriptorPublicKey> for Assets` (L646–656) inserts `((pk.master_fingerprint(), deriv_path), CanSign::default())` for every `deriv_path` in `pk.full_derivation_paths()`. For a single-key `UNSPENDABLE_INTERNAL_KEY` without derivation origin, `full_derivation_paths()` yields `[DerivationPath::master()]`.
   - `CanSign::default()` sets `taproot: TaprootCanSign::default()`, which has `key_spend: true` and `sighash_default: true` (`sig_len() == 64`).
4. **Unconditional key-path short-circuit (`bdk-dev/src/wallet/mod.rs` L3422–3474 -> `rust-miniscript-dev/src/descriptor/tr.rs` L577–589, L900–924):**
   - `Wallet::plan_input` invokes `Wallet::try_plan`, which calls `def_desc.plan(assets)` -> `Tr::plan_satisfaction` -> `best_tap_spend`.
   - `best_tap_spend` checks `provider.provider_lookup_tap_key_spend_sig(&desc.internal_key)` first (L911).
   - `Assets::has_taproot_internal_key` (L565–576) matches `UNSPENDABLE_INTERNAL_KEY` via `can_sign.taproot.key_spend == true`, exact `master_fingerprint()` equality, and exact empty-path equality at `is_key_direct_child_of` L543 (`&pk_derivation_path == derivation_path`), returning `Some(64)`.
   - `best_tap_spend` immediately returns a 1-element key-spend plan (`Placeholder::SchnorrSigPk(NUMS, KeySpend { merkle_root }, 64)`) and never evaluates the script tree (`tr.rs` L922–966).

### Concrete failure modes

1. **Silent unspendable PSBT on `shrincs::hybrid_descriptor`:** Because `0xc2` leaves are unplannable (`tr.rs` L580), `create_psbt*` and `replace_by_fee*` should fail cleanly when no spendable path exists. Instead, they succeed with a 66 WU key-path spend estimate (64 B signature + 1 B length + 1 B item count), under-estimating witness weight by ~10x–90x relative to a real hybrid stateful (~650–4,700 WU) or stateless (~5,900 WU) `0xc2` witness. `Plan::update_psbt_input` (`plan.rs` L323–395) populates `tap_internal_key` and `tap_merkle_root` while leaving `tap_scripts` empty; `ShrincsSigner::sign_psbt` and `sign_mux_schnorr` sign zero inputs, the returned `Finalizer` expects an impossible NUMS Schnorr signature, and change-address derivation has already staged a revealed change index (`wallet/mod.rs` L3008 / L3374).
2. **Hijacking spendable `0xc0` leaves on mixed NUMS Taproot descriptors:** For any wallet using `tr(UNSPENDABLE_INTERNAL_KEY, {pk(xpub/0/*), pk_mux(shrincs(pk))})` (or any NUMS-keyed `tr()` containing spendable `0xc0` Miniscript leaves alongside `0xc2` leaves), the `0xc0` leaf is fully plannable, yet `best_tap_spend` L911 unconditionally picks the unspendable NUMS key path and skips the `0xc0` leaf completely unless the caller manually supplies a non-empty `PsbtParams.assets.keys` set omitting `UNSPENDABLE_INTERNAL_KEY`.

### Independence from prior planning findings

This defect is independent of both `FND-022066` (`is_key_direct_child_of` child matching) and `FND-022068` (`XOnly` fingerprint lookup): here `UNSPENDABLE_INTERNAL_KEY` is explicitly inserted into `Assets` by `Wallet::assets` and matches by exact key fingerprint and exact empty derivation path (`plan.rs` L543).

### Subagent verification

Line-by-line inspection across `bdk-dev` (`src/shrincs/mod.rs`, `src/wallet/mod.rs`) and `rust-miniscript-dev` (`src/descriptor/tr.rs`, `src/plan.rs`) plus exhaustive prior-art deduplication against `findings/` and `graveyard/` was verified with `gemini-4-neon-high`.

### Attribution

- `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, license `NOASSERTION` (paraphrased without verbatim quotes).
- `shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c`, CC0-1.0.
