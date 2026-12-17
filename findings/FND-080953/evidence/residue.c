#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "schnorr448.h"

#define FRAME 32768
static const uint8_t seed[] = "schnorr448-stack-residue-proof-seed-2026-12-17";
static schnorr448_xprv_t xprv, child1, child2, grand;
static schnorr448_xpub_t xpub, cxp;
static schnorr448_musig2_session_rand_t rnd;
static schnorr448_musig2_secnonce_t sn;
static schnorr448_musig2_pubnonce_t pn, det_pn;
static schnorr448_musig2_aggnonce_t an;
static schnorr448_musig2_keyagg_ctx_t ctx;
static schnorr448_musig2_session_t session;
static schnorr448_musig2_psig_t psig, det_psig;
static schnorr448_digest_t digest;
static uint8_t expected[56];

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
            printf("  residue offset=%zu len=%zu\n", i, n);
            hits++;
        }
    }
    return hits;
}

static int setup_musig(void) {
    if (schnorr448_musig2_nonce_gen(&sn, &pn, &rnd, &xprv.seckey, &xpub.pubkey, 0, 0, 0, 0)) return 10;
    if (schnorr448_musig2_nonce_agg(&an, &pn, 1)) return 11;
    if (schnorr448_musig2_key_agg(&ctx, &xpub.pubkey, 1)) return 12;
    if (schnorr448_musig2_session_init(&session, &ctx, &an, &digest)) return 13;
    return 0;
}

int main(int argc, char **argv) {
    int control = argc >= 3 && !strcmp(argv[1], "control");
    const char *mode = control ? argv[2] : (argc >= 2 ? argv[1] : "partial_k1");
    memset(&rnd, 0x42, sizeof(rnd));
    memset(&digest, 0x24, sizeof(digest));
    if (schnorr448_bip32_master_from_seed(&xprv, seed, sizeof(seed) - 1)) return 2;
    if (schnorr448_bip32_xpub_from_xprv(&xpub, &xprv)) return 3;
    int rc = 0;
    size_t hits = 0;
    if (!strcmp(mode, "partial_k1") || !strcmp(mode, "partial_k2") || !strcmp(mode, "partial_x")) {
        rc = setup_musig();
        if (rc) return rc;
        if (!strcmp(mode, "partial_k1")) memcpy(expected, sn.k1.bytes, 56);
        else if (!strcmp(mode, "partial_k2")) memcpy(expected, sn.k2.bytes, 56);
        else memcpy(expected, xprv.seckey.bytes, 56);
        spray();
        if (!control) rc = schnorr448_musig2_partial_sign(&psig, &sn, &xprv.seckey, &session);
        hits = scan(expected, 56);
        printf("mode=%s control=%d rc=%d hits=%zu\n", mode, control, rc, hits);
        return hits ? 42 : 0;
    }
    if (!strcmp(mode, "det_x") || !strcmp(mode, "det_sign")) {
        memcpy(expected, xprv.seckey.bytes, 56);
        spray();
        if (!control) rc = schnorr448_musig2_deterministic_sign(&det_pn, &det_psig, &xprv.seckey, &an, &xpub.pubkey, 1, NULL, 0, &digest, NULL);
        hits = scan(expected, 56);
        printf("mode=%s control=%d rc=%d x_hits=%zu\n", mode, control, rc, hits);
        return hits ? 42 : 0;
    }
    if (!strcmp(mode, "xpub_x")) {
        memcpy(expected, xprv.seckey.bytes, 56);
        spray();
        if (!control) rc = schnorr448_bip32_xpub_from_xprv(&cxp, &xprv);
        hits = scan(expected, 56);
        printf("mode=%s control=%d rc=%d x_hits=%zu\n", mode, control, rc, hits);
        return hits ? 42 : 0;
    }
    if (!strcmp(mode, "master_sk")) {
        memcpy(expected, xprv.seckey.bytes, 56);
        spray();
        if (!control) rc = schnorr448_bip32_master_from_seed(&child1, seed, sizeof(seed) - 1);
        hits = scan(expected, 56);
        printf("mode=%s control=%d rc=%d master_sk_hits=%zu\n", mode, control, rc, hits);
        return hits ? 42 : 0;
    }
    if (!strcmp(mode, "derive_parent") || !strcmp(mode, "derive_child")) {
        child1 = xprv;
        uint32_t idx = 0x80000000u | 44u;
        if (!strcmp(mode, "derive_child")) {
            if (schnorr448_bip32_derive_xprv(&child2, &child1, idx)) return 4;
            memcpy(expected, child2.seckey.bytes, 56);
        } else {
            memcpy(expected, child1.seckey.bytes, 56);
        }
        spray();
        if (!control) rc = schnorr448_bip32_derive_xprv(&grand, &child1, idx);
        hits = scan(expected, 56);
        printf("mode=%s control=%d rc=%d hits=%zu\n", mode, control, rc, hits);
        return hits ? 42 : 0;
    }
    printf("unknown mode\n");
    return 5;
}
