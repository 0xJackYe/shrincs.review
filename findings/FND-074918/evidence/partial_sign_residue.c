#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "schnorr448.h"

#define FRAME 32768
static const uint8_t seed[] = "schnorr448-stack-residue-proof-seed-2026-12-17";
static schnorr448_xprv_t xprv;
static schnorr448_xpub_t xpub;
static schnorr448_musig2_session_rand_t rnd;
static schnorr448_musig2_secnonce_t sn;
static schnorr448_musig2_pubnonce_t pn;
static schnorr448_musig2_aggnonce_t an;
static schnorr448_musig2_keyagg_ctx_t ctx;
static schnorr448_musig2_session_t session;
static schnorr448_musig2_psig_t psig;
static schnorr448_digest_t digest;
static uint8_t expected_k1[56], expected_k2[56];

__attribute__((noinline)) static void spray(void) {
    volatile uint8_t b[FRAME];
    for (size_t i = 0; i < FRAME; i++) b[i] = 0xa5;
}

__attribute__((noinline)) static size_t scan(const uint8_t *needle, size_t n) {
    volatile uint8_t b[FRAME];
    size_t hits = 0;
    for (size_t i = 0; i + n <= FRAME; i++) {
        size_t j = 0;
        while (j < n && b[i + j] == needle[j]) j++;
        if (j == n) {
            printf("residue offset=%zu len=%zu\n", i, n);
            hits++;
        }
    }
    return hits;
}

static int setup(void) {
    if (schnorr448_musig2_nonce_gen(&sn, &pn, &rnd, &xprv.seckey, &xpub.pubkey, 0, 0, 0, 0)) return 10;
    if (schnorr448_musig2_nonce_agg(&an, &pn, 1)) return 11;
    if (schnorr448_musig2_key_agg(&ctx, &xpub.pubkey, 1)) return 12;
    if (schnorr448_musig2_session_init(&session, &ctx, &an, &digest)) return 13;
    return 0;
}

static void printhex(const char *name, const uint8_t *p, size_t n) {
    printf("%s=", name);
    for (size_t i = 0; i < n; i++) printf("%02x", p[i]);
    putchar('\n');
}

int main(int argc, char **argv) {
    int control = argc == 2 && !strcmp(argv[1], "control");
    memset(&rnd, 0x42, sizeof(rnd));
    memset(&digest, 0x24, sizeof(digest));
    if (schnorr448_bip32_master_from_seed(&xprv, seed, sizeof(seed) - 1)) return 2;
    if (schnorr448_bip32_xpub_from_xprv(&xpub, &xprv)) return 3;

    int rc = setup();
    if (rc) return rc;
    memcpy(expected_k1, sn.k1.bytes, 56);
    spray();
    if (!control) rc = schnorr448_musig2_partial_sign(&psig, &sn, &xprv.seckey, &session);
    size_t k1 = scan(expected_k1, 56);

    rc = setup();
    if (rc) return rc;
    memcpy(expected_k2, sn.k2.bytes, 56);
    spray();
    if (!control) rc = schnorr448_musig2_partial_sign(&psig, &sn, &xprv.seckey, &session);
    size_t k2 = scan(expected_k2, 56);

    printf("mode=%s rc=%d k1_hits=%zu k2_hits=%zu\n",
           control ? "control" : "partial_sign", rc, k1, k2);
    if (!control) {
        int secnonce_zero = 1;
        const uint8_t *sn_bytes = (const uint8_t *)&sn;
        for (size_t i = 0; i < sizeof(sn); i++) secnonce_zero &= sn_bytes[i] == 0;
        printf("secnonce_zero=%d\n", secnonce_zero);
        printhex("k1", expected_k1, 56);
        printhex("k2", expected_k2, 56);
        printhex("psig", psig.bytes, 56);
        printhex("b", session.nonce_coeff.bytes, 56);
        printhex("e", session.challenge.bytes, 56);
        printhex("L", ctx.keyagg_list_hash, 32);
        printhex("pk", xpub.pubkey.bytes, 56);
        printhex("x", xprv.seckey.bytes, 56);
        if (rc != SCHNORR448_OK || !secnonce_zero) return 3;
    }
    return (k1 || k2) ? 42 : 0;
}
