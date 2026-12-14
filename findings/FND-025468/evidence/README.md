# Checking one-pass page transfers

These examples use synthetic files only. They never open a wallet or talk to a storage device. The mathematical arguments use integer arithmetic. All source in this directory is original to this contribution, with arithmetic lemmas, fixture generation and checks adapted from my earlier FND-024950.

## Start here

Use the project's isolated environment and Python 3.10 or newer with assertions enabled. The checker uses only the standard library. From this directory choose one of the following.

```sh
python3 -IB verify.py --brief
python3 -IB verify.py
python3 -IB verify.py --brief --replay
```

The first command checks [the manifest](SHA256SUMS) and both worked examples. The second also performs two exhaustive tests. The third adds proof checking, recompiling with warnings as errors and replaying the result with a fresh kernel. It needs stock Lean 4.33.1 with leanchecker on PATH or supplied by `--bin /path/to/lean/bin`. Omitting `--brief` runs the exhaustive tests as well.

- [test_transfer.py](test_transfer.py) enumerates pairs of strictly increasing lists of the same length and tries every input. Four layouts use the numbers zero through seven. A fifth uses zero through nine. Of 1,129,700 inputs, 244,578 pass the guards. All 493,096 direct states, including initial states, decode to the two correct ranks and the right remaining count. The test includes decreases.
- [test_shifts.py](test_shifts.py) checks 484,694 cuts for words up to length eight on three symbols and 745,472 cuts through length twelve on two symbols. It also checks 1,407,344 next writes, including cases with equal adjacent bytes. Longer structured cases extend to 19,267 occupied positions before insertion.

## Optional byte comparison

The file tests reuse four small modules from the earlier format. In a review repository checkout containing [FND-024950](https://github.com/shrincsnet/shrincs.review/tree/7c8c99f7398ae84941bc202040f568bc6f11a81e/findings/FND-024950/evidence) use its evidence directory. The [checker](verify.py) pins all four file hashes before copying the modules to a new temporary directory. The comparison makes no downloads. Use a network-disabled isolated environment as required by the project.

```sh
python3 -IB verify.py --brief --base ../../FND-024950/evidence
python3 -IB verify.py --brief --base ../../FND-024950/evidence --full
```

The first command runs the 140 small comparisons. The second includes all 162. To run one page size add, for example, `--page 512`. To retain the two JSON files per size use `--save` with an existing empty output directory. A full run can take several minutes.

[compare.py](compare.py) reconstructs both traces from the same marked initial image. It applies every original write and compares the complete original trace with the digest published in FND-024950. It also checks the digest of each new trace, the exact final file, the resolved vector and the next page and its entire contents at every new cut. The two writers may encode progress differently. Each trace triple gives the changed page, a mode and the digest of all 65,536 bytes. The previous trace uses the earlier parser's mode. The new one uses the high part of the tag above the low 32 bits.

| Page bytes | Cases | Original writes | Revised writes | Original page zero | Revised page zero | Direct passes | Fewer writes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | 38 | 664 | 279 | 351 | 87 | 24 | 17 |
| 1,024 | 38 | 406 | 204 | 222 | 87 | 24 | 17 |
| 2,048 | 38 | 282 | 168 | 160 | 87 | 24 | 17 |
| 4,096 | 48 | 644 | 291 | 346 | 114 | 33 | 26 |
| Total | 162 | 1,996 | 942 | 1,079 | 375 | 105 | 77 |

The 52 increments at positive positions use the previous writer unchanged. Five insertions use its original support procedure. Each of these finishes in one write. Of the 105 direct insertions, 77 save writes and 28 tie. The set includes many short inputs and deliberately includes the same near-capacity insertion at all four page sizes. Totals are descriptive. No distribution of wallet activity is assumed.

Extra tests, excluded from the table, deliberately force eight fallback paths that still move values, verify four histories of 256 increments with 3,080 interruptions and check capacity refusal. The refusal happens before the first write.

## How the files correspond

- [transfer.py](transfer.py) implements the one-pass decision and reader. Its inputs are two increasing rank maps and the number of entries below any argument for each map. At an upper step the old digit must be possible and the new digit impossible under the old interval. At the lower steps a projected bit must switch on every digit. The code checks these properties before issuing a write.
- [shifts.py](shifts.py) implements the run check and restoration without a supplied cut. One trailing zero is virtual. The reader can remove any one symbol of the identified run.
- [adapter.py](adapter.py) supplies the original rank functions, the high bits in page zero, exact tag offsets, fixed data pages and stable file layout. It uses the prior rank sweeps if any direct guard fails. A value shift starts by writing the new control page containing any high value bytes. Unchanged value pages are skipped. When all are unchanged the writer can go straight to the final control page.

## Lean statement map

[DirectUpdate.lean](DirectUpdate.lean) imports only Init. The [axiom report](axioms.txt) lists all 92 statements.

| Statement | What to check |
| --- | --- |
| `OnePass.translate`, `OnePass.exact_residue` | Full aligned intervals force a translation. Short old intervals identify a rank by its low digits. |
| `OnePass.still_old`, `OnePass.already_new` | The top-down digit test before and after the write. |
| `OnePass.search`, `OnePass.decode_sum` | The reader discovers the cut without a cut argument. The checked bit flips make the exclusive-or sum telescope. |
| **`DirectUpdate.rank`** | One tag under 128 for every cut, unchanged high control quotient, exactly one changed digit per step, write comparison against both sweeps. |
| `RunShift.undo`, `RunShift.recover`, **`RunShift.resume`** | Decode a duplicated run, handle the final zero, recover the exact outstanding value pages after any prefix and finish. |
| `DirectUpdate.original`, `TransferCost.concrete` | Fallback counts, the four caps and the direct examples at full width. |
| `PageLimit.lower`, `PageLimit.within_two` | A changed page must be replaced at least once even if other intermediate file representations are allowed. |
| `PageLimit.new_codes`, `PageLimit.original_values`, `PageLimit.original_sweep` | The extra progress codes occupy disjoint ranges and fit the original tag fields. |

These theorems concern the transition rules on numbers, digits, value words and pages. The increasing maps and the representation of stable files are inputs from FND-024950. The rank theorem assumes the stated tests hold and requires no claim about how frequently they succeed. Bit selection is parameterized by any public deterministic function. The Python implementation and the earlier file machinery are separate from this formal check. No time or working memory limit is imposed.
