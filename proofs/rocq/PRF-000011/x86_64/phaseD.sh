#!/bin/sh
# Phase D (--network none): rerun only libshrincs's @proof/audit and @proof/audit-test on the finished x86 build.
# The audit lists git-tracked proof sources; the work copy is an export without .git, so a throwaway local
# index of the same files is created first (nothing is committed or sent anywhere).
set -u
NIXF="--extra-experimental-features nix-command --extra-experimental-features flakes --option sandbox false --option substituters '' --offline --option filter-syscalls false --max-jobs 1 --cores 2"
cd /pr/work
L=/pr/logs; date -u > $L/audit-start.txt
git config --global safe.directory '*'
[ -d .git ] || git init -q
grep -qx '_build/' .gitignore 2>/dev/null || printf '_build/\n' >> .git/info/exclude
git add -A .
git ls-files -- 'proof/*.v' | wc -l > $L/audit-tracked-count.txt
eval nix $NIXF develop -c sh -c "'
  set -x
  dune build -j 1 @proof/audit 2>&1;      echo audit-exit \$?
  cp _build/default/proof/audit-report.txt /pr/logs/ 2>/dev/null
  dune build -j 1 @proof/audit-test 2>&1; echo audit-test-exit \$?
'" > $L/audit.log 2>&1; echo "audit phase exit $?" >> $L/status.txt
date -u > $L/audit-end.txt
