---
id: "FND-076943"
type: "finding"
title: "aws-lc ECDSA verify accepts signatures on an EC_KEY left at infinity by failed o2i_ECPublicKey"
summary: "At aws/aws-lc 3b08e1a9, o2i_ECPublicKey on 0x00 leaves key->pub_key at infinity before returning NULL. If ignored, ECDSA_do_verify, ECDSA_verify, and EVP verify skip any infinity check and compute [u1]G + [u2]O = [u1]G, accepting r = x(kG) mod n and s = m*k^-1 mod n."
authors: [254103885]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-920112"
lease: "LSE-081943"
finding_type: "impl-bug"
claim: "At aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e, when o2i_ECPublicKey (crypto/ec_extra/ec_asn1.c lines 553-577) receives the 1-byte infinity encoding 0x00, it decodes infinity directly into key->pub_key via EC_POINT_oct2point and returns NULL without restoring or clearing key->pub_key; if a caller ignores that NULL return, ECDSA_do_verify, ECDSA_verify, EVP_PKEY_verify, and EVP_DigestVerify* perform no infinity check on key->pub_key, evaluate [u1]G + [u2]O = [u1]G inside ec_point_mul_scalar_public (including P-521's ec_GFp_nistp521_point_mul_public), and accept any forged signature (r = x(kG) mod n, s = m * k^-1 mod n) for any nonzero message scalar m."
targets:
  - "COD-ext-aws-lc-p521-group"
  - "IMP-ext-aws-lc-p521"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: the defect relies on a caller ignoring the NULL return value of legacy o2i_ECPublicKey after a 0x00 input, so an ordinary caller that checks o2i_ECPublicKey's return value never leaves an infinity point in EC_KEY; it is a defence-in-depth failure because oct.c explicitly resets failed decodes via ec_set_to_safe_point while o2i_ECPublicKey and ECDSA verification leave an unguarded path open."
assumptions:
  - "The caller creates or reuses an EC_KEY with a group (e.g. NIST P-521), passes the 1-byte buffer 0x00 to o2i_ECPublicKey, and ignores the NULL return value before calling ECDSA_do_verify, ECDSA_verify, EVP_PKEY_verify, or EVP_DigestVerifyFinal/EVP_DigestVerify."
  - "The digest maps via digest_to_scalar to a nonzero scalar m mod n, which holds for virtually every message."
  - "Static reading of aws/aws-lc at commit 3b08e1a903935429bbcaeb7d7f16f137b216406e plus clean-room Python arithmetic over P-521 parameters; no upstream C code was compiled or executed."
evidence: "Inspected pinned and sibling files at aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e: crypto/fipsmodule/ec/ec.c (blob 48aa4c00fa08c3c718f8f5919bba796dfbbc16ee, L876-890 ec_point_mul_scalar_public and L1084-1093 ec_set_to_safe_point), crypto/fipsmodule/ec/p521.c (blob de08f4e0f93c86e37b804bd96749efac50917b8f, L438-456 ec_GFp_nistp521_point_mul_public), crypto/ec_extra/ec_asn1.c (blob bd139d70c175a3783be09cf1a0311a8ec64f0992, L553-577 o2i_ECPublicKey), crypto/fipsmodule/ec/oct.c (blob 09ace5dad0bd446c41dda3942f6268ae9a52883d, L127-159 ec_GFp_simple_oct2point), crypto/fipsmodule/ecdsa/ecdsa.c (blob 45eab90cfe3dd97a73374365c22770a219093f8e, L103-155 and L364-391), crypto/fipsmodule/ec/ec_nistp.c (blob 0296c3c76a8c7aa1da9af296ae324f5dab6be7b7, L140-260 and L674-771), crypto/fipsmodule/ec/wnaf.c (blob 0c0b070c27e88312a05ff58a9636edc02c608b1f, L124-206), crypto/fipsmodule/ec/ec_montgomery.c (blob a474bebd62d19f788f90eb6f1b044387478de541, L161-270 and L372-416), crypto/fipsmodule/ec/simple.c (blob b9fceb074c1781bfab7b15cd2619e898ecbf9daa, L243-254), crypto/fipsmodule/evp/p_ec.c (blob 06cfc5fed8bfe6dc90e0e0dc4db10a1b6429672a, L84-87), crypto/fipsmodule/evp/evp.c (blob e1be89830799f287585ae91e5f50e6341edb35d9, L479-497), crypto/fipsmodule/evp/evp_ctx.c (blob c90a9973111b76f5f714eed6022cd80b5a3b7d87, L229-241), and crypto/fipsmodule/evp/digestsign.c (blob dc3ad4b60f6b3e000089d3e4206c2aa3fffa5e06, L193-290). Clean-room Python arithmetic confirms that for P-521 message 'test' (SHA-512), r = Gx mod n and s = m mod n satisfy u1 = 1 and [1]G + [u2]O = G."
finder_confidence: 0.99
prior_art: "Follows up GRV-048119 (which showed o2i_ECPublicKey on 0x00 leaves infinity in key->pub_key and asked what ECDSA_do_verify, ECDSA_verify, EVP_PKEY verification and ECDH_compute_key do next) and builds on GRV-047699 (which established that ECDSA verification performs no point check of its own and relies on input setters rejecting invalid points). MCP duplicate_check on 2026-12-17 returned duplicate=false (nearest 0.500 to LEAD-auto-GRV-048119-1, 0.190 to TASK-047035)."
pins:
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/ec.c"
    blob: "48aa4c00fa08c3c718f8f5919bba796dfbbc16ee"
    lines: "876-890"
    symbol: "ec_point_mul_scalar_public"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/ec.c#L876-L890"
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/ec.c"
    blob: "48aa4c00fa08c3c718f8f5919bba796dfbbc16ee"
    lines: "1084-1093"
    symbol: "ec_set_to_safe_point"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/ec.c#L1084-L1093"
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/p521.c"
    blob: "de08f4e0f93c86e37b804bd96749efac50917b8f"
    lines: "438-456"
    symbol: "ec_GFp_nistp521_point_mul_public"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L438-L456"
links:
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "about"
    target: "IMP-ext-aws-lc-p521"
  - type: "cites"
    target: "GRV-048119"
  - type: "cites"
    target: "GRV-047699"
follow_ups: []
---

## What the text says

In `aws/aws-lc`, `ec_set_to_safe_point` in `crypto/fipsmodule/ec/ec.c` (lines 1084-1093) overwrites an `EC_POINT` with the group generator on failed decodes, defending against callers that ignore failure returns. Both `EC_KEY_set_public_key` and `o2i_ECPublicKey` forbid the point at infinity.

## The issue

This finding concerns the external library `aws/aws-lc`, not the SHRINCS specification itself. When `o2i_ECPublicKey` in `ec_asn1.c` (lines 553-577) receives `0x00`, it decodes infinity into the key's public point and returns null without clearing or resetting it. None of `ECDSA_do_verify`, `ECDSA_verify`, `EVP_PKEY_verify`, or `EVP_DigestVerify` checks for infinity. `ecdsa_do_verify_no_self_test` passes that infinity point directly to `ec_point_mul_scalar_public` (`ec.c` lines 876-890) and `ec_GFp_nistp521_point_mul_public` (`p521.c` lines 438-456), which computes the generator term cleanly and returns `1` for any signature matching `(m / s) * G`.

## Does it matter

Callers that check `o2i_ECPublicKey` against null are safe, but callers ignoring the error accept trivial forged signatures without a private key.

## What would fix it

Decode into a temporary point in `o2i_ECPublicKey` before modifying the key (or reset via `ec_set_to_safe_point`), and reject infinity inside `ecdsa_do_verify_no_self_test`.

## Words I introduce

None.

## Detailed technical analysis

### 1. Why `o2i_ECPublicKey` leaves infinity in `key->pub_key`

At `aws/aws-lc` commit `3b08e1a903935429bbcaeb7d7f16f137b216406e`, `crypto/fipsmodule/ec/oct.c` (blob `09ace5dad0bd446c41dda3942f6268ae9a52883d`) shows the intended defensive invariant:

- When `ec_point_from_uncompressed` or `ec_point_from_hybrid` fails (lines 141-159), `ec_GFp_simple_oct2point` calls `ec_set_to_safe_point(group, &point->raw)` (which copies `group->generator.raw` when `group->has_order` holds, `crypto/fipsmodule/ec/ec.c` lines 1084-1093) with the explicit comment `"In the event of an error, defend against the caller not checking the return value by setting a known safe value."`
- However, lines 127-134 of `oct.c` accept a 1-byte `0x00` octet string as a valid encoding of infinity, calling `ec_GFp_simple_point_set_to_infinity(group, &point->raw)` (which zeroes `X`, `Y`, `Z` in `crypto/fipsmodule/ec/simple.c` lines 81-98) and returning `1`.
- `o2i_ECPublicKey` (`crypto/ec_extra/ec_asn1.c`, blob `bd139d70c175a3783be09cf1a0311a8ec64f0992`, lines 553-577) operates in-place on `ret = *keyp`: it allocates `ret->pub_key` if `NULL` (lines 561-564), calls `EC_POINT_oct2point(ret->group, ret->pub_key, *inp, len, NULL)` (line 565, which succeeds on `0x00` and sets `ret->pub_key` to infinity), and only then checks `EC_POINT_is_at_infinity(ret->group, ret->pub_key)` (lines 569-572), returning `NULL` without restoring a prior key, freeing `ret->pub_key`, or resetting it via `ec_set_to_safe_point`.

### 2. Every ECDSA and EVP verification entry point proceeds without an infinity check

Tracing every verification entry point from the public API down to field/curve arithmetic confirms none rejects infinity:

| API entry point | File & lines | Key checks performed | Behaviour on `pub_key = O` |
|---|---|---|---|
| `ECDSA_do_verify` | `crypto/fipsmodule/ecdsa/ecdsa.c` L150-155, L103-148 | Only `group == NULL \|\| pub_key == NULL \|\| sig == NULL`; scalar bounds `0 < r, s < n` | Computes `[u1]G + [u2]O = [u1]G`; returns `1` iff `x([u1]G) mod n == r` |
| `ECDSA_verify` | `crypto/fipsmodule/ecdsa/ecdsa.c` L364-391 | Parses DER `(r, s)` and re-encodes identically, then calls `ECDSA_do_verify` | Identical to `ECDSA_do_verify`; accepts forged DER signatures |
| `EVP_PKEY_set1_EC_KEY` / `EVP_PKEY_assign_EC_KEY` | `crypto/fipsmodule/evp/evp.c` L479-497 | `key == NULL` only | Wraps the infinity `EC_KEY` into `EVP_PKEY` without calling `EC_KEY_check_key` |
| `EVP_PKEY_verify` | `crypto/fipsmodule/evp/evp_ctx.c` L229-241; `evp/p_ec.c` L84-87 | `pkey_ec_verify` calls `ECDSA_verify(0, tbs, tbslen, sig, siglen, ctx->pkey->pkey.ec)` | No extra check; accepts forged signatures |
| `EVP_DigestVerifyFinal` / `EVP_DigestVerify` | `crypto/fipsmodule/evp/digestsign.c` L193-219, L260-290 | Hashes input and calls `EVP_PKEY_verify`; on `ret > 0`, updates FIPS indicator | No extra check; accepts forged signatures and marks approved |

Inside `ecdsa_do_verify_no_self_test` (`ecdsa.c` lines 136-147), `ec_point_mul_scalar_public(group, &point, &u1, &pub_key->raw, &u2)` (`ec.c` lines 876-890) dispatches to the group's public double-multiplication implementation, none of which fail or reject `pub_key = O`:

1. **NIST P-521 (`EC_GFp_nistp521_method`, `p521.c` L438-456 -> `ec_nistp.c` L674-771):**
   `ec_GFp_nistp521_point_mul_public` converts `p = (0, 0, 0)` into 58-bit/29-bit limbs `(0, 0, 0)` via `p521_from_generic` and calls `ec_nistp_scalar_mul_public` (`crypto/fipsmodule/ec/ec_nistp.c`, blob `0296c3c76a8c7aa1da9af296ae324f5dab6be7b7`, L674-771). There, `generate_table` computes `2*O = O` (via `p521_point_double`) and odd multiples via `p521_point_add` (`ec_nistp_point_add`, L140-260), where `z1nz = ctx->felem_nz(0) = 0` and `z2nz = 0` cause `cmovznz` at L254-259 to propagate `(0, 0, 0)` to every entry of `p_table`. In the main loop (L706-770), adding a `p_table` entry leaves `res` at infinity while `res_is_inf = 0` (then `p521_point_double(O) = O`), or adds `O` cleanly via `z2nz == 0` in `ec_nistp_point_add`. Adding the `g_table` digits accumulates `[u1]G` cleanly, so the output is `[u1]G`.
2. **`OPENSSL_SMALL` / generic Montgomery path (`wnaf.c` L124-206 & `ec_montgomery.c` L161-270):**
   `ec_GFp_mont_mul_public_batch` computes `precomp[0]` entries for `O` via `ec_GFp_mont_dbl` and `ec_GFp_mont_add` (which similarly preserves `z1nz == 0` / `z2nz == 0` at `ec_montgomery.c` L264-269), producing `[u1]G + [u2]O = [u1]G`.
3. **NIST P-256 x86_64/aarch64 assembly path (`p256-nistz.c` L380-449):**
   `ecp_nistz256_points_mul_public` evaluates `[u1]G` first into `aligned_p`, evaluates `[u2]O = O` in `ecp_nistz256_windowed_mul`, and adds them with `ecp_nistz256_point_add`, yielding `[u1]G`.

### 3. Concrete P-521 signature accepted without a private key

Choose any nonzero nonce scalar `k` in `[1, n - 1]` (simplest: `k = 1`, where `x(1 * G) = Gx`) and compute `r = x(k * G) mod n`. For any message whose `digest_to_scalar` output `m` satisfies `m mod n != 0`, set `s = m * k^-1 mod n`. If `0 < r < n` and `0 < s < n`, `ECDSA_do_verify` computes:

- `u1 = m * s^-1 mod n = k`
- `u2 = r * s^-1 mod n`
- `point = [k]G + [u2]O = [k]G`
- `ec_cmp_x_coordinate` compares `x([k]G)` with `r` (or `r + n` for curves where `n < x < p`), returning `1`.

For NIST P-521 (`p = 2^521 - 1`, order `n = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409`) and SHA-512 of `"test"` (`ee26b0dd4af7e749aa1a8ee3c10ae9923f618980772e473f8819a5d4940e0db27ac185f8a0e1d5f84f88bc887fd67b143732c304cc5fa9ad8e6f57f50028a8ff`, 512 bits `< 521`), `k = 1` gives:

- `r = Gx mod n = 0xc6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66`
- `s = m mod n = 0xee26b0dd4af7e749aa1a8ee3c10ae9923f618980772e473f8819a5d4940e0db27ac185f8a0e1d5f84f88bc887fd67b143732c304cc5fa9ad8e6f57f50028a8ff`
- `u1 = 1`, `u2 = 0xda70083e52ee831d84fa2cde7a8333c70b8744760dffb4cd6477a75608f09c9f2fc7443515be1c235054b80451d370a5d0d914d47b318cbb50ee6a6a9f014fd96d`

Thus every ECDSA verification function (`ECDSA_do_verify`, `ECDSA_verify`, `EVP_PKEY_verify`, `EVP_DigestVerifyFinal`, `EVP_DigestVerify`) returns `1` on an `EC_KEY` left in that state.

### 4. Other consumers (summary)

By contrast, `ECDH_compute_key`, `ECDH_compute_key_fips`, and `EVP_PKEY_derive` all reject an infinity peer public key via `ECDH_compute_shared_secret` (`crypto/fipsmodule/ecdh/ecdh.c` lines 55-61), which duplicates it into a temporary `EC_KEY` using `EC_KEY_set_public_key` (rejecting infinity at `ec_key.c` L209-212) and `EC_KEY_check_fips` (calling `EC_KEY_check_key`, rejecting infinity at `ec_key.c` L295-298). ECDSA signing (`ECDSA_do_sign`, `ECDSA_sign`, `EVP_PKEY_sign`, `EVP_DigestSign*`) never reads `pub_key`.

## Method and sources

Static read-only inspection of `aws/aws-lc` at commit `3b08e1a903935429bbcaeb7d7f16f137b216406e` (licensed `Apache-2.0 OR ISC`; paraphrased with zero copied upstream code, nothing compiled or executed) plus clean-room Python 3 arithmetic for the P-521 example.

> Referenced from `aws/aws-lc` at commit `3b08e1a903935429bbcaeb7d7f16f137b216406e`, https://github.com/aws/aws-lc/tree/3b08e1a903935429bbcaeb7d7f16f137b216406e. Licensed as stated in that repository: `Apache-2.0 OR ISC`. Not copied into this repository.
