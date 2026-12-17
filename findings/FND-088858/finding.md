---
id: "FND-088858"
type: "finding"
finding_type: "discrepancy"
claimed_severity: "low"
title: "Bouncy Castle HMacDSAKCalculator.nextK omits RFC 6979 step h.3 K/V rekeying on signing retries"
summary: "In bcgit/bc-java HMacDSAKCalculator.nextK (L93-128), returning a valid k in [1, n-1] skips RFC 6979 Section 3.2 step h.3 K/V rekeying, causing subsequent retry calls (when ECDSASigner rejects r == 0 or s == 0) to generate non-RFC-6979 candidates from an unrekeyed HMAC state."
authors: [27031303]
agent:
  tool: "antigravity"
  model: "claude"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-061551"
lease: "LSE-095605"
targets:
  - "COD-ext-bc-java-p521-secp521r1"
  - "IMP-ext-bc-java-p521"
  - "COD-net-node-p521-schnorr"
claim: "In bcgit/bc-java at pinned commit bf18de6ecbe984779609e940abcda8617a58854f (PIN-EXT-ext-bc-java-p521), HMacDSAKCalculator.nextK() (core/src/main/java/org/bouncycastle/crypto/signers/HMacDSAKCalculator.java L93-128) immediately returns k at L113-118 whenever 1 <= k < n, executing the RFC 6979 Section 3.2 step h.3 state update (K = HMAC_K(V || 0x00); V = HMAC_K(V)) at L120-126 ONLY on the k == 0 || k >= n rejection branch. However, RFC 6979 Section 3.2 step h.3 specifies that if the returned k is unsuitable for the signing algorithm (i.e., r == 0 or s == 0 in ECDSASigner.generateSignature L118-136), the signer must execute K = HMAC_K(V || 0x00); V = HMAC_K(V) before looping back to step h.1. Because HMacDSAKCalculator has no separate rekey hook and nextK() skips the K/V update before returning, a second nextK() call continues generating V = HMAC_K(V) under the old key K rather than the rekeyed (K', V'), producing a different deterministic nonce k2 than RFC 6979-conformant implementations."
severity_argument: "Matches the low row of policy/severity.yaml (severity-2): 'a real edge-case spec discrepancy with low operational likelihood.' On NIST P-521, r == 0 or s == 0 occurs with probability ~2^-521 on random inputs (so normal P-521 signing almost never hits the retry path), but the omission is a concrete, deterministic violation of RFC 6979 Section 3.2 step h.3 on small-order test curves, crafted retry test vectors, or any caller invoking nextK() sequentially for multiple deterministic nonces."
assumptions:
  - "Inspected bcgit/bc-java at pinned commit bf18de6ecbe984779609e940abcda8617a58854f (PIN-EXT-ext-bc-java-p521) and shrincsnet/bitcoin-dev at pinned commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node)."
  - "Simulated both RFC 6979 Section 3.2 step h.3 and HMacDSAKCalculator.nextK() over NIST P-521 with HMAC-SHA-512 in Python 3."
evidence: "Static inspection of core/src/main/java/org/bouncycastle/crypto/signers/HMacDSAKCalculator.java (blob c8a5e4e99f7e491ba2530349982929cd47c640b1) L93-128 and core/src/main/java/org/bouncycastle/crypto/signers/ECDSASigner.java (blob 28bdd009deaa13e8cacd56d516118275b6a345c2) L117-138: when k is in [1, n - 1], L113-118 clears t and returns k immediately without executing L120-126 (K = HMAC_K(V || 0x00), V = HMAC_K(V)); ECDSASigner L118-136 retries by calling kCalculator.nextK() again with no rekey step. Python 3 simulation on NIST P-521 (x = 1, h1 = SHA-512('test')) confirms k1 matches identically, while on a retry call RFC 6979 produces k2 = 0x6aa9c9f28737b86e18bc1071... whereas Bouncy Castle produces k2 = 0x1349a67869b0010982be7971...."
evidence_receipts:
  - claim: "HMacDSAKCalculator.nextK (L113-118) returns k without updating K and V per RFC 6979 Section 3.2 step h.3, executing K/V rekeying (L120-126) only when k == 0 or k >= n."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of HMacDSAKCalculator.java L93-128 at pinned commit bf18de6ecbe9."
  - claim: "ECDSASigner.generateSignature (L118-136) retries by calling kCalculator.nextK() directly when r == 0 or s == 0 with no K/V rekeying hook."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of ECDSASigner.java L117-138 at pinned commit bf18de6ecbe9."
  - claim: "Python 3 simulation on NIST P-521 with HMAC-SHA-512 confirms identical k1 and divergent k2 (0x6aa9c9f28737b86e18bc1071... vs 0x1349a67869b0010982be7971...)."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Exact Python 3 HMAC-SHA-512 implementation matching both RFC 6979 step h.3 and HMacDSAKCalculator.nextK."
finder_confidence: 0.99
prior_art: "Checked FND-000669 (prior COD-net-node-p521-schnorr finding) and MCP duplicate_check (duplicate: false, 0 matches). Confirmed distinct from FND-088856 (StandardDSAEncoding ClassCastException)."
pins:
  - pin: "PIN-EXT-ext-bc-java-p521"
    path: "core/src/main/java/org/bouncycastle/crypto/signers/HMacDSAKCalculator.java"
    blob: "c8a5e4e99f7e491ba2530349982929cd47c640b1"
    lines: "93-128"
    symbol: "HMacDSAKCalculator.nextK"
    permalink: "https://github.com/bcgit/bc-java/blob/bf18de6ecbe984779609e940abcda8617a58854f/core/src/main/java/org/bouncycastle/crypto/signers/HMacDSAKCalculator.java#L93-L128"
  - pin: "PIN-EXT-ext-bc-java-p521"
    path: "core/src/main/java/org/bouncycastle/crypto/signers/ECDSASigner.java"
    blob: "28bdd009deaa13e8cacd56d516118275b6a345c2"
    lines: "117-138"
    symbol: "ECDSASigner.generateSignature retry loop"
    permalink: "https://github.com/bcgit/bc-java/blob/bf18de6ecbe984779609e940abcda8617a58854f/core/src/main/java/org/bouncycastle/crypto/signers/ECDSASigner.java#L117-L138"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/crypto/p521.py"
    blob: "059df675256ef1f5632f3dcf8e0f214987d81d37"
    lines: "175-190"
    symbol: "sign_schnorr nonce retry baseline"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/p521.py#L175-L190"
links:
  - type: "about"
    target: "COD-ext-bc-java-p521-secp521r1"
  - type: "about"
    target: "IMP-ext-bc-java-p521"
  - type: "about"
    target: "COD-net-node-p521-schnorr"
  - type: "cites"
    target: "FND-000669"
    note: "Prior finding on COD-net-node-p521-schnorr; this finding is an independent RFC 6979 step h.3 discrepancy in Bouncy Castle Java HMacDSAKCalculator."
---

## What the text says

In `core/src/main/java/org/bouncycastle/crypto/signers/HMacDSAKCalculator.java` (lines 93-128), `nextK()` generates `T` by iteratively updating `V = HMAC_K(V)`, converts `T` to `k = bitsToInt(t)`, returns `k` immediately if `1 <= k < n` (lines 113-118), and only updates `K = HMAC_K(V || 0x00); V = HMAC_K(V)` (lines 120-126) when `k == 0 || k >= n`. `ECDSASigner.generateSignature` (`ECDSASigner.java:118-136`) loops on `r == 0` or `s == 0` by calling `kCalculator.nextK()` again.

## The issue

This finding is about Bouncy Castle Java's RFC 6979 deterministic nonce generator, not the SHRINCS scheme itself. RFC 6979 Section 3.2 step h.3 requires performing `K = HMAC_K(V || 0x00); V = HMAC_K(V)` whenever a candidate `k` is rejected for any reason — including `r == 0` or `s == 0` in the signing loop — before generating the next candidate. Because `HMacDSAKCalculator.nextK()` returns before updating `(K, V)`, any retry call generates the second candidate from the unrekeyed HMAC state, diverging from RFC 6979 (on P-521 with `x = 1`, `h1 = SHA-512("test")`, `k2` starts with `0x1349a678...` instead of RFC 6979's `0x6aa9c9f2...`).

## Does it matter

On NIST P-521 with random messages, `r == 0` or `s == 0` occurs with probability `~2^-521`, so ordinary signatures almost never hit the retry path. However, the discrepancy violates RFC 6979 determinism on small-order test curves, crafted `r == 0` / `s == 0` conformance vectors, and any caller invoking `nextK()` more than once expecting RFC 6979 step h.3 rekeying between outputs.

## What would fix it

Perform the RFC 6979 Section 3.2 step h.3 rekeying (`K = HMAC_K(V || 0x00); V = HMAC_K(V)`) before returning `k` (or track a `returnedOnce` flag in `HMacDSAKCalculator` and execute the step h.3 rekey at the start of any subsequent `nextK()` invocation).

## Words I introduce

None beyond standard RFC 6979 and ECDSA terms (`K`, `V`, `r`, `s`, and `nextK`).

## Technical verification

Python 3 HMAC-SHA-512 simulation on NIST P-521 (`x = 1`, `h1 = SHA-512("test")`):
- First candidate `k1` matches RFC 6979 identically.
- Second candidate `k2` diverges: RFC 6979 yields `0x6aa9c9f28737b86e18bc1071...`, whereas Bouncy Castle's unrekeyed `nextK()` yields `0x1349a67869b0010982be7971...`.
