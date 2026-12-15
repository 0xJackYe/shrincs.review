#!/bin/sh
# SPDX-License-Identifier: MIT
# TVS-000047 recipe. Every step that compiles or runs pinned code runs in a container with --network none.
# NODE = source tree of PIN-R4-net-node (d8b78453), built with cmake (bitcoind, test_bitcoin) into BUILD.
# WALLET = source tree of PIN-R4-net-wallet (88a2202a); copy lane_wallet.rs to crates/p521/examples/tvs47_lane.rs
#   and build: cargo build --offline --release -p bdk_p521 --example tvs47_lane
# 1. python3 gen.py vectors.jsonl                    (independent reference; imports no lane)
# 2. python3 merge.py lines vectors.jsonl in.txt
# 3. C++ lanes (inside the container, -I NODE/src):
#      g++ -std=c++20 -O2 lane_node.cpp BUILD/lib/libbitcoin_crypto.a -o lane_int128
#      g++ -std=c++20 -O2 -U__SIZEOF_INT128__ -c NODE/src/crypto/p521.cpp -o p521_portable.o
#      g++ -std=c++20 -O2 -U__SIZEOF_INT128__ -c lane_node.cpp -o lane.o
#      g++ lane.o p521_portable.o BUILD/lib/libbitcoin_crypto.a -o lane_portable
#    Check: g++ -U__SIZEOF_INT128__ -E p521.cpp shows "class uint128_t"; without -U it does not.
# 4. lane_int128 < in.txt > int128.txt;  lane_portable < in.txt > portable.txt
#    tvs47_lane < in.txt > rust.txt;     python3 -I lane_node_py.py NODE/test/functional/test_framework/crypto < in.txt > python.txt
# 5. python3 merge.py merge vectors.jsonl .         (fills "observed", prints mismatches)
