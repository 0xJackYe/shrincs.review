---
id: "FND-031291"
type: "finding"
title: "Jagged and merged Ligerito provers and verifiers ignore PcsParams.merkle_hash, breaking Blake3 completeness"
summary: "In locked starius/flock-secp, all four jagged/merged prover entry points and both jagged/merged verifier paths bypass PcsParams::ligerito_{prover,verifier}_config() and hardcode embedded SHA-256 configs, causing unconditional completeness failure under HashKind::Blake3."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-037076"
pins:
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.toml"
    lines: "8-15"
    symbol: "flock-core and flock-prover locked revision a8b35564c407cd6149b29b81df273b01f0e96110"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.toml#L8-L15"
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.lock"
    lines: "445-466"
    symbol: "flock-core and flock-prover git+https://github.com/starius/flock-secp#a8b35564c407cd6149b29b81df273b01f0e96110"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.lock#L445-L466"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "635-671"
    symbol: "prove_batch_inner, circuit_pcs_params -> prove_fast_ligerito_jagged_union_circuit"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L635-L671"
links:
  - type: "about"
    target: "COD-flockroot-proof"
  - type: "about"
    target: "IMP-impl-flockroot"
finding_type: "impl-bug"
claim: "In starius/flockroot's locked proving crate starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110), all four jagged and merged prover paths (crates/flock-prover/src/prover.rs:348, 887, 1136, 1867) and both jagged and merged verifier paths (crates/flock-core/src/verifier.rs:473, 846) bypass PcsParams::ligerito_{prover,verifier}_config() and call pcs::ligerito::{prover,verifier}_config_for() directly, dropping PcsParams.merkle_hash. Because all 45 embedded security TOMLs specify hash = \"sha256\" while pcs::commit builds the L0 Merkle tree with params.merkle_hash (commit.rs:455), any caller configuring HashKind::Blake3 gets a hybrid BLAKE3-L0 / SHA-256-recursive proof that unconditionally fails verification with VerifyError::PcsJagged(VerifyErrorJagged::Ligerito). Additionally, verifier.rs:419-427 and 590-598 omit merkle_hash and profile when validating attacker-controlled commitment.params against pcs_params."
targets:
  - "COD-flockroot-proof"
  - "IMP-impl-flockroot"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.'). starius/flockroot currently sets merkle_hash: Default::default() (HashKind::Sha256) in src/proof.rs:669, so default flockroot runs are unaffected today. However, the bug unconditionally breaks proof completeness for every jagged and merged flock-core/flock-prover pipeline (including flockroot's own prove_fast_ligerito_jagged_union_circuit / verify_ligerito_jagged_union_circuit entry points) the moment HashKind::Blake3 is selected, and verifier.rs omits merkle_hash and profile from its commitment.params equality check."
assumptions:
  - "A caller configures PcsParams { merkle_hash: HashKind::Blake3, .. } and invokes any jagged or merged prove/verify entry point in flock-prover / flock-core (or flockroot switches circuit_pcs_params from Default::default() to HashKind::Blake3)."
  - "Static source audit of starius/flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d) and locked starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110); no upstream code executed (protocol F2)."
evidence: "Static inspection of crates/flock-core/src/pcs/commit.rs (lines 57-65, 118-147, 452-468), crates/flock-core/src/pcs/ligerito.rs (lines 354-431, 4119-4129), all 45 embedded TOMLs under crates/flock-core/configs/ligerito/*.toml (every file specifies hash = \"sha256\"), crates/flock-prover/src/prover.rs (lines 348, 887, 1136, 1867 vs migrated lines 114, 216, 1722), and crates/flock-core/src/verifier.rs (lines 419-427, 473-478, 590-598, 846-851 vs migrated line 904)."
finder_confidence: 0.99
prior_art: "Checked CON-prior-art-* nodes, all merged and open PIN-R1-impl-flockroot findings, all graveyard records, and all open PRs on shrincsnet/shrincs.review via preflight_035.py (0 matches, max_score 0.0). Zero prior findings or graveyard entries touch PcsParams::merkle_hash, ligerito_prover_config, ligerito_verifier_config, or jagged/merged hash-config propagation."
follow_ups: []
---

# Jagged and merged Ligerito provers and verifiers ignore `PcsParams.merkle_hash`, breaking Blake3 completeness

## What the text says

In locked `starius/flock-secp`, `PcsParams` (`crates/flock-core/src/pcs/commit.rs`, lines 57-65) exposes `pub merkle_hash: HashKind` (`Sha256` or `Blake3`). `PcsParams::ligerito_prover_config` and `ligerito_verifier_config` (`commit.rs`, lines 118-147) explicitly instruct callers to prefer them over calling `ligerito::{prover,verifier}_config_for` directly so `self.merkle_hash` overrides the embedded TOML hash and L0 matches all recursive levels.

## The issue

This defect is in `starius/flockroot`'s locked `flock-secp` crates, not the SHRINCS specification. While non-jagged paths migrated to `pcs_params.ligerito_{prover,verifier}_config()`, all four jagged/merged prover sites (`prover.rs`, lines 348, 887, 1136, 1867) and both jagged/merged verifier sites (`verifier.rs`, lines 473, 846) still call `prover_config_for` / `verifier_config_for` directly. Every embedded config TOML (`configs/ligerito/*.toml`, 45 files) specifies `hash = "sha256"`. Because `pcs::commit` (`commit.rs`, line 455) builds L0 with `params.merkle_hash`, setting `HashKind::Blake3` produces a BLAKE3 L0 root opened under SHA-256 recursive trees and verified under SHA-256 (`ligerito.rs`, line 4126), causing 100% completeness failure. Furthermore, `verifier.rs` (lines 419-427, 590-598) checks `commitment.params` equality on four fields but omits `merkle_hash` and `profile`.

## Does it matter

Low severity. `flockroot` currently passes `merkle_hash: Default::default()` (`Sha256`) at `src/proof.rs:669`, so default `flockroot` proofs pass. However, every jagged and merged pipeline breaks completeness under `HashKind::Blake3`, and attacker-controlled `commitment.params.merkle_hash` and `profile` are unchecked in `verifier.rs`.

## What would fix it

Replace all six direct `prover_config_for` / `verifier_config_for` calls in `prover.rs` and `verifier.rs` with `pcs_params.ligerito_prover_config()` / `pcs_params.ligerito_verifier_config()`, and add `merkle_hash` and `profile` comparisons to the `commitment.params` checks in `verifier.rs`.

## Words I introduce

None.

## Attribution and Verified Blobs

Upstream attribution (Template C):
- `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d` (`PIN-R1-impl-flockroot`, Tier-2, `paths: {}`), MIT, Copyright (c) 2026 Boris Nagaev; and MIT, Copyright (c) 2026 Succinct Labs, Benedikt Bunz and William Wang (also offered under Apache-2.0).
- Paired locked proving library `starius/flock-secp` at `a8b35564c407cd6149b29b81df273b01f0e96110` (pinned directly in `flockroot/Cargo.toml` L8-15, `Cargo.lock` L445-466, and `build.rs` `FLOCKROOT_FLOCK_BASE`), MIT OR Apache-2.0, Copyright (c) 2026 Succinct Labs, Benedikt Bunz, and William Wang.

Verified SHA-1 git blob IDs at the pinned commits (`PIN-R1-impl-flockroot` records `paths: {}`, so blobs are recorded here rather than in front matter):
- `starius/flockroot` (`246f2559e7447f2471f5b0cddfb625232b7ce00d`):
  - `Cargo.toml`: `3540f81a9d8f4f70e9bd19349c0d8a0e955fa37b`
  - `Cargo.lock`: `1cf7746e73e954d0911ae634404aefaa88b25cd4`
  - `build.rs`: `a46222f7e897aad2ba6541ff6662bb9fb85e4e38`
  - `src/proof.rs`: `088fe7919fa987c87084a0961761daf68f31afe3`
- `starius/flock-secp` (`a8b35564c407cd6149b29b81df273b01f0e96110`):
  - `crates/flock-core/src/pcs/commit.rs`: `2ecc8619c62a1cbee199037d19831e486f5b6560` ([L57-L65, L118-L147, L452-L468](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/pcs/commit.rs#L118-L147))
  - `crates/flock-core/src/pcs/ligerito.rs`: `2011bb8a94730072016a15f3f34acde2c4543fab` ([L379-L431, L4119-L4129](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/pcs/ligerito.rs#L379-L431))
  - `crates/flock-core/src/verifier.rs`: `579b6c64e66809212e56ddb67ae3fc80ced7efb5` ([L419-L427, L473-L478, L590-L598, L846-L851](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/verifier.rs#L473-L478))
  - `crates/flock-prover/src/prover.rs`: `00df6d71f03a9c23789efe3a6f2d0f28b4ccbd03` ([L348, L887, L1136, L1867](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-prover/src/prover.rs#L1134-L1138))

## Detailed Technical Analysis

### 1. Documented Hash-Stamping Contract in `PcsParams`

`crates/flock-core/src/pcs/commit.rs` defines `PcsParams::merkle_hash: HashKind` (line 64) and uses it directly when committing the L0 Merkle tree in `pcs::commit` (line 455):

```rust
let merkle_tree = merkle::merkle_tree(codeword_bytes, params.n_leaves(), params.merkle_hash);
```

To keep Ligerito's L0 verification and recursive Merkle levels consistent with `params.merkle_hash`, `PcsParams` defines `ligerito_prover_config()` and `ligerito_verifier_config()` (`commit.rs:118-147`):

```rust
pub fn ligerito_prover_config(&self) -> Result<crate::pcs::ligerito::ProverConfig, String> {
    let mut cfg = crate::pcs::ligerito::prover_config_for(
        self.log_msg_len(),
        self.log_batch_size,
        self.profile,
    )?;
    cfg.merkle_hash = self.merkle_hash;
    Ok(cfg)
}
```

Its doc comment explicitly warns: *"Prefer this over calling `ligerito::prover_config_for` directly: the embedded security config carries its own `hash` field, but the Merkle hash the opening must use is the one the commitment was built under. This stamps `self.merkle_hash` over it, so the L0 tree and every recursive level cannot end up on different hashes."*

### 2. All Six Unmigrated Jagged / Merged Call Sites

While the non-jagged pipelines (`prover.rs:114, 216, 1722`; `verifier.rs:904`; `r1cs_hashes/chain_common.rs:283, 387`; `r1cs_hashes/merkle_path_common.rs:330, 521`) were migrated to `pcs_params.ligerito_{prover,verifier}_config()`, **every jagged and merged pipeline** was missed:

1. **`flock-prover/src/prover.rs:348`** (`prove_fast_ligerito_jagged_from_witness`) — calls `pcs::ligerito::prover_config_for(log_n, pcs_params.log_batch_size, pcs_params.profile)`.
2. **`flock-prover/src/prover.rs:887`** (`prove_fast_ligerito_jagged_union_merged`) — calls `pcs::ligerito::prover_config_for(...)`.
3. **`flock-prover/src/prover.rs:1136`** (`prove_union_with_binding`, backing `prove_fast_ligerito_jagged_union`, `prove_fast_ligerito_jagged_union_mixed_class`, and **`prove_fast_ligerito_jagged_union_circuit`**, which is `flockroot`'s prover entry point at `src/proof.rs:638`) — calls `pcs::ligerito::prover_config_for(...)`.
4. **`flock-prover/src/prover.rs:1867`** (`prove_fast_ligerito_jagged_union_timed`) — calls `pcs::ligerito::prover_config_for(...)`.
5. **`flock-core/src/verifier.rs:473`** (`verify_ligerito_jagged_union_merged`) — calls `crate::pcs::ligerito::verifier_config_for(log_n, pcs_params.log_batch_size, pcs_params.profile)`.
6. **`flock-core/src/verifier.rs:846`** (`verify_claims_jagged_ligerito`, backing `verify_ligerito_jagged`, `verify_ligerito_jagged_union`, `verify_ligerito_jagged_union_timed`, `verify_ligerito_jagged_union_mixed_class`, and **`verify_ligerito_jagged_union_circuit`**, `flockroot`'s verifier entry point at `src/proof.rs:1010`) — calls `crate::pcs::ligerito::verifier_config_for(...)`.

### 3. Deterministic Completeness Failure Under `HashKind::Blake3`

All 45 embedded security TOML files (`crates/flock-core/configs/ligerito/m{22..36}_{fast,slim,secure}.toml`, indexed by `EMBEDDED_CONFIGS` at `ligerito.rs:354-355`) contain `hash = "sha256"` (zero files declare `"blake3"`). When a caller constructs `PcsParams { merkle_hash: HashKind::Blake3, .. }` and proves/verifies through any of the six paths above:

1. `pcs::commit` builds the L0 Merkle tree and `commitment.root` using **BLAKE3** (`commit.rs:455`).
2. `prover_config_for` returns a `ProverConfig` with `merkle_hash == HashKind::Sha256`, so the prover opens L0 leaf proofs from the BLAKE3 tree while building all recursive L1..Lr Merkle trees with **SHA-256**.
3. `verifier_config_for` returns a `VerifierConfig` with `merkle_hash == HashKind::Sha256`, so `recursive_verifier_with_basis_succinct` (`ligerito.rs:4119-4129`) invokes `verify_level_opens(&proof.initial_root, ..., config.merkle_hash)` with **SHA-256** against a **BLAKE3** `initial_root`, unconditionally returning `false` (`Err(VerifyError::PcsJagged(VerifyErrorJagged::Ligerito))`).

### 4. Secondary Gap: Incomplete `commitment.params` Validation in `verifier.rs`

In `verify_ligerito_jagged_union_merged` (`verifier.rs:419-427`) and `verify_union_piops` (`verifier.rs:590-598`), the verifier explicitly comments that `commitment.params` is attacker-controlled because the Fiat-Shamir transcript binds only `commitment.root`, and rejects mismatches on `m`, `log_batch_size`, `log_inv_rate`, and `num_ntts()`. However, both guards omit `commitment.params.merkle_hash != pcs_params.merkle_hash` and `commitment.params.profile != pcs_params.profile`, allowing a crafted proof carrying mismatched `commitment.params.merkle_hash` or `profile` to pass the params-equality gate silently (unlike `PcsParams`'s doc comment at `commit.rs:60-62` stating `merkle_hash` is carried in `Commitment` so the verifier can verify the same hash was committed under).

### 5. Counterarguments and Falsification

- **Why `flockroot`'s default path passes today:** `flockroot/src/proof.rs:669` initializes `PcsParams.merkle_hash` via `Default::default()` (`HashKind::Sha256`), which coincidentally matches the `"sha256"` field hardcoded in all 45 embedded TOMLs. The defect triggers deterministically for any caller using `HashKind::Blake3` (which `flock-core` explicitly advertises and tests in `commit.rs:580-591` and `ligerito.rs:5698-5714`) or if `flockroot` switches `circuit_pcs_params` to `HashKind::Blake3`.
- **Falsification:** This finding would be falsified if all six call sites in `prover.rs` and `verifier.rs` called `pcs_params.ligerito_{prover,verifier}_config()` (or stamped `cfg.merkle_hash = pcs_params.merkle_hash`) and `verifier.rs:419-427, 590-598` compared `commitment.params.merkle_hash` and `commitment.params.profile` against `pcs_params`.
