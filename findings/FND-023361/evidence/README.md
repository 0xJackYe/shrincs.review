# Choosing individual hashes in a packed state tree

The question is how much hash storage the host needs if it can choose every node separately. The analysis fixes one traversal and accounts for any one or two selected packets. All sizes below are in bytes. Hash calls include the reserve for trying a second value at one selected packet.

| Plan | Levels below the root | Hash storage | Maximum read | Maximum calls |
| --- | --- | ---: | ---: | ---: |
| A | 2, 10, 18 | 8,421,504 | 66,500 | 3,097 |
| B | A in the first quarter and C in the other three | 8,421,600 | 62,500 | 2,972 |
| C | 3, 10, 18 | 8,421,632 | 58,436 | 2,845 |
| D | 3, 9, 18 | 8,405,248 | 70,724 | 3,229 |

The exact tests cover two regions of budgets.

* When the read limit is at most 66,500 and hash storage is below 8,421,728, a plan exists exactly when at least one of A, B or C meets all three limits.
* When the read limit is at most 71,680, calls are limited to at most 4,096 and hash storage is below 8,405,344, a plan exists exactly when D meets all three limits.

In both statements the limits apply to the same plan. The maximizing requests for bytes and calls may differ. The two minimum storage results for the examples in the finding require no extra restriction on hash storage. At the larger read limit, the bound on calls matters.

## Reproduce

Use the project's isolated runner. Python 3.10 or newer suffices for the finite checks. The formal proof uses Lean 4.33.1 with only Init. No extra packages, network, Bitcoin software, keys or wallet data are needed. Run from this directory.

```sh
python3 -IB verify.py
python3 -IB verify.py --replay
```

If the Lean executables are outside PATH, pass `--bin /path/to/lean/bin` on the second command. The first command checks the six files in [SHA256SUMS](SHA256SUMS) and runs [check.py](check.py). The second also builds [Placement.lean](Placement.lean) with warnings as errors in a temporary directory, compares all 55 theorem reports with [axioms.txt](axioms.txt) and runs `leanchecker --fresh -v Placement`. Six reports have no axioms. The rest use only subsets of propext, Classical.choice and Quot.sound.

## Why a small table is enough

At each height a row consists of lower bounds. A bound has seven integers. The first is storage in digest slots. The next three are the idle, one-packet and peak costs in bytes. The last three use the same cases but count the number of hash calls plus one. A row covers a tree when at least one entry is no larger in any of the seven coordinates. An entry may be overly optimistic. For example, some entries give a large cache count and zero costs.

[certificate.py](certificate.py) looks only a short distance above the lowest remaining slot count at each height. It covers everything more expensive with one zero-cost entry. It then works backwards to merge some entries using coordinate minima. This procedure may produce a bound too weak to answer a different question. No part of the proof assumes the search succeeds in general.

For the two examples, the program regenerates the exact tables embedded in Lean. It checks 1,502 ordered pairs for the first certificate and 969 for the second. Each pair is tested with both choices at the parent. Increasing the minimum slot count by one in the first entry of either last row makes the corresponding check fail. Lean checks both complete chains independently, including every child pair and both flags. The proof uses kernel reduction of closed Boolean expressions.

For a direct finite comparison, the program enumerates 32,906 flag assignments through height 3, including bits at the root and at leaves. For each request it removes all descendants of inactive saved nodes using bit masks. It counts retained terminals, packet terminals and internal calculations separately. Across 1,213,860 visits, including the empty selection, all seven coordinates match the recursive calculation.

At height 27 it visits real node indices for five layouts. In each quarter the flags depend only on depth. The 110 representatives per layout include four singleton classes, six cross-quarter classes and 25 possible first divergence depths in each of four quarters. Exchanging left and right below a quarter preserves the flags. Every pair in each class therefore has the same counts. The program also checks the sum of the class sizes. The fifth layout drops two level-3 hashes in one quarter without saving their parent. Its maximum read is 66,564, above the 65,536 limit.

## Proof map

All names are in the namespace `NodePlacement`.

| Question | Relevant declarations |
| --- | --- |
| Are all bit selections counted, and are all bills real? | `request_visit`, `visit_request`, `request_limit` |
| Are the prices exact? | `work_account`, `upper`, `exact_prices`, `exact_limit`, `logical_account` |
| Can one recompute with a second packet value? | `rebuild`, `trail_length`, `reuse` |
| Why do lower bounds compose? | `lower_join`, `fits_smaller`, `children_fit`, `link_ok`, `valid_next`, `chain_sound` |
| Does each table really give the advertised bound? | `read_chain`, `joint_chain`, `read_lower`, `joint_lower` |
| Which layouts attain the four triples? | `uniform_cost`, `hit_A`, `hit_B`, `hit_C`, `hit_D` |
| What can fit? | `band_exact`, `joint_exact`, `read_minimum`, `joint_minimum`, `one_fewer`, `two_fewer` |

In the Lean constructors the numbers in a uniform part count heights above the leaves. At total depth 27, heights 9, 17 and 24 mean depths 18, 10 and 3 from the root. A stored digest is used only on a subtree without a selected packet. The value theorems assume agreement only where such digests are fetched. The counting proof does not depend on how digest values are calculated. This model measures logical reads. Page alignment, indexes, working memory, compression of default values, durable writes and device checks are outside it.
