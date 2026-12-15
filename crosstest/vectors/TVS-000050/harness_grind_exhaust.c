/* SPDX-License-Identifier: MIT
 *
 * Clean-room C99 grind-exhaustion and counter=65535 loop upper-bound harness
 * for PIN-R4-libshrincs (e33b4a62) and PIN-R4-libshrincs-hgrind (db679c57).
 *
 * Links unmodified src/wots.c, src/thash.c, and src/util.c against a
 * deterministic mock shrincs_sha256 (excluding src/sha256.c) to verify:
 *   1) Mode "exhaust": all 65536 counters 0..65535 are probed in ascending
 *      big-endian order and shrincs_wots_c_sign returns SHRINCS_SIGN_FAILED (-2).
 *   2) Mode "hit65535": counters 0..65534 return sum 0, counter 65535 (0xffff)
 *      returns sum 240 (0x78 * 16), shrincs_wots_c_sign returns SHRINCS_OK (0)
 *      with sig[0..1] == 0xff 0xff after exactly 65536 H_grind calls, and
 *      shrincs_wots_c_pubkey_from_sig recovers the exact pubkey_gen output.
 */

#include "shrincs.h"
#include "sha256.h"

#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static int g_mode = 0; /* 0 = exhaust, 1 = hit65535 */
static uint32_t g_grind_calls = 0;
static size_t g_grind_len = 0;
static int g_order_ok = 1;
static uint32_t g_last_counter = 0;

void shrincs_sha256(uint8_t out[SHRINCS_SHA256_DIGEST_BYTES],
                    const uint8_t *in,
                    size_t len)
{
    /* Detect H_grind calls: ADRS[9] == 22 (SF_WOTS_C_GRIND) at offset 64+9=73,
     * preimage length 112 (4-byte pad) or 116 (8-byte pad). */
    if ((len == 112 || len == 116) && in[73] == 22) {
        uint32_t ctr = ((uint32_t)in[len - 2] << 8) | (uint32_t)in[len - 1];
        if (g_grind_len == 0) g_grind_len = len;
        if (g_grind_len != len) g_order_ok = 0;
        if (g_grind_calls < 65536 && ctr != g_grind_calls) {
            /* In pubkey_from_sig after signing, ctr == 65535 is allowed. */
            if (!(g_mode == 1 && g_grind_calls == 65536 && ctr == 65535)) {
                g_order_ok = 0;
            }
        }
        g_grind_calls++;
        g_last_counter = ctr;

        memset(out, 0, SHRINCS_SHA256_DIGEST_BYTES);
        if (g_mode == 1 && ctr == 65535) {
            /* 16 bytes of 0x78 -> 32 nibbles alternating 7 and 8 -> sum = 16*15 = 240. */
            memset(out, 0x78, 16);
        }
        return;
    }

    /* Deterministic non-trivial mix for PRF / F / T_sf calls so chain iteration
     * and pubkey recovery remain sensitive to every chain step. */
    uint32_t acc = 0x811c9dc5u;
    for (size_t i = 0; i < len; i++) {
        acc ^= in[i];
        acc *= 0x01000193u;
    }
    for (size_t j = 0; j < SHRINCS_SHA256_DIGEST_BYTES; j++) {
        acc ^= (uint32_t)(j * 37u + len);
        acc *= 0x01000193u;
        out[j] = (uint8_t)(acc >> 24);
    }
}

int main(void)
{
    uint8_t sk_seed[16], pk_seed[16], digest[32];
    uint8_t pk_gen[16], pk_rec[16], sig[SHRINCS_WOTS_SIG_BYTES];
    for (int i = 0; i < 16; i++) {
        sk_seed[i] = (uint8_t)(0x10 + i);
        pk_seed[i] = (uint8_t)(0xa0 + i);
    }
    for (int i = 0; i < 32; i++) {
        digest[i] = (uint8_t)(0x40 + i);
    }

    /* Test 1: Grind exhaustion over 0..65535 */
    g_mode = 0;
    g_grind_calls = 0;
    g_grind_len = 0;
    g_order_ok = 1;
    g_last_counter = 0;
    int rc_exhaust = shrincs_wots_c_sign(sig, digest, sk_seed, pk_seed,
                                         191, 0x0123456789abcdefULL, false, 64);
    uint32_t calls_exhaust = g_grind_calls;
    size_t len_exhaust = g_grind_len;
    int order_exhaust = g_order_ok;
    uint32_t last_exhaust = g_last_counter;

    /* Test 2: Exact counter = 65535 (0xffff) boundary acceptance */
    g_mode = 1;
    g_grind_calls = 0;
    g_grind_len = 0;
    g_order_ok = 1;
    g_last_counter = 0;
    shrincs_wots_c_pubkey_gen(pk_gen, sk_seed, pk_seed,
                              191, 0x0123456789abcdefULL, false, 64);
    int rc_hit = shrincs_wots_c_sign(sig, digest, sk_seed, pk_seed,
                                     191, 0x0123456789abcdefULL, false, 64);
    uint32_t calls_hit = g_grind_calls;
    size_t len_hit = g_grind_len;
    int order_hit = g_order_ok;
    uint32_t sig_ctr = ((uint32_t)sig[0] << 8) | (uint32_t)sig[1];

    int rc_rec = shrincs_wots_c_pubkey_from_sig(pk_rec, sig, digest, pk_seed,
                                                191, 0x0123456789abcdefULL);
    int pk_match = (rc_rec == SHRINCS_OK && memcmp(pk_gen, pk_rec, 16) == 0);

    printf("{\"exhaust\":{\"rc\":%d,\"expected_rc\":%d,\"calls\":%u,\"preimage_bytes\":%zu,\"order_ok\":%s,\"last_counter\":%u},"
           "\"hit65535\":{\"rc\":%d,\"expected_rc\":%d,\"calls\":%u,\"preimage_bytes\":%zu,\"order_ok\":%s,\"sig_counter\":%u,\"recover_rc\":%d,\"pk_match\":%s}}\n",
           rc_exhaust, SHRINCS_SIGN_FAILED, calls_exhaust, len_exhaust, order_exhaust ? "true" : "false", last_exhaust,
           rc_hit, SHRINCS_OK, calls_hit, len_hit, order_hit ? "true" : "false", sig_ctr, rc_rec, pk_match ? "true" : "false");

    if (rc_exhaust != SHRINCS_SIGN_FAILED || calls_exhaust != 65536 || !order_exhaust || last_exhaust != 65535) {
        return 1;
    }
    if (rc_hit != SHRINCS_OK || calls_hit != 65536 || !order_hit || sig_ctr != 65535 || !pk_match) {
        return 1;
    }
    return 0;
}
