#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <goldilocks/ed448.h>

static void dump(const char *label, const uint8_t *b, size_t n) {
    printf("%s=", label);
    for (size_t i = 0; i < n; i++) printf("%02x", b[i]);
    printf("\n");
}

int main(void) {
    /* RFC 8032 Section 7.4 test vector 1 */
    const uint8_t sk[57] = {
        0x6c, 0x82, 0xa5, 0x62, 0xcb, 0x80, 0x8d, 0x10,
        0xd6, 0x32, 0xbe, 0x89, 0xc8, 0x51, 0x3e, 0xbf,
        0x6c, 0x92, 0x9f, 0x34, 0xdd, 0xfa, 0x8c, 0x9f,
        0x63, 0xc9, 0x96, 0x0e, 0xf6, 0xe3, 0x48, 0xa3,
        0x52, 0x8c, 0x8a, 0x3f, 0xcc, 0x2f, 0x04, 0x4e,
        0x39, 0xa3, 0xfc, 0x5b, 0x94, 0x49, 0x2f, 0x8f,
        0x03, 0x2e, 0x75, 0x49, 0xa2, 0x00, 0x98, 0xf9,
        0x5b
    };
    uint8_t pk_real[57], pk_wrong[57], sig1[114], sig2[114];
    const uint8_t msg[] = "transfer 100";
    const uint8_t ctx[1] = {0};

    goldilocks_ed448_derive_public_key(pk_real, sk);
    memcpy(pk_wrong, pk_real, 57);
    pk_wrong[0] ^= 0x01;

    goldilocks_ed448_sign(sig1, sk, pk_real, msg, sizeof(msg) - 1, 0, ctx, 0);
    goldilocks_ed448_sign(sig2, sk, pk_wrong, msg, sizeof(msg) - 1, 0, ctx, 0);

    printf("r_equal=%d\n", memcmp(sig1, sig2, 57) == 0);
    printf("s_equal=%d\n", memcmp(sig1 + 57, sig2 + 57, 57) == 0);
    dump("sk", sk, 57);
    dump("pk_real", pk_real, 57);
    dump("pk_wrong", pk_wrong, 57);
    dump("sig1", sig1, 114);
    dump("sig2", sig2, 114);

    /* Same behavior in prehash API */
    goldilocks_ed448_prehash_ctx_p ph;
    uint8_t psig1[114], psig2[114];
    goldilocks_ed448_prehash_init(ph);
    goldilocks_ed448_prehash_update(ph, msg, sizeof(msg) - 1);
    goldilocks_ed448_sign_prehash(psig1, sk, pk_real, ph, ctx, 0);
    goldilocks_ed448_sign_prehash(psig2, sk, pk_wrong, ph, ctx, 0);
    printf("prehash_r_equal=%d prehash_s_equal=%d\n",
           memcmp(psig1, psig2, 57) == 0,
           memcmp(psig1 + 57, psig2 + 57, 57) == 0);
    return 0;
}
