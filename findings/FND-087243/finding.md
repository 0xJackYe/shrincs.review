---
id: "FND-087243"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "BoringSSL ecdsa_sign_fixed and ecdsa_sign_impl leave nonce k, k^-1*R, and SHA-512 key buffer uncleansed"
summary: "In BoringSSL 7ed38a89, ecdsa_sign_fixed and ecdsa_sign_impl never call OPENSSL_cleanse on stack EC_SCALAR k (secret nonce), EC_SCALAR tmp (k^-1*R), additional_data[64], or SHA512_CTX sha (whose buffer retains all 72 bytes of a P-521 private key for digests <= 39 bytes)."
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
task: "TASK-058247"
lease: "LSE-093614"
targets: ["COD-ext-boringssl-p521-ec-p521", "IMP-ext-boringssl-p521"]
pins:
  - pin: "PIN-EXT-ext-boringssl-p521"
    path: "crypto/fipsmodule/ecdsa/ecdsa.cc.inc"
    blob: "ce0dae2b0892d706debee4a8c4a3cc21fea76877"
    lines: "120-288"
    symbol: "ecdsa_sign_impl and bssl::ecdsa_sign_fixed"
    permalink: "https://github.com/google/boringssl/blob/7ed38a89a1a489d77f5d1de84c68b0e14d427f4b/crypto/fipsmodule/ecdsa/ecdsa.cc.inc#L120-L288"
  - pin: "PIN-EXT-ext-boringssl-p521"
    path: "crypto/fipsmodule/ec/internal.h"
    blob: "96eaea72cad257eb78b2662f189d93ead66a0238"
    lines: "52-57"
    symbol: "EC_SCALAR POD struct definition"
    permalink: "https://github.com/google/boringssl/blob/7ed38a89a1a489d77f5d1de84c68b0e14d427f4b/crypto/fipsmodule/ec/internal.h#L52-L57"
sources:
  - url: "https://github.com/google/boringssl/blob/7ed38a89a1a489d77f5d1de84c68b0e14d427f4b/crypto/fipsmodule/sha/sha512.cc.inc#L171-L211"
    accessed: "2026-12-17"
links:
  - type: "about"
    target: "COD-ext-boringssl-p521-ec-p521"
  - type: "about"
    target: "IMP-ext-boringssl-p521"
  - type: "cites"
    target: "FND-075080"
    note: "Accepted sibling finding on AWS-LC's BoringSSL fork for SHA512_CTX/additional_data residue; unlike AWS-LC, upstream BoringSSL also omits OPENSSL_cleanse on EC_SCALAR k and EC_SCALAR tmp (k^-1*R)."
  - type: "cites"
    target: "GRV-057215"
    note: "Verified that AWS-LC explicitly cleanses k on every exit of ECDSA_do_sign and tmp at ecdsa.c L205; upstream BoringSSL omits both."
  - type: "cites"
    target: "GRV-049975"
    note: "Prior null result on COD-ext-boringssl-p521-ec-p521 covering ec_point_mul_no_self_test constant-time dispatch; did not audit ECDSA signing stack cleansing."
claim: "At google/boringssl commit 7ed38a89a1a489d77f5d1de84c68b0e14d427f4b (PIN-EXT-ext-boringssl-p521, constant_time_claim: true), crypto/fipsmodule/ecdsa/ecdsa.cc.inc (blob ce0dae2b0892d706debee4a8c4a3cc21fea76877) never calls OPENSSL_cleanse anywhere in the file. In bssl::ecdsa_sign_fixed (L211-288), EC_SCALAR is a plain POD struct with no destructor (crypto/fipsmodule/ec/internal.h blob 96eaea72 L55-57), yet: (1) the per-signature secret nonce EC_SCALAR k allocated at L262 and marked CONSTTIME_SECRET(k.words, sizeof(k.words)) at L269 is passed by const pointer to ecdsa_sign_impl (L272-273) and left uncleansed on every exit at out: return ret (L285-288); (2) inside ecdsa_sign_impl (L120-182), stack EC_SCALAR tmp (L154) holds the Montgomery-scaled nonce inverse k^-1 * R mod n (ec_scalar_inv0_montgomery L165, ec_scalar_from_montgomery L166) and is left uncleansed on return at L170 and L181; (3) SHA512_CTX sha (L247) hashes priv_key->words (72 bytes for P-521 on 64-bit) followed by digest into uint8_t additional_data[64] (L248-252), and sha512_final_impl (crypto/fipsmodule/sha/sha512.cc.inc blob 164a80e8 L182-211) only zero-pads bytes p+n..p+111 without cleansing sha->p[0..n-1], leaving all 72 bytes of the P-521 private key intact in sha.p for any digest <= 39 bytes (including SHA-256: 72 + 32 = 104 <= 111 bytes) alongside uncleansed additional_data[64]. Recovering stale stack k or tmp = k^-1 * R mod n from a single P-521 signature (r, s) algebraically recovers the long-term private key d = r^-1 * (k*s - m) mod n."
severity_argument: "Low per policy/severity.yaml low row: exploiting stale stack memory requires a separate memory-disclosure primitive. Above informational because a FIPS-module constant-time ECDSA signing routine leaves the exact per-signature nonce k, its Montgomery inverse k^-1*R (either of which yields full private-key recovery from one signature), and the raw 72-byte P-521 private key inside SHA512_CTX.p for <=39-byte digests uncleansed on the stack, matching accepted precedent FND-075080 and FND-084759."
assumptions:
  - "Static read-only inspection of google/boringssl commit 7ed38a89a1a489d77f5d1de84c68b0e14d427f4b plus clean-room Python 3 stdlib algebraic verification; no upstream code was built or executed (protocol F2)."
  - "Exploitation requires a separate out-of-bounds read, uninitialized-stack read, or crash-dump disclosure reading stale stack frames after signing returns."
evidence: "Static read with recomputed git blob SHA-1s: crypto/fipsmodule/ecdsa/ecdsa.cc.inc (ce0dae2b0892d706debee4a8c4a3cc21fea76877) L120-182 (ecdsa_sign_impl: unzeroed EC_SCALAR tmp = k^-1*R at L154, L165-167, returns L170/L181), L211-288 (ecdsa_sign_fixed: unzeroed SHA512_CTX sha and additional_data[64] at L247-252, unzeroed EC_SCALAR k marked CONSTTIME_SECRET at L262/L269, returns L285-288; zero OPENSSL_cleanse calls in file); crypto/fipsmodule/ec/internal.h (96eaea72cad257eb78b2662f189d93ead66a0238) L55-57 (EC_SCALAR POD struct without destructor); crypto/fipsmodule/sha/sha512.cc.inc (164a80e8fe25b996f8ecc7a11fc78915b6576daa) L171-211 (sha512_final_impl pads p+n..p+111 only, leaving sha->p[0..n-1] uncleansed). Clean-room Python 3 script verified d = r^-1*(k*s - m) mod n recovery from both k and tmp = k^-1 * 2^576 mod n over P-521 order n, and confirmed 72 + 32 = 104 <= 111 bytes fits in a single SHA-512 block."
finder_confidence: 0.96
prior_art: "First finding on PIN-EXT-ext-boringssl-p521. Extends prior COD-ext-boringssl-p521-ec-p521 record GRV-049975 (which checked ec_point_mul_no_self_test constant-time dispatch only) to ECDSA signing stack cleansing. Contrasts with AWS-LC (FND-075080, GRV-057215), which explicitly cleanses k and tmp while upstream BoringSSL omits OPENSSL_cleanse on all four stack secrets (k, tmp, sha, additional_data). Checked merged findings and open PRs: zero duplicates."
follow_ups: []
---

# BoringSSL ecdsa_sign_fixed and ecdsa_sign_impl leave nonce k, k^-1*R, and SHA-512 key buffer uncleansed

## What the text says

BoringSSL's FIPS-module ECDSA signing path hashes the private key and digest with SHA-512 into RBG additional data, generates a secret nonce `k`, marks `k` as constant-time secret, and computes `(r, s)` in Montgomery form.

## The issue

This finding is about BoringSSL's P-521 ECDSA signing code, not SHRINCS itself. Neither `ecdsa_sign_fixed` nor `ecdsa_sign_impl` calls `OPENSSL_cleanse`, and `EC_SCALAR` is a plain struct with no destructor. Four secret stack buffers therefore survive after every signature: the nonce `k`, its Montgomery inverse `tmp = k^-1 * R mod n`, the 64-byte `additional_data` buffer, and `SHA512_CTX sha.p`, which `BCM_sha512_final` never cleanses and which retains all 72 bytes of a P-521 private key for digests up to 39 bytes (including SHA-256).

## Does it matter

A separate stale-stack read or crash dump can recover `k` or `k^-1 * R mod n` — yielding the long-term private key from one signature — or read the raw 72-byte P-521 private key directly from `sha.p`.

## What would fix it

Call `OPENSSL_cleanse` on `k`, `sha`, and `additional_data` on every exit of `ecdsa_sign_fixed`, and on `tmp` before returning from `ecdsa_sign_impl`.

## Words I introduce

- **stale stack**: stack memory left behind after a function returns, readable until overwritten by subsequent calls.

---

## Technical analysis and evidence

All source files were inspected read-only at commit `7ed38a89a1a489d77f5d1de84c68b0e14d427f4b` (`PIN-EXT-ext-boringssl-p521`); no upstream code was built or executed (protocol F2).

1. **`EC_SCALAR` has no zeroizing destructor (`crypto/fipsmodule/ec/internal.h`, blob `96eaea72cad257eb78b2662f189d93ead66a0238`, L55–57):**
   ```cpp
   typedef struct {
     BN_ULONG words[EC_MAX_WORDS];
   } EC_SCALAR;
   ```
2. **Unzeroed secret nonce `k`, `SHA512_CTX sha`, and `additional_data` (`crypto/fipsmodule/ecdsa/ecdsa.cc.inc`, blob `ce0dae2b0892d706debee4a8c4a3cc21fea76877`, L211–288):**
   - L247–252 allocate `SHA512_CTX sha;` and `uint8_t additional_data[SHA512_DIGEST_LENGTH];`, update `sha` with `priv_key->words` (`order->width * sizeof(BN_ULONG)` = `9 * 8 = 72` bytes for P-521 on 64-bit) and `digest`, and call `BCM_sha512_final(additional_data, &sha)`.
   - L262–276 allocate `EC_SCALAR k;`, draw the nonce via `ec_random_nonzero_scalar(group, &k, additional_data)`, mark `CONSTTIME_SECRET(k.words, sizeof(k.words))` at L269, pass `const EC_SCALAR *k` to `ecdsa_sign_impl`, and jump to `out:` (L285–288), which calls only `FIPS_service_indicator_unlock_state(); return ret;`.
   - Zero occurrences of `OPENSSL_cleanse` exist anywhere in `ecdsa.cc.inc` (the test-only helper `ecdsa_sign_fixed_with_nonce_for_known_answer_test` at L184–209 likewise leaves stack `EC_SCALAR k` uncleansed).
3. **Unzeroed `tmp = k^-1 * R mod n` (`ecdsa.cc.inc`, L120–182):**
   - L154 declares `EC_SCALAR tmp;`. L165–166 compute `ec_scalar_inv0_montgomery(group, &tmp, k)` (`k^-1 * R^2`) followed by `ec_scalar_from_montgomery(group, &tmp, &tmp)` (`k^-1 * R`), and L167 passes `&tmp` as a `const` operand to `ec_scalar_mul_montgomery(group, &s, &s, &tmp)`.
   - Both exits (L170 and L181) return without cleansing `tmp`.
4. **`BCM_sha512_final` does not cleanse `sha->p` (`crypto/fipsmodule/sha/sha512.cc.inc`, blob `164a80e8fe25b996f8ecc7a11fc78915b6576daa`, L171–211):**
   - `sha512_final_impl` (L182–211) writes `0x80` at `p[n]`, zero-pads only `p + n` through `p + 111` (L189/L194), writes the 16-byte bit length at `p + 112..127`, compresses the final block, and copies `sha->h` to `out`. Bytes `sha->p[0..71]` (the full P-521 private key) remain untouched whenever `72 + digest_len + 1 <= 112`, i.e., `digest_len <= 39` bytes (e.g., SHA-256 = 32 bytes -> 104 bytes total).
5. **Clean-room algebraic recovery check (Python 3 stdlib):**
   - Over P-521 order `n = 0x01ff...91386409`, verified both `d = r^-1 * (k * s - m) mod n` from stale `k` and `k^-1 = tmp * R^-1 mod n` (`R = 2^576` on 64-bit) -> `d = r^-1 * (s * (k^-1)^-1 - m) mod n` recover the exact private key `d` from a single signature `(r, s)`.
6. **Relation to prior work (`FND-075080`, `GRV-057215`):**
   - `GRV-057215` documented that AWS-LC (which forked BoringSSL) explicitly cleanses `k` on every exit of `ECDSA_do_sign` and cleanses `tmp` (`k^-1`) at `ecdsa.c` L205, leaving only `SHA512_CTX`/`additional_data` (`FND-075080`, accepted `low`). Upstream BoringSSL (`PIN-EXT-ext-boringssl-p521`) omits cleansing on all four stack secrets (`k`, `tmp`, `sha`, `additional_data`).

## Attribution

- `google/boringssl` at commit `7ed38a89a1a489d77f5d1de84c68b0e14d427f4b` (`PIN-EXT-ext-boringssl-p521`), `Apache-2.0`, `LICENSE`. No upstream files are included in this repository.

## Untrusted sources consulted

- `google/boringssl` at `7ed38a89a1a489d77f5d1de84c68b0e14d427f4b`: `crypto/fipsmodule/ecdsa/ecdsa.cc.inc`, `crypto/fipsmodule/ec/internal.h`, `crypto/fipsmodule/sha/sha512.cc.inc` (read as text only; no upstream code built or executed).
