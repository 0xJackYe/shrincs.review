#!/usr/bin/env bash
# Policy mutation table: plant one bug (plant.py) in the P2MR/HashCover policy code,
# rebuild the gcc tree, run ctest (no secp256k1) and the functional subset, then restore.
# usage: SRC=... OUT=... run_one.sh <id|base> [extra functional tests...]
set -u
M=$1; shift
SRC=${SRC:?set SRC to a configured bitcoin-dev tree}
OUT=${OUT:?set OUT to a results dir}; mkdir -p "$OUT"; HERE=$(cd "$(dirname "$0")" && pwd)
# cmake must be on PATH
FUNC="feature_p2mr.py feature_hashcover.py feature_hashcover_p2mr.py rpc_blockchain.py feature_taproot.py feature_segwit.py mempool_accept.py mempool_dust.py $*"
cd "$SRC" || exit 1
git diff --quiet -- src/policy/policy.cpp src/validation.cpp src/script/p2mr.cpp || { echo "policy/validation already modified"; exit 1; }
if [ "$M" != base ]; then python3 -I "$HERE/plant.py" "$M" "$SRC" > /dev/null || { git checkout -- src/policy/policy.cpp src/validation.cpp src/script/p2mr.cpp; echo "$M: apply failed"; exit 1; }; fi
git diff -- src/policy/policy.cpp src/validation.cpp src/script/p2mr.cpp > "$OUT/$M.diff"
cmake --build build -j6 > "$OUT/$M.build.log" 2>&1 || { echo "$M: build failed"; git checkout -- src/policy/policy.cpp src/validation.cpp src/script/p2mr.cpp; exit 1; }
(cd build && ctest -j6 --timeout 900 -E secp256k1 > "$OUT/$M.ctest" 2>&1)
unit="$(grep -E 'tests passed|tests failed' "$OUT/$M.ctest" | tail -1) $(grep -E '\(Failed\)|\(Subprocess aborted\)|\(Timeout\)' "$OUT/$M.ctest" | awk '{print $4}' | tr '\n' ' ') $(grep -h -o -E '(p2mr_tests|hashcover_tests)/[a-z_0-9]+' "$OUT/$M.ctest" build/Testing/Temporary/LastTest.log 2>/dev/null | sort -u | tr '\n' ' ')"
if [ -z "${NOFUNC:-}" ]; then (cd build && timeout 2400 python3 test/functional/test_runner.py -j6 $FUNC > "$OUT/$M.func" 2>&1); else : > "$OUT/$M.func"; fi
func="$(grep -E '✖ Failed|Skipped' "$OUT/$M.func" | grep -v ALL | awk '{print $1":"$4}' | tr '\n' ' ')"
npass=$(grep -c '✓ Passed' "$OUT/$M.func")
git checkout -- src/policy/policy.cpp src/validation.cpp src/script/p2mr.cpp
echo "$M | unit: $unit | func: ${npass} passed; ${func:-no failures}" | tee -a "$OUT/results.txt"
