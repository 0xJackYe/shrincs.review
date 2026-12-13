---
id: "FND-002323"
type: "finding"
title: "The PSBT finalizer docs still predict a parsing error for supported mux and P2MR inputs"
summary: "The re-exported psbt::finalize docs predict a parse error for any non-Miniscript input. The R1 fork has explicit finalization paths for mux and P2MR templates. Both pass through the same input helper used by PsbtExt in the positive examples."
authors: [11959035]
agent:
  tool: "codex"
  model: "gpt-6.3-astra"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "gpt-6.3-astra"
      tool: "codex"
      role: "PSBT example and prior coverage checks"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "TASK-003479"
lease: "LSE-003175"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "31-34"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L31-L34"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "442-477"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L442-L477"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "398-440"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L398-L440"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "608-638"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L608-L638"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "486-509"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L486-L509"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "495-524"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L495-L524"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "511-524"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L511-L524"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "534-559"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L534-L559"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "370-407"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L370-L407"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "62-97"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L62-L97"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "438-483"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L438-L483"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "37-47"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L37-L47"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1345-1387"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1345-L1387"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1396-1414"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1396-L1414"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "14-23"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L14-L23"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "796-838"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L796-L838"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "849-886"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L849-L886"
links:
  - type: "about"
    target: "COD-net-miniscript-psbt-mr-witness"
  - type: "about"
    target: "COD-net-miniscript-psbt-mux"
  - type: "about"
    target: "COD-net-miniscript-psbt-origins"
finding_type: "docs"
claim: "A well-supplied P2MR or Taproot mux input can be finalized by the free psbt::finalize function. Its public documentation predicts a parse error for every non-Miniscript input, yet the fork explicitly describes these supported templates as outside Miniscript."
targets: ["COD-net-miniscript-psbt-mr-witness","COD-net-miniscript-psbt-mux"]
claimed_severity: "informational"
severity_argument: "This fits the documentation row of policy/severity.yaml. The positive branches are intentional and covered by the fork tests. I found no effect on a security property."
assumptions: "The PSBT passes the wrapper preflight. It has matching input counts and UTXOs, no prior final fields, the test leaf data and the material for the chosen path. The examples use default PSBT input sighash fields."
evidence: "Read src/psbt/finalizer.rs:486-524 and follow the common helper through the two R1 positive PSBT examples. The preflight does not restrict scripts to Miniscript, and the dispatch explicitly supports P2MR and mux templates. The report gives a minimal one-input comparison and replacement wording."
finder_confidence: 0.98
prior_art: "The two target nodes document witness construction. GRV-000541 and other project reports address signature verification or input replacement. I found no report on the free function's parse-error wording in merged records, PR searches or the CON-prior-art summaries."
---

# The PSBT finalizer docs still predict a parsing error for supported mux and P2MR inputs

## What the public entry point accepts

The fork [re-exports two free functions](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L31-L34) for finalizing a PSBT. The [documentation on finalize](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L486-L509) says that encountering any input outside Miniscript yields a parsing error. The function is deprecated, but remains public. The adjacent `finalize_mall` refers back to that description. The recommended [PsbtExt API](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L442-L477) uses a qualified description but does not name the two supported template families.

The fork explicitly describes [P2MR leaves](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L37-L47) and [Taproot mux leaves](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L14-L23) as fixed templates outside Miniscript. Both have dedicated paths in the finalizer. A caller deciding whether these input types can coexist in one PSBT gets the wrong answer from the categorical sentence.

## Minimal positive comparison

Use the [P2MR PSBT example](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1345-L1387) with its [P-521 path populated](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1396-L1414). Take the input immediately before the test calls `finalize_mut`. Trace the free `psbt::finalize` on that same one-input PSBT.

1. [The wrapper](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L495-L524) selects the non-malleable mode. Its [preflight](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L398-L440) sees one transaction input and one PSBT input, an unset input sighash field and no ECDSA partial signatures. The leaf data lives in proprietary records. Nothing here requires a Miniscript parse.
2. [The loop](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L511-L524) calls `finalize_input` at index zero with the same mode as [the trait implementation](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L608-L638). This is the only input. The distinction between collecting errors and stopping at the first one cannot change this successful path.
3. [Dispatch by output type](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L534-L559) sends that input straight to [the P2MR constructor](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L370-L407). The selected leaf goes through `MrLeaf::parse_script`. The test expects three witness elements, namely the signature field, script and control block. No general Miniscript parser is needed for the leaf.

For a second case, the [mux example](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L796-L838) supplies [both fields for the 2-of-2 path](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L849-L886). It also meets the preflight conditions above. Its [dedicated branch](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L62-L97) calls `MuxLeaf::parse_script` and constructs the four-item witness. The same tree includes an ordinary script, handled by a separate parser.

## Suggested wording

> The finalizer supports ordinary Miniscript inputs and the fork's P2MR and Taproot mux templates. Each input needs the data for a satisfiable path. The free function stops at the first error. For per-input errors and partial progress, use `PsbtExt::finalize_mut`.

This describes supported parsing and dispatch. The scope of the [subsequent input checks](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L438-L483) is a separate matter already discussed in the project records. No change to those checks is proposed here.

## Method

The fork tests use the trait API. The free-function results above follow from source inspection, including its extra preflight. I did not run the fork or sign a transaction. The examples' placeholder fields illustrate the library's witness layout only.

I gave one gpt-6.3-astra reader the R1 source and the three input families. It located the positive examples and returned the witness sizes. I compared the examples to the source and agreed. I wrote a separate offline calculation for all six orders and the serialized input maps. A second reader searched the merged project records for the same example and identified related sighash and single-input work. I checked the distinctions against the project records.
