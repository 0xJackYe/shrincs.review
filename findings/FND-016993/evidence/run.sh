#!/bin/sh
# Usage: run.sh GSR_COPY NODE_CHECKOUT
#   GSR_COPY: bitcoin-gsr/shrincs-gsr at 83ec6cc, with gsr/build/txeval built by gsr/tools/build_txeval.sh
#   NODE_CHECKOUT: bitcoin-gsr/bitcoin at 1ef8163 with a CMake build in build/ (bitcoin-util and the
#   static libraries txeval links), as the repository's README describes.
# Runs the repository's test_verifiers.py and the attached test on the pinned code and with the one
# change in changes.txt, each in a fresh copy, in docker --network none.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
run() {
  docker run --rm --network none -v /usr:/usr:ro -v "$1":/g -v "$2":/node:ro -w /g/gsr \
    --user "$(id -u):$(id -g)" -e BITCOIN_GSR=/node -e PYTHONDONTWRITEBYTECODE=1 ubuntu:26.04 \
    python3 -B -s "$3" 2>&1 | grep -E '^(Ran|OK|FAILED|FAIL:)' | sed 's/ (.*//'
}
for variant in pinned changed; do
  d=$(mktemp -d "$here/gsr.XXXXXX")
  cp -r "$1"/. "$d"
  rm -rf "$d"/gsr/__pycache__
  if [ $variant = changed ]; then
    grep -q 'DUP 64 MIN DUP 7 ADD 3 RSHIFT' "$d/gsr/verifiers.py"
    sed -i '164s/DUP 64 MIN/DUP 63 MIN/' "$d/gsr/verifiers.py"
    sed -n 164p "$d/gsr/verifiers.py" | grep -q 'DUP 63 MIN'
  fi
  cp "$here/test_stage3_high_index.py" "$d/gsr/"
  echo "== $variant"
  echo "-- test_verifiers.py"; run "$d" "$2" test_verifiers.py
  echo "-- test_stage3_high_index.py"; run "$d" "$2" test_stage3_high_index.py
  rm -rf "$d"
done
