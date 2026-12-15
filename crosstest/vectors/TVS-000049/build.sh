#!/bin/bash
# SPDX-License-Identifier: MIT
# usage: build.sh SHRINCS_CPP OUT  (SRC: src/ of shrincsnet/bitcoin-dev at d8b7845)
set -e
SRC=${SRC:-$HOME/bitcoin-dev/src}
g++ -std=c++20 -O1 -I"$SRC" -DDISABLE_OPTIMIZED_SHA256 "$(dirname "$0")/harness.cpp" "$1" "$SRC/crypto/sha256.cpp" -o "$2"
