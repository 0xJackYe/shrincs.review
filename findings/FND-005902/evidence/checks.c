/* A minimal check program for shrincs-c: each check prints PASS or FAIL, and the exit status is the number of
   failures. Built with the library's sources; uses only its public header. */
#include <stdio.h>
#include <string.h>
#include "shrincs.h"

static int failures = 0;
static void check(int ok, const char* what) { printf("%s %s\n", ok ? "PASS" : "FAIL", what); if (!ok) failures++; }

int main(void)
{
    static uint8_t sig[SL_SIZE + 64];
    const uint8_t msg[32] = {1, 2, 3};
    PublicKey pk; SecretKey sk; State st;

    shrincs_key_gen(&pk, &sk, &st);
    uint32_t ok = shrincs_sign_stateful(msg, sizeof msg, &sk, &st, sig);
    uint32_t len = N + WOTS_SIGN_LEN + st.q * N; /* signing returns 1 on success, 0 on refusal */
    check(ok == 1 && shrincs_verify(msg, sizeof msg, sig, len, &pk), "a fresh stateful signature verifies");
    check(st.q == 1, "the counter advanced to 1");
    sig[len / 2] ^= 1;
    check(!shrincs_verify(msg, sizeof msg, sig, len, &pk), "a stateful signature with one bit flipped is refused");
    sig[len / 2] ^= 1;
    for (uint32_t extra = 1; extra < N; extra++) {
        memset(sig + len, 0, extra);
        if (shrincs_verify(msg, sizeof msg, sig, len + extra, &pk)) { check(0, "a stateful signature with trailing bytes is refused"); break; }
        if (extra == N - 1) check(1, "a stateful signature with trailing bytes is refused");
    }
    uint8_t other[32] = {9};
    check(!shrincs_verify(other, sizeof other, sig, len, &pk), "a stateful signature on another message is refused");

    uint32_t sl = SL_SIZE;
    check(shrincs_sign_stateless(msg, sizeof msg, &sk, sig) == 1 && shrincs_verify(msg, sizeof msg, sig, sl, &pk), "a stateless signature verifies");
    sig[N + 5] ^= 1;
    check(!shrincs_verify(msg, sizeof msg, sig, sl, &pk), "a stateless signature with one bit flipped is refused");

    uint8_t seed[3 * N];
    for (uint32_t i = 0; i < sizeof seed; i++) seed[i] = (uint8_t)(i * 5 + 1);
    PublicKey rpk; SecretKey rsk; State rst;
    shrincs_restore(seed, &rpk, &rsk, &rst);
    uint32_t r = shrincs_sign_stateful(msg, sizeof msg, &rsk, &rst, sig);
    check(r == 0 && rst.q == 0, "stateful signing refuses the state restore returns");

    printf("RESULT failures=%d\n", failures);
    return failures;
}
