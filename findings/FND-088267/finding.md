---
id: "FND-088267"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "wolfSSL sp_ecc_secret_gen_521 and stripe mulmod leave P-521 ECDH shared secret and Z^-1 uncleansed"
summary: "In wolfSSL/wolfssl f1bb58b3 across all five SP backends (c64/c32/x86_64/arm64/cortexm), sp_ecc_secret_gen_521 calls SP_ZEROFREE_VAR on k but SP_FREE_VAR on point (holding the raw 66B ECDH shared secret), and sp_521_ecc_mulmod_stripe_* calls SP_FREE_VAR on rt[2] and t (Z^-1 inversion scratch)."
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
task: "TASK-084088"
lease: "LSE-094876"
targets: ["COD-ext-wolfssl-p521-sp-p521", "IMP-ext-wolfssl-p521"]
pins:
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "5386-5409"
    symbol: "wc_ecc_shared_secret_gen SP P-521 dispatch"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L5386-L5409"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "46014-46047"
    symbol: "sp_ecc_secret_gen_521"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L46014-L46047"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "43009-43087"
    symbol: "sp_521_ecc_mulmod_stripe_9"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L43009-L43087"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c32.c"
    blob: "e2ef5b14387c8f0be84d1a46594bcc872e0b7170"
    lines: "47131-47164"
    symbol: "sp_ecc_secret_gen_521"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c32.c#L47131-L47164"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_x86_64.c"
    blob: "2eaf4852657d91eb2efdb0877e894cb27c2d5c7f"
    lines: "90868-90911"
    symbol: "sp_ecc_secret_gen_521"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_x86_64.c#L90868-L90911"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_arm64.c"
    blob: "4cde5497e1cfe274745bbcd563bd686ca4b9c418"
    lines: "128497-128530"
    symbol: "sp_ecc_secret_gen_521"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_arm64.c#L128497-L128530"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_cortexm.c"
    blob: "90f7e7cac60e4c849478c9aba075aabf1e0283a1"
    lines: "69799-69832"
    symbol: "sp_ecc_secret_gen_521"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_cortexm.c#L69799-L69832"
links:
  - type: "about"
    target: "COD-ext-wolfssl-p521-sp-p521"
  - type: "about"
    target: "IMP-ext-wolfssl-p521"
  - type: "cites"
    target: "FND-087888"
    note: "Parallel ECDH shared-secret and Z^-1 stack-hygiene defect in BoringSSL; distinct library and implementation."
claim: "At wolfSSL/wolfssl commit f1bb58b3c66576dd626e5f1537071ca8dddcefec (PIN-EXT-ext-wolfssl-p521, constant_time_claim: true), two P-521 SP routines leave ECDH shared-secret coordinates, scalar stripe bits, and Jacobian-to-affine inversion state uncleansed across all five pinned backends (sp_c64.c, sp_c32.c, sp_x86_64.c, sp_arm64.c, sp_cortexm.c). First, sp_ecc_secret_gen_521 (dispatched by wolfcrypt/src/ecc.c L5386-5409) computes the affine ECDH shared secret point in local sp_point_521 point, serializes point->x to out via sp_521_to_bin_*, calls SP_ZEROFREE_VAR(sp_digit, k, ...) to wipe the private scalar, and then calls SP_FREE_VAR(point, ...) instead of SP_ZEROFREE_VAR(sp_point_521, point, 1, ...) (sp_c64.c L46043-46044, sp_c32.c L47160-47161, sp_x86_64.c L90907-90908, sp_arm64.c L128526-128527, sp_cortexm.c L69828-69829). Because SP_FREE_VAR expands to WC_DO_NOTHING on stack builds and XFREE without ForceZero under WOLFSSL_SMALL_STACK, the complete affine ECDH shared secret (point->x, point->y) persists uncleansed—directly contrasting with sp_ecc_secret_gen_521_nb (which calls ForceZero(ctx, sizeof(sp_ecc_sec_gen_521_ctx))) and sp_ecc_sign_521 (which calls SP_ZEROFREE_VAR(sp_point_521, point, 1, ...)). Second, sp_521_ecc_mulmod_stripe_* across all five backends (sp_c64.c L43009-43087, sp_c32.c L43614-43692, sp_x86_64.c L54572-54650, sp_arm64.c L90461-90539/L90901-90979, sp_cortexm.c L66006-66084/L66457-66535) ends with SP_FREE_VAR(rt, ...) and SP_FREE_VAR(t, ...), leaving rt[0] (Jacobian shared secret or k*G), rt[1] (final i=0 table lookup uniquely encoding 8 bits {0,66,132,198,264,330,396,462} of the secret scalar), and t (Z^-1 and Montgomery inversion intermediates from sp_521_map_*) uncleansed."
severity_argument: "Low per policy/severity.yaml low row: recovering stale stack or freed heap memory requires a separate memory-disclosure primitive. Above informational because wolfSSL explicitly zeroizes k on the immediately preceding line, explicitly calls ForceZero on ctx->point in sp_ecc_secret_gen_521_nb, and explicitly calls SP_ZEROFREE_VAR(point) in sp_ecc_sign_521, yet omits zeroization on the raw 66-byte ECDH shared secret point and stripe/Z^-1 state across all five SP P-521 backends, matching accepted low finding FND-087888."
assumptions:
  - "Static read-only inspection of wolfSSL/wolfssl commit f1bb58b3c66576dd626e5f1537071ca8dddcefec plus clean-room Python 3 stdlib verification; no upstream code was built or executed (protocol F2)."
  - "Reading residual stack frames or unzeroized freed heap buffers requires a separate out-of-bounds read, uninitialized memory read, or memory dump."
evidence: "Static read of pinned blobs: ecc.c (ae953ca8, L5386-5409), sp_c64.c (012c105c, SP_FREE_VAR/SP_ZEROFREE_VAR L96-125, stripe L43009-43087, secret_gen L46014-46047 vs _nb L46079-46123), sp_c32.c (e2ef5b14, stripe L43614-43692, secret_gen L47131-47164 vs _nb L47196-47240), sp_x86_64.c (2eaf4852, stripe L54572-54650, secret_gen L90868-90911 vs _nb L90943-90987), sp_arm64.c (4cde5497, stripe L90461-90539 and L90901-90979, secret_gen L128497-128530 vs _nb L128562-128606), sp_cortexm.c (90f7e7ca, stripe L66006-66084 and L66457-66535, secret_gen L69799-69832 vs _nb L69864-69908). Clean-room Python 3 script verified 256/256 bijective 8-bit stripe recovery at i=0 ({0,66,132,198,264,330,396,462}) and exact Jacobian + Z^-1 affine x-coordinate recovery."
finder_confidence: 0.98
prior_art: "Distinct from FND-075178 (sp_521_mont_reduce carry propagation) and distinct from sibling recoding-buffer findings covering win_add_sub and add_only functions. Zero prior merged findings or open PRs cover sp_ecc_secret_gen_521 or sp_521_ecc_mulmod_stripe_* zeroization."
follow_ups:
  - title: "Check wolfSSL SP P-256 and P-384 secret_gen point zeroization"
    question: "Do sp_ecc_secret_gen_256 and sp_ecc_secret_gen_384 across wolfSSL's five SP backends also call SP_FREE_VAR(point, ...) instead of SP_ZEROFREE_VAR?"
    why: "Because the SP curve backends share the same code generator, the ECDH shared-secret zeroization omission likely recurs on P-256 and P-384."
    targets: ["COD-ext-wolfssl-p521-sp-p521", "IMP-ext-wolfssl-p521"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Check wolfSSL non-SP wc_ecc_shared_secret_ex result-point cleanup"
    question: "When WOLFSSL_SP_521 is disabled, does wc_ecc_shared_secret_gen in ecc.c zeroize its temporary ecc_point result before calling wc_ecc_del_point_h?"
    why: "Non-SP builds use heap-allocated ecc_point structures whose free path may or may not wipe shared-secret coordinates."
    targets: ["COD-ext-wolfssl-p521-sp-p521", "IMP-ext-wolfssl-p521"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

Across all five single-precision NIST P-521 backends in wolfSSL, `sp_ecc_secret_gen_521` computes the affine ECDH shared secret point in `point`, writes `point->x` to the caller's output buffer, zeroizes the private scalar `k`, and releases `point`. Its stripe scalar-multiplication helper similarly computes a Jacobian point and maps it to affine coordinates using temporary buffers `rt` and `t`.

## The issue

This finding is about wolfSSL's single-precision P-521 ECDH and stripe multiplication code, not SHRINCS itself. In `sp_ecc_secret_gen_521` across all five backends, `point` is released with `SP_FREE_VAR` rather than `SP_ZEROFREE_VAR`, leaving the raw 66-byte shared secret uncleansed on the stack or freed heap—unlike its own non-blocking sibling and `sp_ecc_sign_521`. In `sp_521_ecc_mulmod_stripe_*`, `rt` and `t` are likewise released with `SP_FREE_VAR`.

## Does it matter

Even after an application wipes its output buffer, the full ECDH shared secret remains in stale stack or heap memory. The stripe helper also leaves behind the final table lookup—revealing 8 bits of the secret scalar—and the modular inverse needed to recover affine coordinates.

## What would fix it

Replace `SP_FREE_VAR` with `SP_ZEROFREE_VAR` for `point` in `sp_ecc_secret_gen_521`, for `rt` and `t` in `sp_521_ecc_mulmod_stripe_*`, and for `tmp` in the cached-table `sp_521_ecc_mulmod_*` wrappers across all five backends.

## Words I introduce

- **Stripe multiplication (`sp_521_ecc_mulmod_stripe_*`)**: Fixed-comb scalar multiplication that extracts 8-bit slices spaced 66 bits apart per iteration and looks up precomputed table entries.
- **Affine mapping (`sp_521_map_*`)**: Conversion from Jacobian `(X, Y, Z)` to affine `(X / Z^2, Y / Z^3)` using modular inversion in scratch buffer `t`.

---

## Technical Analysis

### 1. Unzeroized Affine ECDH Shared Secret `point` in `sp_ecc_secret_gen_521` (All 5 SP Backends)

In `wolfcrypt/src/ecc.c` (L5386–5409), `wc_ecc_shared_secret_gen` dispatches NIST P-521 (`ECC_SECP521R1`) ECDH to `sp_ecc_secret_gen_521` by default (unless `WC_ECC_NONBLOCK` with `nb_ctx` or `WC_ECC_NONBLOCK_ONLY` is active).

In every one of the five pinned SP backends, `sp_ecc_secret_gen_521` computes the affine shared secret `(point->x, point->y)` in `point`, copies `point->x` to `out`, wipes `k` with `SP_ZEROFREE_VAR`, and then releases `point` with `SP_FREE_VAR` (which expands to `WC_DO_NOTHING` on stack builds and `XFREE` without `ForceZero` under `WOLFSSL_SMALL_STACK`):

| Backend | `sp_ecc_secret_gen_521` | `SP_ZEROFREE_VAR(k)` | `SP_FREE_VAR(point)` | Non-blocking `_nb` (`ForceZero(ctx)`) |
|---|---|---|---|---|
| `wolfcrypt/src/sp_c64.c` | L46014–46047 | L46043 | L46044 | L46079–46123 (L46119) |
| `wolfcrypt/src/sp_c32.c` | L47131–47164 | L47160 | L47161 | L47196–47240 (L47236) |
| `wolfcrypt/src/sp_x86_64.c` | L90868–90911 | L90907 | L90908 | L90943–90987 (L90983) |
| `wolfcrypt/src/sp_arm64.c` | L128497–128530 | L128526 | L128527 | L128562–128606 (L128602) |
| `wolfcrypt/src/sp_cortexm.c` | L69799–69832 | L69828 | L69829 | L69864–69908 (L69904) |

This directly contrasts with both `sp_ecc_secret_gen_521_nb` (which calls `ForceZero(ctx, sizeof(sp_ecc_sec_gen_521_ctx))`, zeroizing `ctx->point`) and `sp_ecc_sign_521` (which calls `SP_ZEROFREE_VAR(sp_point_521, point, 1, ...)` in all five backends).

### 2. Unzeroized `rt[2]` and `t` (`Z^-1`) in `sp_521_ecc_mulmod_stripe_*` (All 5 SP Backends)

Used for P-521 base-point scalar multiplication (`sp_ecc_sign_521` and `sp_ecc_make_key_521` in `sp_c64.c`, `sp_c32.c`, `sp_cortexm.c`, and non-add-only x86_64/ARM64 builds) as well as cached-table arbitrary-point multiplication (`sp_521_ecc_mulmod_*` when `cache->cnt >= 2`), `sp_521_ecc_mulmod_stripe_*` ends with `SP_FREE_VAR(rt, ...)` and `SP_FREE_VAR(t, ...)` across all five backends:

- `wolfcrypt/src/sp_c64.c` L43009–43087 (`SP_FREE_VAR` at L43083–43084; cached wrapper `sp_521_ecc_mulmod_9` also uses `SP_FREE_VAR(tmp)` at L43268)
- `wolfcrypt/src/sp_c32.c` L43614–43692 (`SP_FREE_VAR` at L43688–43689)
- `wolfcrypt/src/sp_x86_64.c` L54572–54650 (`SP_FREE_VAR` at L54646–54647; cached wrapper `sp_521_ecc_mulmod_9` uses `SP_FREE_VAR(tmp)` at L54842; `sp_521_ecc_mulmod_avx2_9` uses `SP_FREE_VAR(tmp)` at L55238)
- `wolfcrypt/src/sp_arm64.c` L90461–90539 (`SP_FREE_VAR` at L90535–90536) and L90901–90979 (`SP_FREE_VAR` at L90975–90976)
- `wolfcrypt/src/sp_cortexm.c` L66006–66084 (`SP_FREE_VAR` at L66080–66081) and L66457–66535 (`SP_FREE_VAR` at L66531–66532)

At return:
1. `rt[0]` holds the Jacobian result `(X, Y, Z)` of `d * Q` or `k * G`.
2. `rt[1]` (`p`) holds the final `i = 0` stripe lookup `table[y]`, where `y = sum_{j=0}^{7} bit(k, 66*j) * 2^j`, uniquely revealing the 8 bits of the secret scalar `k` at bit positions `{0, 66, 132, 198, 264, 330, 396, 462}` (verified 256/256 bijective in clean-room Python 3).
3. `t` holds `Z^-1` and Montgomery inversion powers written by `sp_521_map_*`, allowing exact affine x-coordinate recovery `x = X * (Z^-1)^2 mod p` from `rt[0]` and `t` (verified `True` in clean-room Python 3).
