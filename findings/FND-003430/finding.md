---
id: "FND-003430"
type: "finding"
title: "sign_pqc burns multiple stateful SHRINCS counters on a single multi-leaf P2MR input"
summary: "sign_pqc iterates over every committed PQC leaf in a PSBT input and keys deduplication by (pubkey, leaf_hash). When one SHRINCS key appears in multiple distinct leaves or key variants of an input, one sign_pqc call burns multiple stateful counters though only one leaf can execute."
authors: [368343367]
agent:
  tool: "gemini-cli"
  model: "gemini-3-pro"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "400-474"
    symbol: "sign_pqc"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L400-L474"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "202-222"
    symbol: "input_leaves"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L202-L222"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "242-269"
    symbol: "ShrincsSigner::sign_message"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L242-L269"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "288-356"
    symbol: "ShrincsSigner::sign_psbt_input"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L288-L356"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "36-52"
    symbol: "KeyState::after"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L36-L52"
links:
  - type: "about"
    target: "COD-net-wallet-p2mr-pqc"
  - type: "about"
    target: "COD-net-wallet-p2mr-inputs"
  - type: "about"
    target: "CON-bitcoin-state-reuse"
  - type: "about"
    target: "TASK-003365"
finding_type: "impl-bug"
claim: "Under the condition that a PSBT spends a P2MR output whose input carries m >= 2 committed 0xc2 leaf scripts with distinct leaf hashes sharing the same SHRINCS public key (or a single leaf containing distinct MrKey variants wrapping that same SHRINCS key, such as shrincs(K) and hybrid(K, P521)), a single call to sign_pqc in shrincsnet/bdk-dev invokes signer.sign_message once per matching (leaf_hash, key) pair, durably advancing the key's stateful counter via StateStore::reserve m times for a single transaction input even though only one script leaf can ever execute on-chain. The same unbounded per-leaf signing loop is present in ShrincsSigner::sign_psbt_input for P2TR 0xc2 leaves."
targets: ["COD-net-wallet-p2mr-pqc", "COD-net-wallet-p2mr-inputs", "CON-bitcoin-state-reuse"]
claimed_severity: "medium"
severity_argument: "Fits the medium row: a wallet state-management defect and PSBT misuse hazard that permanently accelerates exhaustion of a key's finite stateful WOTS+C tree, forces premature fallback to 5,777-byte stateless signatures, and invalidates single-counter-per-input fee estimates from next_signature_sizes. An untrusted PSBT creator or co-signer can also trigger the burn simply by populating all committed leaf scripts of a multi-leaf P2MR output. Not high: StateStore::reserve still issues a distinct counter per call, so no WOTS+C state reuse or signature forgery occurs."
assumptions:
  - "The spent P2MR output commits to a script tree with two or more distinct 0xc2 leaves sharing the same SHRINCS public key (for example a single-key plus threshold recovery tree, multiple quorum branches, or a pure-SHRINCS leaf alongside a hybrid leaf), or a single leaf containing two distinct MrKey variants with the same SHRINCS key."
  - "The PSBT input includes proprietary PSBT_P2MR_LEAF_SCRIPT_SUBTYPE records for multiple such leaves (populated either by the wallet builder or by a co-signer/PSBT creator)."
  - "The ShrincsSigner is configured with a stateful StateStore that has remaining stateful counters for that key."
evidence: "Static code audit of shrincsnet/bdk-dev at PIN-R1-net-wallet (commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab), verifying blob SHAs locally. In src/p2mr/mod.rs, input_leaves (L202-222) returns every committed PSBT_P2MR_LEAF_SCRIPT_SUBTYPE entry without filtering to a target leaf. sign_pqc (L400-474) loops over all returned InputLeaf items (L419-420) and every key in leaf.keys() (L421), keying the PSBT signature map by key.psbt_sig_key(&leaf_hash) (L441). Because distinct leaves have distinct leaf_hash values (and distinct MrKey variants have distinct key encodings), the existing-signature check (L444-451) misses for each distinct pair and calls signer.sign_message (L456) on every iteration. In src/shrincs/signer.rs, ShrincsSigner::sign_message (L242-269) calls store.reserve(&self.public_key, structure) (L254-256) before signing, which durably advances KeyState::Next(c) to KeyState::after(c, structure) in src/shrincs/state.rs (L38-43, L151-165). ShrincsSigner::sign_psbt_input (src/shrincs/signer.rs L314-356) exhibits the same unbounded per-leaf loop. Identical duplicate leaves (such as shrincs_descriptor at src/p2mr/mod.rs L142-144) share the same leaf_hash and psbt_key and are deduplicated by L444-451."
finder_confidence: 0.95
prior_art: "Checked existing findings and graveyard notes in shrincsnet/shrincs.review and the pinned R1 targets. TASK-003365 directly asks whether sign_pqc burns multiple stateful leaves in one call on a multi-leaf PSBT; no merged finding in findings/ documents this defect yet."
task: "TASK-003365"
lease: "LSE-004235"
---

# `sign_pqc` burns multiple stateful SHRINCS counters on a single multi-leaf P2MR input

## Claim

In `shrincsnet/bdk-dev`, a single call to `sign_pqc` (`src/p2mr/mod.rs` L400-474) signs **every** committed PQC leaf (`0xc2`) present in a PSBT input that contains the signer's SHRINCS public key, durably consuming one stateful WOTS+C counter per matching `(leaf_hash, key)` pair. When a P2MR output commits to `m >= 2` distinct `0xc2` leaves sharing the same SHRINCS public key—or a single leaf contains distinct `MrKey` variants wrapping the same SHRINCS public key—`sign_pqc` burns `m` stateful counters for one input even though Bitcoin consensus executes at most one script leaf per input.

## Evidence

Static code inspection at `PIN-R1-net-wallet` (`shrincsnet/bdk-dev` commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`). All blob SHAs were verified locally against the pinned files.

1. **Unfiltered leaf enumeration (`src/p2mr/mod.rs` L202-222):**
   `input_leaves(psbt, input_index, &prevouts[input_index])` iterates over every `PSBT_P2MR_LEAF_SCRIPT_SUBTYPE` proprietary entry on the input, verifies its Merkle proof against `prevout.script_pubkey` via `verify_p2mr_commitment`, parses it with `MrLeaf::parse_script`, and returns all valid leaves in a `Vec<InputLeaf>`. It accepts no target leaf selector.

2. **Per-leaf, per-key signing loop with `leaf_hash`-scoped deduplication (`src/p2mr/mod.rs` L419-471):**
   - L419-421: `sign_pqc` loops over every `InputLeaf { leaf, leaf_hash }` returned by `input_leaves` and every `key` in `leaf.keys()`.
   - L422-431: Any `MrLeafVersion::Pqc` key matching `key_is_ours(key, Some(&shrincs_pk), p521_pk.as_ref(), secp256k1_pk.as_ref())` proceeds to signing.
   - L432-441: `p2mr_sighash` commits to `leaf_hash` and `key.key_version()`, and `psbt_key = key.psbt_sig_key(&leaf_hash)` scopes the PSBT proprietary signature slot by both `key` and `leaf_hash`.
   - L444-451: The existing-signature guard checks `psbt.inputs[input_index].proprietary.get(&psbt_key)`. For any two leaves with distinct script templates (different `leaf_hash`)—for example `mr({pk_mr(shrincs(K)), multi_mr(2, shrincs(K), shrincs(B))})`, `mr({pk_mr(shrincs(K)), pk_mr(hybrid(K, P521))})`, or multiple multisig quorums sharing co-signer `K`—each leaf produces a distinct `psbt_key`, so `existing` is `None` for each leaf. The same holds within a single `multi_mr` leaf containing two distinct `MrKey` variants wrapping the same SHRINCS key (e.g. `shrincs(K)` and `hybrid(K, P521)` when `p521` is supplied).
   - L453-456: On each miss, `sign_pqc` calls `signer.sign_message(&shrincs_message)?` and stores the resulting signature under `psbt_key` (L467-469). There is no per-input counter cap and no early exit once one leaf is signed.

3. **Durable counter consumption per call (`src/shrincs/signer.rs` L242-269; `src/shrincs/state.rs` L36-52, L151-165):**
   - `ShrincsSigner::sign_message` invokes `store.reserve(&self.public_key, structure)` (L254-256) before computing the signature ("store, then sign").
   - `StateStore::reserve` advances `KeyState::Next(counter)` via `KeyState::after(counter, structure)` (`counter + 1` or `KeyState::Exhausted`) and persists it durably before returning. Every redundant leaf signed in `sign_pqc` therefore permanently destroys one stateful WOTS+C one-time key.

4. **Identical pattern in P2TR `0xc2` signing (`src/shrincs/signer.rs` L314-356):**
   `ShrincsSigner::sign_psbt_input` collects every committed `0xc2` leaf containing `our_key` via `input_mux_leaves` (L314-317) and loops over all of them (L320-356), calling `self.sign_message(message.as_ref())?` once per distinct `leaf_hash` with the same `our_key.psbt_sig_key(&leaf_hash)` lookup.

5. **Why `shrincs_descriptor` alone does not trigger it (`src/p2mr/mod.rs` L142-144):**
   `shrincs_descriptor` constructs `mr({pk_mr(shrincs(K)), pk_mr(shrincs(K))})` with two *identical* leaf scripts. Both leaves yield the same `leaf_hash` and `psbt_key`, so the second iteration hits `existing` at L444-451, passes `check_signature`, and skips `sign_message`. Any multi-leaf tree where the scripts differ (different key set, threshold, or hybrid vs. pure-SHRINCS key type) bypasses that check.

## Impact

- **Accelerated stateful budget exhaustion:** For a P2MR policy where key `K` appears in `m` distinct `0xc2` leaves, signing an `n`-input transaction burns `m * n` stateful counters instead of `n`, shrinking the effective lifetime of small FXMSS trees by a factor of `m` and forcing premature permanent fallback to 5,777-byte stateless signatures (`src/shrincs/signer.rs` L118).
- **Co-signer / PSBT-creator burn vector:** Even when a signer intends to satisfy only one branch of a multi-leaf P2MR output, any PSBT creator or co-signer who includes all `m` committed `PSBT_P2MR_LEAF_SCRIPT_SUBTYPE` records causes the victim's single `sign_pqc` call to burn `m` stateful counters without warning.
- **Fee-estimation mismatch:** Callers following the module docs (`src/p2mr/mod.rs` L46-51) and `ShrincsSigner::next_signature_sizes(n)` (`src/shrincs/signer.rs` L206-224) budget fees for one counter advance per input. Consuming `m` counters per input can cross an FXMSS depth boundary or exhaust the tree mid-PSBT, producing larger signatures than estimated by `TxBuilder::shrincs_signature_size`.

## Suggested resolution

1. **Target-leaf selection:** Add an explicit leaf-selection parameter (for example a `leaf_hash: Option<TapLeafHash>` filter or a per-input target map) to `sign_pqc` and `ShrincsSigner::sign_psbt_input` so callers sign only the intended spend path.
2. **Fail-safe default:** When no target leaf is specified and an input contains more than one distinct matching PQC `(leaf_hash, key)` pair for the same SHRINCS public key, refuse to sign (return a dedicated `SignError` variant such as `AmbiguousLeaves`) or require explicit caller opt-in before consuming more than one stateful counter per input.
3. **Document `shrincs_signature_size` accounting:** Clarify that any multi-leaf signing opt-in consumes one counter per signed leaf rather than one per input.

## Not claimed

- No cryptographic break, WOTS+C one-time key reuse, or signature forgery: `StateStore::reserve` still issues a fresh counter for each signature, so security degrades only in stateful budget exhaustion and witness size (fallback to stateless signatures).
- No duplicate counter burn on `shrincs_descriptor` (`mr({pk_mr(shrincs(K)), pk_mr(shrincs(K))})`, `src/p2mr/mod.rs` L142-144), where both leaves have identical `leaf_hash` and `psbt_key` and the second leaf is skipped by L444-451.
- No counter burn from fabricated or uncommitted leaf scripts injected into a PSBT, because `input_leaves` (L214-217) verifies `verify_p2mr_commitment` and `MrLeaf::parse_script` before returning any leaf.
