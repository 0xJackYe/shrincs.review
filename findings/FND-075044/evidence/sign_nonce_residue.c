#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "schnorr448.h"

#define FRAME 32768
static const uint8_t seed[] = "schnorr448-stack-residue-proof-seed-2026-12-17";
static const uint8_t expected_k[56] = {
    0x55,0x04,0x65,0x09,0x24,0xb9,0xc5,0xb0,0x76,0xa6,0x64,0xcc,0x8e,0x0b,
    0xe8,0x0a,0x76,0x3f,0x9a,0xb6,0xe8,0x20,0x5c,0x12,0x2b,0x2f,0x7e,0x2c,
    0x1b,0xb0,0x1d,0xae,0xac,0x32,0x51,0x66,0xb2,0x0b,0xee,0x21,0x83,0x12,
    0x56,0x0f,0xf2,0x38,0x7c,0x6b,0x73,0xc0,0x2f,0x1e,0xd2,0x80,0xbf,0x3b
};
static schnorr448_xprv_t xprv;
static schnorr448_xpub_t xpub;
static schnorr448_digest_t digest;
static schnorr448_sig_t sig;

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

static void printhex(const char *name, const uint8_t *p, size_t n) {
    printf("%s=", name);
    for (size_t i = 0; i < n; i++) printf("%02x", p[i]);
    putchar('\n');
}

int main(int argc, char **argv) {
    int control = argc == 2 && !strcmp(argv[1], "control");
    memset(&digest, 0x24, sizeof(digest));
    if (schnorr448_bip32_master_from_seed(&xprv, seed, sizeof(seed) - 1)) return 2;
    if (schnorr448_bip32_xpub_from_xprv(&xpub, &xprv)) return 3;

    spray();
    int rc = 0;
    if (!control) rc = schnorr448_sign(&sig, &xprv.seckey, &digest, NULL);
    size_t hits = scan(expected_k, 56);
    printf("mode=%s rc=%d k_hits=%zu\n", control ? "control" : "sign", rc, hits);
    if (!control) {
        printhex("k", expected_k, 56);
        printhex("sig", sig.bytes, 112);
        printhex("pk", xpub.pubkey.bytes, 56);
        printhex("x", xprv.seckey.bytes, 56);
        if (rc != SCHNORR448_OK) return 3;
    }
    return hits ? 42 : 0;
}
