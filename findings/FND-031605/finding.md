---
id: "FND-031605"
type: "finding"
title: "ExternalSigner::SignTransaction blindly replaces psbtx without verifying txid or merging"
summary: "In shrincsnet/bitcoin-dev (src/external_signer.cpp:118-124), ExternalSigner::SignTransaction decodes the subprocess PSBT and executes psbtx = *signer_psbtx without checking GetUniqueID() or calling Merge(), enabling silent tx substitution and wiping pre-existing partial signatures."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-037653"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: a compromised or buggy external signer can silently substitute an arbitrary transaction (redirecting funds/fees) that FillPSBT immediately finalizes, and multi-party PSBTs lose pre-existing partial signatures instead of merging."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, ExternalSigner::SignTransaction (src/external_signer.cpp:118-124) assigns psbtx = *signer_psbtx without verifying psbtx.GetUniqueID() == signer_psbtx->GetUniqueID() or merging via psbtx.Merge(*signer_psbtx), allowing silent transaction replacement and loss of existing PSBT fields in ExternalSignerScriptPubKeyMan::FillPSBT."
targets:
  - "IMP-net-node"
assumptions:
  - "A wallet uses an external signer via ExternalSignerScriptPubKeyMan::FillPSBT (e.g., send, bumpfee, or walletprocesspsbt)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/external_signer.cpp L80-127 and src/wallet/external_signer_scriptpubkeyman.cpp L88-114 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for external_signer and ExternalSigner; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/external_signer.cpp` (lines 118–124), `ExternalSigner::SignTransaction` decodes the base64 PSBT returned by the external signer subprocess into `signer_psbtx` and overwrites the caller's PSBT directly with `psbtx = *signer_psbtx;`. Its caller `ExternalSignerScriptPubKeyMan::FillPSBT` (`src/wallet/external_signer_scriptpubkeyman.cpp`, lines 108–112) immediately finalizes and returns that PSBT.

## The issue

`SignTransaction` neither verifies that `signer_psbtx->GetUniqueID() == psbtx.GetUniqueID()` (that the underlying unsigned transaction is unchanged) nor merges the returned PSBT into the original via `psbtx.Merge(*signer_psbtx)`.

## Does it matter

Yes, for two independent reasons. First, a buggy or compromised external signer script can return a completely different transaction (altering recipient addresses, amounts, or fees) and the wallet will silently finalize and broadcast it. Second, in multi-party PSBTs (such as multisig, CoinJoin, or hybrid signing workflows), any pre-existing partial signatures or proprietary metadata omitted by the external signer are silently erased instead of merged.

## What would fix it

Verify `signer_psbtx->GetUniqueID() == psbtx.GetUniqueID()` and merge the returned PSBT into `psbtx` via `psbtx.Merge(*signer_psbtx)` (returning an error if either check fails) instead of blindly overwriting `psbtx`.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/external_signer.cpp:118-124`: `DecodeBase64PSBT(...)` followed directly by `psbtx = *signer_psbtx;`.
  - `src/wallet/external_signer_scriptpubkeyman.cpp:88-114`: `FillPSBT` invokes `SignTransaction` and immediately finalizes the overwritten PSBT.

