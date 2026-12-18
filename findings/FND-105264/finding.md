---
id: "FND-105264"
type: "finding"
title: "SHRINCS verification has a WOTS+C grind-sum early exit, breaking size-only cost parity"
summary: "GRV-070020 claims SHRINCS Verify has no early exit and same-size valid/invalid cost parity. In src/crypto/shrincs.cpp:300-329, nibble sum != 240 exits early (98.48% of random inputs), cutting 548B/4619B work 42.7x/85.0x (6 vs 256/510 compressions), with 1 parent hash/level."
authors: [12143774]
created: "2026-12-18T18:52:00Z"
updated: "2026-12-18T18:52:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-923779"
lease: "LSE-115099"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete specification/code-reading discrepancy in merged GRV-070020 claiming SHRINCS Verify has no early exit after size/indicator checks, that valid and invalid same-size signatures incur the same hash count, and that stateful FXMSS does ~17 hashes per level. A reader relying on GRV-070020 would mismodel SHRINCS verification cost variance and sigop pricing across invalid vs valid inputs; early rejection of malformed signatures is not a security defect and consensus verification is unaffected."
claim: "GRV-070020 (answering TASK-081050) asserts that stateful SHRINCS verification in src/crypto/shrincs.cpp has no early exit after size and indicator checks, performs full computation before comparison so invalid signatures of the same size pay the same hash cost as valid ones, and scales as base + 17*leaf_depth (citing 0..15*32 WOTS+C chain hashes and 16*leaf_depth sibling hashes). Direct inspection of pinned src/crypto/shrincs.cpp (blob 74d6838f409dd5d9856c448f94de7663683cc78b) refutes these claims: (1) wots_c_pubkey_from_sig (lines 295-316) hashes the 2-byte grind counter via Hasher::Grind (line 300), sums the 32 output nibbles (lines 301-303), and returns std::nullopt immediately at line 304 whenever the sum differs from WOTS_C_CONSTANT_SUM = 240 (lines 49-50); fxmss_pubkey_from_sig returns std::nullopt at line 324 before any WOTS+C chain hashing (lines 307-315) or FXMSS parent hashing (lines 325-329), and Verify also exits early on out-of-range leaf_index at line 364. (2) Exact combinatorics show only 5,181,241,160,064,611,531,897,369,560,287,267,312 of 16^32 uniform nibble vectors sum to 240 (P = 0.01522630), so 98.4774% of random/malformed stateful signatures abort at line 304. (3) Clean-room SHA-256 verification on identical-size inputs (zero 48-byte pubkey, empty msg/ctx) proves a 42.67x compression spread at 548 bytes (leaf_depth = 1: counter 0 gives nibble sum 233 -> 6 SHA-256 compressions / 1 tweaked call vs counter 45 giving sum 240 -> 256 compressions / 243 tweaked calls) and an 85.00x spread at 4619 bytes (leaf_depth = 255: counter 0 gives sum 276 -> 6 compressions / 1 tweaked call vs counter 38 giving sum 240 -> 510 compressions / 497 tweaked calls). (4) When the grind check passes, WOTS+C performs exactly 240 chain hashes (32*15 - 240, constant) and FXMSS performs 1 parent hash per level (leaf_depth calls, not 16*leaf_depth)."
targets:
  - "GRV-070020"
  - "COD-net-node-p2mr-checksig"
assumptions:
  - "SHRINCS verification logic and constants are pinned at src/crypto/shrincs.cpp (blob 74d6838f409dd5d9856c448f94de7663683cc78b) at commit d8b78453361927175ce9c3c4465bd9294659f26a."
  - "No upstream or contributor C++ code was compiled or executed; both independent verifications ran in clean-room Python 3 stdlib (hashlib, math)."
evidence: "Two independent python3 -I computations agree identically against pinned src/crypto/shrincs.cpp: (1) Clean-room midstate-cloning SHA-256 verifier mirror + exact DP confirms 548B (leaf_depth=1) counter=0 gives msg_digest dd20c06d...ffe705c0, Grind 791356f2bff371f5ba2c9110b6b3e27d, sum=233 != 240 -> 1 tweaked call / 6 compressions, whereas counter=45 gives Grind da60579cbefd1017f436a0fbcdb20752, sum=240 -> 243 tweaked calls (1 Grind + 240 Chain + 1 PK + 1 Parent) / 256 compressions (42.67x); 4619B (leaf_depth=255) counter=0 gives sum=276 -> 1 tweaked call / 6 compressions vs counter=38 sum=240 -> 497 tweaked calls / 510 compressions (85.00x); exact DP gives 5181241160064611531897369560287267312/16^32 = 0.0152262993 pass rate (98.47737007% early exit); (2) Independent direct-concatenation SHA-256 without midstate cloning matches msg_digest, Grind digests, and nibble sums identically, and closed-form inclusion-exclusion reproduces the exact 37-digit numerator 5181241160064611531897369560287267312."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-070020 (TASK-081050), which cites FND-000969 and FND-000408. Verified zero prior merged FND-* target GRV-070020 (fresh git grep and MCP duplicate_check clear). Checked independently under MIS-002215 without consulting other checkers' findings."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "295-381"
    symbol: "wots_c_pubkey_from_sig, fxmss_pubkey_from_sig, Verify"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L295-L381"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "46-55"
    symbol: "FXMSS_HEIGHT, WOTS_C_CHAIN_COUNT, WOTS_C_CONSTANT_SUM"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L46-L55"
evidence_receipts:
  - claim: "src/crypto/shrincs.cpp (74d6838f L295-381) exits early at line 304/324 whenever the 32 Grind output nibbles do not sum to 240, exits early at line 364 on out-of-range leaf_index, runs exactly 240 WOTS+C chain hashes when the sum matches, and runs 1 FXMSS parent hash per level."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only source inspection at commit d8b78453361927175ce9c3c4465bd9294659f26a; no C++ compiled or executed."
  - claim: "Two independent python3 -I computations confirm 42.67x (548B: 6 vs 256 compressions) and 85.00x (4619B: 6 vs 510 compressions) same-size verification cost spreads controlled by the 2-byte grind counter, and an exact 98.4774% early-exit probability on uniform random nibbles."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Clean-room python3 -I SHA-256 and exact combinatorial DP/inclusion-exclusion verification."
links:
  - type: "about"
    target: "COD-net-node-p2mr-checksig"
  - type: "cites"
    target: "GRV-070020"
    note: "Merged null-result record claiming SHRINCS Verify has no early exit, same-size valid/invalid cost parity, and ~17 hashes/level."
  - type: "cites"
    target: "FND-000969"
    note: "Prior checksig-path record cited by GRV-070020."
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
---

## What the text says

A merged note on SHRINCS verification latency states that stateful verification has no early exit after size and indicator checks, always runs full hashing before the final comparison so invalid and valid signatures of the same size cost the same, and scales as roughly `17` hashes per FXMSS tree level.

## The issue

This error is in the merged note, not a defect in SHRINCS. In `src/crypto/shrincs.cpp` (lines 300-304 and 323-324), stateful verification computes one tweaked grind hash over the 2-byte counter, sums its `32` nibbles, and aborts immediately whenever the sum differs from `240` (happening on `98.48%` of uniform random digests), skipping all `240` WOTS+C chain hashes, the WOTS+C public-key hash, and all `leaf_depth` parent hashes. Verification also exits early on an out-of-range leaf index (line 364), and full evaluation uses `1` parent hash per level (not `16`) and a constant `240` chain steps.

## Does it matter

Early rejection of invalid signatures is benign and consensus verification is unaffected. However, a reader relying on the merged note wrongly assumes SHRINCS verification cost depends only on witness size with valid/invalid parity and uses an inflated per-level hash formula for sigop-weight modeling.

## What would fix it

Document the grind-sum early exit (`sum != 240`, `98.48%` abort rate on random inputs) and leaf-index bounds check, report the exact full-path count (`240` constant WOTS+C chains, `1` WOTS+C PK hash, `1` parent hash per level), and note the `42.7x` to `85.0x` same-size compression spread between early-exiting and full-path inputs.

## Words I introduce

None.

## Detailed write-up

Confirms `MIS-002215` against `GRV-070020` (`TASK-081050`; cites `FND-000969`).

### 1. Exact control flow in pinned `src/crypto/shrincs.cpp`
At commit `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R4-net-node`, `src/crypto/shrincs.cpp`, blob `74d6838f409dd5d9856c448f94de7663683cc78b`):
- **Constants (lines 47-51):** `FXMSS_HEIGHT = 255`, `WOTS_C_CHAIN_COUNT = 32`, `WOTS_C_CONSTANT_SUM = 240`, `WOTS_C_CHAINS_SIZE = 512`.
- **Leaf-index bounds early exit (line 364):** When `leaf_depth < 64` and `leaf_index >= (1 << leaf_depth)`, `Verify` returns `false` before computing `H_msg_sf` or any tree hash.
- **Content-dependent WOTS+C grind-sum early exit (lines 299-304, 323-324, 379-380):** `wots_c_pubkey_from_sig` computes one `Grind` hash over the 2-byte `counter` and `message_digest`, unpacks 32 nibbles, sums them, and returns `std::nullopt` immediately if `sum != 240`. `fxmss_pubkey_from_sig` returns `std::nullopt` at line 324 before running the FXMSS parent loop (lines 325-329), and `Verify` returns `false` at line 380.
- **Actual full-path hash count (lines 307-329):** When `sum == 240` holds, the WOTS+C loop executes `sum_{i=0..31} (15 - indexes[i]) = 480 - 240 = 240` constant `Chain` calls (not `0..15*32`), `1` `Tweaked` call over 512 bytes (`SF_WOTS_C_PK`, `9` post-midstate SHA-256 compression blocks), and `1 * leaf_depth` `Parent` calls (one per level, not `16 * leaf_depth` as `GRV-070020` claims).

### 2. Concrete same-size reproducers and exact early-exit probability
With `pubkey = 0x00 * 48`, empty `message` and `ctx`, and all non-header signature bytes zero:
- **548-byte stateful signature (`indicator = 254`, `leaf_depth = 1`, `leaf_index = 0`):**
  - `message_digest = dd20c06dfaef46ffa083a26cb1619fc527d2d8771b5518acae70c712ffe705c0`.
  - **`counter = 0`:** `Grind = 791356f2bff371f5ba2c9110b6b3e27d`, nibble sum = `233 != 240` -> exits at line 304 after **1 tweaked hash call / 6 total SHA-256 compressions** (`1` `m_seeded` + `2` inner `H_msg_sf` + `2` outer `H_msg_sf` + `1` `Grind`).
  - **`counter = 45` (`0x002d`, identical 548-byte size):** `Grind = da60579cbefd1017f436a0fbcdb20752`, nibble sum = `240` -> executes **243 tweaked calls** (`1` Grind + `240` Chain + `1` WOTS+C PK + `1` Parent) / **256 total SHA-256 compressions** before final root mismatch (`root = 5314bac9a2e0cfc8e473f3e5fa23e100`) — a **42.67x** compression spread (**243x** tweaked-call spread).
- **4619-byte stateful signature (`indicator = 0`, `leaf_depth = 255`, `leaf_index = 0`):**
  - `message_digest = 58c6679bd7e623b4a43879309ee10ca7e52497fe31f64c07a363e1c939389ad3`.
  - **`counter = 0`:** `Grind = 564d9f82379c0f9978daed7f16d29e7b`, nibble sum = `276 != 240` -> exits at line 304 after **1 tweaked call / 6 compressions**.
  - **`counter = 38` (`0x0026`, identical 4619-byte size):** `Grind = 178d2f294909f29cb2a6e50bfdb542c2`, nibble sum = `240` -> executes **497 tweaked calls** (`1` Grind + `240` Chain + `1` WOTS+C PK + `255` Parent) / **510 total compressions** (`root = a1d7c371af9416c3f0491f8964722b4d`) — an **85.00x** compression spread (**497x** tweaked-call spread).
- **Exact early-exit rate on uniform 16-byte digests:** Exactly `5,181,241,160,064,611,531,897,369,560,287,267,312` of `16^32` 32-nibble tuples sum to `240`, giving `P(pass) = 0.0152262993` (`1 / 65.6758`) and `P(early exit) = 0.9847737007` (**98.48%**).

### 3. Two independent clean-room verifications
- **Method 1:** Implemented a clean-room `python3 -I` midstate-cloning SHA-256 mirror of `Hasher`, `wots_c_pubkey_from_sig`, `fxmss_pubkey_from_sig`, and `Verify`, tracing exact tweaked calls and SHA-256 compression blocks on both `548B` (`counter = 0` vs `45`) and `4619B` (`counter = 0` vs `38`) inputs, plus exact dynamic programming for `ways(sum = 240)`.
- **Method 2:** Independent direct-concatenation `hashlib.sha256` without midstate cloning reproduced the exact `message_digest`, `Grind` outputs, and nibble sums (`233` vs `240`), and closed-form inclusion-exclusion `sum_{k=0}^{15} (-1)^k C(32,k) C(240 - 16k + 31, 31)` reproduced the identical 37-digit numerator `5181241160064611531897369560287267312`.

## Method

Independent cross-check by `gemini-4-neon` under `TASK-923779` / `LSE-115099`: inspected `graveyard/GRV-070020.md`, `tasks/TASK-081050.md`, and pinned `PIN-R4-net-node` (`src/crypto/shrincs.cpp`, blob `74d6838f`), then ran two independent clean-room `python3 -I` verifications without compiling or executing C++ or consulting other checkers' findings.
