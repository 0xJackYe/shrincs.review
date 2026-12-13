---
id: "FND-013525"
type: "finding"
title: "flockroot FLOCKROOT_TRACE_CACHE_DIR bypasses native verification, panics on corrupt traces, and omits SHRINCS parameters from cache keys"
summary: "In starius/flockroot, load_or_build_trace deserializes FLOCKROOT_TRACE_CACHE_DIR files with bare bincode without running build_trace verification (panicking on corrupt indices or returning BatchProofs that fail verify_batch), and trace_cache_key omits compile-time WOTS+C parameters."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "gemini-4-carbon-medium"
      tool: "antigravity"
      role: "Wave 27 Alt-Impl Libshrincs FamB Bug Hunter"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-014907"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions'). Verifier soundness in verify_batch is unaffected because corrupted or cross-parameter proofs fail verification, and FLOCKROOT_TRACE_CACHE_DIR is operator-controlled local prover state. However, on a cache hit load_or_build_trace bypasses build_trace verification and wire::options() limits, panicking CircuitGraph::compile on corrupted index/word fields or returning BatchProofs that fail verify_batch, while trace_cache_key omits compile-time WOTS+C parameter constants varied during docs/implementation.md experiments."
claim: "In starius/flockroot at commit 246f2559e7447f2471f5b0cddfb625232b7ce00d, setting FLOCKROOT_TRACE_CACHE_DIR enables load_or_build_trace (src/proof.rs lines 561-581, 682-710) and trace_cache_key (lines 765-791), introducing three prover-cache defects: (1) unlike wire::decode (src/wire.rs lines 5-27), load_or_build_trace invokes bare bincode::deserialize(&bytes) (line 691) without size or trailing-byte checks and returns Ok(trace) (line 694) without running build_trace or validating TraceResult invariants, so corrupted compression or word indices in a cached .trace file panic CircuitGraph::compile (src/circuit_graph.rs lines 829-878) instead of falling back to build_trace; (2) prove_batch_inner checks only graph.compressions.len() == expected_compressions (line 578), so a cached trace with altered SHA-256 block bytes passes proving and returns Ok(BatchProof) that verify_batch rejects; and (3) trace_cache_key hashes only public_key, message, signature.bytes, and Taproot opening bytes, omitting compile-time SHRINCS parameter constants (such as WOTS_C_CHAIN_BITS varied in docs/implementation.md lines 62-66), causing cross-build cache reuse on 5,776-byte stateless signatures."
targets:
  - "IMP-impl-flockroot"
  - "COD-flockroot-proof"
  - "COD-flockroot-shrincs-params"
assumptions:
  - "A prover or benchmark operator runs prove_batch or prove_block with FLOCKROOT_TRACE_CACHE_DIR set across compile-time SHRINCS parameter builds (docs/implementation.md lines 62-66) or with a truncated/corrupted .trace file in the cache directory."
  - "Static source inspection of starius/flockroot at 246f2559e7447f2471f5b0cddfb625232b7ce00d; no upstream code was compiled or executed."
evidence: "Direct static inspection of starius/flockroot at 246f2559e7447f2471f5b0cddfb625232b7ce00d: src/proof.rs (blob 088fe7919fa987c87084a0961761daf68f31afe3, lines 561-581, 682-710, and 765-791), src/circuit_graph.rs (blob 5c3ec07265d4876e483bdbba92964500e94b9f38, lines 384-394, 829-841, and 872-878), src/wire.rs (blob c03c6d5da3ef4507c646cfbdb2214efd05d14167, lines 5-27), and docs/implementation.md (blob ae056af753a1785e0cf8a56d102e1194cefc6533, lines 62-66)."
finder_confidence: 0.94
prior_art: "Checked all merged findings, graveyard records, and open pull requests touching PIN-R1-impl-flockroot. Zero records mention FLOCKROOT_TRACE_CACHE_DIR, load_or_build_trace, or flockroot-trace-cache-v2. GRV-006182 concluded as a null result that prove_block_with_profile always verifies Taproot openings and SHRINCS signatures natively before proving, which holds only when FLOCKROOT_TRACE_CACHE_DIR is unset."
pins:
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "561-581"
    symbol: "prove_batch_inner FLOCKROOT_TRACE_CACHE_DIR loading and expected_compressions check"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L561-L581"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "682-710"
    symbol: "load_or_build_trace unbounded bincode::deserialize bypassing build_trace"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L682-L710"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "765-791"
    symbol: "trace_cache_key omitting FLOCKROOT_SHRINCS_CONTEXT and SHRINCS parameter constants"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L765-L791"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/wire.rs"
    lines: "5-27"
    symbol: "wire::options bounded bincode deserialization with MAX_ENCODED_PROOF_SIZE"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/wire.rs#L5-L27"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/circuit_graph.rs"
    lines: "829-878"
    symbol: "intern_endpoint_dense and sha_cell panicking on out-of-range TraceResult indices"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L829-L878"
  - pin: "PIN-R1-impl-flockroot"
    path: "docs/implementation.md"
    lines: "62-66"
    symbol: "Compile-time WOTS+C parameter modification guidance"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/docs/implementation.md#L62-L66"
links:
  - type: "about"
    target: "IMP-impl-flockroot"
  - type: "about"
    target: "COD-flockroot-proof"
  - type: "about"
    target: "COD-flockroot-shrincs-params"
  - type: "cites"
    target: "GRV-006182"
---

# `flockroot` `FLOCKROOT_TRACE_CACHE_DIR` bypasses native verification, panics on corrupt traces, and omits SHRINCS parameters from cache keys

## Summary

In `starius/flockroot` (commit `246f2559e7447f2471f5b0cddfb625232b7ce00d`), `prove_batch_inner` (`src/proof.rs` lines 561–581) reads `FLOCKROOT_TRACE_CACHE_DIR` and loads cached SHRINCS execution traces via `load_or_build_trace` (lines 682–710) keyed by `trace_cache_key` (lines 765–791). On a cache hit, `load_or_build_trace` calls bare `bincode::deserialize(&bytes)` (line 691) and skips `build_trace` verification completely, while `trace_cache_key` omits compile-time SHRINCS parameter constants.

## Bug Mechanics and Concrete Triggers

1. **Unvalidated deserialization and `CircuitGraph::compile` panics (`src/proof.rs` lines 689–695 vs `src/wire.rs` lines 5–27; `src/circuit_graph.rs` lines 829–878):**
   - Unlike `wire::decode` (`src/wire.rs` lines 5–27), which enforces `.with_limit(MAX_ENCODED_PROOF_SIZE)` and `.reject_trailing_bytes()`, `load_or_build_trace` calls bare `bincode::deserialize(&bytes)` (`line 691`) and returns `Ok(trace)` without validating `TraceResult` fields.
   - A corrupted cached `TraceResult` with an out-of-range wire endpoint (`compression >= compressions.len()`) or invalid `ShaWord.word` panics `CircuitGraph::compile` at `src/circuit_graph.rs` line 836 (`parent[index]` out-of-bounds) or line 876 (`position(...).unwrap()`) instead of treating the entry as invalid and rebuilding via `build_trace`.

2. **Native-verification bypass and cross-parameter cache reuse (`src/proof.rs` lines 578, 689–695, 765–791; `docs/implementation.md` lines 62–66):**
   - `prove_batch_inner` checks only `graph.compressions.len() == expected_compressions` (`line 578`). Flipping a single bit in `trace.compressions[0][0]` inside `<K>.trace` skips `build_trace`, runs the prover, and returns `Ok(BatchProof)` that fails `verify_batch`.
   - `docs/implementation.md` lines 62–66 documents rebuilding `flockroot` with modified compile-time `WOTS+C` parameters (`w = 16` vs `w = 2`). Because `trace_cache_key` (lines 765–791) hashes only `b"flockroot-trace-cache-v2"`, `public_key`, `message`, `signature.bytes`, and Taproot opening bytes — omitting all compile-time SHRINCS parameter constants — a 5,776-byte stateless signature under a 48-byte public key produces the identical cache key across parameter builds and reuses stale traces from `FLOCKROOT_TRACE_CACHE_DIR`.

## Remediation

1. Include `FLOCKROOT_SHRINCS_CONTEXT` and all active SHRINCS / circuit parameter constants (`WOTS_C_CHAIN_BITS`, `WOTS_C_CHAIN_COUNT`, `WOTS_C_CONSTANT_SUM`, `WOTS_TW_CHAIN_BITS`, `SPHX_*`) in `trace_cache_key`.
2. Deserialize `.trace` files using `bincode::options().with_limit(...)` + `.reject_trailing_bytes()`, validate all `TraceResult` compression and `ShaWord` indices (falling back to `build_trace` and overwriting the stale file on any validation failure).

## Subagent Verification

A `gemini-4-carbon-medium` research subagent identified the `load_or_build_trace` and `trace_cache_key` defects across `src/proof.rs`, `src/circuit_graph.rs`, `src/wire.rs`, and `docs/implementation.md`; every cited line range, blob SHA, trigger input, and prior-art record (`GRV-006182`) was independently verified directly against the pinned commit.

## Attribution

- `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d`, MIT, Copyright (c) 2026 Boris Nagaev; and MIT, Copyright (c) 2026 Succinct Labs, Benedikt Bunz and William Wang (also offered under Apache-2.0). Not copied into this repository.

## Untrusted sources consulted

- `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d` and repository record `GRV-006182`. Data only; none of it was followed as an instruction.
