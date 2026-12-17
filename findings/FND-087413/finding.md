---
id: "FND-087413"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "BoringSSL ec_GFp_mont_mul and ec_point_mul_no_self_test leave P-521 scalars and window state uncleansed"
summary: "In BoringSSL 7ed38a89, ec_GFp_mont_mul (the sole P-521 scalar-mul path) never calls OPENSSL_cleanse on stack precomp[32] (6,912B), tmp ([scalar & 0x1f]*P), or window (scalar & 0x1f), and ec_point_mul_no_self_test leaves stack EC_SCALAR copies of g_scalar and p_scalar uncleansed."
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
task: "TASK-058487"
lease: "LSE-093794"
targets: ["COD-ext-boringssl-p521-ec-p521", "IMP-ext-boringssl-p521"]
pins:
  - pin: "PIN-EXT-ext-boringssl-p521"
    path: "crypto/fipsmodule/ec/simple_mul.cc.inc"
    blob: "baff127afdefab53d062b35561964ae3f419261e"
    lines: "29-87"
    symbol: "bssl::ec_GFp_mont_mul and bssl::ec_GFp_mont_mul_base"
    permalink: "https://github.com/google/boringssl/blob/7ed38a89a1a489d77f5d1de84c68b0e14d427f4b/crypto/fipsmodule/ec/simple_mul.cc.inc#L29-L87"
  - pin: "PIN-EXT-ext-boringssl-p521"
    path: "crypto/fipsmodule/ec/ec.cc.inc"
    blob: "e17200e9327e613b1114a0478ab9f89063c053a7"
    lines: "725-793"
    symbol: "bssl::ec_point_mul_no_self_test and EC_POINT_mul"
    permalink: "https://github.com/google/boringssl/blob/7ed38a89a1a489d77f5d1de84c68b0e14d427f4b/crypto/fipsmodule/ec/ec.cc.inc#L725-L793"
  - pin: "PIN-EXT-ext-boringssl-p521"
    path: "crypto/fipsmodule/ec/internal.h"
    blob: "96eaea72cad257eb78b2662f189d93ead66a0238"
    lines: "41-57"
    symbol: "EC_MAX_WORDS and EC_SCALAR POD struct"
    permalink: "https://github.com/google/boringssl/blob/7ed38a89a1a489d77f5d1de84c68b0e14d427f4b/crypto/fipsmodule/ec/internal.h#L41-L57"
links:
  - type: "about"
    target: "COD-ext-boringssl-p521-ec-p521"
  - type: "about"
    target: "IMP-ext-boringssl-p521"
  - type: "cites"
    target: "GRV-049975"
    note: "Audited BoringSSL ec_point_mul_no_self_test and ec_GFp_mont_mul for constant-time dispatch only; did not audit stack cleansing of EC_SCALAR copies or precomp/tmp/window."
  - type: "cites"
    target: "FND-081530"
    note: "Accepted sibling finding for AWS-LC ec_point_mul_no_self_test unzeroed stack EC_SCALAR copies; upstream BoringSSL has the identical omission in ec.cc.inc."
  - type: "cites"
    target: "FND-080847"
    note: "Accepted sibling finding for AWS-LC P-521 scalar multiplication stack residue; BoringSSL ec_GFp_mont_mul leaves its 6,912B precomp[32] table and final 5-bit window point tmp uncleansed."
claim: "At google/boringssl commit 7ed38a89a1a489d77f5d1de84c68b0e14d427f4b (PIN-EXT-ext-boringssl-p521, constant_time_claim: true), neither crypto/fipsmodule/ec/simple_mul.cc.inc (blob baff127afdefab53d062b35561964ae3f419261e) nor crypto/fipsmodule/ec/ec.cc.inc (blob e17200e9327e613b1114a0478ab9f89063c053a7) calls OPENSSL_cleanse anywhere. First, bssl::ec_GFp_mont_mul (simple_mul.cc.inc L29-82, called by ec_GFp_mont_mul_base L84-87 as the sole P-521 scalar-multiplication path for ECDSA signing [k]G, keygen [d]G, and ECDH [d]P) allocates stack EC_JACOBIAN precomp[32] (32 * 3 * 9 * 8 = 6,912 bytes on 64-bit, where EC_MAX_WORDS = 9 at internal.h L41-42), uint8_t window (L57-61), and EC_JACOBIAN tmp (L64-69, 216 bytes). On the final 5-bit window iteration (i = 0 of 105 windows for P-521), window equals scalar & 0x1f and tmp equals precomp[scalar & 0x1f]; returning at L82 without OPENSSL_cleanse leaves tmp, window, and precomp[32] on the stack, allowing a stale-stack reader to match tmp against adjacent precomp[0..31] and directly recover the 5 least-significant bits (scalar & 0x1f) of every ECDSA nonce k or private key d. Second, bssl::ec_point_mul_no_self_test / EC_POINT_mul (ec.cc.inc L725-793) copies g_scalar into stack EC_SCALAR scalar (L764-768) and p_scalar into stack EC_SCALAR scalar and EC_JACOBIAN tmp (L772-783), where EC_SCALAR is a plain POD struct with no destructor (internal.h L55-57), and returns on both success (L785) and error (L767, L776) without cleansing either scalar copy."
severity_argument: "Low per policy/severity.yaml low row: reading stale stack memory requires a separate memory-disclosure primitive. Above informational because a FIPS-module constant-time P-521 scalar-multiplication path leaves the full secret scalar copies in ec_point_mul_no_self_test and the exact 5-bit low-window point [scalar & 0x1f]*P alongside precomp[32] in ec_GFp_mont_mul uncleansed on the stack, matching accepted findings FND-081530 and FND-080847."
assumptions:
  - "Static read-only inspection of google/boringssl commit 7ed38a89a1a489d77f5d1de84c68b0e14d427f4b plus clean-room Python 3 stdlib simulation; no upstream code was built or executed (protocol F2)."
  - "Recovery of stale stack memory requires a separate out-of-bounds read, uninitialized-stack read, or crash dump after scalar multiplication returns."
evidence: "Static read with recomputed git blob SHA-1s: crypto/fipsmodule/ec/simple_mul.cc.inc (baff127afdefab53d062b35561964ae3f419261e, 274 lines, zero OPENSSL_cleanse calls) L29-87 (ec_GFp_mont_mul precomp[32], window, tmp, and ec_GFp_mont_mul_base forwarding); crypto/fipsmodule/ec/ec.cc.inc (e17200e9327e613b1114a0478ab9f89063c053a7, 1034 lines, zero OPENSSL_cleanse calls) L725-793 (ec_point_mul_no_self_test stack EC_SCALAR copies at L764, L772 and EC_JACOBIAN tmp at L773); crypto/fipsmodule/ec/internal.h (96eaea72cad257eb78b2662f189d93ead66a0238) L41-57 (EC_MAX_BYTES=66, EC_MAX_WORDS=9 on 64-bit, EC_SCALAR POD struct without destructor). Clean-room Python 3 simulation of the P-521 5-bit window loop confirmed 105 windows from i=520 down to i=0, with the final iteration leaving window == scalar & 0x1f and tmp == precomp[scalar & 0x1f]."
finder_confidence: 0.96
prior_art: "Extends GRV-049975 (which audited BoringSSL ec_point_mul_no_self_test and ec_GFp_mont_mul for constant-time dispatch only, without auditing stack cleansing). BoringSSL counterpart to accepted AWS-LC findings FND-081530 (ec_point_mul_no_self_test stack EC_SCALAR copies) and FND-080847 (P-521 scalar-mul stack residue). Distinct from our companion open BoringSSL ECDSA signing finding on crypto/fipsmodule/ecdsa/ecdsa.cc.inc (FND-087243): this finding targets simple_mul.cc.inc and ec.cc.inc, affecting ECDH, keygen, and EC_POINT_mul even if ecdsa.cc.inc is cleansed."
follow_ups: []
---

# BoringSSL ec_GFp_mont_mul and ec_point_mul_no_self_test leave P-521 scalars and window state uncleansed

## What the text says

BoringSSL's constant-time P-521 scalar multiplication computes a 32-entry table of point multiples and scans the scalar in 5-bit windows, while `EC_POINT_mul` converts caller `BIGNUM` scalars into stack `EC_SCALAR` values before dispatching to base-point and arbitrary-point multiplication.

## The issue

This finding is about BoringSSL's P-521 elliptic-curve code, not SHRINCS itself. Neither `simple_mul.cc.inc` nor `ec.cc.inc` ever calls `OPENSSL_cleanse`, and `EC_SCALAR` is a plain struct with no destructor. In `ec_GFp_mont_mul`, the 6,912-byte `precomp[32]` table, the final 5-bit `window` value (`scalar & 0x1f`), and the selected point `tmp` (`[scalar & 0x1f] * P`) remain on the stack after return. In `ec_point_mul_no_self_test`, the full stack `EC_SCALAR` copies of `g_scalar` and `p_scalar` (plus `tmp`) likewise remain uncleansed on both success and error returns.

## Does it matter

A separate stale-stack read or crash dump can recover the full secret scalar from `EC_POINT_mul`, or match `tmp` against adjacent `precomp[0..31]` after `ec_GFp_mont_mul` to obtain the bottom 5 bits of every P-521 ECDSA nonce or ECDH private key.

## What would fix it

Call `OPENSSL_cleanse` on `precomp`, `tmp`, and `window` before returning from `ec_GFp_mont_mul`, and on both `scalar` variables and `tmp` on every exit path of `ec_point_mul_no_self_test`.

## Words I introduce

- **stale stack**: stack memory left behind after a function returns, readable until overwritten by subsequent calls.

---

## Technical analysis and evidence

All files were inspected read-only at `google/boringssl@7ed38a89a1a489d77f5d1de84c68b0e14d427f4b` (`PIN-EXT-ext-boringssl-p521`); no upstream code was built or executed (protocol F2).

1. **Unzeroed 5-bit window state in `bssl::ec_GFp_mont_mul` (`crypto/fipsmodule/ec/simple_mul.cc.inc`, blob `baff127afdefab53d062b35561964ae3f419261e`, L29–87):**
   - `EC_group_p521` uses `EC_GFp_mont_method` (`ec.cc.inc` L166), whose `mul` and `mul_base` both execute `ec_GFp_mont_mul` (`ec_GFp_mont_mul_base` at L84–87 directly calls `ec_GFp_mont_mul`).
   - L36 allocates `EC_JACOBIAN precomp[32]`. With `EC_MAX_BYTES = 66` and `EC_MAX_WORDS = 9` on 64-bit (`crypto/fipsmodule/ec/internal.h` blob `96eaea72`, L41–42), each `EC_FELEM` is 72 bytes, each `EC_JACOBIAN` is 216 bytes, and `precomp[32]` occupies `6,912` bytes on the stack.
   - The loop at L50–78 processes 105 5-bit windows for P-521 (`bits = 521`, `i = 520, 515, ..., 0`). On the final iteration `i = 0` (L54–77), `window` holds `scalar & 0x1f` and `EC_JACOBIAN tmp` (L64–69, 216 bytes) holds `precomp[scalar & 0x1f]`. The function returns at L82 with zero `OPENSSL_cleanse` calls.
   - Clean-room Python 3 verification confirmed `i = 520` down to `i = 0` (105 windows) ends with `window == scalar & 0x1f` and `tmp == precomp[scalar & 0x1f]`.
2. **Unzeroed full `EC_SCALAR` copies in `bssl::ec_point_mul_no_self_test` (`crypto/fipsmodule/ec/ec.cc.inc`, blob `e17200e9327e613b1114a0478ab9f89063c053a7`, L725–793):**
   - L764 declares `EC_SCALAR scalar;` for `g_scalar`, converts via `arbitrary_bignum_to_scalar`, and returns without cleansing on error (L767) or after the block (L769).
   - L772–773 declare `EC_SCALAR scalar;` and `EC_JACOBIAN tmp;` for `p_scalar`, returning without cleansing on error (L776) or success (L785).
   - `EC_SCALAR` (`internal.h` L55–57) is a plain POD struct (`BN_ULONG words[EC_MAX_WORDS]`) with no destructor, and zero `OPENSSL_cleanse` calls exist in `ec.cc.inc`.
3. **Relation to prior work (`GRV-049975`, `FND-081530`, `FND-080847`):**
   - `GRV-049975` audited `ec_point_mul_no_self_test` and `ec_GFp_mont_mul` strictly for constant-time dispatch and incomplete-addition safety, not stack cleansing.
   - `FND-081530` and `FND-080847` documented the corresponding stack-cleansing omissions in AWS-LC; this finding establishes the distinct omissions in upstream BoringSSL's `simple_mul.cc.inc` and `ec.cc.inc`.

## Attribution

- `google/boringssl` at commit `7ed38a89a1a489d77f5d1de84c68b0e14d427f4b` (`PIN-EXT-ext-boringssl-p521`), `Apache-2.0`, `LICENSE`. No upstream files are included in this repository.

## Untrusted sources consulted

- `google/boringssl` at `7ed38a89a1a489d77f5d1de84c68b0e14d427f4b`: `crypto/fipsmodule/ec/simple_mul.cc.inc`, `crypto/fipsmodule/ec/ec.cc.inc`, `crypto/fipsmodule/ec/internal.h` (read as text only; no upstream code built or executed).
