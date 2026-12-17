#!/usr/bin/env bash
# Offline standalone build-and-run helper for repro_x448_stack.c against pinned
# openssl/openssl ab056904134ab9f6e6b624426531e3331ce46e5e crypto/ec/curve448/.
# Usage: ./run_repro.sh /path/to/openssl/crypto/ec/curve448
set -euo pipefail
DIR="${1:?Usage: $0 /path/to/openssl/crypto/ec/curve448}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/openssl" "$TMP/internal" "$TMP/crypto"
cat <<'EOF' > "$TMP/openssl/e_os2.h"
#pragma once
#include <stdint.h>
#include <stddef.h>
#define ossl_inline inline
#define __owur
#define OPENSSL_LITTLE_ENDIAN 1
#define L_ENDIAN 1
#define SIXTY_FOUR_BIT_LONG 1
typedef unsigned __int128 uint128_t;
typedef __int128 int128_t;
EOF
cat <<'EOF' > "$TMP/internal/e_os.h"
#pragma once
#include <openssl/e_os2.h>
#include <string.h>
EOF
cat <<'EOF' > "$TMP/openssl/macros.h"
#pragma once
#define ossl_unused __attribute__((unused))
#define NON_EMPTY_TRANSLATION_UNIT static int _dummy_tu __attribute__((unused));
EOF
cat <<'EOF' > "$TMP/openssl/crypto.h"
#pragma once
#include <stddef.h>
void OPENSSL_cleanse(void *ptr, size_t len);
EOF
cat <<'EOF' > "$TMP/openssl/types.h"
#pragma once
#include <stddef.h>
EOF
cat <<'EOF' > "$TMP/internal/numbers.h"
#pragma once
#include <limits.h>
#include <stdint.h>
#define UINT128_MAX ((uint128_t)-1)
#define INT128_MAX ((int128_t)(UINT128_MAX >> 1))
#define UINT128_C(x) ((uint128_t)(x))
EOF
cat <<'EOF' > "$TMP/internal/constant_time.h"
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
static inline uint64_t value_barrier_64(uint64_t a) { uint64_t r = a; __asm__("" : "+r"(r)); return r; }
static inline uint32_t value_barrier_32(uint32_t a) { uint32_t r = a; __asm__("" : "+r"(r)); return r; }
static inline uint64_t constant_time_msb_64(uint64_t a) { return 0 - (a >> 63); }
static inline uint64_t constant_time_is_zero_64(uint64_t a) { return constant_time_msb_64(~a & (a - 1)); }
static inline uint64_t constant_time_select_64(uint64_t m, uint64_t a, uint64_t b) { m = value_barrier_64(m); return (m & a) | (~m & b); }
static inline void constant_time_cond_swap_64(uint64_t m, uint64_t *a, uint64_t *b) { uint64_t t = (*a ^ *b) & value_barrier_64(m); *a ^= t; *b ^= t; }
static inline void constant_time_lookup(void *out, const void *table, size_t rowsize, size_t numrows, size_t idx) {
    uint8_t *o = (uint8_t *)out;
    const uint8_t *t = (const uint8_t *)table;
    memset(o, 0, rowsize);
    for (size_t i = 0; i < numrows; i++) {
        uint8_t m = (uint8_t)(0 - (uint8_t)(i == idx));
        for (size_t j = 0; j < rowsize; j++) o[j] |= (uint8_t)(t[i * rowsize + j] & m);
    }
}
EOF
cat <<'EOF' > "$TMP/crypto/ecx.h"
#pragma once
#include <stdint.h>
int ossl_x448(uint8_t out_shared_key[56], const uint8_t private_key[56], const uint8_t peer_public_value[56]);
void ossl_x448_public_from_private(uint8_t out_public_value[56], const uint8_t private_key[56]);
EOF

gcc -O2 -Wall -Wextra -Wno-uninitialized -I"$TMP" -I"$DIR" -I"$DIR/arch_64" \
    "$SCRIPT_DIR/repro_x448_stack.c" \
    "$DIR/curve448.c" "$DIR/scalar.c" "$DIR/f_generic.c" \
    "$DIR/arch_64/f_impl64.c" "$DIR/curve448_tables.c" -o "$TMP/repro"
"$TMP/repro"
