---
id: "FND-088055"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "Mbed TLS ecp_mul_comb_after_precomp leaves full comb-recoded secret scalar k[] uncleansed on stack"
summary: "In Mbed-TLS/TF-PSA-Crypto 14681136, ecp_mul_comb_after_precomp allocates stack k[COMB_MAX_D+1] (262B) and parity_trick, recodes the entire 521-bit secret scalar m into k[] via ecp_comb_recode_scalar, and returns without mbedtls_platform_zeroize. Clean-room Python proves 100% inversion to m."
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
task: "TASK-059367"
lease: "LSE-094551"
targets: ["COD-ext-mbedtls-p521-ecp-p521", "IMP-ext-mbedtls-p521"]
pins:
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/ecp.c"
    blob: "929f04798d6079634e4496f946321ac4ac94de7c"
    lines: "1687-1716"
    symbol: "ecp_comb_recode_core"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/ecp.c#L1687-L1716"
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/ecp.c"
    blob: "929f04798d6079634e4496f946321ac4ac94de7c"
    lines: "2024-2117"
    symbol: "ecp_comb_recode_scalar and ecp_mul_comb_after_precomp"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/ecp.c#L2024-L2117"
links:
  - type: "about"
    target: "COD-ext-mbedtls-p521-ecp-p521"
  - type: "about"
    target: "IMP-ext-mbedtls-p521"
  - type: "cites"
    target: "FND-075079"
    note: "Prior Mbed TLS finding covering ecdsa.c data[] in deterministic ECDSA only; distinct from ecp.c ecp_mul_comb_after_precomp, which affects randomized and deterministic ECDSA, keygen, and ECDH."
  - type: "cites"
    target: "GRV-050093"
    note: "Prior null result on COD-ext-mbedtls-p521-ecp-p521 checking mbedtls_mpi_write_binary value-independence; did not audit ecp_mul_comb_after_precomp stack zeroization."
claim: "At Mbed-TLS/TF-PSA-Crypto commit 146811368f4f4bc754964def303b5775ab5eed42 (PIN-EXT-ext-mbedtls-p521, constant_time_claim: true), drivers/builtin/src/ecp.c (blob 929f04798d6079634e4496f946321ac4ac94de7c) contains only a single mbedtls_platform_zeroize call (at L554, unrelated to scalar multiplication). In ecp_mul_comb_after_precomp (L2067-2117), executed on every P-521 ECDSA signing ([k]G), key generation ([d]G), and ECDH ([d]P) operation, the function allocates stack variables unsigned char parity_trick (L2079) and unsigned char k[COMB_MAX_D + 1] (L2080, where COMB_MAX_D = (MBEDTLS_ECP_MAX_BITS + 1) / 2 at L1635, giving 262 bytes for P-521). ecp_comb_recode_scalar (L2024-2058) zeroes its internal MPIs M and mm via mbedtls_mpi_free (L2054-2055) after writing the complete signed-comb recoding of M = (m if odd else N - m) into k[0..d] via ecp_comb_recode_core (L1687-1716); ecp_mul_comb_core (L1946-1951) receives const unsigned char x[] read-only; and ecp_mul_comb_after_precomp exits at cleanup: return ret (L2115-2116) without calling mbedtls_platform_zeroize on k or parity_trick. Clean-room Python 3 verification confirms that (k[0..d], parity_trick) deterministically inverts to the exact 521-bit secret scalar m across all tested odd/even scalars for both P-521 base-point (w=6, d=87) and arbitrary-point (w=5, d=105) multiplications."
severity_argument: "Low per policy/severity.yaml low row: recovering stale stack memory requires a separate memory-disclosure primitive. Above informational because a constant-time embedded/hardware-wallet scalar-multiplication routine explicitly frees/zeroes its temporary MPIs M and mm yet leaves the full bijective signed-comb encoding k[0..d] and parity_trick of every 521-bit ECDSA nonce or ECDH/keygen private key uncleansed on the stack, matching accepted findings FND-075079, FND-080847, and FND-087413."
assumptions:
  - "Static read-only inspection of Mbed-TLS/TF-PSA-Crypto commit 146811368f4f4bc754964def303b5775ab5eed42 plus clean-room Python 3 stdlib comb-recoding inversion proof; no upstream code was built or executed (protocol F2)."
  - "Recovery of stale stack memory requires a separate out-of-bounds read, uninitialized-stack read, or crash dump after scalar multiplication returns."
evidence: "Static read with recomputed git blob SHA-1: drivers/builtin/src/ecp.c (929f04798d6079634e4496f946321ac4ac94de7c, 3478 lines, sole mbedtls_platform_zeroize at L554), L1635 (COMB_MAX_D = (MBEDTLS_ECP_MAX_BITS+1)/2), L1687-1716 (ecp_comb_recode_core), L1946-1951 (ecp_mul_comb_core takes const unsigned char x[]), L2024-2058 (ecp_comb_recode_scalar zeroes M/mm via mbedtls_mpi_free at L2054-2055), L2067-2117 (ecp_mul_comb_after_precomp stack k[COMB_MAX_D+1] at L2080, parity_trick at L2079, cleanup: return ret at L2115-2116 with zero zeroization). Clean-room Python 3 script verified exact bit-for-bit scalar recovery m == invert_comb_recode(k, parity_trick, d, w, N521) on 6 boundary and random 521-bit scalars for both (w=6, d=87) and (w=5, d=105)."
finder_confidence: 0.97
prior_art: "Distinct from FND-075079 (which covered only drivers/builtin/src/ecdsa.c data[] in deterministic ECDSA) and GRV-050093 (which checked mbedtls_mpi_write_binary value-independence). Patching ecdsa.c alone still leaves the full comb-recoded secret scalar k[COMB_MAX_D+1] and parity_trick uncleansed in ecp_mul_comb_after_precomp on every randomized ECDSA, deterministic ECDSA, keygen, and ECDH call. Checked all merged findings and open PRs: zero duplicates."
follow_ups: []
---

# Mbed TLS ecp_mul_comb_after_precomp leaves full comb-recoded secret scalar k[] uncleansed on stack

## What the text says

Mbed TLS performs constant-time short-Weierstrass scalar multiplication using a signed comb method: `ecp_comb_recode_scalar` converts the secret scalar `m` into an odd integer `M` (recording a parity flag), recodes `M` into signed comb digits `k[0..d]`, frees and zeroes its temporary `M` and `mm` big integers, and passes `k` to `ecp_mul_comb_core`.

## The issue

This finding is about Mbed TLS / TF-PSA-Crypto's P-521 scalar multiplication, not SHRINCS itself. Although `ecp_comb_recode_scalar` zeroes its internal big-integer copies of the scalar, its caller `ecp_mul_comb_after_precomp` declares `unsigned char k[COMB_MAX_D + 1]` and `unsigned char parity_trick` on the stack, passes `k` as `const` to `ecp_mul_comb_core`, and returns at `cleanup:` without calling `mbedtls_platform_zeroize` on either variable.

## Does it matter

The recoded byte array `k[0..d]` together with `parity_trick` is a deterministic, bijective encoding of every bit of the 521-bit secret scalar `m`. A separate stale-stack read or crash dump after signing, key generation, or ECDH can directly reconstruct the entire ECDSA nonce (yielding the long-term private key from one signature) or the full ECDH private key.

## What would fix it

Call `mbedtls_platform_zeroize(k, sizeof(k))` and `mbedtls_platform_zeroize(&parity_trick, sizeof(parity_trick))` in the `cleanup:` block of `ecp_mul_comb_after_precomp` before returning.

## Words I introduce

- **stale stack**: stack memory left behind after a function returns, readable until overwritten by subsequent calls.

---

## Technical analysis and evidence

All files were inspected read-only at `Mbed-TLS/TF-PSA-Crypto@146811368f4f4bc754964def303b5775ab5eed42` (`PIN-EXT-ext-mbedtls-p521`); no upstream code was built or executed (protocol F2).

1. **Unzeroed stack allocation (`drivers/builtin/src/ecp.c`, blob `929f04798d6079634e4496f946321ac4ac94de7c`):**
   - L1635 defines `COMB_MAX_D = (MBEDTLS_ECP_MAX_BITS + 1) / 2` (261 for P-521, so `k[COMB_MAX_D + 1]` is 262 bytes).
   - `ecp_comb_recode_scalar` (L2024–2058) computes `M = m` (if odd) or `N - m` (if even, `*parity_trick = 1`), calls `ecp_comb_recode_core(k, d, w, &M)` (L1687–1716), and zeroes `mm` and `M` via `mbedtls_mpi_free` at L2054–2055.
   - `ecp_mul_comb_after_precomp` (L2067–2117) allocates `parity_trick` (L2079) and `k[COMB_MAX_D + 1]` (L2080), passes `k` as `const unsigned char x[]` to `ecp_mul_comb_core` (L1946–1951, L2095), and exits at `cleanup: return ret;` (L2115–2116) with zero calls to `mbedtls_platform_zeroize`. The only `mbedtls_platform_zeroize` call in `ecp.c` is at L554.
2. **Clean-room Python 3 exact inversion proof:**
   - Reimplemented `ecp_comb_recode_core` and `ecp_comb_recode_scalar` in Python 3 stdlib and inverted `(k[0..d], parity_trick)` via `M = sum_{i=0}^{d} (-1)^(k[i] >> 7) * sum_{j=0}^{w-1} (((k[i] & 0x7f) >> j) & 1) * 2^(i + d*j)` and `m = (N - M) if parity_trick else M`.
   - Verified 100% bit-exact recovery on 6 odd/even boundary and random 521-bit scalars (`1`, `2`, `N-2`, `N-1`, and two 521-bit scalars) for both P-521 base-point (`w = 6, d = 87`) and arbitrary-point (`w = 5, d = 105`) comb parameters.

## Attribution

- `Mbed-TLS/TF-PSA-Crypto` at commit `146811368f4f4bc754964def303b5775ab5eed42` (`PIN-EXT-ext-mbedtls-p521`), `Apache-2.0 OR GPL-2.0-or-later`, `LICENSE`. No upstream files are included in this repository.

## Untrusted sources consulted

- `Mbed-TLS/TF-PSA-Crypto` at `146811368f4f4bc754964def303b5775ab5eed42`: `drivers/builtin/src/ecp.c` (read as text only; no upstream code built or executed).
