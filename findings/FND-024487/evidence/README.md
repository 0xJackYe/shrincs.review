# Reproducing the sparse snapshot bound

The table below identifies which checks support each claim. None needs a network service, wallet, public key or signing operation. Use the project's isolated runner. The Python programs require Python 3.10 or newer with assertions enabled. They use the standard library.

| Question | Check |
| --- | --- |
| Where does the threshold come from? | [arithmetic.py](arithmetic.py) checks the counts by direct integer binomial coefficients. [SparseSnapshot.lean](SparseSnapshot.lean) checks separate integer bounds with balanced products. |
| Can rounding lose an entire group? | The Lean statements about probability weights and positive widths cover every supported split. Python compares against 3,359 exact distributions and 103,765 group decisions at four starting widths each. |
| Can every encoded tree fit? | The formal interval model includes actual integer decisions, all three rescaling rules, emitted bits and finalization. The reader checks the chosen branch for every decision of that tree. |
| Do implementations agree? | [cases.py](cases.py) compares the Python writer and reader with any supplied build of [reference.c](reference.c). It checks every output byte, including padding. |
| Can a single scan recover both paths? | [rebuild.py](rebuild.py) checks the separate model in [restore.py](restore.py) against full small trees and an independent bottom-up reference at full size. |
| Does the small table return the same numbers in reverse? | The optional [sweep.c](sweep.c) compares every half size and occupancy against a forward table using quotient and remainder for both roundings. |

## Run the checks

From this directory, start with the fixed file list in [SHA256SUMS](SHA256SUMS) and the short checks.

```sh
python3 -IB verify.py
```

This checks the 11 file digests, the integer counts, exact small distributions at every height, 72 snapshot cases and 16,384 eight-packet comparisons. Add `--full` for all 90 cases and 90 scans of a tree with 134,217,728 logical packets. It compares two generated tables with fixed digests. To keep the tables, use new output paths.

```sh
python3 -IB verify.py --full
python3 -IB cases.py --save cases.json
python3 -IB rebuild.py --full --save rebuild.json
```

With stock Lean 4.33.1 on PATH, add `--replay` to either verification run. Use `--bin /path/to/lean/bin` for a different location. The following command includes both optional groups.

```sh
python3 -IB verify.py --full --replay
```

The verifier compiles the single source in a fresh directory with warnings as errors. It checks all 118 theorem names and their transitive axioms against [axioms.txt](axioms.txt) and calls `leanchecker --fresh -v SparseSnapshot`. Ten reports use no axioms. The others use only subsets of propext, Quot.sound and Classical.choice. This includes the three large inequalities evaluated by the kernel, without any external calculator.

### Optional C comparison

Compile in an isolated directory with an existing C99 implementation, 8-bit bytes, 32-bit unsigned int, exact-width 32-bit and 64-bit unsigned integers and binary standard input and output. Keep assertions enabled. From this directory on a compatible Unix system the following commands use temporary output paths in the current working directory. Choose unused names.

```sh
cc -std=c99 -O2 -Wall -Wextra -Werror -Wpedantic reference.c -o snapshot-model
python3 -IB verify.py --full --binary ./snapshot-model
cc -std=c99 -O3 -Wall -Wextra -Werror -Wpedantic sweep.c -o snapshot-sweep
./snapshot-sweep
```

The second program includes the first source to reuse its lookup function. The full sweep is intentionally separate. It checks 360,355 combinations of half size and smaller population and 1,667,315,737 positive group indices. Its last line should be `31 360355 1667315737`. It does not enumerate all subsets. A second local build with Clang used `-fsanitize=undefined,unsigned-integer-overflow -fsanitize-trap=all`. None of the C programs is a file parser for arbitrary external data.

## What to compare

| Active positions | Layout | Used bits | Unused bits | Synthetic hash calls |
| ---: | --- | ---: | ---: | ---: |
| 19,267 | Adjacent from zero | 524,275 | 13 | 1,255 |
| 19,268 | Adjacent from zero | 524,285 | 3 | 1,283 |
| 19,268 | Adjacent at the high end | 524,286 | 2 | 1,283 |
| 19,268 | Evenly spaced | 524,285 | 3 | 283,307 |
| 19,268 | Affine placement | 524,285 | 3 | 277,377 |

These are cases 40, 41, 51, 60 and 78, indexed from zero. The first has an ordinary cursor. The other four include a pending position. The file is always exactly 65,536 bytes including header, final bits and zero fill. The high-end example attains the upper bound on used bits for this code. The largest scan count includes 28 default hashes and 28 calls to compute a second candidate root.

The Python decoder passes records to a callback in increasing index order. It keeps up to four rows of ten integer slots for the tail calculation. The integer table in C occupies 320 bytes. The 65,536-byte fixture, input pairs, control variables, call stack, output paths and interpreter overhead are separate. The upper bound is on snapshot size, not total RAM.

## Proof map

All names below refer to the single [Lean source](SparseSnapshot.lean).

1. `SnapshotCount.product_fact` proves that the balanced product gives the factorial. `last`, `before` and `after` in that namespace check the three inequalities used at the boundary. `SnapshotLimit.cannot_fit` compares the marked subfamily with the number of all byte strings up to the limit.
2. `SnapshotBinom.factorial`, `adjacent` and `vandermonde` derive the counts. `SnapshotPair.middle` and `balance` pair the mirror weights. `SnapshotPair.estimate` bounds the rounded ratios. `SnapshotRatio.machine` bounds the integer products in a table update.
3. `SnapshotLoss.yes` and `no` bound the integer split. `uniform` covers a fair bit and a byte. `SnapshotPlan.trials` and `halves` include the complement and orientation decisions. `SnapshotLimit.charges` and `shifts` account for every node of the data tree.
4. `SnapshotWindow.available` proves rescaling can finish within 32 shifts. `SnapshotWindow.emitted` gives the size bound for a run. `SnapshotBits.inverse` recovers the branch or byte from an interval. `SnapshotBits.read_next` and `suffix_digit` describe the zero-extended bit reader.
5. `SnapshotOutput.writer` checks delayed bits against the chosen binary fraction. `SnapshotReader.roundtrip` proves every encoded decision selects the intended cell. `SnapshotReader.achievable` supplies a run and the length bound for every modeled tree.

The mapping from a sorted list to occupied leaves, the interpretation of the prefix fields, and the conversion of recovered choices to the list are explained in the finding. The formal reader is a relation on decision sequences. The proof checks the decisions and their bit costs. It does not verify either implementation, instruction counts, file I/O, persistence, the hash functions, or a signing or recovery policy.

## Synthetic tree check

[restore.py](restore.py) evaluates the ordinary packet as a sum of powers of 257. Occupied packets arrive in order. Gaps are filled by the largest aligned empty subtrees that fit. A stack holds at most one partial subtree per height. The scan keeps sibling paths for the cursor and a second request. For a pending mark, a second pass over the saved cursor siblings changes one digit. If the paths diverge, the alternate subtree replaces the corresponding sibling on the other path.

The reference evaluates the ranks in the opposite order and rebuilds all represented levels again after the change. On eight packets the test includes every subset of occupied packets and every ordered pair of locations. For the large cases it builds a dictionary for each occupied level. It compares ranks, every sibling, both roots where applicable and the exact number of hash calls. The example SHA-256 leaf and branch inputs start with different one-byte labels. They serve only to make the comparisons reproducible.
