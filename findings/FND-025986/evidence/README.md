# Check a batch of openings

A host sends one ordered list of fields for a set of packet addresses the reader already has. This directory tests the size of that list in bytes. Everything here is synthetic. There are no keys, transactions, external data files or downloads.

## A short check

Use the project's isolated environment, Python 3.10 or later with assertions enabled, and the standard library. From this directory run

```sh
python3 -IB verify.py
```

This checks [the file hashes](SHA256SUMS) and four examples.

1. For a single requested packet in a tree of height 27, put a one in the first relative root and zeros everywhere else. The frame is byte 04, then 32 zero bytes, then byte 40 in hexadecimal. The smallest possible maximum for a budget of one nonzero field is 33 bytes. This frame uses 34.
2. For address 31 with value 256 in the first packet, the frame is `bc0000000fff80`. The example checks the root against a separate construction.
3. With 64 evenly spaced requests and at most 64 nonzero fields, the maximum is 2,095 bytes. The [integer certificate](envelope.py) gives a minimum of 2,094. [count.py](count.py) uses all possible byte strings up to each length.
4. Put positive labels at positions `j*1048573 mod 2^32`, for j from 0 to 1,499, with values `1 + j mod 256`. Set the last label of the last requested packet to 256. There are 1,501 positives. Among the 64 requested packets two labels are positive. Another 167 fields are explicit sibling roots. The 5,444-byte frame reconstructs the same root as a separate bottom-up tree.

## Optional tests

```sh
python3 -IB verify.py --cases
python3 -IB verify.py --full
python3 -IB verify.py --replay
```

The last option needs stock Lean 4.33.1 with leanchecker on PATH, or specify `--bin /path/to/lean/bin`. It recompiles with warnings as errors, checks [the transitive axiom report](axioms.txt) and runs a fresh kernel replay. Five of 162 statements have no transitive axioms. The rest use a subset of the standard three. Replay checks the stated mathematical model. The Python and C examples are tested separately.

For an optional second reader, use an existing C99 compiler in the same isolated environment. Use a target with 8-bit bytes, unsigned of at least 32 bits and standard unsigned integer types through 64 bits.

```sh
cc -O2 -std=c99 -Wall -Wextra -Werror -Wpedantic -Wconversion -Wshadow opening.c run.c -o run
python3 -IB verify.py --full --reader ./run
```

The executable is the test driver built here. It sees the common sorted packet addresses separately and consumes the frame in order through a byte callback. It emits labels as two bytes each and emits 32 bytes per relative root, in the same traversal order. [cases.py](cases.py) compares every output byte. On x86-64 with Clang 22 the [reader state](opening.h) is 56 bytes. This excludes local temporaries, the output field, the input stream, the requested addresses, the tree walk and the test driver. No target-device timings are claimed. The encoder can use a buffer and a second pass.

## Coverage

- [sizes.py](sizes.py) computes count estimates with fixed-width integer operations. [opening.c](opening.c) implements this separately. [count.py](count.py) tests all 16,728,768 eligible label counts across 1,024 batch sizes for distinct length and residue pairs. It checks the rounding estimate against exact coefficients on ten rows.
- [codec.py](codec.py) uses a reverse pass for the encoder. A second encoder in [cases.py](cases.py) uses unrestricted forward intervals for up to three packets. All 924 combinations of positive label count and explicit sibling count at one packet are included. Full comparisons cover 1,062 frames and 1,380,413 fields, including 12 empty, 124 with a six-bit header, 903 mixed and 23 dense.
- [paths.py](paths.py) uses the illustrative packet and branch hashes from FND-024487. The caller passes sorted distinct packet numbers. [shapes.py](shapes.py) checks all 65,809 nonempty request sets through depth four and tests 666 reconstructed synthetic roots. A separate bottom-up walk checks both extreme placements at every batch size.
- [envelope.py](envelope.py) checks the exact maximum at each budget by bounding the full count on both sides. It compares with direct sums on 1,524 small families. For packet counts 1, 2, 4, through 1,024 by doubling, it checks both extreme placements, counting a shared case once. Of 168,047 budget cases, 22,023 meet the minimum and 146,024 use one extra byte. This grid assigns no probability to wallet activity.

## Lean reading guide

[BatchOpen.lean](BatchOpen.lean) imports only Init. The following are entry points.

| Statement | Meaning |
| --- | --- |
| `BatchLower.any_competitor` | A competitor that recovers every field from at most b bytes gives an upper bound of b+1 for the proposed frame. The same frame fits the full shared budget. |
| `BatchLower.lower`, `BatchLower.all_data` | Count every allowed value tuple by a list without repetitions. Include shorter competing byte strings. |
| `BatchTree.limit`, `sharp`, `smallest`, `consecutive` | Both extremes are sharp. `adjacent_sum` and `xor_height` justify the simple count from adjacent requests. |
| `BatchTail.half`, `BatchMass.trade` | Cover the dense branch by pairing adjacent groups. A mixed group gives up at least a factor of 2^217 in count. |
| `BatchEstimate.normalize`, `binom`, `dense` | Upward rounding through a sequence of normalized ratios. |
| `BatchIdentify.residue`, `root_short`, `root_unique` | The receiver can infer the count from its residue and the byte length. |
| `BatchInterval.identify`, `identify_dense`, `identify_literal`, `terminal` | Decode one symbol and the complete integer interval, including the 31 omitted zeros. |
| `BatchCharge.shifts_fit`, `BatchQueue.combine` | Total possible rounding loss and arbitrary interleavings of the field types. |
| `BatchOpening.roots`, `labels`, `mixed`, `dense` | The four nonempty formats meet the bit budgets. The empty tuple of nondefault fields takes no bytes. |
| `BatchCertificate.accept`, `mixed_below` | Exact optimum from two integer comparisons. Mixed cases need no separate maximum search when another case already reaches that optimum. |

The model assumes an agreed tree, request set, field order and zero-subtree roots. A label may have 257 distinct values, including exhaustion. A relative root is any 256-bit word. The mathematical lower bound concerns preserving this entire tuple. It does not require arbitrary hash outputs to be reachable in a particular tree. The example hashes, the ordered traversal in code, physical transport and storage behavior are outside the formal model.
