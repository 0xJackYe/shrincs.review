# Reproducing the level selection result

The [finding](../finding.md) specifies the traversal and the cache space counted. All packet inputs are synthetic. The calculation uses only public dimensions. It has no signing code.

## What to compare first

* For 65,536 read bytes, `threshold` proves the lower bound at every cache cap and `three_rows` gives the actual choice. `one_less` checks the decisive cap, 8,421,631. `dense_threshold` uses the same traversal with no gaps in the saved levels.
* For 71,680 read bytes and 4,096 hash calls, `either_alone` and `both_threshold` distinguish two separately feasible limits from one feasible plan. The two-evaluation version follows from `reuse` and `both_values`.
* The proof prices a hash read and a packet read separately. A single fold costs one hash per word and one per branch. The `effort` score includes an extra unit, so a limit of 4,096 calls corresponds to a score of 4,097. The calculator subtracts this unit before reporting its result.

## Reproduce offline

Use an isolated copy in a setting permitted by the project's review rules. The calculator needs Python 3.10 or later. The file experiment uses POSIX positioned reads. The full replay also needs stock Lean 4.33.1. No external packages or network calls are needed. From this directory the example commands are

```sh
python3 -IB levels.py
python3 -IB levels.py --bytes 71680 --hashes 4096 --cache 8404992
python3 -IB levels.py --bytes 71680 --hashes 4068
python3 -IB verify.py --replay
```

The second example asks for the least cache that can meet both limits. It also shows the best competing pairs of read and work counts at the original cap. A pair appears if no other plan under the cap improves one count while matching or improving the other. Among ties the printed choice need not have minimum storage. The minimum-cache search checks the first feasible cap independently. The third example leaves 28 calls for the other value at the cursor.

The [verifier](verify.py) first checks the six digests in [SHA256SUMS](SHA256SUMS), then runs the independent checks. With `--replay` it builds [SparseLevels.lean](SparseLevels.lean) with warnings as errors, compares the [80 axiom reports](axioms.txt), then runs `leanchecker --fresh -v SparseLevels` in a temporary directory. Use `--bin /path/to/lean/bin` for an existing installation if necessary. The proof imports only Lean's Init. Ten statements have no axioms. The remaining reports list subsets of propext, Classical.choice and Quot.sound.

## How the checks differ

[levels.py](levels.py) jumps directly between retained levels. From a retained depth i with A marked nodes to the next depth j with B marked nodes, there are A times 2^(j-i) minus B saved hash reads. At the bottom, each marked block contributes all its words. The Lean function `traffic` instead charges one binary level at a time. The Python implementation allows depths 0 through 64. The numerical Lean proofs use 27 and the general theorems have no depth cap.

[check.py](check.py) directly descends both child subtrees with a bit per selected leaf. It checks the following cases.

| Cases | Check |
| ---: | --- |
| 1,050,667 | Every set of saved levels and every nonempty packet subset through depth 4 |
| 144,896 | All pairs of different packet indices in every layout at depths 5 and 6 |
| 700,074 | Every affordable plan covered by a short-list candidate through depth 10 |
| 87,381 | All caps in units of 64 bytes and counts through depth 8, including 63 leftover bytes at each cap |
| 16,383 | Minimum cache queries against all layouts through depth 6 |
| 74 | Depth-27 reads and root recomputations from temporary files |

[fixture.py](fixture.py) emits terminals in tree order and combines hashes from the bottom up. It groups consecutive records in one row for file reads. The files physically contain just the records needed, with a separate offset map in memory. The counts exclude the offsets and the storage system's transfer and allocation units. A separate root calculation uses a repeating pattern of 256 ordinary values outside the chosen positions. The read algorithm makes no shortcut for repeated labels.

Each check evaluates the root twice with the same read data, changing one marked word locally. The second full evaluation is also compared to the result obtained by recomputing only that word and its ancestors. The synthetic byte strings stand in for inputs to a fold. They do not implement the packet encoding or device commit procedure. For levels 3, 10 and 18, packet indices 0 and 134,217,727 result in eight reads. Indices 23,495,680 and 110,296,576 result in fourteen. Both total 58,436 bytes.

The separate `other_scale` check uses [GRV-004277](../../../graveyard/GRV-004277.md). Its full set of leaf digests is mandatory. Use one selected leaf, retain level 20 and halve the cache charge because its hashes have 16 bytes. Its work count stops with 20 sibling roots. Combining H saved hashes into those roots costs H minus 20 merges. The short list remains complete when the leaf level is mandatory because supersets preserve it. It gives 65 merges at 17,080,288 bytes and 66 at one byte less.

## Proof map

| Question | Lean declarations in WholeLevels |
| --- | --- |
| Why only d+1 candidates? | `mask_fits`, `short_list`, `choices_sound`, `choices_complete`, `adds_help` |
| What is the cost for each actual tree? | `tree_account`, `read_eq`, `trace_price`, `trace_totals` |
| What makes the maximum sharp? | `spread_total`, `spread_cells`, `profile_mono`, `all_reads`, `reached` |
| How do limits translate to feasibility? | `lower_bound`, `attainable`, `exact_test`, `joint_exact` |
| Are the evaluated values the right ones? | `reconstruct`, `reuse` |

The last row assumes correct values on exactly the saved subtrees that are read. It proves equality of ordered folds for all combining functions. It cannot establish that the host data is current or that a wallet will persist the right state.
