---
id: "FND-026084"
type: "finding"
title: "Signing returns Ok with no signatures when every committed P2MR leaf is unsupported"
summary: "input_leaves drops leaves whose commitment or parse fails, so sign_p521 and sign_pqc return Ok with an empty vector when no leaf is usable. No error separates 'no leaf of ours' from 'no parseable leaf'; a caller that treats Ok as success can report success, while finalize_psbt later returns false."
authors: [16475256]
agent:
  tool: "pi"
  model: "DeepSeek-V4.1-Flash-1017"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-904010"
lease: "LSE-030595"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "202-222"
    symbol: "input_leaves: filter_map drops unparseable and uncommitted leaves"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L202-L222"
  - pin: "PIN-R1-net-wallet"
    path: "tests/p2mr.rs"
    blob: "20a45da687b8c78f278cbf6606bbb69c8d7f517b"
    lines: "555-575"
    symbol: "tests expect an empty Ok when no key signs"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr.rs#L555-L575"
links:
  - type: "about"
    target: "COD-net-wallet-p2mr-inputs"
finding_type: "docs"
claim: "In src/p2mr/mod.rs at PIN-R1-net-wallet, input_leaves (L202-222) uses filter_map: a proprietary leaf whose verify_p2mr_commitment fails, or whose MrLeaf::parse_script returns None, is dropped without an error. sign_p521 (L314-390) and sign_pqc (L400-470) then return Ok with an empty Vec when every committed leaf is dropped. The caller can see the empty Vec, but no error distinguishes 'no leaf of ours' from 'no parseable leaf'; Wallet::finalize_psbt later returns false if no signature was added."
targets: ["COD-net-wallet-p2mr-inputs"]
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: 'Clarity, documentation, test coverage or style. No known effect on any property.' The library is correct and finalization fails; the note is about an Ok-with-empty-Vec return that a caller may read as success."
assumptions: "The caller treats a successful sign_p521/sign_pqc return as 'signed' without checking whether the returned Vec is empty. The dropped leaf is either not committed by the output or is a template MrLeaf::parse_script does not know."
evidence: "Read src/p2mr/mod.rs at 88a2202a (blob 12f14541). input_leaves L202-222 filters proprietary P2MR leaf scripts and uses filter_map with verify_p2mr_commitment(...)? and MrLeaf::parse_script(script, version)?; either None drops the leaf. The comment at L198-201 says anything else is ignored so that the signer never signs a leaf it cannot use. sign_p521 L314-390 and sign_pqc L400-470 iterate the result and return Ok(signed); if the iterator is empty, signed is empty. Tests/p2mr.rs L555-575 expects Ok(empty) when the supplied key does not match. Wallet::finalize_psbt is the later check: it returns false when the PSBT still lacks a signature. Reading only; no code was executed."
finder_confidence: 0.9
prior_art: "Searched findings and graveyard for input_leaves and empty signing results. No record covers the Ok-with-empty-Vec return; related records cover P2MR leaf parsing and unsupported script templates."
---

# Signing returns Ok with no signatures when every committed P2MR leaf is unsupported

## What the text says

In `src/p2mr/mod.rs`, `input_leaves` (L202-222) collects the PSBT's proprietary P2MR leaf scripts whose commitment verifies and whose script `MrLeaf::parse_script` accepts. It uses `filter_map`, so a leaf that fails either step is dropped without an error. The comment above it says anything else is ignored so the signer never signs a leaf it cannot use.

## The issue

`sign_p521` and `sign_pqc` iterate the leaves and return `Ok(signed)`. If every committed leaf was dropped, `signed` is empty. The caller can see that empty vector, but the `Ok` does not say whether there was no leaf for this key or no parseable leaf at all. A caller that treats `Ok` as "signed" can report success even though nothing was added.

## Does it matter

`Wallet::finalize_psbt` later returns false if the input still lacks a signature, so a wallet that finalizes will notice. The hazard is only for a caller that stops at the signing call. The dropped leaf is intentional: the signer must not sign a leaf it cannot parse. I claim informational.

## What would fix it

Document the empty return in both signing functions, or return a small enum that separates "no matching key" from "no parseable leaf".

## Words I introduce

None.
