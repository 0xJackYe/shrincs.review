/*
 * Offline PoC compiling pinned openssl/openssl ab056904134ab9f6e6b624426531e3331ce46e5e
 * crypto/ec/curve448/{curve448.c,scalar.c,f_generic.c,arch_64/f_impl64.c,curve448_tables.c}
 * with minimal header stubs (no external OpenSSL headers required).
 * Demonstrates that ossl_x448_derive_public_key (curve448.c:473-498) calls
 * OPENSSL_cleanse on the public point p (256 bytes) while leaving both the
 * clamped 56-byte private key scalar2 and the decoded halved scalar the_scalar
 * verbatim on the stack after return.
 */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "point_448.h"

void ossl_x448_derive_public_key(uint8_t out[56], const uint8_t scalar[56]);
void ossl_curve448_scalar_decode_long(curve448_scalar_t s, const unsigned char *ser, size_t ser_len);
void ossl_curve448_scalar_halve(curve448_scalar_t out, const curve448_scalar_t a);

static size_t g_cleanse_calls = 0;
static size_t g_cleanse_lens[64];
static int g_recording = 0;

void OPENSSL_cleanse(void *ptr, size_t len) {
    volatile uint8_t *p = (volatile uint8_t *)ptr;
    while (len--) *p++ = 0;
    if (g_recording && g_cleanse_calls < 64) {
        g_cleanse_lens[g_cleanse_calls] = (size_t)((const uint8_t *)p - (const uint8_t *)ptr);
    }
    if (g_recording) g_cleanse_calls++;
}

/* Keep inputs, needles, and output in static storage, never on the probed stack. */
static uint8_t g_sk[56], g_clamped[56], g_pk[56];
static curve448_scalar_t g_halved;

__attribute__((noinline))
static void scrub_stack(void) {
    volatile uint8_t z[16384];
    for (size_t i = 0; i < sizeof(z); i++) z[i] = 0x5A;
}

__attribute__((noinline))
static void call_derive(void) {
    ossl_x448_derive_public_key(g_pk, g_sk);
}

static int find_bytes(const volatile uint8_t *buf, size_t n, const uint8_t *needle, size_t nl, size_t *off) {
    for (size_t i = 0; i + nl <= n; i++) {
        int ok = 1;
        for (size_t j = 0; j < nl; j++) {
            if (buf[i + j] != needle[j]) { ok = 0; break; }
        }
        if (ok) { *off = i; return 1; }
    }
    return 0;
}

__attribute__((noinline))
static void scan_stack(const char *label) {
    volatile uint8_t probe[16384];
    size_t oc = 0, oh = 0;
    int fc = find_bytes(probe, sizeof(probe), g_clamped, 56, &oc);
    int fh = find_bytes(probe, sizeof(probe), (const uint8_t *)g_halved, sizeof(g_halved), &oh);
    printf("%s: scalar2_56_found=%d(off=%zu) the_scalar_%zu_found=%d(off=%zu)\n",
           label, fc, oc, sizeof(g_halved), fh, oh);
}

int main(void) {
    /* RFC 7748 Section 6.2 Alice private key */
    static const uint8_t alice[56] = {
        0x9a,0x8f,0x49,0x25,0xd1,0x51,0x9f,0x57,0x75,0xcf,0x46,0xb0,0x4b,0x58,
        0x00,0xd4,0xee,0x9e,0xe8,0xba,0xe8,0xbc,0x55,0x65,0xd4,0x98,0xc2,0x8d,
        0xd9,0xc9,0xba,0xf5,0x74,0xa9,0x41,0x97,0x44,0x89,0x73,0x91,0x00,0x63,
        0x82,0xa6,0xf1,0x27,0xab,0x1d,0x9a,0xc2,0xd8,0xc0,0xa5,0x98,0x72,0x6b
    };
    static const uint8_t expect_pk[56] = {
        0x9b,0x08,0xf7,0xcc,0x31,0xb7,0xe3,0xe6,0x7d,0x22,0xd5,0xae,0xa1,0x21,
        0x07,0x4a,0x27,0x3b,0xd2,0xb8,0x3d,0xe0,0x9c,0x63,0xfa,0xa7,0x3d,0x2c,
        0x22,0xc5,0xd9,0xbb,0xc8,0x36,0x64,0x72,0x41,0xd9,0x53,0xd4,0x0c,0x5b,
        0x12,0xda,0x88,0x12,0x0d,0x53,0x17,0x7f,0x80,0xe5,0x32,0xc4,0x1f,0xa0
    };
    memcpy(g_sk, alice, 56);
    memcpy(g_clamped, alice, 56);
    g_clamped[0] &= 0xFC;
    g_clamped[55] |= 0x80;
    ossl_curve448_scalar_decode_long(g_halved, g_clamped, 56);
    ossl_curve448_scalar_halve(g_halved, g_halved);

    scrub_stack();
    scan_stack("before");
    g_cleanse_calls = 0;
    g_recording = 1;
    call_derive();
    g_recording = 0;
    scan_stack("after ");

    printf("rfc7748_pk_match=%d sizeof_point=%zu sizeof_scalar=%zu cleanse_calls=%zu lens=",
           memcmp(g_pk, expect_pk, 56) == 0,
           sizeof(curve448_point_t), sizeof(curve448_scalar_t), g_cleanse_calls);
    for (size_t i = 0; i < g_cleanse_calls && i < 64; i++) {
        printf("%s%zu", i ? "," : "", g_cleanse_lens[i]);
    }
    printf("\n");
    return 0;
}
