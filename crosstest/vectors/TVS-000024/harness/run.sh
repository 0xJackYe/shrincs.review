#!/bin/sh
# Runs the TASK-000431/432/433 differential inside the network-off sandbox (el-sandbox-cargo-unlocked: crates
# fetched in phase 1, everything below offline). Usage: sh run.sh [smoke]
set -e
MODE=${1:-full}
T=${CARGO_TARGET_DIR:-$PWD/target}
echo "== start $(date -u +%H:%M:%S) mode $MODE"
echo "== tools"
python3 --version; g++ --version | head -1; rustc --version; cargo --version; uname -m

echo "== pinned file check (git blob ids of every copied upstream file)"
bad=0; n=0
while read -r blob path rest; do
  n=$((n+1)); have=$(git hash-object --no-filters "$path")
  [ "$have" = "$blob" ] || { echo "BLOB MISMATCH $path have $have want $blob"; bad=$((bad+1)); }
done < pins.txt
echo "checked $n files, mismatches $bad"; [ "$bad" = 0 ]

echo "== R1 vector generation (tools/gen_test_vectors.py at 4a01ad55)"
( cd r1 && t0=$(date +%s) && python3 -m tools.gen_test_vectors && echo "generator ran in $(( $(date +%s) - t0 ))s" ) 2>&1
for f in keygen.csv signatures_valid.csv; do
  echo "$f: sha256 $(sha256sum r1/vectors/$f | cut -c1-64) | generator .fp $(cat r1/vectors/$f.fp) | committed .fp $(cat r1/pinned/$f.fp) | rows $(($(wc -l < r1/vectors/$f) - 1)) | bytes $(wc -c < r1/vectors/$f)"
done

echo "== build wallet driver (debug, release) and node driver"
cargo build -q 2>&1 | tail -20
cargo build -q --release 2>&1 | tail -20
echo "bitcoin_hashes resolved: $(grep -A1 'name = "bitcoin_hashes"' Cargo.lock | grep version)"
echo "hex-conservative resolved: $(grep -A1 'name = "hex-conservative"' Cargo.lock | grep version || echo none)"
g++ -std=c++20 -O2 -Wall -Inode/src -o node-verify node/verify_main.cpp node/src/crypto/shrincs.cpp node/src/crypto/sha256.cpp node/src/crypto/sha256_sse4.cpp 2>&1 | tail -20
echo "node driver built: $(sha256sum node-verify | cut -c1-16)"

echo "== smoke: one valid row through each verifier"
row=$(sed -n 2p r1/vectors/signatures_valid.csv | tr -d '\r')
line=$(python3 -I -c 'import sys; f=sys.argv[1].split(","); print(f[1], f[2], f[3] or "-", f[6])' "$row")
echo "node:   $(echo "$line" | ./node-verify)"
echo "wallet: $(echo "$line" | $T/debug/vec5-wallet verify) (debug) $(echo "$line" | $T/release/vec5-wallet verify) (release)"

if [ "$MODE" = smoke ]; then
  echo "== smoke: R1 stateless sign timing"
  python3 -I -c '
import importlib.util, sys, time
s = importlib.util.spec_from_file_location("r1s", "r1/impl/shrincs.py"); m = importlib.util.module_from_spec(s); sys.modules["r1s"] = m; s.loader.exec_module(m)
import csv
rows = list(csv.DictReader(open("r1/vectors/signatures_valid.csv", newline="")))
sk = bytes.fromhex(rows[0]["seckey"]); pk = bytes.fromhex(rows[0]["pubkey"])
t = time.time(); sig = m.shrincs_sign(b"x", b"", sk, None, None); print("r1 stateless sign %.1fs" % (time.time() - t), len(sig))
t = time.time(); ok = m.shrincs_verify(b"x", sig, b"", pk); print("r1 stateless verify %.2fs" % (time.time() - t), ok)
'
  echo "== smoke: diff5 --quick"
  python3 -I diff5.py $T/debug/vec5-wallet $T/release/vec5-wallet ./node-verify --quick > diff-quick.out 2>&1 || { tail -30 diff-quick.out; exit 1; }
  grep '^#' diff-quick.out
  grep -c '"id"' diff-quick.out
  echo "== done $(date -u +%H:%M:%S)"
  exit 0
fi

chmod +x regtest/nodebin/*
if [ "$MODE" != regtest ]; then
echo "== wallet crate's own test at its pin (tests/upstream_vectors.rs, fingerprints of spec ab78e53)"
cargo test -q --release -p bdk_shrincs --test upstream_vectors 2>&1 | tail -8 || true

echo "== node's own unit tests, built from d8b78453 by the coordinator (shrincs_tests, p2mr_tests)"
chmod +x regtest/nodebin/*
echo "test_bitcoin sha256 $(sha256sum regtest/nodebin/test_bitcoin | cut -c1-64)"
regtest/nodebin/test_bitcoin --run_test=shrincs_tests --log_level=test_suite 2>&1 | grep -E 'Entering|Leaving|error|No errors|failure' | head -20
regtest/nodebin/test_bitcoin --run_test=p2mr_tests 2>&1 | tail -2

echo "== diff5 (full)"
python3 -I diff5.py $T/debug/vec5-wallet $T/release/vec5-wallet ./node-verify
fi

echo "== regtest end-to-end (bitcoind built from d8b78453)"
echo "bitcoind sha256 $(sha256sum regtest/nodebin/bitcoind | cut -c1-64)"
mkdir -p regtest/build && ln -sfn ../nodebin regtest/build/bin
sed -e "s#^SRCDIR=.*#SRCDIR=$PWD/regtest#" -e "s#^BUILDDIR=.*#BUILDDIR=$PWD/regtest/build#" regtest/config.ini.in > regtest/test/config.ini
VEC5_R1=$PWD/r1/impl/shrincs.py VEC5_VECTORS=$PWD/r1/vectors VEC5_WALLET=$T/release/vec5-wallet VEC5_OUT=$PWD/regtest-out.json \
  python3 regtest/test/functional/vec5_p2mr.py --tmpdir=/tmp/vec5rt > regtest.log 2>&1 && echo "regtest: PASS" || { echo "regtest: FAIL"; tail -60 regtest.log; }
grep -E 'TestFramework \(INFO\)' regtest.log | sed 's/^[0-9TZ:.-]* //' | head -60
echo "==BEGIN regtest=="
cat regtest-out.json 2>/dev/null || echo '{}'
echo
echo "==END regtest=="

echo "== harness files (sha256)"
sha256sum Cargo.toml run.sh diff5.py wallet/main.rs node/verify_main.cpp regtest/test/functional/vec5_p2mr.py pins.txt
echo "== done $(date -u +%H:%M:%S)"
