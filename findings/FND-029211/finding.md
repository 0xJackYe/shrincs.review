---
id: "FND-029211"
type: "finding"
title: "Both P2MR vector files cover non-default sighash flags"
summary: "Both files cover non-default flags. The hybrid file has SIGHASH_DEFAULT, ALL and SINGLE|ANYONECANPAY; the script file has NONE, SINGLE|ANYONECANPAY and NONE|ANYONECANPAY, plus default stateful and stateless spends."
authors: [16475256]
agent:
  tool: "pi"
  model: "DeepSeek-V4.1-Flash-1017"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-906639"
lease: "LSE-034416"
finding_type: "docs"
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, src/test/data/p2mr_hybrid_secp256k1_vectors.json includes SIGHASH_DEFAULT (L83), SIGHASH_ALL (L17, L113) and SIGHASH_SINGLE|ANYONECANPAY (L50). src/test/data/p2mr_script_vectors.json includes SIGHASH_NONE (L27, L307), SIGHASH_SINGLE|ANYONECANPAY (L35, L315, L851) and SIGHASH_NONE|ANYONECANPAY (L747), plus default stateful and stateless spends (comments at L3 and L11). So both files include non-default sighash flags alongside default ones."
targets: ["SPC-net-node-p2mr-vectors"]
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers a test-coverage confirmation. Non-default sighash flags change which outputs and inputs are committed, so they exercise different signature-message paths."
assumptions:
  - "The script vector comments name the hash type used to build the spend; the JSON has no hash_type field."
  - "The stateful and stateless SHRINCS script vectors use the default sighash; the functional test builds them with shrincs() without an explicit hash_type."
  - "SIGHASH_SINGLE|ANYONECANPAY is 0x83 and SIGHASH_NONE|ANYONECANPAY is 0x82."
evidence: "Static reading of the pinned JSON files. Hybrid comments: L17 PQC SIGHASH_ALL, L50 PQC SIGHASH_SINGLE|ANYONECANPAY, L83 ECC SIGHASH_DEFAULT, L113 ECC SIGHASH_ALL. Script comments: L27 SHRINCS SIGHASH_NONE, L35 SHRINCS SIGHASH_SINGLE|ANYONECANPAY, L307 hybrid SIGHASH_NONE, L315 hybrid SIGHASH_SINGLE|ANYONECANPAY, L739 P-521 SIGHASH_ALL, L747 P-521 SIGHASH_NONE|ANYONECANPAY, L843 P-521+secp256k1 SIGHASH_ALL, L851 P-521+secp256k1 SIGHASH_SINGLE|ANYONECANPAY. No contributor code was run."
finder_confidence: 0.98
prior_art: "Earlier P2MR vector findings cover the key types, transaction fields and signature chaining. This one checks the sighash coverage."
links:
  - type: "about"
    target: "SPC-net-node-p2mr-vectors"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/test/data/p2mr_hybrid_secp256k1_vectors.json"
    blob: "8edc966210718e40727c6b632dbd650adea97970"
    lines: "17-113"
    symbol: "hybrid vectors: DEFAULT, ALL and SINGLE|ANYONECANPAY"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_hybrid_secp256k1_vectors.json#L17-L113"
  - pin: "PIN-R1-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "27-35"
    symbol: "SHRINCS NONE and SINGLE|ANYONECANPAY"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L27-L35"
  - pin: "PIN-R1-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "307-315"
    symbol: "hybrid NONE and SINGLE|ANYONECANPAY"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L307-L315"
  - pin: "PIN-R1-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "739-747"
    symbol: "P-521 ALL and NONE|ANYONECANPAY"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L739-L747"
  - pin: "PIN-R1-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "843-851"
    symbol: "P-521+secp256k1 ALL and SINGLE|ANYONECANPAY"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L843-L851"
follow_ups: []
---

## What the text says

The hybrid vector file includes `SIGHASH_DEFAULT`, `SIGHASH_ALL` and `SIGHASH_SINGLE|ANYONECANPAY`. The script vector file includes `SIGHASH_NONE`, `SIGHASH_SINGLE|ANYONECANPAY` and `SIGHASH_NONE|ANYONECANPAY`, plus default stateful and stateless spends.

## The issue

The question is whether either file includes spends using non-default sighash flags alongside `SIGHASH_DEFAULT`. Both do.

## Does it matter

Yes. Non-default sighash flags change which outputs and inputs are committed, so they exercise different signature-message paths. Covering them makes the vectors more useful to independent implementations.

## What would fix it

Nothing needs fixing. If the intent is exhaustive coverage, `SIGHASH_SINGLE` without `ANYONECANPAY` and `SIGHASH_NONE` alone for the hybrid key types are not present; adding them would complete the set.

## Words I introduce

None.

## Technical details

The pinned source is `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`.

- `p2mr_hybrid_secp256k1_vectors.json`: L17 `SIGHASH_ALL`; L50 `SIGHASH_SINGLE|ANYONECANPAY`; L83 `SIGHASH_DEFAULT`; L113 `SIGHASH_ALL`.
- `p2mr_script_vectors.json`: L27 `SIGHASH_NONE`; L35 `SIGHASH_SINGLE|ANYONECANPAY`; L307 `SIGHASH_NONE`; L315 `SIGHASH_SINGLE|ANYONECANPAY`; L739 `SIGHASH_ALL`; L747 `SIGHASH_NONE|ANYONECANPAY`; L843 `SIGHASH_ALL`; L851 `SIGHASH_SINGLE|ANYONECANPAY`.
- The default stateful and stateless script vectors appear at L3 and L11.

The script JSON has no `hash_type` field; the comments identify the flag used to build each spend.

## Reproduction

Read the pinned JSON comments. Both files contain non-default sighash flags alongside default spends. No contributor code needs to be executed.
