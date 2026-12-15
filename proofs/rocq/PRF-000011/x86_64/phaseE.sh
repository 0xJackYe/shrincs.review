#!/bin/sh
# Phase E (--network none): libshrincs's own test matrix on the finished x86 build: gcc, CompCert ccomp, ASan/UBSan.
set -u
NIXF="--extra-experimental-features nix-command --extra-experimental-features flakes --option sandbox false --option substituters '' --offline --option filter-syscalls false --max-jobs 1 --cores 2"
cd /pr/work
L=/pr/logs; date -u > $L/tests-start.txt
eval nix $NIXF develop -c sh -c "'
  set -x
  ccomp -version
  dune build -j 2 @test/runtest 2>&1;     echo check-exit \$?
  dune build -j 2 @test/check-ccomp 2>&1; echo check-ccomp-exit \$?
  dune build -j 2 @test/check-asan 2>&1;  echo check-asan-exit \$?
  dune build -j 2 @test/spec-test 2>&1;   echo spec-test-exit \$?
  ls -la _build/default/lib/*/libshrincs.a
  sha256sum _build/default/lib/*/libshrincs.a
'" > $L/tests.log 2>&1; echo "tests phase exit $?" >> $L/status.txt
date -u > $L/tests-end.txt
