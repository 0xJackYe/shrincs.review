/* SPDX-License-Identifier: MIT
 *
 * TVS-000054 differential harness for PIN-R4-libshrincs (e33b4a62) and
 * PIN-R4-libshrincs-hgrind (db679c57).
 *
 * Compiles against an unmodified read-only checkout of SHRINCS/libshrincs:
 *   cc -std=c99 -O2 -Wall -Wextra -I<repo>/include -I<repo>/src \
 *      harness_libshrincs.c <repo>/src/sha256.c <repo>/src/thash.c <repo>/src/util.c \
 *      -o harness_libshrincs
 *
 * Line-oriented stdin/stdout protocol (all byte arrays lowercase hex, '-' for empty):
 *   ADRS <height> <index_hex> <type> <w1_hex> <w2_hex> <w3_hex>
 *   SHA256 <msg_hex>
 *   THASH <pk_seed_hex> <adrs_hex> <msg_hex>
 *   HGRIND <pk_seed_hex> <height> <index_hex> <digest_hex> <counter>
 *   WOTS_PKGEN <sk_seed_hex> <pk_seed_hex> <height> <index_hex> <balanced_int> <depth>
 *   WOTS_SIGN <digest_hex> <sk_seed_hex> <pk_seed_hex> <height> <index_hex> <balanced_int> <depth>
 *   WOTS_PKFROM <sig_hex> <digest_hex> <pk_seed_hex> <height> <index_hex>
 */

#include <ctype.h>
#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Include upstream wots.c directly so internal static helpers (shrincs_wots_c_h_grind,
   shrincs_wots_c_base_2b, shrincs_wots_c_map_digest) are tested alongside the public API
   without modifying any upstream file. */
#include "wots.c"

static int hex_val(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static size_t parse_hex(const char *s, uint8_t *out, size_t max_len) {
    if (strcmp(s, "-") == 0) return 0;
    size_t slen = strlen(s);
    if (slen % 2 != 0 || slen / 2 > max_len) {
        fprintf(stderr, "invalid hex length: %zu (max %zu)\n", slen, max_len);
        exit(2);
    }
    for (size_t i = 0; i < slen / 2; i++) {
        int hi = hex_val(s[2 * i]);
        int lo = hex_val(s[2 * i + 1]);
        if (hi < 0 || lo < 0) {
            fprintf(stderr, "invalid hex char\n");
            exit(2);
        }
        out[i] = (uint8_t)((hi << 4) | lo);
    }
    return slen / 2;
}

static void print_hex(const uint8_t *buf, size_t len) {
    for (size_t i = 0; i < len; i++) {
        printf("%02x", buf[i]);
    }
}

int main(void) {
    static char line[16384];
    static uint8_t msg[4096];

    while (fgets(line, sizeof(line), stdin) != NULL) {
        char *p = line;
        while (*p && isspace((unsigned char)*p)) p++;
        if (*p == '\0' || *p == '#') continue;

        char *cmd = strtok(p, " \t\r\n");
        if (!cmd) continue;

        if (strcmp(cmd, "ADRS") == 0) {
            unsigned height = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            uint64_t index = strtoull(strtok(NULL, " \t\r\n"), NULL, 16);
            unsigned ty = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            uint32_t w1 = (uint32_t)strtoul(strtok(NULL, " \t\r\n"), NULL, 16);
            uint32_t w2 = (uint32_t)strtoul(strtok(NULL, " \t\r\n"), NULL, 16);
            uint32_t w3 = (uint32_t)strtoul(strtok(NULL, " \t\r\n"), NULL, 16);
            uint8_t adrs[SHRINCS_THASH_ADDR_BYTES];
            shrincs_adrs_pack(adrs, (uint8_t)height, index, (uint8_t)ty, w1, w2, w3);
            printf("OK ");
            print_hex(adrs, sizeof(adrs));
            printf("\n");
        } else if (strcmp(cmd, "SHA256") == 0) {
            char *mhex = strtok(NULL, " \t\r\n");
            size_t mlen = parse_hex(mhex, msg, sizeof(msg));
            uint8_t out[SHRINCS_SHA256_DIGEST_BYTES];
            /* msg is always a valid non-NULL pointer even when mlen == 0 (sha256.h L35-37). */
            shrincs_sha256(out, msg, mlen);
            printf("OK ");
            print_hex(out, sizeof(out));
            printf("\n");
        } else if (strcmp(cmd, "THASH") == 0) {
            uint8_t pk_seed[N], adrs[SHRINCS_THASH_ADDR_BYTES], out[N];
            parse_hex(strtok(NULL, " \t\r\n"), pk_seed, N);
            parse_hex(strtok(NULL, " \t\r\n"), adrs, SHRINCS_THASH_ADDR_BYTES);
            size_t mlen = parse_hex(strtok(NULL, " \t\r\n"), msg, sizeof(msg));
            if (mlen <= SHRINCS_THASH_MAX_MSG) {
                shrincs_thash(out, pk_seed, adrs, msg, mlen);
                printf("OK ");
                print_hex(out, N);
                printf("\n");
            } else {
                /* Exercise shrincs_sha256 directly when msglen > SHRINCS_THASH_MAX_MSG (512),
                   reporting CAP_EXCEEDED along with the raw shrincs_sha256[:16] digest. */
                static uint8_t full_pre[64 + SHRINCS_THASH_ADDR_BYTES + 4096];
                uint8_t full_hash[SHRINCS_SHA256_DIGEST_BYTES];
                memcpy(full_pre, pk_seed, N);
                memset(full_pre + N, 0, SHRINCS_THASH_PKSEED_PAD);
                memcpy(full_pre + 64, adrs, SHRINCS_THASH_ADDR_BYTES);
                memcpy(full_pre + 64 + SHRINCS_THASH_ADDR_BYTES, msg, mlen);
                shrincs_sha256(full_hash, full_pre, 64 + SHRINCS_THASH_ADDR_BYTES + mlen);
                printf("CAP_512 ");
                print_hex(full_hash, N);
                printf("\n");
            }
        } else if (strcmp(cmd, "HGRIND") == 0) {
            uint8_t pk_seed[N], digest[SHRINCS_WOTS_MSG_BYTES], out[N];
            uint8_t indexes[WOTS_C_CHAIN_COUNT];
            parse_hex(strtok(NULL, " \t\r\n"), pk_seed, N);
            unsigned height = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            uint64_t index = strtoull(strtok(NULL, " \t\r\n"), NULL, 16);
            parse_hex(strtok(NULL, " \t\r\n"), digest, SHRINCS_WOTS_MSG_BYTES);
            uint32_t counter = (uint32_t)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            shrincs_wots_c_h_grind(out, pk_seed, (uint8_t)height, index, digest, counter);
            shrincs_wots_c_base_2b(indexes, out);
            uint32_t sum = 0;
            for (int i = 0; i < WOTS_C_CHAIN_COUNT; i++) sum += indexes[i];
            int mapped = shrincs_wots_c_map_digest(indexes, pk_seed, digest, (uint8_t)height, index, counter);
            printf("OK ");
            print_hex(out, N);
            printf(" %u %d %d\n", sum, mapped, GRIND_PAD);
        } else if (strcmp(cmd, "WOTS_PKGEN") == 0) {
            uint8_t sk_seed[N], pk_seed[N], pk[N];
            parse_hex(strtok(NULL, " \t\r\n"), sk_seed, N);
            parse_hex(strtok(NULL, " \t\r\n"), pk_seed, N);
            unsigned height = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            uint64_t index = strtoull(strtok(NULL, " \t\r\n"), NULL, 16);
            unsigned bal_raw = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            unsigned depth = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            /* Note: C99 _Bool coerces any non-zero integer to true (1). */
            bool balanced = (bal_raw != 0);
            shrincs_wots_c_pubkey_gen(pk, sk_seed, pk_seed, (uint8_t)height, index, balanced, (uint8_t)depth);
            printf("OK ");
            print_hex(pk, N);
            printf("\n");
        } else if (strcmp(cmd, "WOTS_SIGN") == 0) {
            uint8_t digest[SHRINCS_WOTS_MSG_BYTES], sk_seed[N], pk_seed[N];
            uint8_t sig[SHRINCS_WOTS_SIG_BYTES];
            parse_hex(strtok(NULL, " \t\r\n"), digest, SHRINCS_WOTS_MSG_BYTES);
            parse_hex(strtok(NULL, " \t\r\n"), sk_seed, N);
            parse_hex(strtok(NULL, " \t\r\n"), pk_seed, N);
            unsigned height = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            uint64_t index = strtoull(strtok(NULL, " \t\r\n"), NULL, 16);
            unsigned bal_raw = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            unsigned depth = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            int rc = shrincs_wots_c_sign(sig, digest, sk_seed, pk_seed, (uint8_t)height, index, bal_raw != 0, (uint8_t)depth);
            if (rc == SHRINCS_OK) {
                uint32_t ctr = ((uint32_t)sig[0] << 8) | sig[1];
                printf("OK %u ", ctr);
                print_hex(sig, sizeof(sig));
                printf("\n");
            } else {
                printf("ERR %d\n", rc);
            }
        } else if (strcmp(cmd, "WOTS_PKFROM") == 0) {
            uint8_t sig[SHRINCS_WOTS_SIG_BYTES], digest[SHRINCS_WOTS_MSG_BYTES], pk_seed[N], pk[N];
            parse_hex(strtok(NULL, " \t\r\n"), sig, SHRINCS_WOTS_SIG_BYTES);
            parse_hex(strtok(NULL, " \t\r\n"), digest, SHRINCS_WOTS_MSG_BYTES);
            parse_hex(strtok(NULL, " \t\r\n"), pk_seed, N);
            unsigned height = (unsigned)strtoul(strtok(NULL, " \t\r\n"), NULL, 10);
            uint64_t index = strtoull(strtok(NULL, " \t\r\n"), NULL, 16);
            int rc = shrincs_wots_c_pubkey_from_sig(pk, sig, digest, pk_seed, (uint8_t)height, index);
            if (rc == SHRINCS_OK) {
                printf("OK ");
                print_hex(pk, N);
                printf("\n");
            } else {
                printf("ERR %d\n", rc);
            }
        } else {
            fprintf(stderr, "unknown cmd: %s\n", cmd);
            return 2;
        }
    }
    return 0;
}
