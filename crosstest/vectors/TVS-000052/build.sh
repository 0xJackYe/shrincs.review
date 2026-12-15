#!/bin/bash
# SPDX-License-Identifier: MIT
# Build standalone consensus VerifyScript harness against PIN-R4-net-node (d8b78453).
# Usage: build.sh OUT [SRC]
set -euo pipefail
OUT="${1:?usage: build.sh OUT [SRC]}"
SRC="${2:-${SRC:-$HOME/bitcoin-dev/src}}"
DIR="$(cd "$(dirname "$0")" && pwd)"
TMP_OBJ="${OUT}.secp256k1.o"
TMP_PC="${OUT}.precomp.o"
TMP_PG="${OUT}.precomp_gen.o"
trap 'rm -f "$TMP_OBJ" "$TMP_PC" "$TMP_PG"' EXIT

SECP_FLAGS=(
  -O2 -I"$SRC/secp256k1/include" -I"$SRC/secp256k1/src"
  -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG
  -DENABLE_MODULE_ELLSWIFT -DENABLE_MODULE_RECOVERY
  -DECMULT_WINDOW_SIZE=15 -DECMULT_GEN_PREC_BITS=4
  -DCOMB_BLOCKS=43 -DCOMB_TEETH=6
)
cc "${SECP_FLAGS[@]}" -c "$SRC/secp256k1/src/secp256k1.c" -o "$TMP_OBJ"
cc "${SECP_FLAGS[@]}" -c "$SRC/secp256k1/src/precomputed_ecmult.c" -o "$TMP_PC"
cc "${SECP_FLAGS[@]}" -c "$SRC/secp256k1/src/precomputed_ecmult_gen.c" -o "$TMP_PG"

c++ -std=c++20 -O2 \
  -I"$SRC" -I"$SRC/secp256k1/include" \
  -DDISABLE_OPTIMIZED_SHA256 \
  "$DIR/harness.cpp" \
  "$SRC/script/interpreter.cpp" \
  "$SRC/script/p2mr.cpp" \
  "$SRC/script/script.cpp" \
  "$SRC/script/script_error.cpp" \
  "$SRC/primitives/transaction.cpp" \
  "$SRC/crypto/shrincs.cpp" \
  "$SRC/crypto/p521.cpp" \
  "$SRC/crypto/sha256.cpp" \
  "$SRC/crypto/sha512.cpp" \
  "$SRC/crypto/hmac_sha512.cpp" \
  "$SRC/crypto/sha1.cpp" \
  "$SRC/crypto/ripemd160.cpp" \
  "$SRC/crypto/hex_base.cpp" \
  "$SRC/hash.cpp" \
  "$SRC/uint256.cpp" \
  "$SRC/pubkey.cpp" \
  "$SRC/support/cleanse.cpp" \
  "$SRC/util/strencodings.cpp" \
  "$TMP_OBJ" "$TMP_PC" "$TMP_PG" \
  -o "$OUT"
