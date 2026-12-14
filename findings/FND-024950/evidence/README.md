# Checking in-place counter updates

Use synthetic data only. The only file being modeled is an array of 65,536 bytes in memory. There is no wallet access, I/O to a device, signing or network operation. All programs are original to this contribution except the counting lemmas adapted from my earlier FND-024487.

## Reproduction

Use the project's isolated environment, Python 3.10 or newer, and assertions enabled. The programs use only the Python standard library. Run the following commands from this directory.

```sh
python3 -IB verify.py
python3 -IB verify.py --replay
python3 -IB verify.py --full
```

The first command checks the [manifest](SHA256SUMS), cardinalities, ranks, colors, four complete counter histories and 140 shorter file trials. The second also rebuilds the [formal model](AtomicSnapshot.lean) with warnings as errors. It requires stock Lean 4.33.1 and leanchecker, already on PATH or supplied with `--bin /path/to/lean/bin`. The third includes the large files. The flags can be combined. The large trials may take many minutes. Each simulated interruption calls the reader again. Use `--page 512`, `--page 1024`, `--page 2048` or `--page 4096` to select the corresponding file trials. The other short checks still run.

The full run compares each generated trace against its own digest in [verify.py](verify.py). To retain a trace use a new path, for example

```sh
python3 -IB trials.py --page 512 --full --save trace512.json
```

Each row in `writes` gives the page number, the decoded mode after that write, and SHA-256 of all 65,536 bytes at that cut. The trace starts at the pending image. The initial mark is a separate replacement. Modes 0 and 1 mean ordinary and pending. Modes 2 and 3 record the parity of the old byte. The next V modes are value pages and the following 2R modes are support pages in the first and second passes. These mode numbers are the parsed representation. The field packing is in `tag` and `untag` in [machine.py](machine.py).

## Checks to expect

| Check | Expected |
| --- | ---: |
| Split rows in [direct.py](direct.py) | 66,563 |
| Subset rank and inverse pairs | 65,814 |
| Prefix counts with a distinguished position | 30,870 |
| Increasing lists in [testmix.py](testmix.py) | All 16,383 nonempty subsets of 0 through 13 |
| Mixed ranks, changing edges, shared endpoints | 2,064,384 / 589,921 / 169,965 |
| Complete histories in [history.py](history.py) | 4 times 256 increments with 3,088 cut checks |
| Quick file trials in [trials.py](trials.py) | 140 files and 744 cuts |
| Full file trials, including the quick files | 162 files and 1,996 cuts |

| Page bytes | Full files | Cuts | Longest trace | Writes to page zero in that trace |
| ---: | ---: | ---: | ---: | ---: |
| 512 | 38 | 664 | 435 | 218 |
| 1,024 | 38 | 406 | 217 | 109 |
| 2,048 | 38 | 282 | 107 | 54 |
| 4,096 | 48 | 644 | 53 | 27 |

The `header-1` case attains the maximum in every row for this writer. It inserts at offset 201 in the sorted list. The last row adds trials of each header length, shifts across value page boundaries, and consecutive positions at both ends. The `top` case needs just one control write. The rank and every encoded value stay zero. No claim of a typical workload or a lower bound on writes follows from these traces.

For every trial the checker forms an independent expected vector by changing a single entry in a dictionary and sorting the positions. At each cut it passes only the chosen layout and the bytes to `restart`, compares the recovered state with the expected one, and compares the next page and its complete contents against the uninterrupted schedule. The final bytes must match a direct encoding. Every phase is exercised. The mark at a zero position with a full file is representable, but its larger successor is declined before any writes. The history tests include the transition to 256 and refusal to mark an exhausted position.

## Formal statement map

The model compiles in a fresh directory. The script compares 201 theorem reports with [axioms.txt](axioms.txt), then runs `leanchecker --fresh -v AtomicSnapshot`. Nineteen reports have no axiom dependencies. The others use subsets of the standard propext, Quot.sound and Classical.choice.

| Statement in [AtomicSnapshot.lean](AtomicSnapshot.lean) | Scope |
| --- | --- |
| `RewriteCount.width`, `more_strings` | Independent support field width and adjacent impossible case |
| `RewriteTree.unpack_ok`, `restore` | Both directions of the count-based recursive ordering |
| `RewriteInsert.increasing`, `included` | Strict order when omitting or inserting one fixed position |
| `RewriteRank.decode`, `same_page` | Inverse of a mixed rank and a criterion for skipping a page |
| `RewriteColor.ten_colors`, `edge` | Three reductions, unique edge and endpoint |
| `RewriteLayout.recover_header`, `RewriteFile.read_write` | Bit capacity, tags and recovery from the three packed words |
| `RewriteJob.discover`, `support_ok`, `value_ok` | Address reconstruction, the inserted offset and the old data |
| `RewriteResume.repeat_cut` | A second interruption recovers the remaining suffix again |
| **`RewriteLocal.insertion`** | Stable endpoints, single-page writes, size, count and restart from every active file |
| **`RewritePositive.existing`** | Existing counter, parity, exact write count and result |

For insertion the path in the theorem is determined by the address. The data at the omitted leaf have a single possibility. The other positions and all positive values are arbitrary within the capacity bound. During a positive increment the vector of positive bytes includes the selected position. The encodings use little-endian integers. In an active file the decoder is given the layout and file words. Neither the original vector nor the cut number is a decoder input.

## Implementation notes

The mathematical inverse counts all images below a threshold. The executable [ranks.py](ranks.py) follows the selected path through left-count rows. A split with capacities a and b and k positions has weight C(a,i) C(b,k-i) at i. Neighboring weights have ratio (a-i)(k-i) divided by (i+1)(b-k+i+1). The binary splitting function returns the product of successive ratios and the sum of preceding partial products over a range with a common denominator. Reflection and the middle row shorten the sum.

For one missing position the capacities are h-1 and h, or h and h-1. Write S for the symmetric prefix strictly below d and w for the symmetric weights. The asymmetric prefix is

```text
(h (2h-k) S ± d (h-k+d) w[d]) / (2 h²).
```

Use plus for a missing left position. In that case the multiplier at i is (h-i)/h. Subtracting consecutive terms i(h-k+i)w[i] gives h(k-2i)w[i], so the prefix correction telescopes. A missing right position reverses the sign. The guess for the starting row uses logarithms. Every row selection is settled by exact integer comparisons. Caches contain binomial coefficients, row weights and prefix counts, all functions of public dimensions.

Within a selected row the right child's rank changes fastest. [mixes.py](mixes.py) uses the resulting embedding and its lower prefix count for both endpoint decoders and the two possible further edges needed by the color. No transition table is stored.

The formal statements concern the mathematical format and traces. The Python shortcuts and byte operations are tested separately. Working memory and running time are unrestricted. Correct input, one serialized writer, durable atomic page replacements and no outstanding writes across restart are assumptions. Nothing here checks storage hardware, establishes authenticity or decides which pending outcome the host should install.
