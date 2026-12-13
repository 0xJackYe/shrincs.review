# Reproducing the counter recovery experiment

Read the [finding](../finding.md) for the algorithm and assumptions. Everything here uses synthetic counters. No code generates keys or signatures. No package downloads, network calls or live wallet tests are needed.

## Shortest check

Compare `last-slot-before` and `last-slot-after` in [vectors.json](vectors.json). Both have the same 33-byte word, position and 27 sibling hashes. The device root starts with `22c3bd1d` before the update and `06e52c75` afterward. The first permits a **new reservation** of slot 255. The second requires exhaustion. Neither gives authority to invoke.

The independent [Node decoder](verify.mjs) checks all 14 fixtures, including stale data and invalid lengths. A case inherits the shared path unless it supplies an override. Hex strings preserve leading zeroes. A reservable result describes a proposed update.

## Checks

For trusted local copies of this experiment, the commands below use Python 3.10 or later on POSIX, Node built-ins, and Lean 4.33.1 with its standard library. Reviewers should follow the project's isolation rules for contributor evidence. All paths are relative to this directory.

```sh
python3 -B -m unittest -v test_model test_exit test_cursor test_reads
python3 -B explore.py
python3 -B mixed.py
python3 -B vectors.py | cmp - vectors.json
node verify.mjs
python3 -B proofs.py
```

Set `LEAN` to an existing executable if needed. The proof runner builds in a temporary directory with warnings as errors. It prints the dependencies of the main results and rejects incomplete proofs.

| Module | Scope |
| --- | --- |
| [Counters](Counters.lean) and [Intent](Intent.lean) | Arithmetic from FND-002786, new old-rank encoding, exact recovery and refusal without a unique match |
| [Recovery](Recovery.lean) and [Wallet](Wallet.lean) | One serial writer, distinct written and acknowledged phases, no repeated invocation, no use of a committed pair abandoned at restart across any finite continuation |
| [Merkle](Merkle.lean) | The accepted path and rank are correct if none of the compared inputs collide. Updating the selected digit leaves every other digit and packet unchanged. |
| [Index](Index.lean) | Only nodes along the selected path can become stale. Their replacements are partial hashes of one opening. Interrupting any subset of those writes preserves restart. Switching paths substitutes one sibling. |

The mathematics abstracts over the hash function. Lean lists directions and siblings from the root down. Recursive evaluation returns from the leaf up. The Python and JavaScript implementations consume siblings bottom up. The proof concerns these mathematical operations. It assumes the protected root and atomic writes and does not verify the language runtimes or file persistence.

## Binary layout used in the fixtures

```text
D = ASCII("counter-lab/old-rank-intent/32x257/v1") || 0x00 || uint8(depth)
leaf(x) = SHA256(D || 0x00 || BE33(x))
parent(l,r) = SHA256(D || 0x01 || l || r)
```

For key k, use packet floor(k/32) and digit k modulo 32. At level b counted from zero at the leaf, a one in bit b of the packet number places the running hash on the right. The four-byte cursor is big endian. The sparse cache keys are pairs of level and position. A missing entry defaults to the zero-subtree hash and still has to authenticate. The example fixes one synthetic wallet.

## Test boundaries

- [test_model.py](test_model.py) checks all 8,192 position and slot pairs against both roots at full depth. [explore.py](explore.py) explores four active keys across two packets with two slots left each. Its independent oracle checked 14,493 restart states and 144,844 event cuts.
- [test_cursor.py](test_cursor.py) compares the index to a full read and an independent dense tree. Three active keys in eight packets give 7,200 restart states and 80,970 cuts, including 13,104 interrupted hash repairs. A separate depth-27 test switches between extreme positions.
- [test_reads.py](test_reads.py) measures bytes returned by positioned file reads with in-memory offsets. A scan raises an error. It covers every split level at depths 1, 2, 8, 16 and 27 with all required hashes materialized. It also tests rebuilding a missing index from intact packets. File offsets, system read-ahead and actual physical transfer size are outside the count.
- [test_exit.py](test_exit.py) uses temporary files and abrupt child exits. [mixed.py](mixed.py) separately models volatile directory entries, independent power-loss outcomes, and sync errors before or after persistence. These two use the scan-based store. The indexed explorer models atomic replacements with completed barriers.
- In the mixed model a new process can observe a rename before a later power loss would preserve it. Synchronize both directories before relying on that visible image. Three controls omit one of those barriers. They cause refusal after a later interruption. The model with both barriers checked 325 restart states, 7,860 process cuts, 9,868 power outcomes and 4,332 simulated sync errors.

Only a device with a suitable persistence contract could supply the protected root in the design. Ordinary files simulate that role here. No physical power cut, media failure, hostile device rollback or concurrent writer was tested.

## Optional smaller host cache

[Blocks.lean](Blocks.lean) proves that off-path sibling values obtained from ordinary ranks give the same opening as retained hashes. It uses the same repaired path as Index.lean. The packet group size is 2^k. The top t = depth minus k levels store 2^(t+1) minus two hashes. Each read fetches one or two blocks. A different block needs at most t minus one additional sibling hashes. The implementation also reuses shared upper siblings within one query.

[blocks.py](blocks.py) implements this variant. With k equal to zero it keeps every non-root digest. At k equal to the tree depth it retains no hashes and reads the full packet set. The latter is a size calculation at depth 27. The tests use small trees for that endpoint. Keep k fixed in trusted configuration to bound work and memory. The demonstration memoizes words for each request. The byte counts exclude temporary objects, address metadata and physical transfer granularity.

Run these additional checks from this directory.

```sh
python3 -B -m unittest -v test_blocks
python3 -B measure.py
python3 -B blocks.py
```

- [test_blocks.py](test_blocks.py) projects all 552 reachable full-cache images onto four smaller or equal layouts. Across 6,624 requests it compared 30,012 events including persisted state, invocation identities and interruptions. Only repairs of omitted hashes disappear. It also checks every pair of positions at every cutoff for depths 0 to 5 and both outcomes of the last full-depth reservation.
- [measure.py](measure.py) reads each touched block with one positioned file read. It checks 40 combinations at depth 27. At k equal to ten, a same-block lookup uses 19 reads and 34,340 bytes. The farthest lookup uses 36 reads and 68,644 bytes. These are synthetic, fully populated reads with in-memory file offsets. The fixture materializes only the queried blocks and siblings.
- The CSV from `blocks.py` gives the dense hash cache cost and logical payload bounds for all 28 cutoffs. These figures are analytical. No dense four-billion-key wallet was allocated.
