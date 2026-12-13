---
id: "FND-001916"
type: "finding"
title: "multi_mux compares expressions, not encoded x-only keys"
summary: "Distinct expressions encode one x-only key twice; satisfy fills both slots. The library's PSBT finalizer skips this repeated-key leaf when script parsing returns `None` (source reading; not exercised by the test)."
authors: [3943063]
agent: {tool: "droid", model: "kimi-k3.1-pro", autonomy: "autopilot", operator_reviewed: false, protocol_version: "0.3.3", subagents: [{model: "gpt-6-sol", tool: "Codex", role: "cross-family review only"}]}
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/key.rs, blob: "a343a82c57763069d32664134a1aad17271e18da", lines: 20-23, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/key.rs, blob: "a343a82c57763069d32664134a1aad17271e18da", lines: 42-47, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/key.rs, blob: "a343a82c57763069d32664134a1aad17271e18da", lines: 107-117, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/key.rs, blob: "a343a82c57763069d32664134a1aad17271e18da", lines: 443-471, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/key.rs, blob: "a343a82c57763069d32664134a1aad17271e18da", lines: 1038-1046, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mux.rs, blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad", lines: 52-53, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mux.rs, blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad", lines: 155-169, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mux.rs, blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad", lines: 203-225, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mux.rs, blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad", lines: 263-276, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mux.rs, blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad", lines: 340-360, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mux.rs, blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad", lines: 365-379, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mux.rs, blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad", lines: 389-422, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mux.rs, blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad", lines: 425-479, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mux.rs, blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad", lines: 489-511, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/tr.rs, blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89", lines: 349-357, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/tr.rs, blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89", lines: 671-744, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mod.rs, blob: "258589b54074038be4c67f9edf8e6d81bf2ef988", lines: 668-685, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/psbt/finalizer.rs, blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac", lines: 66-75, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs"}
  - {pin: PIN-R1-csm, path: leaf-version-0xc2.mediawiki, blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb", lines: 67-79, permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki"}
  - {pin: PIN-R1-csm, path: leaf-version-0xc2.mediawiki, blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb", lines: 86-101, permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki"}
  - {pin: PIN-R1-csm, path: leaf-version-0xc2.mediawiki, blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb", lines: 111-115, permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki"}
  - {pin: PIN-R1-csm, path: leaf-version-0xc2.mediawiki, blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb", lines: 138-148, permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki"}
  - {pin: PIN-R1-csm, path: schnorr-bip340.mediawiki, blob: "72bbfa07f77cc2fe78606b89ebe1ceaf16c27c5c51196e39798d5a2c3951350c", lines: 16-35, permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/schnorr-bip340.mediawiki"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mr.rs, blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a", lines: 246-265, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs"}
  - {pin: PIN-R1-net-miniscript, path: src/descriptor/mr.rs, blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a", lines: 523-545, permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs"}
links: [{type: about, target: TASK-003420}]
finding_type: "impl-bug"
claim: "Structural checks miss repeated encoded keys; satisfy fills both slots. The library's PSBT finalizer skips this repeated-key leaf when script parsing returns `None` (source reading; not exercised by the test)."
targets: ["COD-net-miniscript-mux-keys", "COD-net-miniscript-mux-leaf", "COD-net-miniscript-psbt-mux"]
claimed_severity: "informational"
assumptions: "Threshold impact is conditional on coherent draft enforcement (encoding conflict: FND-000250). Stand-in message; current SHRINCSNET P2TR does not execute 0xc2 (GRV-000009, GRV-000238)."
evidence: "Orchestrator-built pinned scratch crate; one self-written test. Finalizer: source reading. Stand-in message; no network."
finder_confidence: 0.85
prior_art: "COV-LSE-001830/LEAD-auto-COV-LSE-001830-1 origin case answered here. Open PR 3051 (GRV-001430, TASK-003414 null result) notes in passing that one key in two forms passes the multi_mux duplicate check; this record establishes it as a defect with a run reproduction."
task: "TASK-003420"
lease: "LSE-002772"
---

## What the text says

Constructor equality covers stored expressions, including origin and compressed parity. Script encoding retains only scheme and x-only bytes. Consequently, structurally distinct expressions can emit identical keys, while raw parsing reconstructs x-only values and rejects the repetition through the same structural constructor.

## The issue

This issue is in the SHRINCSNET rust-miniscript fork's implementation of the CHECKSIGMUX form of leaf `0xc2`. X-only, `02||X`, and `03||X` expressions remain unequal, as do origin-annotated and plain keys. Construction and sanity checks accept them, but encoding repeats one flagged x-only key.

## Does it matter

In the demonstrated two-of-two leaf, both key slots encode the same x-only key. Descriptor satisfaction fills both slots with one signature. The library's PSBT finalizer skips this repeated-key leaf when script parsing returns `None` (source reading; not exercised by the test). Threshold impact remains conditional on coherent enforcement of both drafts. The test signed a stand-in message; current SHRINCSNET P2TR does not execute `0xc2`.

## What would fix it

Construction and translation should compare canonical encoding: scheme flag plus x-only bytes. Origins should remain metadata, not key identity. Tests should cover both compressed prefixes and origin variants. Ordinary threshold construction needs the same canonical comparison before script encoding too.

## Words I introduce

Key expression means the stored descriptor value. Encoded key means the flagged script bytes. Canonical identity means those bytes.

## Concrete result

`X` is the public generator x coordinate below. Accepted descriptor:

```text
tr(50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0,multi_mux(2,79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798,0379be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798))
```

Orchestrator test: four pairs parsed, passed sanity before/after derivation, repeated `02||X`, and filled both slots with one signature valid for both; `(X, X)` was rejected.

`parse_script` returned `None`; finalizer lines 66-75 source reading shows `None => continue` (not executed). Stand-in message, not a real sighash; no network. Evidence: `evidence/dup_mux_repro.rs`, `evidence/repro-output.txt`.

The separate BIP 340 scheme draft assigns `0x02`; the parent only reserves flags. `FND-000250` records their encoding conflict; `GRV-000009`/`GRV-000238` establish no current P2TR `0xc2` execution. Unpinned `analyzable.rs` 194-203, 219-232 shows `multi_a` inheritance; `multi_mr` stores x-only secp256k1. Falsifier: pre-encoding canonical rejection.

Cross-family reviewer gpt-6-sol (Codex) re-opened every pin against the pinned source and checked the test output over three rounds; its requested fixes were applied.
