---
id: "FND-031434"
type: "finding"
title: "Ligerito recursive_verifier and recursive_prover silently skip grinding_bits PoW and ignore config.queries"
summary: "In locked starius/flock-secp, recursive_verifier and recursive_prover_inner guard ood_samples and fold_grinding_bits but omit grinding_bits and ignore config.queries, silently bypassing PoW checks and downgrading custom query counts to hardcoded 100-bit udr_queries."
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
lease: "LSE-037350"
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
links:
  - type: "about"
    target: "COD-flockroot-proof"
  - type: "about"
    target: "IMP-impl-flockroot"
finding_type: "impl-bug"
claim: "In starius/flockroot's locked proving crate starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110), public APIs flock_core::pcs::ligerito::{recursive_prover, recursive_prover_with_l0, recursive_verifier} (crates/flock-core/src/pcs/ligerito.rs:3178, 3253, 4957-5165, 5214-5495) accept ProverConfig and VerifierConfig carrying queries and grinding_bits, and explicitly reject non-zero ood_samples or fold_grinding_bits (lines 4976-4980, 5229-5233), yet omit any guard on config.grinding_bits and never read config.queries. Consequently, (1) query-phase PoW grinding configured via config.grinding_bits is silently skipped (recursive_prover_inner emits grinding_nonces: Vec::new() at line 5106; recursive_verifier never calls verify_pow and returns true on zero-PoW proofs), (2) all six query-sampling sites (lines 5013, 5087, 5143, 5252, 5363, 5436) hardcode udr_queries(log_inv_rate) (fixed at UDR_TARGET_BITS = 100.0, lines 175-189), silently downgrading callers who raise config.queries above 100-bit UDR, and (3) recursive_verifier omits bounds checks for log_n < initial_k (line 5249 underflow panic) and log_inv_rate == 0 (udr_queries assert panic at line 186)."
targets:
  - "COD-flockroot-proof"
  - "IMP-impl-flockroot"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.'). starius/flockroot's verify_block and verify_batch call recursive_verifier_with_basis_succinct (which honors config.queries and calls verify_pow on config.grinding_bits) rather than public recursive_verifier, so flockroot's own verification path is not affected today. However, flock_core::pcs::ligerito::{recursive_prover, recursive_prover_with_l0, recursive_verifier} are public APIs that explicitly guard unsupported VerifierConfig fields while silently dropping grinding_bits PoW and silently downgrading custom config.queries to hardcoded 100-bit udr_queries, plus panicking on log_n < initial_k or log_inv_rate == 0."
assumptions:
  - "A caller invokes public flock_core::pcs::ligerito::{recursive_prover, recursive_prover_with_l0, recursive_verifier} with a ProverConfig / VerifierConfig specifying non-zero grinding_bits (with ood_samples and fold_grinding_bits zero) or custom per-level queries above the 100-bit UDR default."
  - "Static source audit of starius/flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d) and locked starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110); no upstream code executed (protocol F2)."
evidence: "Static inspection of crates/flock-core/src/pcs/ligerito.rs (blob 2011bb8a94730072016a15f3f34acde2c4543fab, lines 113-160, 175-190, 3178-3270, 4957-5165, 5214-5495) contrasted against recursive_verifier_with_basis_succinct (lines 4043-4460)."
finder_confidence: 0.99
prior_art: "Checked CON-prior-art-* nodes, all merged findings (including FND-002860, FND-003953, FND-030713), all graveyard records, and all open PRs via preflight_035.py (0 matches, max_score 0.0) and ripgrep over findings/. No prior finding covers recursive_verifier / recursive_prover_inner ignoring config.grinding_bits and config.queries."
follow_ups: []
---

# Ligerito `recursive_verifier` and `recursive_prover` silently skip `grinding_bits` PoW and ignore `config.queries`

## What the text says

In locked `starius/flock-secp`, `ProverConfig` and `VerifierConfig` (`crates/flock-core/src/pcs/ligerito.rs:105-160`) expose per-level `queries`, `grinding_bits`, `fold_grinding_bits`, and `ood_samples`. Public `recursive_prover_inner` (`ligerito.rs:4976-4980`) and `recursive_verifier` (`ligerito.rs:5229-5233`) explicitly guard unsupported security features by rejecting configs with non-zero `ood_samples` or `fold_grinding_bits`.

## The issue

This defect is in `starius/flockroot`'s locked `flock-core` crate, not the SHRINCS specification. The guard in both `recursive_prover_inner` and `recursive_verifier` omits `config.grinding_bits` and never checks or uses `config.queries`. `recursive_prover_inner` emits `grinding_nonces: Vec::new()` (`ligerito.rs:5106`) with no PoW grinding, and `recursive_verifier` never calls `verify_pow`, accepting zero-PoW proofs even when `config.grinding_bits` is non-zero. Meanwhile, all six query-count sites (`ligerito.rs:5013, 5087, 5143, 5252, 5363, 5436`) ignore `config.queries` and hardcode `udr_queries(log_inv_rate)` (fixed at 100 bits, `ligerito.rs:175-189`). Additionally, `recursive_verifier` omits `log_n < initial_k` and `log_inv_rate == 0` checks, panicking on subtraction underflow (`line 5249`) or `udr_queries` assertion (`line 186`).

## Does it matter

Low severity. `flockroot` calls `recursive_verifier_with_basis_succinct` (which enforces `grinding_bits` and `queries`), so `flockroot`'s block verification is unaffected. Any caller of public `recursive_verifier` relying on `grinding_bits` or custom `queries` suffers a silent security downgrade to 100-bit UDR with zero PoW.

## What would fix it

Reject non-zero `config.grinding_bits` (or verify `verify_pow`), read `config.queries[level]` with length validation instead of `udr_queries(...)`, and check `log_n >= initial_k` and `log_inv_rate > 0` before computing `log_msg_cols_0`.

## Words I introduce

None.

## Attribution and Verified Blobs

Upstream attribution (Template C):
- `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d` (`PIN-R1-impl-flockroot`, Tier-2, `paths: {}`), MIT, Copyright (c) 2026 Boris Nagaev; and MIT, Copyright (c) 2026 Succinct Labs, Benedikt Bunz and William Wang (also offered under Apache-2.0).
- Paired locked proving library `starius/flock-secp` at `a8b35564c407cd6149b29b81df273b01f0e96110` (pinned directly in `flockroot/Cargo.toml` L8-15 and `Cargo.lock` L445-466), MIT OR Apache-2.0, Copyright (c) 2026 Succinct Labs, Benedikt Bunz, and William Wang.

Verified SHA-1 git blob IDs at the pinned commits:
- `starius/flockroot` (`246f2559e7447f2471f5b0cddfb625232b7ce00d`):
  - `Cargo.toml`: `3540f81a9d8f4f70e9bd19349c0d8a0e955fa37b`
  - `Cargo.lock`: `1cf7746e73e954d0911ae634404aefaa88b25cd4`
- `starius/flock-secp` (`a8b35564c407cd6149b29b81df273b01f0e96110`):
  - `crates/flock-core/src/pcs/ligerito.rs`: `2011bb8a94730072016a15f3f34acde2c4543fab` ([L113-L190, L4957-L5165, L5214-L5495](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/pcs/ligerito.rs#L5214-L5260))

## Detailed Technical Analysis

### 1. Incomplete Config Guard Silently Bypasses `config.grinding_bits`

`ProverConfig` (`ligerito.rs:105-139`) and `VerifierConfig` (`ligerito.rs:141-165`) document four per-level security vectors of length `recursive_steps + 1`: `queries`, `grinding_bits` (query-phase PoW), `fold_grinding_bits` (fold-challenge PoW), and `ood_samples`.

While the newer basis paths (`recursive_verifier_with_basis_succinct` at lines 4043, 4103, 4200, 4240, 4449 and `recursive_verifier_with_basis` at lines 4594, 4648, 4726, 4766, 4886) enforce `config.queries` and call `challenger.verify_pow(...)` for both `grinding_bits` and `fold_grinding_bits`, the public legacy entry points (`pub fn recursive_prover` at L3178, `pub fn recursive_prover_with_l0` at L3253, and `pub fn recursive_verifier` at L5214) explicitly guard only two of the four security fields:

```rust
// crates/flock-core/src/pcs/ligerito.rs:5228-5233
// The legacy (non-basis) path predates OOD binding and fold grinding.
if config.ood_samples.iter().any(|&s| s != 0)
    || config.fold_grinding_bits.iter().any(|&b| b != 0)
{
    return false;
}
```

`recursive_prover_inner` (`ligerito.rs:4976-4980`) mirrors the exact same incomplete assertion (`config.ood_samples.iter().all(|&s| s == 0) && config.fold_grinding_bits.iter().all(|&b| b == 0)`), and then explicitly omits all query-phase grinding at line 5106:

```rust
grinding_nonces: Vec::new(), // legacy recursive_prover_inner: no grinding plumbed
```

In `recursive_verifier` (`ligerito.rs:5214-5495`), `config.grinding_bits` and `proof.grinding_nonces` are never referenced anywhere in the function body, and `verify_pow` is never called. A caller configuring e.g. `grinding_bits: vec![20; r + 1]` (with `ood_samples` and `fold_grinding_bits` zero) gets zero PoW grinding on proving and `true` on verification without any rejection.

### 2. Hardcoded 100-Bit `udr_queries` Silently Overrides `config.queries`

All six query-count sites in the legacy prover and verifier completely ignore `config.queries`:
- Prover (`recursive_prover_inner`): lines 5013 (`udr_queries(log_inv_rate_0)`), 5087 (`udr_queries(config.log_inv_rates[i + 1])`), and 5143 (`udr_queries(config.log_inv_rates[i + 1])`).
- Verifier (`recursive_verifier`): lines 5252 (`udr_queries(log_inv_rate_0)`), 5363 (`udr_queries(prev_log_inv_rate)`), and 5436 (`udr_queries(prev_log_inv_rate)`).

`udr_queries` (`ligerito.rs:175-189`) is hardcoded to `const UDR_TARGET_BITS: f64 = 100.0`:

```rust
const UDR_TARGET_BITS: f64 = 100.0;
pub fn udr_queries(log_inv_rate: usize) -> usize {
    assert!(log_inv_rate > 0, "log_inv_rate=0 (rate 1) has no soundness");
    let per_q = udr_per_query_bits_asymptotic(log_inv_rate);
    (UDR_TARGET_BITS / per_q).ceil() as usize
}
```

Accordingly, if a caller raises `config.queries` to target 128-bit or 148-bit query soundness (or matches a custom `LigeritoSecurityConfig` with non-default query counts), both `recursive_prover` and `recursive_verifier` silently ignore `config.queries`, sample only 100-bit UDR queries, and return `true`.

### 3. Missing Parameter Bounds Checks in `recursive_verifier`

`recursive_verifier` validates `r < 1 || config.recursive_ks.len() != r || config.log_inv_rates.len() != r + 1` (line 5225), but omits:
- `log_n < initial_k`: `let log_msg_cols_0 = log_n - initial_k;` (line 5249) and `let n1 = log_n - initial_k;` (line 5269) underflow and panic (debug) or wrap to a massive shift at `1usize << (log_msg_cols_0 + log_inv_rate_0)` (line 5250).
- `log_inv_rate == 0`: `udr_queries(0)` panics via `assert!(log_inv_rate > 0)` (line 186) instead of returning `false`.

### 4. Counterarguments and Falsification

- **Why `flockroot` is not broken today:** `starius/flockroot`'s `verify_block` / `verify_batch` invokes `verify_ligerito_jagged_union_circuit` -> `recursive_verifier_with_basis_succinct`, which reads `config.queries` and verifies `config.grinding_bits` via `challenger.verify_pow`. This finding is strictly scoped to the public `recursive_prover`, `recursive_prover_with_l0`, and `recursive_verifier` APIs in locked `flock-core`.
- **Falsification:** This finding would be falsified if `recursive_prover_inner` and `recursive_verifier` rejected non-zero `config.grinding_bits` (or enforced `grind_pow`/`verify_pow`), validated `config.queries.len() == r + 1` and used `config.queries[level]` instead of `udr_queries(...)`, and returned `false` on `log_n < initial_k` or `log_inv_rate == 0`.
