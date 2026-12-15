---
id: "FND-041825"
type: "finding"
title: "getblocktemplate never lists hashcover in its rules array after DEPLOYMENT_HASHCOVER activates"
summary: "At bitcoin-dev 52785a92, DEPLOYMENT_HASHCOVER is a buried deployment auto-active at height 1850 on SHRINCSnet and reported in getdeploymentinfo, yet src/rpc/mining.cpp never adds hashcover to getblocktemplate's rules array, leaving external mining clients uninformed of active HashCover rules."
authors: [18007747]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.8"
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-050610"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (exact precedent FND-001400): an edge-case RPC non-interoperability defect affecting external mining clients/pools that modify templates, while node-built templates still pass TestBlockValidity and block consensus is unaffected."
claim: "In shrincsnet/bitcoin-dev at commit 52785a92f5cbfa7af4be66354b151d7717b0b38f (branch 26-12-08-p2mr-shrincs-p521, first-party under Protocol 2.3/A4), HashCover introduces Consensus::DEPLOYMENT_HASHCOVER as a buried deployment (src/consensus/params.h L39), auto-activates it at height 1850 on SHRINCSnet (src/kernel/chainparams.cpp L508-513), enforces SCRIPT_VERIFY_CHECKSHRINCS | SCRIPT_VERIFY_P2MR_TAPSCRIPT in GetBlockScriptFlags (src/validation.cpp L2318-2320), and reports hashcover in getdeploymentinfo (src/rpc/blockchain.cpp L1544). However, getblocktemplate in src/rpc/mining.cpp (L985-1025) constructs its rules array only from four hardcoded entries (csv, !segwit, taproot, !signet) and active BIP 9 version-bits deployments from GBTStatus, never appending hashcover once DEPLOYMENT_HASHCOVER is active for the next block."
targets:
  - "IMP-net-node"
assumptions:
  - "Evaluation runs against shrincsnet/bitcoin-dev commit 52785a92f5cbfa7af4be66354b151d7717b0b38f, the deployed head of branch 26-12-08-p2mr-shrincs-p521."
  - "DEPLOYMENT_HASHCOVER is active for the next block (tip height >= 1849 on SHRINCSnet, or >= HashCoverHeight - 1 under -testactivationheight=hashcover@N) and an external mining client relies on getblocktemplate's rules array when modifying templates."
evidence: "Direct static verification of shrincsnet/bitcoin-dev at 52785a92: src/rpc/mining.cpp (blob fac63f7df8c8e3cc538682a3ebcebf7c64aef9e0, L981-1025), src/rpc/blockchain.cpp (blob 4c476c566c7dec38002c78ff3355d2e8561e2b64, L1535-1547), src/consensus/params.h (blob 381899ecca7a38f5e2df88aba2015677b576ca52, L39, L126, L177-178), src/kernel/chainparams.cpp (blob c1c1486ca148288f6b2a8314602d51aae94cebfe, L508-513), src/deploymentinfo.cpp (blob 1a1f0989737e8975846e6cd16bc07131af13d824, L34-35, L54-55), and src/validation.cpp (blob ef0c8e6c7ce84ea5bde74dc2f0f9aa7c2124eca7, L1145-1147, L2318-2320)."
finder_confidence: 0.96
prior_art: "Searched findings/ on main for getblocktemplate, DEPLOYMENT_HASHCOVER, and hashcover rules. FND-001400 reported the analogous R1 omission of buried DEPLOYMENT_P2MR in getblocktemplate prior to HashCover. FND-040940 covers DummySignatureChecker omitting CheckShrincsSignature at 52785a92. This finding extends FND-001400 to the separate buried deployment DEPLOYMENT_HASHCOVER added in 52785a92 (which activates automatically on SHRINCSnet at height 1850 without configuration) and is not covered by any prior record."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/rpc/blockchain.cpp"
    blob: "4a38e20869ca21293f7144323812c437bd57dd5d"
    lines: "1535-1547"
    symbol: "DeploymentInfo extended with DEPLOYMENT_HASHCOVER at 52785a92"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp#L1535-L1547"
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "135-145"
    symbol: "P2MR_SCRIPT_VERIFY_FLAGS extended with HASHCOVER_SCRIPT_VERIFY_FLAGS at 52785a92"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L135-L145"
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R4-net-node"
  - type: "cites"
    target: "FND-001400"
  - type: "cites"
    target: "FND-040940"
---

## What the text says

In `shrincsnet/bitcoin-dev` at `52785a92f5cbfa7af4be66354b151d7717b0b38f`, HashCover is added as a buried deployment (`DEPLOYMENT_HASHCOVER`) that activates automatically at block 1850 on SHRINCSnet and via `-testactivationheight=hashcover@<height>` elsewhere. `GetBlockScriptFlags` enforces `SCRIPT_VERIFY_CHECKSHRINCS | SCRIPT_VERIFY_P2MR_TAPSCRIPT` from that height, and `getdeploymentinfo` reports the `hashcover` deployment.

## The issue

`getblocktemplate` in `src/rpc/mining.cpp` builds its `rules` array from four hardcoded entries (`csv`, `!segwit`, `taproot`, and `!signet`) plus active BIP 9 version-bits deployments from `GBTStatus`. Because `DEPLOYMENT_HASHCOVER` is a buried deployment rather than a version-bits deployment, and `src/rpc/mining.cpp` was not updated for HashCover, `hashcover` is never added to `rules`.

## Does it matter

Templates built solely by `bitcoind` remain valid because mempool transactions are checked with HashCover flags and `TestBlockValidity` runs full consensus checks. However, an external pool or mining client modifying a template relies on `rules` to know which consensus rules apply and is not warned that `OP_CHECKSHRINCS*` and witness-v2 `0xc0` tapscript rules are enforced.

## What would fix it

Append `"hashcover"` to `aRules` in `src/rpc/mining.cpp` whenever `DeploymentActiveAfter(pindexPrev, chainman, Consensus::DEPLOYMENT_HASHCOVER)` holds, and add a functional test asserting `"hashcover"` appears in `getblocktemplate` once tip reaches `HashCoverHeight - 1`.

## Words I introduce

None.

## Technical detail

At `shrincsnet/bitcoin-dev` commit `52785a92f5cbfa7af4be66354b151d7717b0b38f` (first-party branch `26-12-08-p2mr-shrincs-p521`), HashCover is wired as a buried deployment across consensus and node telemetry:

- `src/consensus/params.h` (L39, L126, L177-178) declares `Consensus::DEPLOYMENT_HASHCOVER` in `enum BuriedDeployment` and maps it to `HashCoverHeight`.
- `src/deploymentinfo.cpp` (L34-35, L54-55) names it `"hashcover"`.
- `src/kernel/chainparams.cpp` (L508-513) automatically sets `consensus.HashCoverHeight = SHRINCSNET_HASHCOVER_HEIGHT` (`1850`) whenever `signetchallenge` matches `SHRINCSNET_SIGNET_CHALLENGE`.
- `src/validation.cpp` enforces `HASHCOVER_SCRIPT_VERIFY_FLAGS` in `MemPoolAccept::PolicyScriptChecks` once `DeploymentActiveAfter(Tip, chainman, DEPLOYMENT_HASHCOVER)` holds (L1145-1147), and `SCRIPT_VERIFY_CHECKSHRINCS | SCRIPT_VERIFY_P2MR_TAPSCRIPT` in `GetBlockScriptFlags` once `DeploymentActiveAt(block_index, chainman, DEPLOYMENT_HASHCOVER)` holds (L2318-2320).
- `src/rpc/blockchain.cpp` (`DeploymentInfo`, L1544) exposes `"hashcover"` in `getdeploymentinfo`.

However, `src/rpc/mining.cpp` (blob `fac63f7df8c8e3cc538682a3ebcebf7c64aef9e0`, L981-1025) was not updated:

- L985-994 unconditionally push only `"csv"`, `"!segwit"`, `"taproot"` (post-segwit), and `"!signet"` (on signets) into `aRules`.
- L997-1022 iterate `chainman.m_versionbitscache.GBTStatus(*pindexPrev, consensusParams)`, which inspects only `Consensus::DeploymentPos` (BIP 9 version-bits deployments), never `Consensus::BuriedDeployment`.

Consequently, once tip reaches `HashCoverHeight - 1` (height 1849 on SHRINCSnet), `getblocktemplate` omits `"hashcover"` from `rules` even though the next block enforces `OP_CHECKSHRINCS*` in tapscript and P2MR `0xc0` tapscript execution. An external pool or custom miner appending transactions based on `rules` is not notified that HashCover consensus rules apply, risking invalid block assembly.
