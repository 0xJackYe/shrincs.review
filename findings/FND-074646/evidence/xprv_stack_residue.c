#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "schnorr448.h"

#define FRAME 32768
static const uint8_t seed[] = "schnorr448-stack-residue-proof-seed-2026-12-17";
static schnorr448_xprv_t parent, child;

__attribute__((noinline)) static void spray_stack(void) {
    volatile uint8_t buf[FRAME];
    for (size_t i = 0; i < FRAME; i++) buf[i] = 0xa5;
}

__attribute__((noinline)) static size_t scan_stack(const uint8_t *needle, size_t n) {
    volatile uint8_t buf[FRAME];
    size_t hits = 0;
    for (size_t i = 0; i + n <= FRAME; i++) {
        size_t j = 0;
        while (j < n && buf[i + j] == needle[j]) j++;
        if (j == n) {
            printf("residue offset=%zu len=%zu\n", i, n);
            hits++;
        }
    }
    return hits;
}

int main(int argc, char **argv) {
    int control = argc == 2 && strcmp(argv[1], "control") == 0;
    if (schnorr448_bip32_master_from_seed(&parent, seed, sizeof(seed) - 1)) return 2;
    int rc = 0;

    spray_stack();
    if (!control) rc |= schnorr448_bip32_derive_xprv(&child, &parent, 0x80000000u);
    size_t sk_hits = scan_stack(parent.seckey.bytes, sizeof(parent.seckey.bytes));

    spray_stack();
    if (!control) rc |= schnorr448_bip32_derive_xprv(&child, &parent, 0x80000000u);
    size_t cc_hits = scan_stack(parent.chain_code.bytes, sizeof(parent.chain_code.bytes));

    printf("mode=%s rc=%d parent_seckey_hits=%zu parent_chain_code_hits=%zu\n",
           control ? "control" : "derive", rc, sk_hits, cc_hits);
    return (sk_hits || cc_hits) ? 42 : 0;
}
