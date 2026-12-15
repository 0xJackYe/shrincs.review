#!/bin/sh
# Phase B (--network none): build the pinned Rocq/VST/SSProve/CompCert toolchain from source with the
# store populated in phase A, then libshrincs's own proof build, audit and CompCert library.
set -u
NIXF="--extra-experimental-features nix-command --extra-experimental-features flakes --option sandbox false --option substituters '' --offline --option filter-syscalls false --max-jobs 1 --cores 2"
cd /pr/work
L=/pr/logs; mkdir -p $L
date -u > $L/start.txt
eval nix $NIXF build --no-link --print-out-paths .#devShells.x86_64-linux.default > $L/toolchain-build.log 2>&1; echo "toolchain exit $?" >> $L/status.txt
eval nix $NIXF develop -c sh -c "'
  set -x
  rocq --version; coqc --version; ccomp -version; clightgen -version
  dune build 2>&1;                 echo dune-build-exit \$?
  dune build -j 1 @proof/prove 2>&1;    echo prove-exit \$?
  dune build -j 1 @proof/audit 2>&1;    echo audit-exit \$?
  cp _build/default/proof/audit-report.txt /pr/logs/ 2>/dev/null
  ls -la _build/default/lib/ccomp/libshrincs.a _build/default/lib/gcc/libshrincs.a
  find _build/default/proof -name \"*.clight.v\" -o -name \"Shrincs*.v\" | head
'" > $L/proof-build.log 2>&1; echo "proof exit $?" >> $L/status.txt
date -u > $L/end.txt
