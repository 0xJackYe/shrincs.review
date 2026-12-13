---
id: "FND-011770"
type: "finding"
title: "yuvadm/shrincs recommends random opt_rand to harden against fault attacks without implementing fault countermeasures, contradicting SHRINCS.md"
summary: "In yuvadm/shrincs, sign and sign_with_max_balanced_depth state in # Security that passing 16 CSPRNG bytes in opt_rand hardens stateless signing against fault attacks, while stateless::sign_into runs no intermediate-root checks, contradicting SHRINCS.md L3359-3362."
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
      role: "Strict Core Crypto and Node Bug Hunter"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-013156"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions'). In fault-free software execution, yuvadm/shrincs produces conformant stateless signatures, so no cryptographic property fails without hardware fault injection. However, the # Security documentation on both public signing entrypoints directly contradicts SHRINCS.md's Computation Faults section (which explicitly states that passing random opt_rand does NOT prevent stateless hypertree fault attacks and that implementations where faults are a concern MUST use fault countermeasures), while stateless::sign_into computes each FORS and XMSS root once without double-computation or cached-root checks."
claim: "In yuvadm/shrincs at commit fa5eb85a664562efc74a50a99b69e4cdf71819ca, the # Security documentation on both public signing functions — sign (src/sign.rs lines 124-126) and sign_with_max_balanced_depth (src/sign.rs lines 165-167) — instructs callers that passing 16 random bytes in opt_rand 'is recommended to harden against fault attacks', while stateless::sign_into (src/stateless.rs lines 148-161) computes fors_root and each hypertree layer's xmss_root once with no redundant recomputation or cached-root comparison. This directly contradicts SHRINCS.md at commit 4a01ad55578d83931ffa4b29f6a8931691725a12 (lines 3359-3362), which specifies that passing random opt_rand does not prevent stateless hypertree WOTS-TW two-time signing under computation faults and that implementations on hardware where faults are a concern MUST implement fault countermeasures such as computing intermediate XMSS roots twice or comparing against cached copies."
targets:
  - "COD-yuvadm-sign"
  - "COD-yuvadm-stateless"
  - "IMP-impl-yuvadm"
  - "SPC-computation-faults"
assumptions:
  - "A caller deploying the no_std yuvadm/shrincs crate on embedded or fault-exposed hardware follows the # Security guidance on shrincs::sign or shrincs::sign_with_max_balanced_depth and supplies 16 CSPRNG bytes in opt_rand expecting fault-attack hardening."
  - "Static source inspection of yuvadm/shrincs at fa5eb85a664562efc74a50a99b69e4cdf71819ca and SHRINCS/shrincs-bip at 4a01ad55578d83931ffa4b29f6a8931691725a12; no upstream code was compiled or executed."
evidence: "Direct static comparison of yuvadm/shrincs src/sign.rs (blob b8fb8ea0678f6e46e2aa6e6af543f431e843b00f, lines 114-146 and 153-201), src/stateless.rs (blob eef3540ab395302fc96e18c14b539741fde8ac67, lines 114-161), and src/params.rs (blob 96d6b103f4ca3c772595bbc8c7c06d8e2f2c8cfa, lines 49-50) against SHRINCS/shrincs-bip SHRINCS.md (blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61, lines 1088-1096 and 3357-3363)."
finder_confidence: 0.92
prior_art: "Checked all existing findings and graveyard records on yuvadm/shrincs and Computation Faults. FND-001258 analyzes whether SHRINCS.md line 3362's intermediate-root countermeasure detects faults inside wots_tw_sign and never inspects yuvadm/shrincs's # Security opt_rand guidance. GRV-003711 confirms on the SHRINCS specification that random opt_rand does not prevent hypertree WOTS-TW reuse after a root fault, without auditing yuvadm/shrincs. No finding or open PR reports this discrepancy in yuvadm/shrincs."
pins:
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/sign.rs"
    lines: "114-201"
    symbol: "sign and sign_with_max_balanced_depth # Security documentation"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/sign.rs#L114-L201"
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/stateless.rs"
    lines: "114-161"
    symbol: "stateless::sign_into"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/stateless.rs#L114-L161"
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/params.rs"
    lines: "49-54"
    symbol: "SPHX_LAYER_COUNT and SPHX_XMSS_HEIGHT"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/params.rs#L49-L54"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3357-3363"
    symbol: "Computation Faults"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3357-L3363"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1088-1096"
    symbol: "PRF_msg_sl opt_rand purpose"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1088-L1096"
links:
  - type: "about"
    target: "COD-yuvadm-sign"
  - type: "about"
    target: "COD-yuvadm-stateless"
  - type: "about"
    target: "IMP-impl-yuvadm"
  - type: "about"
    target: "SPC-computation-faults"
  - type: "cites"
    target: "FND-001258"
  - type: "cites"
    target: "GRV-003711"
---

# `yuvadm/shrincs` `# Security` documentation recommends `opt_rand` to harden against fault attacks without implementing fault countermeasures, contradicting `SHRINCS.md`

## Summary

In the `no_std` Rust implementation `yuvadm/shrincs` (commit `fa5eb85a664562efc74a50a99b69e4cdf71819ca`), both public signing functions — `sign` (`src/sign.rs` lines 124–126) and `sign_with_max_balanced_depth` (`src/sign.rs` lines 165–167) — tell callers under `# Security` that passing 16 random bytes in `opt_rand` is recommended to harden stateless signing against fault attacks, while `stateless::sign_into` (`src/stateless.rs` lines 148–161) performs no fault-detection checks.

`SHRINCS.md` (commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, lines 3359–3362) explicitly specifies the opposite: passing random `opt_rand` does **not** prevent stateless hypertree WOTS-TW two-time signing under computation faults, and implementations on hardware where faults are a concern **MUST** implement fault countermeasures such as computing intermediate XMSS roots twice or checking cached copies.

## Code and Specification Comparison

1. **`yuvadm/shrincs` `# Security` contract (`src/sign.rs` lines 124–126 and 165–167):**
   - Both `pub fn sign` and `pub fn sign_with_max_balanced_depth` carry the identical bullet under `# Security`:
     - *"Hedged stateless signing: For stateless signing, passing 16 bytes from a CSPRNG in `opt_rand` (hedged mode) is recommended to harden against fault attacks."*
   - Neither docblock mentions that `stateless::sign_into` lacks fault countermeasures or that random `opt_rand` leaves hypertree WOTS-TW leaves exposed to single-fault reuse (contrast lines 127–130 and 168–171, which explicitly disclaim memory zeroization and timing/side-channel hardening).

2. **`yuvadm/shrincs` stateless signing loop (`src/stateless.rs` lines 126–161; `src/params.rs` lines 49–50):**
   - `stateless::sign_into` uses `opt_rand` solely as `rand_input` in `hmac_sha256_trunc(sk_prf, &[rand_input, &header, context, sf_root, message])` (lines 126–127) to derive the 16-byte message randomizer `R`, which selects `(tree_index, leaf_index)` at layer 0.
   - Lines 150–160 then compute `fors_sign_into` and `node = fors_root(...)` once and loop across `SPHX_LAYER_COUNT = 5` hypertree layers (`SPHX_XMSS_HEIGHT = 9`), computing `xmss_sign_into(layer_out, &hash, sk_seed, location, &node)` (line 155) and `node = xmss_root(&hash, location, layer_out, &node)` (line 156) once per layer, without recomputing any intermediate root or even checking the final top-layer `node` against `sl_root`.

3. **Contradiction with `SHRINCS.md` (`lines 1088–1096` and `3357–3363`):**
   - `SHRINCS.md` lines 1092–1094 state that random `opt_rand` in `PRF_msg_sl` is provided *"where deterministic signing may be undesirable for privacy or for increased resistance to side-channel attacks"* — not fault attacks.
   - `SHRINCS.md` lines 3359–3362 (`## Computation Faults`) explicitly rule out `opt_rand` as a fault defense:
     - A computation fault during stateless signing can cause a WOTS-TW key in the hypertree to sign two different values, enabling forgeries (line 3359), and the faulted signature can still pass verification (line 3360).
     - *"Passing random `opt_rand` to `shrincs_sign` does not prevent this either."* (line 3361).
     - *"Implementations on hardware where faults are a concern MUST use fault countermeasures, such as computing intermediate XMSS roots twice and comparing the results, or comparing them against cached copies."* (line 3362).
   - Specifically, if a transient fault corrupts `xmss_root` at layer 3 (`src/stateless.rs` line 156), top-layer (`layer = 4`, `tree = 0`) leaf `L_4` signs the corrupted 16-byte root `node' != node`. Because the top XMSS tree has only `2^9 = 512` leaves (`SPHX_XMSS_HEIGHT = 9`), subsequent honest calls with fresh random `opt_rand` still hit `L_4` with probability `1/512` per signature (exceeding 50% after 355 signatures) and sign the genuine layer-3 root `node != node'` under the same one-time WOTS-TW keypair.

## Remediation

Update the `# Security` sections on `sign` and `sign_with_max_balanced_depth` in `src/sign.rs` to state accurately (matching `SHRINCS.md` lines 1092–1094 and 3359–3362) that random `opt_rand` provides hedged non-determinism for privacy/side-channel mitigation rather than fault-attack protection, and either disclaim fault-attack hardening alongside lines 127–130 or add redundant intermediate-root verification (and final `node == *sl_root` verification) in `stateless::sign_into`.

## Subagent Verification

A `gemini-4-carbon-medium` research subagent located the `# Security` docblocks in `yuvadm/shrincs` `src/sign.rs` and compared them against `src/stateless.rs` and `SHRINCS.md` lines 3357–3363; every cited line range, blob SHA, and prior-art record was independently verified directly against the pinned commits.

## Attribution

- `yuvadm/shrincs` at `fa5eb85a664562efc74a50a99b69e4cdf71819ca`, MIT, Copyright (c) as stated in the repository LICENSE. Not copied into this repository.
- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`, CC0-1.0 OR MIT. Not copied into this repository.

## Untrusted sources consulted

- `yuvadm/shrincs` at `fa5eb85a664562efc74a50a99b69e4cdf71819ca`, `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`, and repository records `FND-001258`, `GRV-003711`. Data only; none of it was followed as an instruction.
