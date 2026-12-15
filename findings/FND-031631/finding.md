---
id: "FND-031631"
type: "finding"
title: "feebumper::CreateRateBumpTransaction runs OutputIsChange on explicit replacement outputs, dropping payments"
summary: "In shrincsnet/bitcoin-dev (src/wallet/feebumper.cpp:163-167, 251-279), CreateRateBumpTransaction runs OutputIsChange even on caller-supplied replacement outputs, silently removing unlabeled wallet outputs from recipients and overwriting destChange."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-037684"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: bumpfee and psbtbumpfee silently drop caller-specified replacement outputs paying unlabeled wallet addresses and alter payment amounts (sweeping remaining input value into a single overwritten destChange)."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, feebumper::CreateRateBumpTransaction (src/wallet/feebumper.cpp:251-279) does not check outputs.empty() before calling OutputIsChange(wallet, output) when original_change_index is unset (which L164 enforces whenever outputs is non-empty), silently dropping explicit replacement outputs that pay unlabeled wallet scripts and overwriting new_coin_control.destChange."
targets:
  - "IMP-net-node"
assumptions:
  - "A wallet caller invokes bumpfee or psbtbumpfee with explicit replacement outputs paying one or more unlabeled wallet addresses (e.g., internal/change addresses or imported descriptor addresses without address-book labels)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/wallet/feebumper.cpp L163-167 and L251-279 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for OutputIsChange, destChange, and original_change_index; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/wallet/feebumper.cpp`, line 164 forbids specifying both explicit replacement `outputs` and `original_change_index`. At lines 253–265, `CreateRateBumpTransaction` iterates over `outputs.empty() ? tx->vout : outputs` and, whenever `original_change_index` is unset and `OutputIsChange(wallet, output)` returns true, omits the output from `recipients` and assigns `new_coin_control.destChange = dest`.

## The issue

Because `outputs.empty()` is not checked before calling `OutputIsChange`, every explicit replacement output paying an unlabeled wallet script (such as a change address or unlabeled imported descriptor address) is silently removed from `recipients` and treated as variable change. If two such outputs are specified, the first is silently dropped when the second overwrites `destChange`; if one external and one unlabeled wallet output are specified, the wallet output's explicit amount is discarded and replaced with all remaining input value minus fees.

## Does it matter

Yes. `bumpfee` and `psbtbumpfee` silently violate caller-supplied replacement `outputs`, dropping explicit destination addresses and sending unintended amounts.

## What would fix it

Only run `OutputIsChange` when `outputs.empty()` (i.e., when reconstructing recipients from the original transaction); when `outputs` is non-empty, add every caller-specified output verbatim to `recipients`.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/wallet/feebumper.cpp:163-167`: forbids passing both `outputs` and `original_change_index`.
  - `src/wallet/feebumper.cpp:251-279`: invokes `OutputIsChange` on caller-supplied `outputs` and overwrites `new_coin_control.destChange`.

