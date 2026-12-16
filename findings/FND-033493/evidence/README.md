# Evidence

All runs: shrincsnet/bitcoin-dev built from source on x86_64 Linux, GCC 16.2.1, RelWithDebInfo, no
sanitizers, local regtest only. The tree was PR 66 (52785a92 plus two fuzz targets and a changed
bullet in `doc/p2mr-pqc.md`); none of the tests below uses those.

| File | What it is |
|---|---|
| `plant.py` | Applies one of 20 changes (ids PA-PN, TA, TB, TE, VA-VC) to `src/policy/policy.cpp`, `src/script/p2mr.cpp` or `src/validation.cpp`. |
| `changes.diff` | The 20 changes as diffs against 52785a92. 19 change one line; PJ adds three. |
| `run_one.sh` | Plants one change, rebuilds, runs `ctest -E secp256k1` and eight functional tests, restores the tree. |
| `results-existing-tests.txt` | One line per change with the existing tests. |
| `all-six.diff`, `all-six-summary.txt` | The six missed changes planted together; ctest and the default functional suite. |
| `added-test.diff` | Three `p2mr_tests` cases (the offered pull request). |
| `results-with-added-test.txt` | One line per change, ctest only, with the added test. |

## Reproduce

Run from the root of a shrincsnet/bitcoin-dev checkout at 52785a92; `<evidence>` is this directory.

```
cmake -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo && cmake --build build -j6
for m in base PA PB PC PD PE PF PG PH PI PJ PK PL PM PN TA TB TE VA VB VC; do
  SRC=$PWD OUT=/tmp/out bash <evidence>/run_one.sh $m
done
git apply <evidence>/added-test.diff
for m in base PA PB PC PD PE PF PG PH PI PJ PK PL PM PN TA TB TE VA VB VC; do
  NOFUNC=1 SRC=$PWD OUT=/tmp/out2 bash <evidence>/run_one.sh $m
done
git apply <evidence>/all-six.diff   # on a clean tree, without added-test.diff
cmake --build build -j6 && (cd build && ctest -E secp256k1 && python3 test/functional/test_runner.py)
```

The changes were written by hand alongside the added test, each breaking one rule in one way; they
stand for plausible mistakes, not observed bugs. `results-existing-tests.txt` was made before
`run_one.sh` gained its `NOFUNC` option and its column of failing test-case names.
