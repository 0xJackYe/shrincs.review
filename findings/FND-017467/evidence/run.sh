#!/bin/sh
# Usage: run.sh RUE_COPY RUE_BIN CLVM_TOOLS CARGO_HOME
#   RUE_COPY:   Rigidity/rue-shrincs at fd73234, unmodified
#   RUE_BIN:    directory with `rue` built from xch-dev/rue at 2a5ae017 (the revision the README names)
#   CLVM_TOOLS: directory with `brun` built from Chia-Network/clvm_tools_rs (14934c7 used here)
#   CARGO_HOME: a cargo home holding the crates of RUE_COPY's Cargo.lock (cargo fetch --locked)
# Runs the documented suite (rue test, tests/test_chialisp_compat.py, cargo test --workspace --release)
# and the attached test, on the pinned puzzles and with each change in changes.txt, rebuilding the
# puzzles with `rue build --all --hash` first as CI does. Everything runs in docker --network none.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
d=$(mktemp -d "$here/rue.XXXXXX"); cp -r "$1"/. "$d"; rm -rf "$d/.git"
cp "$here/test_gates.py" "$d/tests/"
cp "$d/puzzles/shrincs.rue" "$d/shrincs.rue.orig"
cat > "$d/suite.sh" <<'IN'
rue build --all --hash >/tmp/b.log 2>&1 || { echo build failed; exit 3; }
rue test >/tmp/t.log 2>&1; echo "rue test: exit $? ($(grep -c 'Running test' /tmp/t.log) tests)"
echo "test_chialisp_compat.py: $(python3 -B -s tests/test_chialisp_compat.py 2>&1 | grep -E '^(OK|FAILED)')"
cargo test --offline --locked --workspace --release 2>&1 | awk '/^test result/{p+=$4; f+=$6} END{print "cargo test: " p " passed, " f " failed"}'
echo "test_gates.py: $(python3 -B -s tests/test_gates.py 2>&1 | grep -E '^(OK|FAILED)')"
IN
run() {
  docker run --rm --network none -v /usr:/usr:ro -v "$HOME/.rustup:/rustup:ro" -v "$HOME/.cargo/bin:/cargobin:ro" \
    -v "$4:/ch" -v "$d:/r" -v "$2:/rb:ro" -v "$3:/t:ro" --user "$(id -u):$(id -g)" \
    -e CARGO_HOME=/ch -e RUSTUP_HOME=/rustup -e RUSTUP_TOOLCHAIN=1.97.1 -e PATH=/rb:/t:/cargobin:/usr/bin:/bin \
    -e CC=/usr/bin/gcc -e CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER=/usr/bin/gcc -e CARGO_TARGET_DIR=/r/target \
    -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 -w /r ubuntu:26.04 sh suite.sh
}
change() {  # line, text that must be on it, replacement
  cp "$d/shrincs.rue.orig" "$d/puzzles/shrincs.rue"
  [ -z "$1" ] && return 0
  sed -n "${1}p" "$d/puzzles/shrincs.rue" | grep -qF "$2"
  python3 -I -c 'import sys; p,n,o,r=sys.argv[1:]; L=open(p).read().split("\n"); i=int(n)-1; assert L[i].count(o)==1; L[i]=L[i].replace(o,r); open(p,"w").write("\n".join(L))' "$d/puzzles/shrincs.rue" "$1" "$2" "$3"
}
for spec in "pinned|||" \
            "C1 line 142, sum conjunct to true|142|(checksum(digits) == 240)|true" \
            "C2 line 141, range conjunct to true|141|((1 << bits) > index)|true" \
            "C3 line 141, > to >=|141|(1 << bits) > index|(1 << bits) >= index" \
            "C4 line 141, 1 << bits to 2 << bits|141|(1 << bits)|(2 << bits)"; do
  name=${spec%%|*}; rest=${spec#*|}; line=${rest%%|*}; rest=${rest#*|}; old=${rest%%|*}; new=${rest#*|}
  change "$line" "$old" "$new"
  echo "== $name"; run "$@"
done
rm -rf "$d"
