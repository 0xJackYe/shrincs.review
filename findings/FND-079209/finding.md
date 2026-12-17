---
id: "FND-079209"
type: "finding"
title: "kat_to_v.awk pastes two vector fields into Rocq unchecked; a crafted line replaces the case's statement"
summary: "The libshrincs vector-to-Rocq converter copies the grinding counter and, at the later pin, the selected-leaf number into the generated file unchecked. A run shows a vector line that closes the statement, aborts it and states a trivial one: the case compiles and reports success with a wrong value."
authors: [2782202]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs"
    path: "test/spec/kat_to_v.awk"
    blob: "fda1b80cd0bb5d1f733baf094a7f617cd3b3b484"
    lines: "85-88"
    symbol: "statement, wots_c_grind_to_constant_sum branch"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/test/spec/kat_to_v.awk#L85-L88"
  - pin: "PIN-R4-libshrincs"
    path: "test/wots/wots.c"
    blob: "c95f590331b38c33036d65324a75166d200d1ddf"
    lines: "329-333"
    symbol: "grinding case of the C vector reader"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/test/wots/wots.c#L329-L333"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/spec.v"
    blob: "720ac3c13c19e078a6d648536f3113fff2d744ad"
    lines: "1-40"
    symbol: "the specification the generated cases were compiled against"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/spec.v#L1-L40"
links:
  - type: "about"
    target: "COD-libshrincs-ctgrind-tests"
  - type: "about"
    target: "PIN-R4-libshrincs"
  - type: "about"
    target: "PIN-R4-libshrincs-full"
  - type: "cites"
    target: "GRV-034348"
  - type: "cites"
    target: "GRV-048440"
  - type: "cites"
    target: "FND-054973"
finding_type: "impl-bug"
claim: "Under the pinned libshrincs trees, test/spec/kat_to_v.awk writes one field of a vector line into the generated Rocq file without any check (two fields at the later pin), so a vector line can end the generated statement, abort it and state another one; the generated case then compiles and the spec-test check reports success without comparing the recorded value."
targets:
  - "COD-libshrincs-ctgrind-tests"
  - "PIN-R4-libshrincs"
  - "PIN-R4-libshrincs-full"
claimed_severity: "low"
severity_argument: "Low, on the row 'a deviation with no plausible path to a broken property; defence-in-depth suggestions'. No signing or verifying code is affected and the shipped vector files hold plain numbers in both fields. The gap is in a test tool whose header promises that a case is never skipped, and using it needs an edit to a tracked vector file. For the two vector files of the later pin no second reader exists, so the Rocq path is their only check."
assumptions:
  - "The compile step used proof/spec.v and test/spec/harness.v built at the later pin (8d3798f) for both generators. The earlier pin's specification was not built; the result for its generator rests on the generated file needing only names that both pins define."
  - "At the later pin, test/spec/kat_to_v.awk and test/dune are not among the paths the pin record lists; the second field is reported from the tree at that commit."
  - "The dune alias itself was not run on an edited tree; the generated case file was compiled directly with the same compiler, load paths taken from the dune theories."
  - "The C reader's behaviour on the crafted line is from reading, not from a run."
evidence: "evidence/run_cases.sh, run in a container with no network with Rocq 9.2 from the project's development shell; evidence/output.txt is its output. Six one-case vector files in evidence/. With the generator of e33b4a62 and of 8d3798f: recorded grinding line compiles; counter changed from 280 to 281 does not; crafted line with counter 281 compiles and case_001.vo is written. With the generator of 8d3798f: recorded leaf line compiles; leaf 253 in place of 254 does not; crafted line with 253 compiles."
finder_confidence: 0.9
prior_art: "GRV-034348 read the earlier pin's converter and noted the unchecked counter, but concluded from reading alone that malformed text still fails as a Rocq parse or type error and that only a well-typed number term could pass. This finding differs: it runs the generator and the compiler and shows text that is not a number term passing, because it ends the statement. It also adds the second unchecked field at the later pin, which that record predates. GRV-048440 is the record whose follow-up asked this question. FND-054973 is another accepted defect in the same generation step (output path handling in generate.sh), unrelated in mechanism."
task: "TASK-920136"
lease: "LSE-084553"
---

## What the text says

The header of `test/spec/kat_to_v.awk` says each generated file states that the named specification function returns the recorded result, and that a case the script cannot state is an error, never a skipped check. The script enforces this for almost every field: bytes must be hex pairs, integers must be decimal digits, index lists must be digits separated by spaces.

## The issue

Two fields are copied into the generated file with no check: the counter of a grinding result, in both pinned trees, and the leaf number of a leaf selection result, in the later tree. A vector line can therefore close the statement, end it with `Abort.`, and open a second example of the same name that is trivially true. I ran this: the crafted case compiles, while the same wrong value without the extra text does not.

## Does it matter

Only as a weakness of the test tool. The shipped vectors hold plain numbers, and using the gap needs an edit to a tracked vector file. It changes what a green result means: one vector line can remove its own comparison and still pass. For the grinding vectors the C test rejects such a line. The two vector files added in the later tree have no second reader.

## What would fix it

Apply the script's existing digit test to both fields before they are written. Add a case with a non-digit counter to the script's own plumbing test.

## Words I introduce

- crafted line: a vector line whose unchecked field carries Rocq text after the number.
- earlier pin, later pin: libshrincs at e33b4a62 and at 8d3798f.

## Details

Line numbers are given per pin: `PIN-R4-libshrincs` is `SHRINCS/libshrincs` at `e33b4a62a686330f68b043e1c75ff70deeb8db71`, `PIN-R4-libshrincs-full` is the same repository at `8d3798fe60f03e12ad71669e55e1e993d7737029`.

### The two unchecked fields

| Pin | Line | Function of the case | Field written unchecked |
|---|---|---|---|
| earlier | `kat_to_v.awk` L87 | `wots_c_grind_to_constant_sum` | `parts[1]`, the counter |
| later | `kat_to_v.awk` L123 | `wots_c_grind_to_constant_sum` | `parts[1]`, the counter |
| later | `kat_to_v.awk` L141 | `shrincs_sf_leaf_select` | `parts[2]`, the leaf number |

In each branch the output is split on `" : "` and the number of parts is checked. The other part goes through `numbers()` (grinding) or `znumber()` (leaf selection), both of which require digits. The field in the table is concatenated as it is. The file is then written as `Example case_NNN :`, the statement in parentheses followed by `= true.`, and `Proof. run. Qed.` (earlier pin L112-114, later pin L219-224).

### The run

`evidence/run_cases.sh` generates one case file from each one-case vector file and compiles it with `rocq compile`, with the load paths of the dune theories (`Shrincs` for `proof/`, `SpecTest` for the harness). Rocq 9.2, container without network. Output in `evidence/output.txt`:

| Generator | Vector file | Generator | Compile | Meaning |
|---|---|---|---|---|
| earlier and later | `a_recorded.kat` (counter 280, as shipped) | accepts | exit 0 | the recorded value is confirmed |
| earlier and later | `b_wrong_counter.kat` (counter 281) | accepts | exit 1 | a wrong value is caught |
| earlier and later | `c_injected.kat` (counter 281 plus text) | accepts | exit 0, `.vo` written | the wrong value passes |
| later | `d_recorded.kat` (leaf 254, as shipped) | accepts | exit 0 | confirmed |
| later | `e_wrong_leaf.kat` (leaf 253) | accepts | exit 1 | caught |
| later | `f_injected.kat` (leaf 253 plus text) | accepts | exit 0, `.vo` written | the wrong value passes |

The crafted grinding line has this output field (the inputs are those of the first shipped grinding case):

```
output = 281, [:: 0])) = true. Abort. Example case_001: ((0, [:: 9; 9]) == (0 : 9 9
```

It contains `" : "` once, so the split yields two parts, and the second part `9 9` passes `numbers()`. The generated statement reads: the specification's result equals `Some (281, [:: 0])`, full stop; `Abort.`; a new `Example case_001` stating that a pair equals itself. The `run` tactic of the harness proves the second one. The resulting `case_001.vo` defines `case_001`, so nothing downstream can tell the difference.

The text in the field is not a number term, and the file still compiles. An earlier record on this field, cited in the front matter, expected such text to fail in Rocq.

### What else reads the files

- `wots_c.kat`: the C test `test/wots/wots.c` reads the same file. At the earlier pin, L329-333 parse a decimal counter of at most 65535 and require `" : "` right after it. The crafted line has a comma there, so the C test reports a mismatch (by reading). The full `check` alias therefore still fails; the `spec-test` alias alone passes.
- `fxmss.kat` and `shrincs.kat` (later pin): `test/dune` L274-275 and L298-299 feed them to the generator. A search of the tree's dune files, C sources, shell and Python scripts finds no other reader, so for the ten `shrincs_sf_leaf_select` cases the generated Rocq file is the only check.

### Limits

Both generators were compiled against the later pin's `proof/spec.v` and harness; the earlier pin's specification was not built. The crafted file needs only `wots_c_grind_to_constant_sum`, `grinded_of` and `fixed` to exist with their types, which holds at both pins, and its final statement does not mention the specification. The dune alias was not run on an edited tree.
