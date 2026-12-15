/* SPDX-License-Identifier: MIT
 * Line-protocol harness for the pinned libshrincs C99 sources (read-only checkout).
 * It includes src/wots.c directly so that the library's own static helpers
 * (PRF, F, H_grind) are exercised, not re-implementations.
 *
 * Input, one request per line, fields separated by single spaces, byte strings in hex
 * ("-" for an empty string):
 *   T pk_seed adrs msg                          -> shrincs_thash
 *   P pk_seed sk_seed height index bal depth chain -> shrincs_wots_c_prf
 *   F pk_seed height index chain hash msg16     -> shrincs_wots_c_f
 *   G pk_seed height index digest32 counter     -> shrincs_wots_c_h_grind
 *   S sk_seed pk_seed digest32 height index bal depth
 *       -> "pk sig" (shrincs_wots_c_pubkey_gen, shrincs_wots_c_sign) or "SIGN_FAILED"
 *   V pk_seed sig digest32 height index         -> pk from shrincs_wots_c_pubkey_from_sig or "REJECT"
 * Output: one line per request.
 */
#include "wots.c"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static size_t unhex(uint8_t *out, size_t cap, const char *s)
{
    if (strcmp(s, "-") == 0) return 0;
    size_t n = strlen(s) / 2;
    if (n > cap) { fprintf(stderr, "too long\n"); exit(2); }
    for (size_t i = 0; i < n; i++) {
        unsigned v;
        if (sscanf(s + 2 * i, "%2x", &v) != 1) { fprintf(stderr, "bad hex\n"); exit(2); }
        out[i] = (uint8_t)v;
    }
    return n;
}

static void puthex(const uint8_t *b, size_t n)
{
    for (size_t i = 0; i < n; i++) printf("%02x", b[i]);
}

int main(void)
{
    static char line[8192];
    while (fgets(line, sizeof line, stdin)) {
        char *tok[12];
        int nt = 0;
        for (char *p = strtok(line, " \r\n"); p && nt < 12; p = strtok(NULL, " \r\n")) tok[nt++] = p;
        if (nt == 0) continue;
        uint8_t pk_seed[16], sk_seed[16], adrs[22], msg[SHRINCS_THASH_MAX_MSG], out[16], dg[32];
        uint8_t sig[SHRINCS_WOTS_SIG_BYTES], pk[16];
        switch (tok[0][0]) {
        case 'T': {
            unhex(pk_seed, 16, tok[1]);
            unhex(adrs, 22, tok[2]);
            size_t ml = unhex(msg, sizeof msg, tok[3]);
            shrincs_thash(out, pk_seed, adrs, msg, ml);
            puthex(out, 16);
            break;
        }
        case 'P':
            unhex(pk_seed, 16, tok[1]);
            unhex(sk_seed, 16, tok[2]);
            shrincs_wots_c_prf(out, pk_seed, sk_seed, (uint8_t)strtoul(tok[3], 0, 10),
                               strtoull(tok[4], 0, 10), strtoul(tok[5], 0, 10) != 0,
                               (uint8_t)strtoul(tok[6], 0, 10), (uint32_t)strtoul(tok[7], 0, 10));
            puthex(out, 16);
            break;
        case 'F':
            unhex(pk_seed, 16, tok[1]);
            unhex(msg, 16, tok[6]);
            shrincs_wots_c_f(out, pk_seed, (uint8_t)strtoul(tok[2], 0, 10), strtoull(tok[3], 0, 10),
                             (uint32_t)strtoul(tok[4], 0, 10), (uint32_t)strtoul(tok[5], 0, 10), msg);
            puthex(out, 16);
            break;
        case 'G':
            unhex(pk_seed, 16, tok[1]);
            unhex(dg, 32, tok[4]);
            shrincs_wots_c_h_grind(out, pk_seed, (uint8_t)strtoul(tok[2], 0, 10), strtoull(tok[3], 0, 10),
                                   dg, (uint32_t)strtoul(tok[5], 0, 10));
            puthex(out, 16);
            break;
        case 'S': {
            unhex(sk_seed, 16, tok[1]);
            unhex(pk_seed, 16, tok[2]);
            unhex(dg, 32, tok[3]);
            uint8_t h = (uint8_t)strtoul(tok[4], 0, 10);
            uint64_t idx = strtoull(tok[5], 0, 10);
            bool bal = strtoul(tok[6], 0, 10) != 0;
            uint8_t depth = (uint8_t)strtoul(tok[7], 0, 10);
            shrincs_wots_c_pubkey_gen(pk, sk_seed, pk_seed, h, idx, bal, depth);
            if (shrincs_wots_c_sign(sig, dg, sk_seed, pk_seed, h, idx, bal, depth) != SHRINCS_OK) {
                printf("SIGN_FAILED");
                break;
            }
            puthex(pk, 16);
            printf(" ");
            puthex(sig, sizeof sig);
            break;
        }
        case 'V':
            unhex(pk_seed, 16, tok[1]);
            unhex(sig, sizeof sig, tok[2]);
            unhex(dg, 32, tok[3]);
            if (shrincs_wots_c_pubkey_from_sig(pk, sig, dg, pk_seed, (uint8_t)strtoul(tok[4], 0, 10),
                                               strtoull(tok[5], 0, 10)) != SHRINCS_OK) {
                printf("REJECT");
                break;
            }
            puthex(pk, 16);
            break;
        default:
            printf("ERR");
        }
        printf("\n");
        fflush(stdout);
    }
    return 0;
}
