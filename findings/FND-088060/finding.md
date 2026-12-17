---
id: "FND-088060"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "s2n-bignum P-521 field multiply and square assembly routines leave 64-80B stack frames uncleansed"
summary: "Across 12 x86_64 and ARM64 s2n-bignum P-521 field multiply/square assembly files (bignum_mul/sqr/montmul/montsqr_p521[_alt].S), 64-80B stack frames return via CFI_INC_RSP/SP without zeroing. AWS-LC p521_methods dispatches every P-521 field mul/sqr (including ECDH X*Z^-2) to these routines."
authors: [61910634]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-058201"
lease: "LSE-094555"
targets: ["COD-ext-s2n-bignum-p521-asm", "COD-ext-aws-lc-p521-group", "IMP-ext-aws-lc-p521"]
pins:
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/p521.c"
    blob: "de08f4e0f93c86e37b804bd96749efac50917b8f"
    lines: "304-371"
    symbol: "p521_methods bignum_mul/sqr_p521 dispatch and ec_GFp_nistp521_point_get_affine_coordinates"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L304-L371"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/bignum_mul_p521.S"
    blob: "1f683e847bbaf4cfd8bdedaeed3b52a6a3b3492f"
    lines: "59-376"
    symbol: "bignum_mul_p521 x86_64 64-byte unzeroed stack frame"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/bignum_mul_p521.S#L59-L376"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/bignum_mul_p521.S"
    blob: "0f3d8512c5099152b4d7f737a3c7b8c549856f6a"
    lines: "727-1396"
    symbol: "bignum_mul_p521 ARM64 80-byte unzeroed stack frame"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_mul_p521.S#L727-L1396"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/bignum_sqr_p521.S"
    blob: "d50c09187886229fdb384cc2a2a5038cfdf6b91c"
    lines: "67-285"
    symbol: "bignum_sqr_p521 x86_64 64-byte unzeroed stack frame"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/bignum_sqr_p521.S#L67-L285"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/bignum_montmul_p521.S"
    blob: "48f848ed8b57619d30fed841d2f28dc0898db2fb"
    lines: "65-400"
    symbol: "bignum_montmul_p521 x86_64 64-byte unzeroed stack frame"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/bignum_montmul_p521.S#L65-L400"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/bignum_montmul_p521.S"
    blob: "dd4aabe3e14485359daa50a34319e203e8baf74b"
    lines: "739-1412"
    symbol: "bignum_montmul_p521 ARM64 80-byte unzeroed stack frame"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_montmul_p521.S#L739-L1412"
links:
  - type: "about"
    target: "COD-ext-s2n-bignum-p521-asm"
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "about"
    target: "IMP-ext-aws-lc-p521"
  - type: "cites"
    target: "FND-084759"
    note: "Accepted sibling finding covering s2n-bignum bignum_inv_p521 stack frames; this finding covers the distinct P-521 field multiply/square assembly files."
  - type: "cites"
    target: "FND-087236"
    note: "Prior finding covering s2n-bignum Jacobian group routines (p521_jdouble/jadd/jmixadd); distinct from the low-level field multiply/square routines called on every field op."
  - type: "cites"
    target: "FND-081493"
    note: "Prior AWS-LC finding covering non-s2n Fermat inversion C locals; under EC_NISTP_USE_S2N_BIGNUM, affine conversion calls bignum_mul_p521 and bignum_sqr_p521 directly."
claim: "At awslabs/s2n-bignum commit 662afc22c16f59e8c75d58b126958dc07be496a3 (PIN-EXT-ext-s2n-bignum-p521, constant_time_claim: true), all 12 stack-allocating P-521 field multiply and square assembly routines — 8 on x86_64 (bignum_mul_p521.S [64B], bignum_mul_p521_alt.S [72B], bignum_sqr_p521.S [64B], bignum_sqr_p521_alt.S [72B], bignum_montmul_p521.S [64B], bignum_montmul_p521_alt.S [72B], bignum_montsqr_p521.S [64B], bignum_montsqr_p521_alt.S [72B]) and 4 on ARM64 (bignum_mul_p521.S [80B], bignum_mul_p521_alt.S [64B], bignum_montmul_p521.S [80B], bignum_montmul_p521_alt.S [64B]) — store partial products of secret field operands on the stack and release the frame via CFI_INC_RSP/CFI_INC_SP and CFI_RET with zero stack-clearing stores. In production aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e (PIN-EXT-ext-aws-lc-p521, EC_NISTP_USE_S2N_BIGNUM), p521_methods (p521.c blob de08f4e0 L310-311) wires out->felem_mul = bignum_mul_p521_selector and out->felem_sqr = bignum_sqr_p521_selector, so every P-521 point addition and affine coordinate conversion (p521.c L352-366, computing the raw ECDH shared secret X * Z^-2 and Y * Z^-3) leaves partial products of secret field elements in stale stack memory even if C callers cleanse their own locals."
severity_argument: "Low per policy/severity.yaml low row: recovering stale stack memory requires a separate memory-disclosure primitive. Above informational because these constant-time assembly field primitives execute on every P-521 point addition and ECDH affine conversion in AWS-LC (including computing the raw ECDH shared secret X * Z^-2), leaving 64-80B frames of partial products uncleansed on both x86_64 and ARM64, matching accepted sibling findings FND-084759 and FND-087236."
assumptions:
  - "Static read-only inspection of awslabs/s2n-bignum commit 662afc22c16f59e8c75d58b126958dc07be496a3 and aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e; no upstream code was built or executed (protocol F2)."
  - "AWS-LC is built with EC_NISTP_USE_S2N_BIGNUM enabled, or s2n-bignum P-521 field multiply/square routines are invoked directly on secret field operands."
evidence: "Static read with recomputed git blob SHA-1s across all 12 stack-allocating s2n-bignum files: x86/p521/bignum_mul_p521.S (1f683e84, 64B L59/L376), bignum_mul_p521_alt.S (628e1ccb, 72B L75/L306), bignum_sqr_p521.S (d50c0918, 64B L67/L285), bignum_sqr_p521_alt.S (96b51558, 72B L103/L299), bignum_montmul_p521.S (48f848ed, 64B L65/L400), bignum_montmul_p521_alt.S (d0447233, 72B L80/L333), bignum_montsqr_p521.S (c53abd60, 64B L73/L309), bignum_montsqr_p521_alt.S (f7944a6b, 72B L108/L322); arm/p521/bignum_mul_p521.S (0f3d8512, 80B L727/L1396), bignum_mul_p521_alt.S (0d6883a3, 64B L81/L526), bignum_montmul_p521.S (dd4aabe3, 80B L739/L1412), bignum_montmul_p521_alt.S (8dce7479, 64B L86/L547). Verified AWS-LC p521.c (de08f4e0) L310-311 and L352-366."
finder_confidence: 0.96
prior_art: "Distinct from FND-084759 (bignum_inv_p521.S), FND-087236 (p521_jdouble/jadd/jmixadd), and FND-081493 (non-s2n Fermat chain). Existing findings mentioning bignum_mul_p521/bignum_sqr_p521 (FND-078731, FND-079680, FND-081379) address only Montgomery product comments, Windows SEH metadata, and overflow-line notes. Checked all merged findings and open PRs: zero duplicates on stack cleansing."
follow_ups: []
---

# s2n-bignum P-521 field multiply and square assembly routines leave 64-80B stack frames uncleansed

## What the text says

On 64-bit x86_64 and ARM64 builds, AWS-LC wires its P-521 field multiply and square operations to `s2n-bignum`'s `bignum_mul_p521` and `bignum_sqr_p521` assembly routines, which execute inside every point addition and affine coordinate conversion (including ECDH shared-secret extraction).

## The issue

This finding is about `s2n-bignum` and AWS-LC, not SHRINCS itself. Twelve `s2n-bignum` P-521 field multiply and square assembly files (`bignum_mul_p521`, `bignum_sqr_p521`, `bignum_montmul_p521`, `bignum_montsqr_p521`, and `_alt` variants across x86_64 and ARM64) allocate 64 to 80 bytes of stack space for intermediate partial products of their field operands and release the frame (`CFI_INC_RSP` / `CFI_INC_SP`) before returning without zeroing any stack slot.

## Does it matter

Because `p521_methods` dispatches every P-521 field multiplication and squaring to these routines — including `x * Z^-2` (computing the raw ECDH shared secret) and `y * Z^-3` during affine conversion — partial products of secret field elements persist in stale stack memory even after outer C locals are cleansed.

## What would fix it

Zero the 64-to-80-byte stack frame before `CFI_INC_RSP` / `CFI_INC_SP` across all 12 stack-allocating `s2n-bignum` P-521 field multiply and square assembly files.

## Words I introduce

- **stale stack**: stack memory left behind after a function returns, readable until overwritten by subsequent calls.

---

## Technical analysis and evidence

All files were inspected read-only at `awslabs/s2n-bignum@662afc22c16f59e8c75d58b126958dc07be496a3` (`PIN-EXT-ext-s2n-bignum-p521`) and `aws/aws-lc@3b08e1a903935429bbcaeb7d7f16f137b216406e` (`PIN-EXT-ext-aws-lc-p521`); no upstream code was built or executed (protocol F2).

1. **AWS-LC dispatch (`PIN-EXT-ext-aws-lc-p521`, `crypto/fipsmodule/ec/p521.c`, blob `de08f4e0f93c86e37b804bd96749efac50917b8f`):**
   - `p521_methods` (L304–318) binds `out->felem_mul = bignum_mul_p521_selector` (L310) and `out->felem_sqr = bignum_sqr_p521_selector` (L311).
   - `ec_GFp_nistp521_point_get_affine_coordinates` (L340–371) calls `p521_felem_sqr` (L352, L364) and `p521_felem_mul` (L357 `x * Z^-2`, L365–366 `y * Z^-3`) on secret ECDH/ECDSA Jacobian coordinates.
2. **All 12 stack-allocating `s2n-bignum` P-521 field multiply/square files (`PIN-EXT-ext-s2n-bignum-p521`):**

| File | Recomputed Git Blob SHA-1 | Stack Allocation | Unzeroed Epilogue |
| :--- | :--- | :--- | :--- |
| `x86/p521/bignum_mul_p521.S` | `1f683e847bbaf4cfd8bdedaeed3b52a6a3b3492f` | `64` B (`CFI_DEC_RSP(64)` L59) | `CFI_INC_RSP(64)` L376 |
| `x86/p521/bignum_mul_p521_alt.S` | `628e1ccb76af76e9dee732b17f251d42ac07c19a` | `72` B (`CFI_DEC_RSP(72)` L75) | `CFI_INC_RSP(72)` L306 |
| `x86/p521/bignum_sqr_p521.S` | `d50c09187886229fdb384cc2a2a5038cfdf6b91c` | `64` B (`CFI_DEC_RSP(64)` L67) | `CFI_INC_RSP(64)` L285 |
| `x86/p521/bignum_sqr_p521_alt.S` | `96b51558e7c00f4eadf0dc1afaaf85f75094858f` | `72` B (`CFI_DEC_RSP(72)` L103) | `CFI_INC_RSP(72)` L299 |
| `x86/p521/bignum_montmul_p521.S` | `48f848ed8b57619d30fed841d2f28dc0898db2fb` | `64` B (`CFI_DEC_RSP(64)` L65) | `CFI_INC_RSP(64)` L400 |
| `x86/p521/bignum_montmul_p521_alt.S` | `d04472339792c33110301f739e1d6e7ff4c3ae5a` | `72` B (`CFI_DEC_RSP(72)` L80) | `CFI_INC_RSP(72)` L333 |
| `x86/p521/bignum_montsqr_p521.S` | `c53abd60cdb2fe627e6f88e1094f55824f7e2505` | `64` B (`CFI_DEC_RSP(64)` L73) | `CFI_INC_RSP(64)` L309 |
| `x86/p521/bignum_montsqr_p521_alt.S` | `f7944a6ba508903cab03c94dff6fec04ec6e6c16` | `72` B (`CFI_DEC_RSP(72)` L108) | `CFI_INC_RSP(72)` L322 |
| `arm/p521/bignum_mul_p521.S` | `0f3d8512c5099152b4d7f737a3c7b8c549856f6a` | `80` B (`CFI_DEC_SP(80)` L727) | `CFI_INC_SP(80)` L1396 |
| `arm/p521/bignum_mul_p521_alt.S` | `0d6883a39e1154e6bb92624abe40a51f19c03bb5` | `64` B (`CFI_DEC_SP(64)` L81) | `CFI_INC_SP(64)` L526 |
| `arm/p521/bignum_montmul_p521.S` | `dd4aabe3e14485359daa50a34319e203e8baf74b` | `80` B (`CFI_DEC_SP(80)` L739) | `CFI_INC_SP(80)` L1412 |
| `arm/p521/bignum_montmul_p521_alt.S` | `8dce747975fc8af7207ff773091f96d5ce565042` | `64` B (`CFI_DEC_SP(64)` L86) | `CFI_INC_SP(64)` L547 |

## Attribution

- `awslabs/s2n-bignum` at commit `662afc22c16f59e8c75d58b126958dc07be496a3` (`PIN-EXT-ext-s2n-bignum-p521`), `Apache-2.0 OR ISC OR MIT-0`, `LICENSE`.
- `aws/aws-lc` at commit `3b08e1a903935429bbcaeb7d7f16f137b216406e` (`PIN-EXT-ext-aws-lc-p521`), `Apache-2.0 OR ISC`, `LICENSE`. No upstream files are included in this repository.

## Untrusted sources consulted

- `awslabs/s2n-bignum` at `662afc22c16f59e8c75d58b126958dc07be496a3` and `aws/aws-lc` at `3b08e1a903935429bbcaeb7d7f16f137b216406e` (read as text only; no upstream code built or executed).
