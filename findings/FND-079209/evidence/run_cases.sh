#!/usr/bin/env bash
# Evidence for FND-079209. Run inside a container with no network, in the
# libshrincs development shell (Rocq 9.2), with:
#   /work            libshrincs at 8d3798f, proof/spec.v already built by dune
#   $1               directory holding this script and the six .kat files
#   $1/gen_e33b4a62.awk, $1/gen_8d3798f.awk
#                    test/spec/kat_to_v.awk as it is at each commit (git show)
#   $1/spec/harness.vo  test/spec/harness.v of 8d3798f, compiled with
#                    rocq compile -R /work/_build/default/proof Shrincs -R $1/spec SpecTest
# For each one-case vector file: generate case_001.v, compile it, report.
set -u
cd "$1"
one() { # generator label vector
  local d="out_$2_$3"; rm -rf "$d"; mkdir -p "$d"
  local n; n=$(awk -v out="$d" -f "$1" "$3.kat" 2>"$d/awk.err"); local arc=$?
  if [ $arc -ne 0 ]; then echo "$2 $3: generator refused ($(cat "$d/awk.err"))"; return; fi
  rocq compile -q -w none -R /work/_build/default/proof Shrincs -R "$PWD/spec" SpecTest \
    -R "$d" Case "$d/case_001.v" >"$d/rocq.out" 2>&1
  local rc=$?
  echo "$2 $3: generator ok, cases=$n; rocq compile exit $rc; case_001.vo $( [ -f "$d/case_001.vo" ] && echo written || echo absent )"
}
for v in a_recorded b_wrong_counter c_injected; do one gen_e33b4a62.awk e33b4a62 $v; done
for v in a_recorded b_wrong_counter c_injected d_recorded e_wrong_leaf f_injected; do one gen_8d3798f.awk 8d3798f $v; done
echo "--- last two lines of the generated file, e33b4a62 c_injected (inputs shortened)"
tail -2 out_e33b4a62_c_injected/case_001.v | sed 's/(fixed [0-9]* \[::[^]]*\])/(fixed ..)/g'
echo "--- last two lines of the generated file, 8d3798f f_injected"
tail -2 out_8d3798f_f_injected/case_001.v
