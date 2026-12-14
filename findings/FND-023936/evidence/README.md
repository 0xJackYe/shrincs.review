# Checking the directory page limits

The problem fixes a particular host file and a read rule. The caption "lower" means a page of 128 saved level-18 digests. One such page represents 65,536 packets. There are 2,048 lower pages. The separate header starts with a four-byte cursor, reserves the rest of its first 32 bytes, and has room for 127 upper digests. Each additional directory page has room for 128 upper digests.

## Reproduce

Use the project's isolated runner. From this directory, with Python 3.10 or newer, the following command checks the seven files named in [SHA256SUMS](SHA256SUMS) and runs the finite calculations.

```sh
python3 -IB verify.py
```

To also check the formal part, use stock Lean 4.33.1. The source imports only Init. If needed pass `--bin /path/to/lean/bin`.

```sh
python3 -IB verify.py --replay
```

This builds [DirectoryLimit.lean](DirectoryLimit.lean) in a temporary directory with warnings as errors. It compares 59 theorem reports against [axioms.txt](axioms.txt) and runs `leanchecker --fresh -v DirectoryLimit`. Three reports use no axioms. The others use only subsets of propext, Quot.sound and Classical.choice.

For positioned file reads, add `--files` to either command. This optional check needs a system with `os.pread`, large offsets and sparse temporary files. Each temporary file has a logical length just above 4 GiB. The test populates the header, directories, 8 MiB of lower hashes and at most two blocks of 512 packets. It closes each file before starting the next case. A file system that allocates all holes on truncation is unsuitable. To keep the page numbers and test roots use `python3 -IB files.py --write measured.json` with a fresh output path. No installation or network access is needed.

## Directory recipe

The file pages are numbered from zero. Page zero holds the cursor and header digests. With m directory pages the next m pages are numbered 1 to m. Lower page i, numbered from zero within the lower array, starts at file page m+1+i. The 33-byte records start at file page m+2049. The header uses digest slots 1 through 127. Every other page starts at slot 0.

The tables give intervals of lower page indices as half-open ranges. A header digest covers each region. If a region has a directory, each digest in that directory covers the stated number of consecutive lower pages. The regions and subregions are aligned powers of two.

| Plan | Range | Region size | Directory | Pages per digest |
| --- | --- | ---: | --- | ---: |
| regular | [0,2048) | 128 | 1 to 16 | 1 |
| tight | [0,224) | 2 | direct from header | 2 |
| tight | [224,256) | 32 | 1 | 1 |
| tight | [256,2048) | 128 | 2 to 15 | 1 |
| mixed | [0,256) | 256 | 1 | 2 |
| mixed | [256,480) | 2 | direct from header | 2 |
| mixed | [480,512) | 32 | 2 | 1 |
| mixed | [512,2048) | 128 | 3 to 14 | 1 |
| small | [0,2048) | 256 | 1 to 8 | 2 |

[layout.py](layout.py) materializes the exact upper addresses and checks the raw offsets of all 262,144 packet blocks. It compares a direct tree walk with the grouping formula for each of 2,048 lower positions per plan. It counts 2,098,176 unordered pairs including equal positions per plan. Every middle page contains at least 32 records. At most two of those records are on selected paths. Thus each middle page visited for one of the two requests must still be read. Each visited lower page has 128 hashes and at most two selected blocks. The union of the single-request page sets gives the exact hash pages in these plans. Each lower-page pair allows two raw blocks with disjoint page ranges. The peak counts below are therefore sharp.

| Plan | Header digests | Directory pages | Header, directories and lower array in bytes | Maximum pages read |
| --- | ---: | ---: | ---: | ---: |
| regular | 16 | 16 | 8,458,240 | 15 |
| tight | 127 | 15 | 8,454,144 | 15 |
| mixed | 126 | 14 | 8,450,048 | 16 |
| small | 8 | 8 | 8,425,472 | 17 |

## Independent checks and limits

[files.py](files.py) uses 71 index pairs per plan. It requests each touched page once, reads a 33-byte record across pages when necessary and checks the actual set of offsets against the group calculation. A synthetic repeating pattern allows a separate reference fold without constructing the whole packet array. The file traversal gets no discount for repetition. Starting with deliberately old digests on the selected paths, it checks the first root against a reference, then uses the saved sibling values to try another value for the first packet after closing the file. The SHA-256 inputs are synthetic tree labels. This test does not implement a signature algorithm, a storage protocol or a wallet. Counts are independent of the operating system's page cache. Running time and device transfer counts are outside the claim.

[project.py](project.py) checks the reasoning that connects the counted file pages to the formal hierarchy. For a smaller tree of four mandatory pages with four digests each, it places optional upper hashes at all subsets of 14 possible positions. This includes stored nodes strictly inside lower pages. For each pair it checks that moving to one relevant upper record per lower subtree cannot increase the required page set, that the hierarchy gives the exact projected set and that the relaxed formal charge can only lower it. It uses a fixed interleaving of the available slots, so enumeration here is over subsets, not all permutations. The proof of the slot bound in Lean allows any page assignment.

## Formal scope

The namespace is `DirectoryLimit`. The formal part starts from an abstract hierarchy of stored nodes, labelled by slot number. Slot 0 stands for a virtual root. `holds` assigns each vertex the number of lower pages whose nearest stored ancestor is that vertex, counting the page's own root as a possible ancestor. Unused slots may be zero-weight children of the virtual root. The text of the finding proves how a file induces the hierarchy. The implementation of the file reader and the transfer from file offsets to the abstract model are checked separately by the two finite programs.

| Question | Declarations |
| --- | --- |
| Can two sufficiently separated raw blocks be selected in any two lower pages? | `five_each`, `distant`, `anchor` |
| Why can no layout reach 14 read pages? | `fourteen_impossible` for the forced sibling slots |
| Why does each group with at least two bare pages get its own digest witness? | `separate`, `ascend`, `token_exists`, `distinct_tokens` |
| Why can those witnesses use at most one extra page in the five-page calculation? | `no_third`, `other_equal`, `one_external`, `header_and_one` |
| Why does the four-page calculation leave only the header? | `extra_zero`, `four_pages` |
| What changes with six pages left? | `zero_root`, `one_exception`, `exact_shape` |
| What is the minimum number of directories? | `need_for_15`, `need_for_16`, `need_for_17` |
| Do the proposed layouts satisfy the required geometry and cost bounds? | `good_regions`, `unique_regions`, `within`, `endpoints`, `space_and_reads` |

The charge in `Budget` ignores all extra digest pages that only contain required records with no heavy descendant. It is a lower bound even when such pages would actually be read. `Six` uses all owners with positive counts and `DyadicStep` uses just one consequence of the power-of-two subtree sizes. In `allowance`, two selections of the same lower page may be charged twice. The upper bound is attained by separated requests at the endpoints. The model fixes the level-18 array and disjoint, aligned storage. It permits fewer or more upper digests, arbitrary nesting and arbitrary upper page addresses. It does not address changing the fixed row, overlapping records, compression, replicated digests, free prior reads or a different traversal.
