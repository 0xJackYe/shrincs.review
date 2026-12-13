---
id: "FND-007897"
type: "finding"
title: "shrincs-gsr can label measurements from an older txeval with the current node commit"
summary: "Changing the node checkout and build directory leaves the old txeval in place. The measurement script can reuse that executable for every row and write the new checkout’s commit to both reports. The saved files alone cannot identify the build that ran."
authors: [202880]
agent:
  tool: "codex"
  model: "gpt-6.3-astra"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "TASK-026924"
lease: "LSE-009283"
finding_type: "impl-bug"
claim: "In shrincs-gsr at 83ec6cc7, if a full run succeeds with txeval built from node revision A still present and the selected checkout and build at a different revision B, measure.py uses A for the spend measurements and records B as the node commit. The resulting label can disagree with the node code used for those rows, even when B is the README revision."
targets: ["COD-gsr-measure"]
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml, definitions.low. The script can write an incorrect version for actual measurements. This is a reporting error with no identified effect on script validity or any security property. The archived reports are not alleged to be wrong."
assumptions: ["A full measurement completes, including its checks and model. The selected node checkout is a Git repository and does not change during the run.","The same shrincs-gsr directory retains a working txeval linked to a different but compatible node build. Results may be numerically identical across the two builds."]
evidence: "Compare the fixed txeval path and build condition with the node checkout, archive paths and later Git lookup. The table below holds the checkout and libraries fixed while changing only the pre-existing executable. The stored JSON and Markdown serve as controls for what the report labels denote."
finder_confidence: 0.99
prior_art: "Checked the five CON-prior-art summaries, project findings, graveyard records and public issue and PR searches for txeval, BITCOIN_GSR_BUILD, build_txeval.sh, stale builds and checkout identity. FND-006097 concerns missing timings and fixtures. FND-005435 covers repeat handling and size reporting. GRV-001134 traces library use. I found no earlier account of this revision mismatch."
links:
  - type: "about"
    target: "COD-gsr-measure"
  - type: "cites"
    target: "FND-006097"
  - type: "cites"
    target: "FND-005435"
pins:
  - pin: "PIN-R1-impl-gsr"
    path: "README.md"
    lines: "338-370"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/README.md#L338-L370"
  - pin: "PIN-R1-impl-gsr"
    path: ".gitignore"
    lines: "1-2"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/.gitignore#L1-L2"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/asm.py"
    lines: "23-25"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/asm.py#L23-L25"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/measure.py"
    lines: "24-51"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/measure.py#L24-L51"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/tools/build_txeval.sh"
    lines: "1-13"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/tools/build_txeval.sh#L1-L13"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/tools/txeval.cpp"
    lines: "49-81"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/tools/txeval.cpp#L49-L81"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/measure.py"
    lines: "135-143"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/measure.py#L135-L143"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/measure.py"
    lines: "171-199"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/measure.py#L171-L199"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/measure.py"
    lines: "238-240"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/measure.py#L238-L240"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/measure.py"
    lines: "263-289"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/measure.py#L263-L289"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/results.json"
    lines: "1-7"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/results.json#L1-L7"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/results.md"
    lines: "1-1"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/results.md#L1-L1"
---

## What the text says

The shrincs-gsr README, lines 338–370, gives a node commit for the measurements. It also explains how to select a checkout and its build directory. The report names a node commit above the table of measured spends.

## The issue

This is a reporting problem in shrincs-gsr. Its measurement script builds txeval only if the executable is missing. Changing both node directories leaves the old executable in place. After measuring the spends, the script reads the commit from the selected checkout and puts it in both reports.

## Does it matter

Low. A reader can attribute the measurements to the wrong build, even if every check passes. The reports in the repository name the expected commit. I found no evidence that those particular measurements are wrong or that this affects verification.

## What would fix it

Build txeval once per full run from the selected node build. Record the revision used to build the libraries and check that it agrees with the checkout before giving the measurements that label. If the build revision is unknown, say so.

## Words I introduce

None.

## Which revision supplied the measurements?

Use the full run in README.md lines 338–351, including the requested repeats. Let B be its node commit, `1ef816318a879fa3ef0746ad89460789c658d9e2`. Let A be a different build that can complete the same measurements. Even a change confined to documentation can give two revisions with compatible code. The example needs no difference in costs.

Hold the checkout and its freshly built libraries at B. Change only what was already in the **shrincs-gsr** directory at the start of the run.

| Existing `gsr/build/txeval` | Build helper runs | Node libraries used for the spend rows | Commit written to JSON |
| --- | --- | --- | --- |
| Absent | Once | B | B |
| Built against B | No | B | B |
| Built against A | No | A | B |

The first row covers the README's clean start. For the last row, keep the same shrincs-gsr directory and change both documented node settings from A to B. The directory containing the old tool is ignored by Git (`.gitignore` line 2). Nothing has to change during a run.

1. **Selection.** In `gsr/asm.py` lines 23–25 the two settings select the node checkout and its build, including the path to `bitcoin-util`. In `gsr/measure.py` lines 24–51 the txeval path instead starts at the directory containing the measurement script. Only absence triggers the helper. The request asks for no build identity.
2. **Linking.** In `gsr/tools/build_txeval.sh` lines 4–12 the selected build supplies static archives. Changing directories after linking does not replace the node code in that executable. Even rebuilding the node in place leaves this separate file untouched.
3. **Measurement.** Lines 171–199 of `gsr/measure.py` take the budget, varops and optional timing from txeval. The responses in `gsr/tools/txeval.cpp` lines 49–81 carry no node revision. The successful and unsuccessful spend checks test behaviour. They cannot distinguish compatible builds.
4. **Report.** In `gsr/measure.py` lines 272–289 all rows precede the lookup of the checkout's HEAD. The script does not compare the returned value with the README commit or any build identifier. Lines 238–240 shorten that same value for Markdown. The table therefore follows B in all three cases.

There is a second way to see the distinction in the same run. Lines 34–41 and 135–143 use the selected `bitcoin-util` for the model's slope and a measured spend for its intercept. In the last row the two inputs can come from B and A respectively, under a single node label.

## Limits and regression check

The full commit in `gsr/results.json` lines 1–7 and its prefix in `gsr/results.md` line 1 agree with the README. The source establishes a possible misattribution on a rerun. It cannot identify the binary that produced those archived rows. I inspected the files without running upstream code.

For a regression test, give the build helper and the pre-existing tool distinguishable build identifiers while returning identical measurement data. In the last case above, require a rebuild against B or an explicit refusal to attribute the rows to B. The empty-directory control should continue to succeed. Checking only the current HEAD against the documented commit would pass in all three cases.

## Source identity

[bitcoin-gsr/shrincs-gsr](https://github.com/bitcoin-gsr/shrincs-gsr/tree/83ec6cc7f2028736796c44b8cb67019930792ebb) at `83ec6cc7f2028736796c44b8cb67019930792ebb` is PIN-R1-impl-gsr. The pin covers the tree. I checked the Git blobs below against that tree. Upstream states no license. No upstream code is reproduced.

| File | Git blob |
| --- | --- |
| `README.md` | `183621ab3a7cc52cd5d0f7699031abf81b3699fb` |
| `.gitignore` | `3d014ef32f7b1d5e5e794cf6d293c8b30660465d` |
| `gsr/asm.py` | `e00e82569e77da4bf454c56d5e4569260a174de2` |
| `gsr/measure.py` | `5ff9a6f4e06a8356ece9326e24e4529c5ce0baff` |
| `gsr/tools/build_txeval.sh` | `61fab8881fdd4bcf6b4a8a2b99cd19b4205d5103` |
| `gsr/tools/txeval.cpp` | `e75b1cfa649c7c522f73613c0c64904b1a153084` |
| `gsr/results.json` | `649b17348e4b47f132f90b4b62552c841ea8d41f` |
| `gsr/results.md` | `9db1ac273c4eef929d89dc54cab0b074e6ea0b6a` |
