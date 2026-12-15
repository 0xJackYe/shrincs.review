#!/bin/sh
# Phase C (--network none): resume libshrincs's proof check and audit with 2 jobs (the first pass ran out of memory).
NIXF="--extra-experimental-features nix-command --extra-experimental-features flakes --option sandbox false --option substituters '' --offline --option filter-syscalls false"
cd /pr/work; L=/pr/logs
eval nix $NIXF develop -c sh -c "'
  set -x
  dune build -j 2 @proof/prove 2>&1;  echo prove-exit \$?
  dune build -j 2 @proof/audit 2>&1;  echo audit-exit \$?
  cp _build/default/proof/audit-report.txt /pr/logs/ 2>/dev/null
  dune build -j 2 @test/spec-test 2>&1; echo spec-test-exit \$?
'" > $L/proof-build2.log 2>&1; echo "phaseC exit $?" >> $L/status.txt
date -u > $L/end2.txt
