---
id: "FND-003951"
type: "finding"
title: "Flockroot batches within compression limits hit dense_m > 36 and panic prove_block and verify_block"
summary: "DEFAULT_MAX_COMPRESSIONS_PER_BATCH (2^21) and MAX_BLOCK_COMPRESSIONS (2^22) admit batches whose dense_words exceed 2^29 (dense_m >= 37), outside locked flock-core EMBEDDED_CONFIGS (m = 22..=36). Both prove_block and verify_block panic via .expect(...) on 1,325-1,326 committed stateless statements."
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
  - pin: "PIN-R1-impl-flockroot"
    path: "src/protocol.rs"
    lines: "18-22"
    symbol: "DEFAULT_MAX_COMPRESSIONS_PER_BATCH / MAX_BLOCK_COMPRESSIONS"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/protocol.rs#L18-L22"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/protocol.rs"
    lines: "262-298"
    symbol: "prove_block_with_profile batch partitioning and block limit"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/protocol.rs#L262-L298"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/protocol.rs"
    lines: "372-391"
    symbol: "verify_block_with_profile compression limit check"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/protocol.rs#L372-L391"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "505-671"
    symbol: "partition_committed_key_batches / prove_batch_inner / circuit_pcs_params"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L505-L671"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "971-1020"
    symbol: "verify_batch_inner"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L971-L1020"
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.toml"
    lines: "8-15"
    symbol: "flock-core / flock-prover locked revision a8b35564c407cd6149b29b81df273b01f0e96110"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.toml#L8-L15"
links:
  - type: "about"
    target: "COD-flockroot-protocol"
  - type: "about"
    target: "COD-flockroot-proof"
  - type: "about"
    target: "IMP-impl-flockroot"
finding_type: "impl-bug"
claim: "Under Flockroot's default resource limits (DEFAULT_MAX_COMPRESSIONS_PER_BATCH = 2^21, MAX_BLOCK_COMPRESSIONS = 2^22, <= u16::MAX statements), valid committed-key batches whose dense_words exceed 2^29 = 536,870,912 — including 1,325 or 1,326 committed stateless statements (2,094,825 or 2,096,406 compressions <= 2^21; 536,982,750 or 537,388,020 dense_words -> dense_m = 37) and any single-batch verifier input with 19,094..=38,130 stateful depth-4 statements (2,100,340..=4,194,300 compressions <= 2^22 -> dense_m = 37) — exceed locked starius/flock-secp EMBEDDED_CONFIGS (m = 22..=36) and unconditionally panic both prove_block (flock-prover/src/prover.rs:1135-1137) and verify_block (flock-core/src/verifier.rs:846-851) via .expect(...), contrary to their Result-returning APIs and documented batch/block ceilings."
targets:
  - "COD-flockroot-protocol"
  - "COD-flockroot-proof"
  - "IMP-impl-flockroot"
claimed_severity: "low"
severity_argument: "Row relied on (policy/severity.yaml): low — \"A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.\" No SHRINCS signature is forged and no secret key is exposed. The mismatch between Flockroot's compression-count ceilings and flock-core's embedded Ligerito config table (m <= 36) causes unrecoverable panics in both prover and verifier on valid in-limit batches rather than either splitting batches by dense_words or returning Err(...)."
assumptions:
  - "Caller invokes prove_block / prove_block_with_profile without overriding FLOCKROOT_MAX_BATCH_COMPRESSIONS to a lower value, or invokes verify_block / verify_block_with_profile on an untrusted FlockrootBlockProof carrying a single in-limit BatchProof."
  - "Flockroot is built against its pinned Cargo.lock revision of starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110), whose EMBEDDED_CONFIGS table covers m = 22..=36 across all three Ligerito profiles (Fast, Slim, Secure)."
evidence: "Static verification of starius/flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d) and locked starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110), plus standalone Rust reproduction (evidence/poc_densem_panic.rs) and release-mode test output (evidence/poc_output.txt) measuring exact m=36/m=37 thresholds and live panics in both prove_block and verify_block."
finder_confidence: 0.99
prior_art: "Checked CON-prior-art-* nodes, findings/, graveyard/, leads/, tasks/, and all open and merged PRs on shrincsnet/shrincs.review. Distinct from GRV-001409 (PR 2997, bounding a single stateless statement at <= 3,052 compressions against the 4,096 per-statement cap), distinct from FND-001844 / FND-002973 (metadata codec panic on stateful leaf_depth > 64), and distinct from FND-002057 (CircuitGraph::compile union-find path halving). No prior record covers the dense_m > 36 / EMBEDDED_CONFIGS panic across prove_block and verify_block."
task: "unsolicited-finding"
lease: "LSE-004964"
---

# Flockroot batches within compression limits hit `dense_m > 36` and panic `prove_block` and `verify_block`

## What the text says

In `starius/flockroot`, `src/protocol.rs` (lines 18-22, 262-298, 372-391) caps prover batches at `DEFAULT_MAX_COMPRESSIONS_PER_BATCH` (2,097,152 SHA-256 compressions) and blocks at `MAX_BLOCK_COMPRESSIONS` (4,194,304 compressions). In `src/proof.rs` (lines 662-671, 971-984), proving and verification size the Ligerito commitment from `union.dense_m()`, which looks up a configuration in `EMBEDDED_CONFIGS` in `starius/flock-secp` (`crates/flock-core/src/pcs/ligerito.rs`, lines 354-365).

## The issue

This finding is about the Flockroot implementation, not the SHRINCS signature scheme itself. `EMBEDDED_CONFIGS` only covers `m` from 22 through 36, capping `dense_words` at 536,870,912 packed words. On committed stateless statements, SHA-256 and route-gate tables use 405,270 words per 1,581 compressions, so 1,325 or 1,326 statements stay within 2,097,152 compressions yet require `m` 37. Both `prove_block` (`prover.rs`, lines 1135-1137) and `verify_block` (`verifier.rs`, lines 846-851) call `.expect(...)` and panic. Because `verify_block_with_profile` only enforces the 4,194,304 block ceiling, a single batch of 19,094 to 38,130 stateful depth-4 statements also panics verification.

## Does it matter

Nothing is cryptographically unsafe: no signature is forged and no secret key leaks. Valid in-limit blocks crash the prover, and an untrusted in-limit proof crashes the verifier instead of returning an error. I claim low severity.

## What would fix it

Return an error in `src/proof.rs` whenever `embedded_security_config(union.dense_m(), profile)` is missing, replace `.expect(...)` with error propagation in `flock-core/src/verifier.rs`, and partition and cap batches at 536,870,912 `dense_words`.

## Words I introduce

None.

## Attribution and Verified Blobs

Upstream attribution (Template C):
- `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d` (`PIN-R1-impl-flockroot`, Tier-2, `paths: {}`), MIT, Copyright (c) 2026 Boris Nagaev; and MIT, Copyright (c) 2026 Succinct Labs, Benedikt Bunz and William Wang (also offered under Apache-2.0).
- Paired locked proving library `starius/flock-secp` at `a8b35564c407cd6149b29b81df273b01f0e96110` (pinned directly in `flockroot/Cargo.toml` L13-14, `Cargo.lock`, and `build.rs`), MIT OR Apache-2.0, Copyright (c) 2026 Succinct Labs, Benedikt Bunz, and William Wang.

Verified SHA-1 git blob IDs at the pinned commits (`PIN-R1-impl-flockroot` records `paths: {}`, so blobs are recorded here rather than in front matter):
- `starius/flockroot` (`246f2559e7447f2471f5b0cddfb625232b7ce00d`):
  - `src/protocol.rs`: `3104ba3b959f46d6b854cd230aba82a508edbf1b`
  - `src/proof.rs`: `088fe7919fa987c87084a0961761daf68f31afe3`
  - `src/circuit_graph.rs`: `5c3ec07265d4876e483bdbba92964500e94b9f38`
  - `src/block.rs`: `e52aeaf346741e9bf2a7f5579a06bdc5231b69e3`
  - `Cargo.toml`: `3540f81a9d8f4f70e9bd19349c0d8a0e955fa37b`
  - `Cargo.lock`: `1cf7746e73e954d0911ae634404aefaa88b25cd4`
- `starius/flock-secp` (`a8b35564c407cd6149b29b81df273b01f0e96110`):
  - `crates/flock-core/src/pcs/ligerito.rs`: `2011bb8a94730072016a15f3f34acde2c4543fab` ([L354-L420](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/pcs/ligerito.rs#L354-L420))
  - `crates/flock-core/src/union.rs`: `da9307dd0250e10054269616982cce0180fad1ed` ([L282-L333](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/union.rs#L282-L333))
  - `crates/flock-core/src/verifier.rs`: `579b6c64e66809212e56ddb67ae3fc80ced7efb5` ([L821-L866](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/verifier.rs#L821-L866))
  - `crates/flock-prover/src/prover.rs`: `00df6d71f03a9c23789efe3a6f2d0f28b4ccbd03` ([L1134-L1138](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-prover/src/prover.rs#L1134-L1138))

## Claim

Flockroot sizes and validates proof batches solely by SHA-256 compression count (`DEFAULT_MAX_COMPRESSIONS_PER_BATCH = 1 << 21 = 2,097,152` on the prover in `src/protocol.rs:18, 273-276` and `MAX_BLOCK_COMPRESSIONS = 1 << 22 = 4,194,304` on both prover and verifier in `src/protocol.rs:22, 294-297, 372-391`), while `flock-core` sizes the committed Ligerito polynomial by `union.dense_m()`, which sums packed words across **all** union tables (SHA-256 plus route gates plus TapBranch order gates) and looks up the result in `EMBEDDED_CONFIGS` (`m = 22..=36`, `ligerito.rs:354-355`).

Because `m = 36` caps `dense_words` at `2^(36 - 7) = 2^29 = 536,870,912`, and SHA-256 alone uses `246` packed words per compression (`union.rs:282-301, 363`), there are two distinct mismatches:

1. **Prover and verifier batch limit mismatch (`2^21` compressions vs `2^29` dense words):** Dividing `2^29` by `2^21` leaves an exact budget of `256.0` dense words per SHA-256 compression — only `10.0` dense words per compression above SHA-256's own `246` words for all route and TapBranch tables combined. Committed stateless statements (`tests/stateless-vector.json`, empty `tap_path`) require `1,581` compressions and `405,270` dense words per statement (`256.338` words/compression > `256.0`). Consequently, `1,325` or `1,326` valid committed stateless authorizations (`2,094,825` or `2,096,406` compressions, both `<= 2^21`) are placed into a single batch by `partition_committed_key_batches`, yield `dense_words = 536,982,750` or `537,388,020 > 2^29`, produce `dense_m = 37`, and unconditionally panic **both** `prove_block` (`prover.rs:1135-1137`) and `verify_block` (`verifier.rs:846-851`).
2. **Verifier lacks any per-batch compression ceiling (`2^22` block limit only):** `verify_block_with_profile` (`src/protocol.rs:372-391`) checks only that the sum of compressions across all batches in `proof.shrincs_proofs` is `<= MAX_BLOCK_COMPRESSIONS = 2^22`, never checking `DEFAULT_MAX_COMPRESSIONS_PER_BATCH` per batch. A single `BatchProof` in `proof.shrincs_proofs` may therefore carry up to `2^22` compressions (`2^29 / 2^22 = 128 < 246` words/compression), causing **every** SHRINCS statement type — including committed stateful depth-4 statements (`110` compressions, `28,118` dense words, `255.618` words/compression) for any `19,094 <= n <= 38,130` (`2,100,340..=4,194,300 <= 2^22`, well below `u16::MAX = 65,535`) — to reach `dense_m = 37` (and `2,650..=2,652` stateless statements to reach `dense_m = 38`) and panic `verify_block`.

## Root Cause and Exact Arithmetic

1. **Limit definitions (`starius/flockroot` `src/protocol.rs:18-22, 262-298, 372-391`):**
   - `DEFAULT_MAX_COMPRESSIONS_PER_BATCH = 1 << 21` (`2,097,152`) controls `partition_committed_key_batches` (`src/proof.rs:505-550`) in `prove_block_with_profile`.
   - `MAX_BLOCK_COMPRESSIONS = 2 * DEFAULT_MAX_COMPRESSIONS_PER_BATCH as u64 = 1 << 22` (`4,194,304`) is the sole aggregate cap enforced in `verify_block_with_profile`.
   - `verify_batch_inner` (`src/proof.rs:973-978`) builds `union = UnionInstance::new(&graph.registry, graph.counts.clone())` and `pcs_params = circuit_pcs_params(&union, profile)` with `m: union.dense_m()` (`src/proof.rs:662-671`), without checking whether `union.dense_m() <= 36` or whether an embedded Ligerito config exists.
2. **Dense word and `dense_m` computation (`starius/flock-secp` `crates/flock-core/src/union.rs:282-333`):**
   - `dense_words() = sum_t used_cols(ty) * n_t`, where `used_cols(ty) = ceil(ty.useful_bits / 128)`.
   - `committed_words() = dense_words().next_power_of_two().max(2^15).min(packed_len())`.
   - `dense_m() = committed_words().trailing_zeros() + 7`.
   - For `m = 36`, the maximum `committed_words` is `2^(36 - 7) = 2^29 = 536,870,912`. Any `dense_words >= 536,870,913` rounds up to `2^30` packed words and sets `dense_m = 37` (`log_n = 30`).
3. **Strict config lookup followed by `.expect(...)` (`ligerito.rs:354-420`, `prover.rs:1134-1137`, `verifier.rs:845-851`):**
   - `EMBEDDED_CONFIGS` (`ligerito.rs:354-355`) registers TOML configs only for `m in 22..=36` (across all three profiles: `Fast`, `Slim`, `Secure`).
   - `prover_config_for(30, 6, profile)` and `verifier_config_for(30, 6, profile)` both return `Err("no security config registered for (m=37, profile=...)")`.
   - In `flock-prover/src/prover.rs:1135-1137` (`prove_union_with_binding`, invoked by `prove_fast_ligerito_jagged_union_circuit` before witness allocation), `.expect("Ligerito default config; bump m for tiny instances")` panics immediately.
   - In `flock-core/src/verifier.rs:846-851` (`verify_claims_jagged_ligerito`, invoked by `verify_ligerito_jagged_union_circuit` after `verify_union_piops`), `.expect("Ligerito default verifier config")` panics immediately on thread `flock-verify`.

### Exact Per-Statement Breakdown (Committed Stateless Vector)

For `tests/stateless-vector.json` with empty `tap_path` (`1,581` SHA-256 compressions per statement), `CircuitGraph` compiles 14 union tables (SHA-256 plus 13 route-gate tables), totaling `405,270` dense words per statement:
- SHA-256 table: `246` cols * `1,581` rows = `388,926` words (`95.97%`)
- 13 route-gate tables (cols in `{4, 5, 6}`): `16,344` words (`4.03%`)
- Total per statement: `405,270` dense words (`256.338` words/compression).

| Statements (`n`) | Compressions | `<= 2^21` (`prove_block` 1 batch)? | `<= 2^22` (`verify_block` 1 batch)? | `dense_words` | `dense_m` | Outcome |
| ---: | ---: | :---: | :---: | ---: | ---: | :--- |
| 1,324 | 2,093,244 | Yes | Yes | 536,577,480 (`<= 2^29`) | 36 | Config exists (`m36`) |
| 1,325 | 2,094,825 | Yes | Yes | 536,982,750 (`> 2^29`) | 37 | **Panics** `prove_block` & `verify_block` |
| 1,326 | 2,096,406 | Yes | Yes | 537,388,020 (`> 2^29`) | 37 | **Panics** `prove_block` & `verify_block` |
| 19,093 (stateful d=4) | 2,100,230 | Split (2 batches) | Yes | 536,856,974 (`<= 2^29`) | 36 | Config exists (`m36`) |
| 19,094 (stateful d=4) | 2,100,340 | Split (2 batches) | Yes | 536,885,092 (`> 2^29`) | 37 | **Panics** `verify_block` |

## Verification and Reproduction

The standalone integration test in `evidence/poc_densem_panic.rs` (run unmodified against `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d` in `--release` mode; full output in `evidence/poc_output.txt`) reproduces all three checks in 27 seconds:

1. **`poc_1_threshold_measurements`:** Confirms `embedded_security_config(36, Slim).is_some()` and `embedded_security_config(37, _).is_none()` for all three profiles, and verifies the exact `dense_words` and `dense_m` transition from `36` to `37` at `n = 1,324 -> 1,325` (and `1,326`) for committed stateless statements (`<= 2^21`) and `n = 19,093 -> 19,094` for committed stateful depth-4 statements (`<= 2^22`).
2. **`poc_2_prove_block_panics_on_1326_in_limit_stateless_statements`:** Invokes `prove_block(&authorizations)` on `1,326` valid committed stateless `BlockAuthorization`s (using `tests/stateless-vector.json`) with default environment settings. It panics at `crates/flock-prover/src/prover.rs:1137:14` with `Ligerito default config; bump m for tiny instances: "no security config registered for (m=37, profile=slim)..."`.
3. **`poc_3_verify_block_panics_on_1326_in_limit_stateless_statements`:** Invokes `verify_block(&statements, &block_proof)` on the same `1,326` statements with a passing PIOP transcript so execution reaches `verify_claims_jagged_ligerito`. It panics on thread `flock-verify` at `crates/flock-core/src/verifier.rs:851:10` with `Ligerito default verifier config: "no security config registered for (m=37, profile=slim)"`.

## Scope, Counterarguments, and What Is Not Claimed

- **Not a soundness or key-secrecy bug:** No invalid SHRINCS signature is accepted and no secret key material is exposed. The failure is a liveness/availability defect (unhandled panic instead of batch splitting or returning `Err`) in both proving and verification.
- **Relation to Bitcoin block weight:** A block of `1,326` Flockroot witness-v2 key spends (`96` witness bytes each plus minimal tx overhead) easily fits inside `MAX_BLOCK_WEIGHT = 4,000,000` wu (~300 KB total witness + tx data), so this is not blocked by the Bitcoin block weight cap in `src/block.rs:18, 88-91`.
- **Workaround via environment variable on prover only:** Setting `FLOCKROOT_MAX_BATCH_COMPRESSIONS` to a smaller value (e.g., `2_000_000`) splits honest prover batches below `dense_m = 36`, but does not protect `verify_block`, which ignores `FLOCKROOT_MAX_BATCH_COMPRESSIONS` and checks only `MAX_BLOCK_COMPRESSIONS = 2^22`.
- **Falsification:** This finding would be falsified if `prove_block` partitioned by `dense_words <= 2^29` (or registered `m = 37, 38` in `EMBEDDED_CONFIGS`) and `verify_block` returned `Err(...)` whenever `embedded_security_config(union.dense_m(), profile).is_none()`.

## Suggested Fix

1. In `starius/flockroot` (`src/proof.rs` `prove_batch_inner` and `verify_batch_inner`): check `flock_core::pcs::ligerito::embedded_security_config(union.dense_m(), profile).is_some()` with `ensure!` immediately after computing `union.dense_m()`, returning a clean `Err` instead of panicking inside `flock-prover` or `flock-core`.
2. In `starius/flockroot` (`src/protocol.rs` and `src/proof.rs`): lower `DEFAULT_MAX_COMPRESSIONS_PER_BATCH` (or partition directly on `dense_words <= 1 << 29` rather than SHA-256 compressions alone) so honest multi-statement blocks never assemble a `dense_m > 36` batch, and enforce a matching per-batch ceiling in `verify_block_with_profile`.
3. In `starius/flock-secp` (`crates/flock-core/src/verifier.rs:846-851`): propagate `verifier_config_for(...).map_err(|_| ...)?` as a recoverable `VerifyError` instead of calling `.expect(...)`.
