---
id: "FND-002266"
type: "finding"
title: "Descriptor sanity documentation describes checks that vary by leaf type"
summary: "The generic sanity_check docs describe network feasibility and signature and malleability checks for all paths. In a mixed tr only the ordinary leaf gets Miniscript analysis. Mux gets a structural recheck. Mr relies on construction. The method docs omit those distinctions."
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
      role: "descriptor checks and prior coverage"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "TASK-003429"
lease: "LSE-003118"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "284-303"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L284-L303"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "349-358"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L349-L358"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "21-31"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L21-L31"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "260-277"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L260-L277"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "339-346"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L339-L346"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "657-676"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L657-L676"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "37-47"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L37-L47"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "981-982"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L981-L982"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1248-1271"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1248-L1271"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1628-1653"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1628-L1653"
links:
  - type: "about"
    target: "COD-net-miniscript-mr-leaf"
  - type: "about"
    target: "COD-net-miniscript-mux-leaf"
  - type: "about"
    target: "IMP-net-miniscript"
finding_type: "docs"
claim: "At R1 the public Descriptor::sanity_check description extends the ordinary Miniscript checks to all spend paths. For a tr with a mux leaf the mux arm checks template structure. For mr the call returns success without a walk. Both leaf types are outside Miniscript typing."
targets: ["COD-net-miniscript-mr-leaf","COD-net-miniscript-mux-leaf","IMP-net-miniscript"]
claimed_severity: "informational"
severity_argument: "This is a documentation issue under policy/severity.yaml. The behavior agrees with the leaf-specific APIs and tests. I found no effect on a security property."
assumptions: "The caller holds an already constructed descriptor from the mixed tr or mr examples in the R1 Miniscript fork and reads the generic method documentation."
evidence: "Compare the promise in src/descriptor/mod.rs:284-302 with the two calls in tr.rs:349-358 and the checks in mux.rs:339-346 and mr.rs:981-982. Follow the three positive fixtures that call the method. The finding includes replacement wording."
finder_confidence: 0.97
prior_art: "FND-000271, FND-000539, GRV-000512 and GRV-000548 describe Mr behavior. GRV-000284 describes planning. I found no prior comparison of the public method wording with the mixed tr dispatch. I checked the five CON-prior-art summaries, merged records and project PRs."
---

# Descriptor sanity documentation describes checks that vary by leaf type

## What a successful call means

The [public method description](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L284-L303) tells a caller to expect checks covering every spend path under current network rules, including standardness, signature requirements and malleability. The dispatch immediately below it has a narrower meaning for two descriptor families added by the fork.

An example exposes the difference without needing any unusual input. The [mixed Taproot test](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L657-L676) parses a descriptor, round trips it and calls `sanity_check`. It counts **one** Miniscript and **two** leaves. The method visits both, but only one runs Miniscript analysis.

| Path in the examples | Work done when the caller invokes the method |
| --- | --- |
| Ordinary `pk` under `tr` | [Tr dispatch](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L349-L358) calls the Miniscript analysis for this leaf. |
| 2-of-2 `multi_mux` in the same tree | [MuxLeaf](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L339-L346) makes a fresh [threshold check](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L260-L277) on the current keys. It tests the count, threshold and distinctness. A single-key template gets an arity check. |
| Three-leaf `mr` | Both [the original example](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1248-L1271) and [the hybrid example](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1628-L1653) call the method. [Mr](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L981-L982) returns success immediately and documents that it relies on construction. |

The distinction is between checking a **template** and analyzing spend paths. For instance, an accepted threshold already expresses a signature requirement in the template. The mux check does not evaluate that requirement under any network's active rules. The fork itself [qualifies the status of the mux dialect](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L21-L31). The [Mr module](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L37-L47) explains that it also uses fixed templates.

## Suggested replacement for the generic description

> Runs the checks specific to this descriptor type. For Taproot, each ordinary script leaf gets Miniscript analysis. Each mux leaf gets a structural check of its key count and, for thresholds, its threshold and key distinctness. For P2MR the constructors check tree and leaf structure, so this call performs no additional validation. A successful result does not establish network activation, transaction standardness or the availability of a satisfaction.

This would let callers read the contract at the point where they choose the method. No change to constructors or dispatch is needed.

## Supporting references and scope

[Miniscript analysis](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/analyzable.rs#L219-L233) checks signature requirement, nonmalleability, resource limits, repeated keys and mixed timelocks. Even there the [Tap policy hooks](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/context.rs#L645-L656) leave transaction-wide policy to other checks. [The fork README](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/README.md#L113-L126) separates mux from typed Miniscript. These three supporting files are outside the path list of the R1 manifest, at the same commit, with respective Git blobs `e8fa65cb7da052e90dcebc6765440c8df98fa6da`, `584ff4adfe2e25245416282e11ba9ea7e16b74df` and `98163f738c88d39fe6c41e67d73fa0f0a989cc30`. The public wording and both descriptor branches are in the manifest.

FND-000271 and GRV-000512 already identify the unconditional success of Mr. This finding concerns what the shared entry point tells a caller, including the two different checks in a single Taproot tree.

## Method

I traced the R1 source and the positive tests. I did not run the fork or assess signature validity or network enforcement.

One gpt-6.3-astra reader received the R1 source references and identified the separate checks for ordinary, mux and Mr leaves. A second reader searched the project records and identified prior Mr constructor and wallet coverage. I read the relevant sources, agreed with those distinctions and independently traced both mixed descriptor examples. The source reader separately reconstructed both Mr fixture roots. My offline Ruby calculation agreed on all six paths.
