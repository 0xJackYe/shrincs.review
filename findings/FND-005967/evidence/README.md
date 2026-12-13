# Evidence: P2MR interpreter rules that no node test checks

Everything here was written for this finding and run on a local machine (macOS, 10 cores), on regtest only.
Nothing was sent to the SHRINCSNET signet or any other network.

## Files

| File | What it is |
|:--|:--|
| `apply_mutants.py` | Inserts the six changes and the control into `src/script/interpreter.cpp`, each selected at run time by the environment variable `P2MR_MUT`. Fails if any edit site is not found exactly once. |
| `mutants.diff` | The resulting diff against the pinned file (blob `2f3989308d270872db9e1c869b9084d232eb8925`). With `P2MR_MUT` unset or 0 every added condition is false, so the code behaves as pinned. |
| `feature_p2mr_gaps.py` | 12 extra spends in the `Case` format of `test/functional/feature_p2mr.py`, which it imports and subclasses. Proposed as an addition to the node's tests. |
| `gaps_blockonly.py` | Runs the same 12 cases through `generateblock` only and logs, per case, whether the block result is as on the pinned code. |
| `blockonly-results.txt` | Its output under each setting (txids elided). |
| `p2mr_gap_vectors.json` | The 12 spends as written by `feature_p2mr_gaps.py` with `TEST_DUMP_DIR` set, on the unchanged node: the same format as the node's `src/test/data/p2mr_script_vectors.json`. |

## Build

- Source: `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`, copied to a separate tree.
- `src/script/interpreter.cpp` before: SHA-256 `536077b8ac8f76b48f437662b37d9e84fd3832ab453ee14a1abe5afe06ce4132`
  (git blob `2f3989308d270872db9e1c869b9084d232eb8925`); after `apply_mutants.py`: SHA-256
  `feffc9b6af8843fb04f235effa4ec2f789602c19c04cdc89086e5a8335fc09ce`.
- `cmake -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo -DBUILD_TESTS=ON -DENABLE_WALLET=ON -DBUILD_GUI=OFF -DENABLE_IPC=OFF -DWITH_ZMQ=OFF -DBUILD_BENCH=OFF`
- `cmake --build build -j10 --target test_bitcoin bitcoind bitcoin-cli` (Apple clang, system `c++`).
- Python 3.13 for the functional tests.

## The settings

| `P2MR_MUT` | Change, for P2MR leaf versions only | Pinned line |
|:--|:--|:--|
| unset or 0 | none (the pinned code) | |
| 1 | the validation weight budget is never enforced | 428-430 |
| 2 | a check with an unknown public key type is not charged against the budget | 422-427 |
| 3 | OP_IF and OP_NOTIF arguments need not be minimal (0xc2 and 0xc4) | 728 |
| 4 | OP_CHECKMULTISIG is available in leaf version 0xc4 | 1222 |
| 5 | OP_SUCCESSx does not end a script of leaf version 0xc4 | 2081 |
| 6 | the initial limit of 1000 stack elements is not applied (0xc2 and 0xc4) | 2090 |
| 100 | control: the lowest bit of the control block is not checked | 2264 |

## Commands, for each setting `m`

```
P2MR_MUT=$m build/bin/test_bitcoin --run_test=p2mr_tests,script_tests,transaction_tests,shrincs_tests,p521_tests,sigcache_tests
for s in $(build/bin/test_bitcoin --list_content 2>&1 | grep -E '^[A-Za-z0-9_]+\*?$' | tr -d '*'); do
  P2MR_MUT=$m build/bin/test_bitcoin --run_test=$s
done
P2MR_MUT=$m python3 build/test/functional/feature_p2mr.py
P2MR_MUT=$m python3 build/test/functional/rpc_blockchain.py
P2MR_MUT=$m python3 build/test/functional/feature_framework_unit_tests.py
P2MR_MUT=$m python3 build/test/functional/feature_p2mr_gaps.py   # after copying it into build/test/functional/
```

The unit suites were run 8 at a time with `xargs -P8`; the functional tests with distinct `--portseed` values.

## Results

| Setting | 6 P2MR-related unit suites | All 156 unit suites | `feature_p2mr.py` | `rpc_blockchain.py`, `feature_framework_unit_tests.py` | `feature_p2mr_gaps.py` |
|:--|:--|:--|:--|:--|:--|
| 0 (pinned code) | pass | pass | pass | pass | pass |
| 1 budget not enforced | pass | pass | pass | pass | **fail** |
| 2 unknown key type not charged | pass | pass | pass | pass | **fail** |
| 3 OP_IF not minimal | pass | pass | pass | pass | **fail** |
| 4 OP_CHECKMULTISIG in 0xc4 | pass | pass | pass | pass | **fail** |
| 5 OP_SUCCESSx ignored in 0xc4 | pass | pass | pass | pass | **fail** |
| 6 no initial stack limit | pass | pass | pass | pass | **fail** |
| 100 control | **fail** (3 errors) | not run | **fail** | not run | pass |

Exit codes are those of the commands above; "pass" means exit 0 and "No errors detected" or "Tests successful".

### How each change fails `feature_p2mr_gaps.py`

| Setting | First case that fails, and how |
|:--|:--|
| 1 | "200 checks of one SHRINCS signature": the mempool accepts it (`AssertionError: No exception raised`) |
| 2 | "200 checks with an unknown key type": the block is accepted (`generateblock` raises nothing) |
| 3 | "OP_IF argument 2, PQC leaf version": the mempool accepts it |
| 4 | "OP_CHECKMULTISIG, ECC leaf version": the mempool accepts it |
| 5 | "OP_SUCCESS, ECC leaf version": the mempool refuses it with "Opcode missing or not understood", not the expected soft-fork reason |
| 6 | "1001 stack elements, PQC leaf version": the mempool accepts it |

### Block acceptance under each setting (`gaps_blockonly.py`)

`feature_p2mr_gaps.py` stops at its first failure. `gaps_blockonly.py` runs all 12 cases through `generateblock` only and
logs each result, so it shows what each change does to consensus. Output in `blockonly-results.txt`:

| Setting | Cases whose block result differs from the pinned code |
|:--|:--|
| 0 | none (12 of 12 as expected) |
| 1 | both 200-check spends: block accepted |
| 2 | 200 checks with an unknown key type: block accepted |
| 3 | OP_IF on 0x02, both leaf versions: block accepted |
| 4 | OP_CHECKMULTISIG in 0xc4: block accepted |
| 5 | OP_SUCCESSx in 0xc4: block rejected ("Opcode missing or not understood") |
| 6 | 1001 stack elements, both leaf versions: block accepted |

### Control

Under setting 100, `p2mr_tests/script_vectors` reports three errors on the vector "lowest bit of the control block not
set" (`src/test/p2mr_tests.cpp` lines 82, 83 and 90), and `feature_p2mr.py` stops with `AssertionError: No exception
raised` on the same case. `feature_p2mr_gaps.py` passes under it, as it does not target that rule.

## Witness sizes of the added spends (unchanged node)

| Case | Witness bytes | Items |
|:--|--:|--:|
| 5 checks of one SHRINCS signature | 711 | 4 |
| 200 checks of one SHRINCS signature | 1,119 | 4 |
| 200 checks with an unknown key type | 537 | 4 |
| OP_IF on 0x01 or 0x02 (each leaf version) | 107 | 3 |
| OP_CHECKMULTISIG, 0xc4 | 106 | 2 |
| OP_SUCCESSx, 0xc4 | 101 | 2 |
| 999 stack elements, 0xc2 | 2,633 | 1,001 |
| 1001 stack elements, 0xc2 | 2,606 | 1,003 |
| 1001 stack elements, 0xc4 | 2,638 | 1,003 |

The budget of a spend is its witness size plus 50, less 50 per check with a non-empty signature. The 200-check spend
has 1,169 units, so its 24th check fails on the unchanged node.
