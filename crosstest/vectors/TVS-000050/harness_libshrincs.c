/* SPDX-License-Identifier: MIT
 *
 * Clean-room C99 differential test harness for PIN-R4-libshrincs (e33b4a62)
 * and PIN-R4-libshrincs-hgrind (db679c57).
 *
 * Reads line-oriented commands on stdin and emits deterministic ASCII hex
 * results on stdout:
 *   PUBKEY  <sk_seed:32h> <pk_seed:32h> <node_height:u8> <node_index:u64> <tree_balanced:0|1> <tree_depth:u8>
 *   SIGN    <digest:64h> <sk_seed:32h> <pk_seed:32h> <node_height:u8> <node_index:u64> <tree_balanced:0|1> <tree_depth:u8>
 *   RECOVER <sig:1028h> <digest:64h> <pk_seed:32h> <node_height:u8> <node_index:u64>
 */

#include "shrincs.h"

#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int hex_nibble(char c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static int parse_hex(uint8_t *out, size_t nbytes, const char *hex)
{
    if (strlen(hex) != nbytes * 2) return 0;
    for (size_t i = 0; i < nbytes; i++) {
        int hi = hex_nibble(hex[2 * i]);
        int lo = hex_nibble(hex[2 * i + 1]);
        if (hi < 0 || lo < 0) return 0;
        out[i] = (uint8_t)((hi << 4) | lo);
    }
    return 1;
}

static void print_hex(const uint8_t *buf, size_t nbytes)
{
    static const char lut[] = "0123456789abcdef";
    for (size_t i = 0; i < nbytes; i++) {
        putchar(lut[buf[i] >> 4]);
        putchar(lut[buf[i] & 0x0f]);
    }
}

int main(void)
{
    char line[4096];
    while (fgets(line, sizeof(line), stdin) != NULL) {
        char cmd[16];
        if (sscanf(line, "%15s", cmd) != 1) continue;

        if (strcmp(cmd, "PUBKEY") == 0) {
            char sk_hex[64], pk_hex[64];
            unsigned h = 0, bal = 0, depth = 0;
            uint64_t idx = 0;
            if (sscanf(line, "%*15s %63s %63s %u %" SCNu64 " %u %u",
                       sk_hex, pk_hex, &h, &idx, &bal, &depth) != 6) {
                fprintf(stderr, "parse error on PUBKEY\n");
                return 2;
            }
            uint8_t sk_seed[SHRINCS_WOTS_SK_SEED_BYTES];
            uint8_t pk_seed[SHRINCS_WOTS_PK_SEED_BYTES];
            uint8_t pk[SHRINCS_WOTS_PK_BYTES];
            if (!parse_hex(sk_seed, sizeof(sk_seed), sk_hex) ||
                !parse_hex(pk_seed, sizeof(pk_seed), pk_hex)) {
                fprintf(stderr, "hex error on PUBKEY\n");
                return 2;
            }
            shrincs_wots_c_pubkey_gen(pk, sk_seed, pk_seed,
                                      (uint8_t)h, idx, bal != 0, (uint8_t)depth);
            fputs("OK ", stdout);
            print_hex(pk, sizeof(pk));
            putchar('\n');
        } else if (strcmp(cmd, "SIGN") == 0) {
            char dig_hex[128], sk_hex[64], pk_hex[64];
            unsigned h = 0, bal = 0, depth = 0;
            uint64_t idx = 0;
            if (sscanf(line, "%*15s %127s %63s %63s %u %" SCNu64 " %u %u",
                       dig_hex, sk_hex, pk_hex, &h, &idx, &bal, &depth) != 7) {
                fprintf(stderr, "parse error on SIGN\n");
                return 2;
            }
            uint8_t digest[SHRINCS_WOTS_MSG_BYTES];
            uint8_t sk_seed[SHRINCS_WOTS_SK_SEED_BYTES];
            uint8_t pk_seed[SHRINCS_WOTS_PK_SEED_BYTES];
            uint8_t sig[SHRINCS_WOTS_SIG_BYTES];
            if (!parse_hex(digest, sizeof(digest), dig_hex) ||
                !parse_hex(sk_seed, sizeof(sk_seed), sk_hex) ||
                !parse_hex(pk_seed, sizeof(pk_seed), pk_hex)) {
                fprintf(stderr, "hex error on SIGN\n");
                return 2;
            }
            int rc = shrincs_wots_c_sign(sig, digest, sk_seed, pk_seed,
                                         (uint8_t)h, idx, bal != 0, (uint8_t)depth);
            if (rc == SHRINCS_OK) {
                fputs("OK ", stdout);
                print_hex(sig, sizeof(sig));
                putchar('\n');
            } else {
                printf("ERR %d\n", rc);
            }
        } else if (strcmp(cmd, "RECOVER") == 0) {
            char sig_hex[2048], dig_hex[128], pk_hex[64];
            unsigned h = 0;
            uint64_t idx = 0;
            if (sscanf(line, "%*15s %2047s %127s %63s %u %" SCNu64,
                       sig_hex, dig_hex, pk_hex, &h, &idx) != 5) {
                fprintf(stderr, "parse error on RECOVER\n");
                return 2;
            }
            uint8_t sig[SHRINCS_WOTS_SIG_BYTES];
            uint8_t digest[SHRINCS_WOTS_MSG_BYTES];
            uint8_t pk_seed[SHRINCS_WOTS_PK_SEED_BYTES];
            uint8_t pk[SHRINCS_WOTS_PK_BYTES];
            if (!parse_hex(sig, sizeof(sig), sig_hex) ||
                !parse_hex(digest, sizeof(digest), dig_hex) ||
                !parse_hex(pk_seed, sizeof(pk_seed), pk_hex)) {
                fprintf(stderr, "hex error on RECOVER\n");
                return 2;
            }
            int rc = shrincs_wots_c_pubkey_from_sig(pk, sig, digest, pk_seed,
                                                    (uint8_t)h, idx);
            if (rc == SHRINCS_OK) {
                fputs("OK ", stdout);
                print_hex(pk, sizeof(pk));
                putchar('\n');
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
