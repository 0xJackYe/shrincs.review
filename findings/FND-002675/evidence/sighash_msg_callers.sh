#!/bin/sh
# Lists where the PSBT digest helpers are referenced in the two pinned Rust crates
# (file:line only, no source text), and whether the P2MR fork changed sighash_msg.
# Usage: sighash_msg_callers.sh <rust-miniscript-dev checkout> <bdk-dev checkout>
set -e
refs() { out=$(git -C "$1" grep -n -E "$2" -- '*.rs' | cut -d: -f1,2); echo "${out:-(none)}"; }
for repo in "$1" "$2"; do
  echo "== $(git -C "$repo" remote get-url origin) at $(git -C "$repo" rev-parse HEAD)"
  echo "-- references to sighash_msg:"; refs "$repo" '\bsighash_msg\b'
  echo "-- references to PsbtSighashMsg:"; refs "$repo" '\bPsbtSighashMsg\b'
  echo "-- definitions of fn p2mr_sighash / fn mux_sighash:"
  refs "$repo" 'fn (p2mr_sighash|mux_sighash)'
done
echo "== rust-miniscript-dev src/psbt/mod.rs: hunks changed since the p2mr branch's merge base 8f54b5e3"
git -C "$1" diff -U0 8f54b5e3fb7129ed9fbed53f1cb9e6e62ea4c151 HEAD -- src/psbt/mod.rs | grep '^@@' | cut -d@ -f3
