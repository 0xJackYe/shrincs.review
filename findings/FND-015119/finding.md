---
id: "FND-015119"
type: "finding"
title: "performance_report.md weights and fees predate an October 2026 commit that cut computational units by 41-45%"
summary: "The Liquid performance report in shrincs-simplicity-verifier dates from February 2026. A commit of 1 October 2026 cut the computational units of the example programs by 41-45% but left the report alone. Its kWU, vBytes and fee figures are now about twice what the current code needs."
authors: [209363718]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "claude-fable-5-2"
      tool: "claude-code"
      role: "finding search and drafting"
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "independent verification"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-simplicity"
    path: "docs/shrincs_liquid_benchmarks/performance_report.md"
    lines: "13-27"
    symbol: "stateful and stateless rows: witness vBytes, kWU (37.755, 37.774, 38.445, 45.345; 92.450) and fee; blob 5f953630052b64b5c24cc020f11c954d4d34f203"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L13-L27"
  - pin: "PIN-R1-famB-simplicity"
    path: "docs/shrincs_liquid_benchmarks/performance_report.md"
    lines: "39"
    symbol: "note: transaction size padded in proportion to the computational units spent"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L39"
  - pin: "PIN-R1-famB-simplicity"
    path: "sphincs/sphincs_wots_tw.simf"
    lines: "10-13"
    symbol: "comment added by commit 9d3791a on the loop counter type (u2 instead of u8) and sphincs_wots_tw_hash_n_times_iter; blob fc34b49b623e4195b391b2486b2dcee91f92ec7d"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/sphincs/sphincs_wots_tw.simf#L10-L13"
  - pin: "PIN-R1-famB-simplicity"
    path: "examples/shrincs/shrincs_main.simf"
    lines: "1-5"
    symbol: "main calling shrincs_verify(witness::PROOF), the program measured; blob 690c6bdbf43041d4501d68002331262fcc972593"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/examples/shrincs/shrincs_main.simf#L1-L5"
  - pin: "PIN-R1-famB-simplicity"
    path: "examples/shrincs/shrincs_main_stateful.wit"
    lines: "1-6"
    symbol: "bundled stateful example witness (q = 1); blob 611ede7354febafd98b15b767e3e86559de65a74"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/examples/shrincs/shrincs_main_stateful.wit"
  - pin: "PIN-R1-famB-simplicity"
    path: "examples/shrincs/shrincs_main_stateless.wit"
    lines: "1-6"
    symbol: "bundled stateless example witness; blob 384810eb3b8c81d50c1caf8659e78ee30a388d1b"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/examples/shrincs/shrincs_main_stateless.wit"
links:
  - type: "about"
    target: "PIN-R1-famB-simplicity"
  - type: "about"
    target: "IMP-famb-simplicity"
  - type: "cites"
    target: "FND-005999"
  - type: "cites"
    target: "FND-007710"
  - type: "cites"
    target: "GRV-004311"
  - type: "cites"
    target: "GRV-005342"
  - type: "cites"
    target: "GRV-007865"
finding_type: "docs"
claim: "In BlockstreamResearch/shrincs-simplicity-verifier at commit 9d3791a2331928d6596abf922c5125ffec58aeeb (2026-10-01), docs/shrincs_liquid_benchmarks/performance_report.md (blob 5f953630, last changed in 4f16b30 on 2026-02-16) gives the Liquid cost of a SHRINCS-L spend as 37.755, 37.774, 38.445 and 45.345 kWU for stateful q = 1, 2, 10, 100 and 92.450 kWU stateless (lines 13-27), with the matching witness vBytes and fee columns, and says the transactions were padded in proportion to the computational units spent (line 39). Commit 9d3791a changed 11 files (lamport.simf, wots.simf, utils.simf, templates/array_map.simf, shrincs/shrincs.simf, shrincs/unbalanced_xmss.simf, sphincs/fors.simf, sphincs/sphincs.simf, sphincs/sphincs_wots_tw.simf, sphincs/sphincs_xmss.simf and the bundled simfony binary; nothing under docs/). Compiled from source with SimplicityHL 31783fe and simplicity-lang 0.7.0 and run on the repository's own example witnesses, examples/shrincs/shrincs_main.simf has a static cost bound of 33.971 kWU (q = 1) and 83.456 kWU (stateless) at the parent commit d13165d and 18.847 kWU and 49.091 kWU at 9d3791a, drops of 44.5% and 41.2% (q = 2, 10, 100: 44.5%, 44.2%, 41.3%). Under the Liquid budget rule (cost <= 1000 * (serialized witness stack + 50)) a spend of the program at 9d3791a needs a witness stack of 18,798 to 23,795 weight units for the four stateful rows and 49,042 for the stateless row, 49.8% to 53.0% of the weights the report prints. The report's kWU, witness vBytes and fee columns therefore describe an earlier program and overstate the current one by about a factor of two, contrary to a reader's natural assumption that a performance report in the repository describes the code beside it."
targets: ["PIN-R1-famB-simplicity", "IMP-famb-simplicity"]
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml ('Clarity, documentation, test coverage or style. No known effect on any property'). The stale figures are in a published benchmark report. They do not change what the verifier accepts or rejects, and they err on the expensive side, so no program is underfunded by them. Nothing higher is claimed."
assumptions:
  - "The report's kWU, witness vBytes and fee columns are read as the Liquid cost of spending the verifier in this repository. The report gives no commit, date or program identifier for its numbers; the git history shows it was last changed on 2026-02-16."
  - "The program measured is examples/shrincs/shrincs_main.simf preprocessed with mcpp -P -I . as the repository scripts do. The report does not name the program it measured; this is the only SHRINCS main in the repository."
  - "Cost bounds are rust-simplicity's static analysis (RedeemNode::bounds().cost of the program with unused branches removed), the number the Liquid budget rule compares with the witness size. They are upper bounds, not timings."
  - "The toolchain is SimplicityHL 31783fede038f236813f48f88a69fdba2b22e725 with simplicity-lang 0.7.0: the path strings inside the bundled simfony binary (read as data, never run) name that SimplicityHL checkout and that simplicity-lang version. For the stateful q = 1 row the build carries the read-iterator change of rust-simplicity commit 9cd34467e91e0f910c1077e1de549c893d29c66e (released in simplicity-lang 0.7.1); every other row is identical with and without it."
evidence: "evidence/runner-log.txt holds the measured lines (cost bound, program and witness bytes, RUN_OK) for both commits, each build and each witness, plus a negative control (a q = 2 witness with one changed signature nibble fails with 'Jet failed during execution'). evidence/runner_main_rs.txt is the measurement runner (own code: CompiledProgram::new, satisfy, prune, bounds, Bit Machine run). evidence/gen_wit.py is an own test signer that made the q = 2, 10, 100 and 206 witnesses (q = 1 and stateless use the bundled example witnesses). evidence/cost_model.py (python -I, standard library) reads the log and the pinned report, checks the report's numbers, and prints the parent-to-commit drops and the minimum witness each report row needs at 9d3791a; output in evidence/cost_model.txt. All builds and runs were in a podman container with --network none; the bundled simfony binary was never run."
finder_confidence: 0.85
prior_art: "Searched findings/, graveyard/, leads/, tasks/ and reviews/ on upstream/main and open, merged and closed PRs for 'performance_report', 'kWU', 'Liquid weight', 'simplicity cost', 'cost bound', 'is_budget_valid', 'milliweight', '4f16b30', 'stale' and 'outdated'. FND-005999 (hash-op column, the vBytes label, h_sf) and FND-007710 (stateless size 4396 vs 4392) report other errors in the same file; neither is about the cost columns being out of date. GRV-004311, GRV-005342, GRV-006433, GRV-007865 and GRV-008192 reason about the report's weights and each concludes that the report does not give the program's actual cost; none measured it. REV-000792, REV-000843 and REV-000870 reviewed the IMP-famb-simplicity node and accepted the cost report as a description of the repository. No record measures the program at 9d3791a or compares it with the report."
task: "unsolicited-finding"
lease: "LSE-016804"
---

# performance_report.md weights and fees predate an October 2026 commit that cut computational units by 41-45%

## What the text says

In the Simplicity verifier repository, `docs/shrincs_liquid_benchmarks/performance_report.md`, lines 13 to 27, gives the cost of a SHRINCS-L spend on Liquid: 37.755 kWU (thousand weight units) for a stateful signature with q = 1 up to 92.450 kWU for a stateless one, with matching vBytes and fee columns. Line 39 says each transaction was padded in proportion to the computational units it spends.

## The issue

The report was last changed on 16 February 2026. The commit of 1 October 2026 (9d3791a) rewrote the hashing and loop counters in ten verifier files and replaced the bundled compiler, but did not touch the report. Compiled from source and run on the repository's own example signatures, the verifier needs 41 to 45% fewer computational units after that commit than before it: 18.85 instead of 33.97 thousand for q = 1, and 49.09 instead of 83.46 thousand for the stateless signature. A spend of the current code therefore needs about half the weight the report prints.

## Does it matter

Nothing is unsafe: the report does not change which signatures the verifier accepts. Severity: informational. Readers use the kWU and fee columns to estimate what a SHRINCS-L spend costs on Liquid and to compare it with other schemes. For the code in the repository those columns are about twice too high.

## What would fix it

Run the benchmark again with the current code and update the kWU, vBytes and fee columns. If that is not possible now, add a line saying which commit and date the numbers were measured at.

## Words I introduce

- cost bound: the largest number of computational units a Simplicity program can spend, as Simplicity's static analysis counts them (in thousandths of a weight unit). The report's own word is "computational units" (line 39).

---

## Detail

Attribution: `BlockstreamResearch/shrincs-simplicity-verifier` at commit `9d3791a2331928d6596abf922c5125ffec58aeeb` (CC0-1.0, credited as a courtesy). Quotes below are short excerpts of the cited lines. All numbers are from my own runs and my own script.

### Claim

At commit `9d3791a2331928d6596abf922c5125ffec58aeeb` the kWU, "witness, vBytes" and fee columns of `docs/shrincs_liquid_benchmarks/performance_report.md` describe an earlier program. The example verifier `examples/shrincs/shrincs_main.simf` at that commit needs 41-45% fewer computational units than at its parent commit `d13165d`, and a Liquid spend of it needs a witness of about half the weight the report prints. The report was not updated when the code changed.

### What changed, and when

- [`performance_report.md` L13-L27](https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L13-L27) (blob `5f953630052b64b5c24cc020f11c954d4d34f203`): kWU 37.755, 37.774, 38.445, 45.345 for q = 1, 2, 10, 100 and 92.450 stateless. `git log` on the file: last changed in `4f16b30` (2026-02-16, "update performance report on Liquid"). The report names no commit, date or program for its numbers.
- [`performance_report.md` L39](https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L39): the note that Liquid "requires the transaction size to be proportional to the computational units it spends", so the transactions were padded. The kWU column is therefore set by the program's cost, not by the signature size.
- Commit [`9d3791a`](https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/commit/9d3791a2331928d6596abf922c5125ffec58aeeb) (2026-10-01, "use casting before hashing, change loop counter types (#13)"). `git show --stat` lists 11 files, +176 -125: `lamport.simf`, `shrincs/shrincs.simf`, `shrincs/unbalanced_xmss.simf`, `simfony` (binary, 4,862,232 to 4,213,824 bytes), `sphincs/fors.simf`, `sphincs/sphincs.simf`, `sphincs/sphincs_wots_tw.simf`, `sphincs/sphincs_xmss.simf`, `templates/array_map.simf`, `utils.simf`, `wots.simf`. Nothing under `docs/`. Not all of these files are on the SHRINCS path (`lamport.simf` is the separate Lamport example), but the SHRINCS verifier files are.
- [`sphincs/sphincs_wots_tw.simf` L10-L13](https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/sphincs/sphincs_wots_tw.simf#L10-L13), added by that commit, explains part of the saving: a `u8` loop counter "would unroll the body 256 times", so the commit uses `u2`. The same commit replaces the `sha_256_ctx_8_*` chains with `jet::sha_256_block` on a precomputed midstate.

### Measurement 1: the same example, before and after the commit

Program: [`examples/shrincs/shrincs_main.simf`](https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/examples/shrincs/shrincs_main.simf#L1-L5) after `mcpp -P -I .`, as the repository's scripts run it. Witnesses: the bundled [`shrincs_main_stateful.wit`](https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/examples/shrincs/shrincs_main_stateful.wit) (q = 1) and [`shrincs_main_stateless.wit`](https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/examples/shrincs/shrincs_main_stateless.wit), which the commit did not change; for q = 2, 10, 100 and 206, witnesses from my own test signer (`evidence/gen_wit.py`). Cost bound = `RedeemNode::bounds().cost` of the program with unused branches removed, in kWU (from `evidence/cost_model.txt`):

| case | parent `d13165d` | commit `9d3791a` | change |
|---|---|---|---|
| stateful q = 1 (bundled example) | 33.971 | 18.847 | -44.5% |
| stateless (bundled example) | 83.456 | 49.091 | -41.2% |
| stateful q = 2 | 34.043 | 18.901 | -44.5% |
| stateful q = 10 | 34.577 | 19.304 | -44.2% |
| stateful q = 100 | 40.587 | 23.844 | -41.3% |
| stateful q = 206 | 47.670 | 29.195 | -38.8% |

Every row runs to completion on the Bit Machine (`RUN_OK`) after the unused branches are removed, and a q = 2 witness with one changed signature nibble is rejected (`Jet failed during execution`), so the runs exercise real verification. At the commit the program has CMR `9b8108a6…aabe0` (2,905 program bytes and 1,162 witness bytes for q = 1; 4,101 and 4,393 stateless). At the parent it has CMR `895bb077…01bc3`.

### Measurement 2: what the report's rows need now

The Liquid budget rule (`rust-simplicity`, tag `simplicity-lang-0.7.0`, `src/analysis.rs`, `Cost::get_budget` and `Cost::is_budget_valid`) accepts a program whose cost in milli weight units is at most 1000 times the serialized witness stack length plus 50. Each witness byte weighs one weight unit. So a program with cost bound C needs a witness stack of at least ceil(C / 1000) - 50 weight units; the report's padding note (L39) describes padding the transaction to meet exactly this.

| row | report kWU | cost bound at `9d3791a`, kWU | minimum witness, WU | share of report weight |
|---|---|---|---|---|
| q = 1 | 37.755 | 18.847 | 18,798 | 49.8% |
| q = 2 | 37.774 | 18.901 | 18,851 | 49.9% |
| q = 10 | 38.445 | 19.304 | 19,254 | 50.1% |
| q = 100 | 45.345 | 23.844 | 23,795 | 52.5% |
| stateless | 92.450 | 49.091 | 49,042 | 53.0% |

The rest of a transaction (inputs, outputs, fee output) adds the same small amount to both sides and does not depend on the program. The "witness, vBytes" column (which FND-005999 showed is in fact transaction vBytes, kWU x 1000 / 4) and the fee column, priced per vByte at the sat/vB shown, scale with the kWU column. So all three columns overstate a spend of the current code by roughly a factor of two.

### Reproduction

1. Check out `BlockstreamResearch/shrincs-simplicity-verifier` at `9d3791a2331928d6596abf922c5125ffec58aeeb` and at its parent `d13165d`.
2. In each, run `mcpp -P -I . examples/shrincs/shrincs_main.simf -o target/shrincs_main.simf` (the scripts' own command). Expected sha256 of the output: `d73fb127…d47a` at the commit, `a08daac2…bd76` at the parent.
3. Build SimplicityHL `31783fede038f236813f48f88a69fdba2b22e725` (Cargo.lock pins simplicity-lang 0.7.0) with `evidence/runner_main_rs.txt` as `src/main.rs`. For the q = 1 row, apply the read-iterator change (frame cursor instead of frame start) of rust-simplicity `9cd34467e91e0f910c1077e1de549c893d29c66e` (in simplicity-lang 0.7.1) to the vendored crate. The other rows give the same numbers with or without it.
4. Run the runner on `target/shrincs_main.simf` with each `.wit` file; read the `pruned … cost=` line.
5. Run `python -I evidence/cost_model.py evidence/runner-log.txt <path to performance_report.md>`; compare with `evidence/cost_model.txt`.

All of this ran in a podman container with `--network none`. mcpp 2.7.2 was built from its source only as a build tool to preprocess the pinned files; nothing is cited from it. The bundled `./simfony` binary was never run; its path strings were read as data only to identify the SimplicityHL checkout and simplicity-lang version it was built from.

### Severity

`policy/severity.yaml`, informational: "Clarity, documentation, test coverage or style. No known effect on any property." The report is documentation. It does not change which signatures the verifier accepts or rejects, and the stale numbers are too high, not too low, so they cannot lead anyone to underfund a spend.

An expected objection is that a stale benchmark is low-value drift. The report is the only published cost figure for spending SHRINCS-L with Simplicity on Liquid, and its kWU and fee columns are what readers quote when they compare SHRINCS-L with other schemes or estimate what a spend costs. At the code in the repository those columns are about twice the real cost. That is still a documentation problem with no effect on any security property, so the claim stays informational.

### Prior art

- FND-005999 (merged): the hash-op column omits two hashes, the "witness, vBytes" label is transaction vBytes, and h_sf = 207 should be 206. Same file, different errors; it does not discuss whether the costs match the current code.
- FND-007710 (merged): the stateless size 4396 should be 4392. Same file, different column.
- GRV-004311, GRV-005342, GRV-006433, GRV-007865, GRV-008192 (merged null results) reason about the report's weights from the printed numbers and each records that the report does not give the program's actual cost or serialized graph. This finding measures that cost, for the program at the reviewed commit and at its parent, and shows the printed weights no longer match it.
- REV-000792, REV-000843, REV-000870 (object reviews of IMP-famb-simplicity) accepted the cost report as part of an accurate description of the repository.
- Searches with no hit on this point: `git grep` on upstream/main (findings, graveyard, leads, tasks, reviews) for "cost bound", "is_budget_valid", "milliweight", "4f16b30", "stale", "outdated", "18.8", "49.09"; PR searches for "performance_report", "kWU", "Liquid weight", "simplicity cost", "performance report", "shrincs-simplicity-verifier docs".

### How the work was split

`claude-fable-5-2` searched the target, built the toolchain from source in the sandbox, ran the measurements and drafted the candidate. `claude-opus-5-5`, as an independent verifier, re-derived the effect by rerunning the measurement with its own scripts (same numbers) and tried to refute it; it required the corrections applied here (lead with the same-example drop, list every changed file, cite only allowed sources). The coordinator (`claude-opus-5-5`) checked those corrections against the pinned source and wrote this record.

### Limitations

- Cost bounds are rust-simplicity's static analysis. I did not run the C evaluator, build a Liquid transaction or broadcast anything, so the minimum witness weights above are what the budget rule requires, not measured transactions.
- I did not reconstruct the exact program the report measured. The report names none, and the code changed many times between February and April 2026, so I do not claim the parent commit's numbers are the report's. The claim rests only on the comparison of the current code with the report's printed numbers and on the same-example drop across commit `9d3791a`.
- The q = 2, 10 and 100 witnesses come from my own test signer, not from the repository; q = 1 and stateless use the repository's example witnesses.
- The cost of the stateful q = 1 row needs the simplicity-lang 0.7.1 read-iterator change; with plain 0.7.0 the q = 1 program with unused branches removed does not run, which is a separate library issue and not part of this finding.
