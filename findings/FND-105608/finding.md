---
id: "FND-105608"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "wolfSSL WC_ECC_NONBLOCK omits key->nb_ctx wipe in wc_ecc_free and uses XMEMSET in wc_ecc_set_nonblock"
summary: "In wolfSSL f1bb58b3, SP P-521 non-blocking contexts store full 521-bit private keys, nonces, and recoded scalar windows across FP_WOULDBLOCK returns; wc_ecc_free never wipes key->nb_ctx on cancellation, and wc_ecc_set_nonblock clears it with plain XMEMSET rather than ForceZero."
authors: [219947]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-923807"
lease: "LSE-115635"
targets: ["COD-ext-wolfssl-p521-sp-p521"]
pins:
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "9162-9284"
    symbol: "wc_ecc_free"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L9162-L9284"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "18724-18739"
    symbol: "wc_ecc_set_nonblock"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L18724-L18739"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfssl/wolfcrypt/sp_int.h"
    blob: "9e5e1c2647ddd664d042df86e5dc7f55ea4d4c6c"
    lines: "427-450"
    symbol: "sp_ecc_ctx_t"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfssl/wolfcrypt/sp_int.h#L427-L450"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "46736-46926"
    symbol: "sp_ecc_sign_521_nb"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L46736-L46926"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "46050-46123"
    symbol: "sp_ecc_secret_gen_521_nb"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L46050-L46123"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "43400-43411"
    symbol: "sp_521_ecc_mulmod_9_nb"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L43400-L43411"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c32.c"
    blob: "e2ef5b14387c8f0be84d1a46594bcc872e0b7170"
    lines: "47956-48105"
    symbol: "sp_ecc_sign_521_nb"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c32.c#L47956-L48105"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_x86_64.c"
    blob: "2eaf4852657d91eb2efdb0877e894cb27c2d5c7f"
    lines: "91816-91964"
    symbol: "sp_ecc_sign_521_nb"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_x86_64.c#L91816-L91964"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_arm64.c"
    blob: "4cde5497e1cfe274745bbcd563bd686ca4b9c418"
    lines: "129043-129191"
    symbol: "sp_ecc_sign_521_nb"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_arm64.c#L129043-L129191"
links:
  - type: "about"
    target: "COD-ext-wolfssl-p521-sp-p521"
  - type: "cites"
    target: "FND-088260"
    note: "Prior wolfSSL SP P-521 blocking scalar-multiplication zeroization finding; this finding covers the WC_ECC_NONBLOCK state-machine lifecycle across FP_WOULDBLOCK cancellation and cleanup."
  - type: "cites"
    target: "FND-088267"
    note: "Prior wolfSSL SP P-521 blocking ECDH zeroization finding; this finding covers non-blocking P-521 sign, ECDH, and keygen context cleanup in wc_ecc_free and wc_ecc_set_nonblock."
claim: "At wolfSSL/wolfssl commit f1bb58b3c66576dd626e5f1537071ca8dddcefec (PIN-EXT-ext-wolfssl-p521), enabling WC_ECC_NONBLOCK with WOLFSSL_SP_NONBLOCK stores complete 521-bit secrets inside caller-owned ecc_nb_ctx_t (key->nb_ctx->sp_ctx.data, 22,440 bytes for non-small P-521 at sp_int.h L433) across FP_WOULDBLOCK returns: ECDSA nonce ctx->k/kInv, private key ctx->x, and mulmod_ctx in sp_ecc_sign_521_nb (sp_c64.c L46736-46751); ECDH private scalar ctx->k, shared point ctx->point, and mulmod_ctx (including ecc_recode_521 v[87] and t[35] when !WOLFSSL_SP_SMALL, or scalar limb n and bit y when WOLFSSL_SP_SMALL) in sp_ecc_secret_gen_521_nb (sp_c64.c L46050-46057); and newly generated private key ctx->k plus mulmod_ctx in sp_ecc_make_key_521_nb (sp_c64.c L45880-45887), mirrored in sp_c32.c, sp_x86_64.c, and sp_arm64.c. Although synchronous completion or error inside each _nb routine (err != FP_WOULDBLOCK) calls ForceZero(ctx, sizeof(...)), mid-operation cancellation after FP_WOULDBLOCK fails to securely wipe this state on both cleanup paths: (1) wc_ecc_free (wolfcrypt/src/ecc.c L9162-9284) scrubs key->k, key->kb, key->ku, key->sign_k, and hardware key buffers with mp_forcezero/ForceZero, yet never touches key->nb_ctx at all, and ecc.h provides no non-blocking context free/wipe API; (2) wc_ecc_set_nonblock (ecc.c L18724-18739) clears an attached or replacement context using plain XMEMSET (L18732, L18735) instead of ForceZero, exposing detachment wipes to compiler dead-store elimination (CWE-14). Additionally, under WOLFSSL_SP_SMALL, sp_521_ecc_mulmod_9_nb (sp_c64.c L43403-43406, sp_c32.c L44008-44011) ForceZeros only ctx->tmp and ctx->t while leaving secret scalar fields ctx->n and ctx->y uncleared, and sp_ecc_secret_gen_521_nb (sp_c64.c L46088-46113) executes switch (ctx->state) even after setting err = BUFFER_E on *outLen < 66U, overwriting err in case 1."
severity_argument: "Low per policy/severity.yaml: recovering residual secret material from a caller's ecc_nb_ctx_t after cancellation requires a separate memory-disclosure primitive. Above informational because wolfSSL explicitly zeroes secret fields in wc_ecc_free and inside completed _nb calls with ForceZero, yet leaves full 521-bit private keys, ECDSA nonces, and recoded scalar windows intact when an in-flight non-blocking operation is aborted and torn down via wc_ecc_free or detached via XMEMSET in wc_ecc_set_nonblock, matching accepted low findings FND-088260 and FND-088267."
assumptions:
  - "Static read-only inspection of wolfSSL/wolfssl commit f1bb58b3c66576dd626e5f1537071ca8dddcefec; no upstream C code was compiled or executed."
  - "The build enables WC_ECC_NONBLOCK, WOLFSSL_SP_NONBLOCK, and WOLFSSL_SP_521, and an operation is cancelled after at least one FP_WOULDBLOCK return (for example on TLS handshake timeout or peer disconnect)."
evidence: "Pinned blob inspection: wolfcrypt/src/ecc.c (ae953ca8) L9162-9284 (wc_ecc_free omits key->nb_ctx completely), L18724-18739 (wc_ecc_set_nonblock uses XMEMSET at L18732 and L18735 instead of ForceZero), L5392-5406, L6627-6640, L8133-8143 (P-521 _nb dispatch); wolfssl/wolfcrypt/ecc.h (977b0d9f) L511-520, L649-650, L1220-1221 (no non-blocking wipe API); wolfssl/wolfcrypt/sp_int.h (9e5e1c26) L427-450 (sp_ecc_ctx_t); wolfcrypt/src/sp_c64.c (012c105c) L43303-43411, L43416-43560, L45909-45948, L46050-46123, L46736-46926; wolfcrypt/src/sp_c32.c (e2ef5b14) L43908-44015, L47026-47065, L47196-47240, L47956-48105; wolfcrypt/src/sp_x86_64.c (2eaf4852) L90775-90814, L90943-90987, L91816-91964; wolfcrypt/src/sp_arm64.c (4cde5497) L128412-128451, L128562-128606, L129043-129191."
finder_confidence: 0.98
prior_art: "No prior record on PIN-EXT-ext-wolfssl-p521 covers WC_ECC_NONBLOCK or ecc_nb_ctx_t zeroization. Prior records FND-088260 and FND-088267 cover blocking SP P-521 stack/heap cleanup in scalar multiplication and ECDH."
follow_ups:
  - title: "Check if sp_ecc_secret_gen_521_nb BUFFER_E overwrite in state 1 allows an out-of-bounds write"
    question: "In sp_ecc_secret_gen_521_nb (sp_c64.c L46088-46113, sp_c32.c L47205-47230, sp_x86_64.c L90952-90977, sp_arm64.c L128571-128596), err = BUFFER_E is set when *outLen < 66U but switch (ctx->state) still executes and overwrites err in case 1; can a caller that reduces *outLen after state 0 trigger an out-of-bounds write?"
    why: "Overwriting BUFFER_E with FP_WOULDBLOCK/MP_OKAY in state 1 could allow sp_521_to_bin_9 to write 66 bytes into a smaller caller buffer."
    targets: ["COD-ext-wolfssl-p521-sp-p521"]
---

## What the text says

wolfSSL's `WC_ECC_NONBLOCK` option lets callers attach an `ecc_nb_ctx_t` buffer to an `ecc_key` via `wc_ecc_set_nonblock` so P-521 signing, ECDH, and key generation can yield `FP_WOULDBLOCK` incrementally. When an operation finishes or errors inside the state machine, it wipes its context with `ForceZero`.

## The issue

This finding is about wolfSSL's non-blocking P-521 context lifecycle, not SHRINCS itself. Between `FP_WOULDBLOCK` returns, `ecc_nb_ctx_t` holds plaintext 521-bit private keys, ECDSA nonces, and recoded window tables. If an operation is cancelled mid-flight, `wc_ecc_free` never wipes `key->nb_ctx` at all (despite scrubbing all other secret fields with `ForceZero`), and `wc_ecc_set_nonblock` clears contexts using plain `XMEMSET` instead of `ForceZero`, leaving detachment wipes exposed to dead-store elimination. Under `WOLFSSL_SP_SMALL`, `sp_521_ecc_mulmod_9_nb` also omits `ctx->n` and `ctx->y` from its `ForceZero`, and `sp_ecc_secret_gen_521_nb` enters its state switch even after setting `BUFFER_E`.

## Does it matter

Cancelled non-blocking handshakes and timed-out operations leave complete 521-bit private keys and ECDSA nonces resident in caller memory after `wc_ecc_free` or compiler-optimized detachment, exposing keys to any subsequent memory disclosure.

## What would fix it

Call `ForceZero(key->nb_ctx, sizeof(ecc_nb_ctx_t))` in `wc_ecc_free`, replace both `XMEMSET` calls in `wc_ecc_set_nonblock` with `ForceZero`, wipe the full struct in `sp_521_ecc_mulmod_9_nb`, and guard `sp_ecc_secret_gen_521_nb`'s switch on `err == FP_WOULDBLOCK`.

## Words I introduce

- **Dead-store elimination**: A compiler optimization that removes `memset` calls on memory that is freed or goes out of scope, prevented by wolfSSL's `ForceZero`.
- **Non-blocking context (`ecc_nb_ctx_t`)**: Caller-owned scratch buffer (`sp_ecc_ctx_t`, 22,440 bytes for non-small P-521) holding live scalar state across `FP_WOULDBLOCK` calls.

---

## Technical Analysis

This analysis answers `ASK-011644` (`TASK-923807`, `PIN-EXT-ext-wolfssl-p521`, `wolfSSL/wolfssl` commit `f1bb58b3c66576dd626e5f1537071ca8dddcefec`) and extends blocking P-521 zeroization findings `FND-088260` and `FND-088267` to the `WC_ECC_NONBLOCK` / `WOLFSSL_SP_NONBLOCK` state machines.

### 1. Live secret state retained across `FP_WOULDBLOCK`

`ecc_nb_ctx_t` (`wolfssl/wolfcrypt/ecc.h:511-520`) wraps `sp_ecc_ctx_t` (`wolfssl/wolfcrypt/sp_int.h:427-450`, `byte data[66*340]` = 22,440 bytes when `!WOLFSSL_SP_SMALL` and `WOLFSSL_SP_521` is enabled). Across `sp_c64.c`, `sp_c32.c`, `sp_x86_64.c`, and `sp_arm64.c`, the three secret-bearing P-521 non-blocking state machines store:

- **`sp_ecc_sign_521_nb`** (`sp_c64.c:46736-46751`, `sp_c32.c:47915-47930`, `sp_x86_64.c:91775-91790`, `sp_arm64.c:129002-129017`): `ctx->k` (full 521-bit ECDSA nonce `k`, overwritten with `kInv = k^-1 mod n` in state 5), `ctx->x` (full 521-bit private key scalar loaded from `priv` in state 3 `MODORDER`), and `ctx->mulmod_ctx`.
- **`sp_ecc_secret_gen_521_nb`** (`sp_c64.c:46050-46057`, `sp_c32.c:47167-47174`, `sp_x86_64.c:90914-90921`, `sp_arm64.c:128533-128540`): `ctx->k` (full 521-bit ECDH private scalar), `ctx->point` (shared point), and `ctx->mulmod_ctx` (`sp_521_ecc_mulmod_9_ctx` containing `ecc_recode_521 v[87]` and `sp_point_521 t[35]` when `!WOLFSSL_SP_SMALL`, `sp_c64.c:43416-43424`, or scalar limb `n`, bit `y`, and `t[3]` when `WOLFSSL_SP_SMALL`, `sp_c64.c:43275-43283`).
- **`sp_ecc_make_key_521_nb`** (`sp_c64.c:45880-45887`, `sp_c32.c:46997-47004`, `sp_x86_64.c:90746-90753`, `sp_arm64.c:128383-128390`): `ctx->k` (newly generated 521-bit private key) and `ctx->mulmod_ctx`.

### 2. Synchronous error/completion path vs mid-operation cancellation

- **Synchronous completion or error (`err != FP_WOULDBLOCK`):** All three outer functions call `ForceZero(ctx, sizeof(...))` whenever `err != FP_WOULDBLOCK` (`sp_c64.c:45943-45945, 46118-46120, 46921-46923`; mirrored in `sp_c32.c:47060-47062, 47235-47237, 48100-48102`, `sp_x86_64.c:90809-90811, 90982-90984, 91959-91961`, `sp_arm64.c:128446-128448, 128601-128603, 129186-129188`).
- **Cancellation/abandonment via `wc_ecc_free(key)` (`ecc.c:9162-9284`):** `wc_ecc_free` explicitly calls `mp_forcezero`/`ForceZero` on `key->sign_k` (L9186), `key->keyRaw`/`key->xSec` (L9229-9230), `key->key_raw` (L9240), `key->dhuk_*` (L9246-9247), `key->k` (L9260), `key->kb` (L9265), and `key->ku` (L9269), **but never references `key->nb_ctx`**. No `wc_ecc_free_nonblock` API exists in `wolfssl/wolfcrypt/ecc.h`.
- **Detachment/reset via `wc_ecc_set_nonblock(key, ctx)` (`ecc.c:18724-18739`):** Both clears at L18732 and L18735 use `XMEMSET` (plain `memset`) rather than `ForceZero`, exposing detachment wipes (`wc_ecc_set_nonblock(key, NULL)`) to compiler dead-store elimination (CWE-14).

### 3. Additional sub-defects inside the P-521 `_nb` helpers

- **Partial wipe in `WOLFSSL_SP_SMALL` `sp_521_ecc_mulmod_9_nb`:** At `sp_c64.c:43403-43406` (and `sp_c32.c:44008-44011`), `if (err != FP_WOULDBLOCK)` runs `ForceZero(ctx->tmp, sizeof(ctx->tmp)); ForceZero(ctx->t, sizeof(ctx->t));` without wiping `ctx->n` or `ctx->y` (unlike the non-small variant at `sp_c64.c:43558-43560`, which calls `ForceZero(ctx, sizeof(*ctx))`).
- **Unguarded `BUFFER_E` in `sp_ecc_secret_gen_521_nb`:** At `sp_c64.c:46088-46113` (mirrored in `sp_c32.c:47205-47230`, `sp_x86_64.c:90952-90977`, `sp_arm64.c:128571-128596`), `if (*outLen < 66U) { err = BUFFER_E; }` is followed by `switch (ctx->state)` without checking `err == FP_WOULDBLOCK`, executing `case 0` (`sp_521_from_mp(ctx->k, 9, priv)`) or overwriting `err` in `case 1`.
