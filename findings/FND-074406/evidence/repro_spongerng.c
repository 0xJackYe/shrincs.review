#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <errno.h>
#include <unistd.h>
#include <goldilocks/spongerng.h>

int main(void) {
    /* 1. len=0 and ENOENT: return FAILURE, leave errno unchanged on len=0, leave prng absorbing all-zero */
    goldilocks_keccak_prng_p rng1, rng2;
    memset(rng1, 0xaa, sizeof(rng1));
    memset(rng2, 0x55, sizeof(rng2));
    errno = 0;
    goldilocks_error_t r1 = goldilocks_spongerng_init_from_file(rng1, "/dev/urandom", 0, 1);
    int e1 = errno;
    errno = 0;
    goldilocks_error_t r2 = goldilocks_spongerng_init_from_file(rng2, "/nonexistent_path_xyz", 32, 1);
    int e2 = errno;
    uint8_t o1[16], o2[16];
    goldilocks_spongerng_next(rng1, o1, sizeof(o1));
    goldilocks_spongerng_next(rng2, o2, sizeof(o2));
    printf("len0: rc=%d errno=%d\n", r1, e1);
    printf("enoent: rc=%d errno=%d\n", r2, e2);
    printf("failed_outputs_identical=%d o1_prefix=%02x%02x%02x%02x\n",
           memcmp(o1, o2, sizeof(o1)) == 0, o1[0], o1[1], o1[2], o1[3]);

    /* 2. Partial read / early EOF: 4-byte file when 32 bytes requested */
    const char *path = "/tmp/short_seed_repro.bin";
    FILE *f = fopen(path, "wb");
    if (!f) return 2;
    uint8_t four[4] = {0xde, 0xad, 0xbe, 0xef};
    fwrite(four, 1, 4, f);
    fclose(f);
    goldilocks_keccak_prng_p rng3;
    errno = 42;
    goldilocks_error_t r3 = goldilocks_spongerng_init_from_file(rng3, path, 32, 1);
    int e3 = errno;
    unlink(path);
    uint8_t raw[sizeof(rng3)];
    memcpy(raw, rng3, sizeof(raw));
    printf("short_eof: rc=%d errno_stale=%d sponge_bytes_0_3=%02x%02x%02x%02x\n",
           r3, e3, raw[0], raw[1], raw[2], raw[3]);
    return 0;
}
