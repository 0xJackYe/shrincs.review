/* Stack-reuse differential for schnorr448_bip32_master_from_seed (BP-WG/schnorr448 96710ea2).
 * Written for FND-079294. Usage: ./master_stack_residue [control]
 * Test: spray a 32 KiB stack frame with 0xa5, call master_from_seed once, then map a
 * second volatile frame over the same stack region and count exact copies of the
 * derived 56-byte master secret key and 32-byte chain code.
 * Control: identical sprays and scans, but the measured call is omitted.
 * The expected secrets are computed once beforehand and kept in static storage;
 * the output aggregate is static too, so the C caller holds no secret copy on its stack. */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "schnorr448.h"
#define FRAME 32768
static const uint8_t seed[32] = {
  0x10,0x11,0x12,0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x1f,
  0x20,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28,0x29,0x2a,0x2b,0x2c,0x2d,0x2e,0x2f};
static schnorr448_xprv_t expected, out;
__attribute__((noinline)) static void spray(void) {
  volatile uint8_t b[FRAME];
  for (size_t i = 0; i < FRAME; i++) b[i] = 0xa5;
}
__attribute__((noinline)) static size_t scan(const uint8_t *needle, size_t n) {
  volatile uint8_t b[FRAME]; size_t hits = 0;
  for (size_t i = 0; i + n <= FRAME; i++) {
    size_t j = 0; while (j < n && b[i + j] == needle[j]) j++;
    if (j == n) hits++;
  }
  return hits;
}
int main(int argc, char **argv) {
  int control = argc == 2 && strcmp(argv[1], "control") == 0;
  if (schnorr448_bip32_master_from_seed(&expected, seed, sizeof seed) != SCHNORR448_OK) return 2;
  int rc = 0;
  spray();
  if (!control) rc = schnorr448_bip32_master_from_seed(&out, seed, sizeof seed);
  size_t sk = scan(expected.seckey.bytes, 56);
  spray();
  if (!control) rc |= schnorr448_bip32_master_from_seed(&out, seed, sizeof seed);
  size_t cc = scan(expected.chain_code.bytes, 32);
  if (!control && memcmp(&out, &expected, sizeof out) != 0) return 3;
  printf("%s rc=%d master_seckey_hits=%zu chain_code_hits=%zu\n", control ? "control" : "test   ", rc, sk, cc);
  return 0;
}
