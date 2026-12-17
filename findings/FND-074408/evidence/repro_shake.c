#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <goldilocks/shake.h>

int main(void) {
    /* 1. SHA3-256 (max_out=32) requested with len=64 into 0xAA-filled buffer */
    goldilocks_sha3_256_ctx_p ctx;
    goldilocks_sha3_256_init(ctx);
    goldilocks_sha3_256_update(ctx, (const uint8_t *)"abc", 3);
    uint8_t out_aa[64];
    memset(out_aa, 0xAA, sizeof(out_aa));
    goldilocks_error_t rc_aa = goldilocks_sha3_256_output(ctx, out_aa, sizeof(out_aa));
    int head_mod = 0, tail_mod = 0;
    for (int i = 0; i < 32; i++) if (out_aa[i] != 0xAA) head_mod++;
    for (int i = 32; i < 64; i++) if (out_aa[i] != 0xAA) tail_mod++;
    printf("oversqueeze_aa: rc=%d head_mod=%d/32 tail_mod=%d/32 tail0=%02x%02x\n",
           (int)rc_aa, head_mod, tail_mod, out_aa[32], out_aa[33]);

    /* 2. Second output call after remaining == 0 */
    uint8_t out2[32];
    memset(out2, 0x55, sizeof(out2));
    goldilocks_error_t rc2 = goldilocks_sha3_256_output(ctx, out2, sizeof(out2));
    int mod2 = 0;
    for (int i = 0; i < 32; i++) if (out2[i] != 0x55) mod2++;
    printf("second_output: rc=%d mod=%d/32 out2=%02x%02x\n",
           (int)rc2, mod2, out2[0], out2[1]);

    /* 3. One-shot SHA3-256 into 0xCC-filled buffer (confirms every tail byte overwritten) */
    uint8_t out_cc[64];
    memset(out_cc, 0xCC, sizeof(out_cc));
    goldilocks_error_t rc_cc = goldilocks_sha3_hash(out_cc, 64, (const uint8_t *)"abc", 3, &GOLDILOCKS_SHA3_256_params_s);
    int tail_cc = 0;
    for (int i = 32; i < 64; i++) if (out_cc[i] != 0xCC) tail_cc++;
    printf("sha3_256_64_cc: rc=%d tail_mod=%d/32 tail0=%02x%02x\n",
           (int)rc_cc, tail_cc, out_cc[32], out_cc[33]);

    /* 4. Update after squeeze under -DNDEBUG: mutates sponge state before returning FAILURE */
    goldilocks_shake256_ctx_p s1, s2;
    goldilocks_shake256_init(s1);
    goldilocks_shake256_init(s2);
    uint8_t dummy[4];
    goldilocks_shake256_output(s1, dummy, sizeof(dummy));
    goldilocks_shake256_output(s2, dummy, sizeof(dummy));
    const uint8_t msg[4] = {1, 2, 3, 4};
    goldilocks_error_t rcu = goldilocks_shake256_update(s2, msg, sizeof(msg));
    uint8_t p1[4], p2[4];
    goldilocks_shake256_output(s1, p1, sizeof(p1));
    goldilocks_shake256_output(s2, p2, sizeof(p2));
    printf("update_after_squeeze: rc=%d state_mutated=%d post1=%02x%02x%02x%02x post2=%02x%02x%02x%02x\n",
           (int)rcu, memcmp(p1, p2, 4) != 0,
           p1[0], p1[1], p1[2], p1[3], p2[0], p2[1], p2[2], p2[3]);
    return 0;
}
