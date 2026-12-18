---
id: "FND-092910"
type: "finding"
title: "-acceptnonstdtxn still applies standard script flags to P2MR mempool checks"
summary: "Upstream made -acceptnonstdtxn=1 check only potential block script flags in the mempool. The fork lacks it: PolicyScriptChecks always uses standard flags plus P2MR bits, rejecting P2MR spends that fail only discouragement flags."
authors: [917751]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-922340"
lease: "LSE-100929"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "1130-1157"
    symbol: "MemPoolAccept::PolicyScriptChecks builds scriptVerifyFlags from STANDARD_SCRIPT_VERIFY_FLAGS plus P2MR bits, with no require_standard branch"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L1130-L1157"
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "about"
    target: "COD-net-node-p2mr-mempool-flags"
  - type: "about"
    target: "COD-net-node-p2mr-policy"
  - type: "cites"
    target: "FND-034425"
  - type: "cites"
    target: "GRV-024553"
  - type: "cites"
    target: "FND-033601"
finding_type: "impl-bug"
claim: "In shrincsnet/bitcoin-dev at d8b78453 and at HashCover head 52785a92, MemPoolAccept::PolicyScriptChecks (src/validation.cpp) unconditionally sets scriptVerifyFlags to STANDARD_SCRIPT_VERIFY_FLAGS plus the P2MR bits from GetBlockScriptFlags (and SCRIPT_VERIFY_P2MR_ECC_DISABLED when the Tripwire has tripped), never consulting m_pool.m_opts.require_standard. Bitcoin Core merged PR 29843 on 2026-10-29 (commit 4251157, after fork base d25470d99 of 2026-09-14), changing that line to use m_all_consensus_script_flags when require_standard is false, so -acceptnonstdtxn=1 on test networks relays transactions that fail only non-mandatory discouragement flags. The fork has no m_all_consensus_script_flags at either commit. So on the SHRINCSNET signet with -acceptnonstdtxn=1, a consensus-valid P2MR spend that fails only a standard discouragement flag (for example SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_PUBKEYTYPE for an unknown P2MR key type, or SCRIPT_VERIFY_DISCOURAGE_OP_SUCCESS) is still rejected in PolicyScriptChecks, contrary to the operator's opt-in. A naive port also needs care: upstream GetAllConsensusScriptFlags has no P2MR bits and GetBlockScriptFlags assumes its flags are a subset, which would fail for SCRIPT_VERIFY_P2MR."
targets: ["IMP-net-node", "COD-net-node-p2mr-mempool-flags", "COD-net-node-p2mr-policy"]
claimed_severity: "low"
severity_argument: "Low: relay policy only, on a test network, behind an explicit operator opt-in (-acceptnonstdtxn=1); no consensus, funds or keys are affected, and default nodes are unchanged. It matters because the deployed network is a signet where non-standard P2MR experiments are exactly what the option is for."
assumptions:
  - "The node runs a test network (signet/regtest/testnet) with -acceptnonstdtxn=1, so require_standard is false; the option is not available on mainnet."
  - "P2MR is active at the tip, so PolicyScriptChecks adds the P2MR bits; the example spend is consensus-valid and fails only a discouragement flag."
  - "Static reading of the pinned fork source, the HashCover head, and upstream commit history; nothing was compiled or run."
evidence: "Fork src/validation.cpp at d8b78453, PolicyScriptChecks: scriptVerifyFlags{STANDARD_SCRIPT_VERIFY_FLAGS | (GetBlockScriptFlags(...) & P2MR_SCRIPT_VERIFY_FLAGS)}, then Tripwire ECC-disable; no require_standard branch and no m_all_consensus_script_flags anywhere in the file (checked at d8b78453 and 52785a92). PreChecks in the same file does gate IsStandardTx/ValidateInputsStandardness/IsWitnessStandard on require_standard, so the script-flag check is the inconsistent one. Upstream commit 4251157 (PR 29843, merged 2026-10-29) changes the corresponding line to (require_standard ? STANDARD_SCRIPT_VERIFY_FLAGS : m_all_consensus_script_flags) and adds GetAllConsensusScriptFlags/Assume subset check. Survey method and other candidates are in the detail section. test_network: none."
finder_confidence: 0.85
prior_art: "FND-034425 (and FND-034152/FND-034429) recorded missing upstream fixes in files the fork did not touch, ruled out of scope with no SHRINCS/P2MR tie; a reviewer proposed surveying the fork-changed P2MR files instead. This check extends that by surveying exactly those seven files from fork base d25470d99 to 2026-12-08 and tracing reachability. GRV-024553 measured witness memory (~28 bytes/WU) and concluded it is bounded and not P2MR-specific, which is why the upstream witness-serialization change (PR 36895) is classified below as an optimisation, not the reported fix. FND-033601 is among the prior records on the mempool-flags target; this check differs from that prior work by surveying upstream fixes merged after the fork base in the fork-changed files and tracing this absent fix to P2MR mempool checks."
follow_ups:
  - title: "Package transactions trimmed after submission are not reconsiderable in the fork"
    question: "Upstream PR 36328 (merged 2026-12-07) makes package transactions trimmed by LimitMempoolSize return TX_RECONSIDERABLE with a fee failure instead of TX_MEMPOOL_POLICY. The fork still returns TX_MEMPOOL_POLICY at both mempool-full sites in AcceptPackage. Is a trimmed P2MR parent package therefore not reconsidered until the next block, and should that fix be ported?"
    why: "It is a second absent upstream fix in a fork-changed file found by the same survey, reachable when a P2MR package is relayed into a full mempool."
    targets: ["IMP-net-node", "COD-net-node-p2mr-mempool-flags"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

The -acceptnonstdtxn option lets a test-network node accept and relay non-standard transactions. Other mempool standardness checks in src/validation.cpp are skipped when standardness is not required. PolicyScriptChecks, however, always checks input scripts against the standard script flags, with the P2MR flags added.

## The issue

This is about the node, not the signature scheme itself. An operator who enables -acceptnonstdtxn on the signet still cannot relay a consensus-valid P2MR spend that fails only a discouragement flag, such as an unknown key type. Upstream changed this check to use only potential block flags when standardness is not required; the fork does not have that change.

## Does it matter

Only for relay on a test network with that option enabled. Consensus, funds and default nodes are unaffected. It matters for experimenting with non-standard P2MR spends on the signet, which is what the option exists for.

## What would fix it

Port the upstream change, adapted for P2MR: when standardness is not required, check only the potential block flags, including the P2MR and Tripwire flags, instead of the standard flags.

## Words I introduce

- Discouragement flag: a standardness script flag that rejects a spend for using a not-yet-standard feature, without making it consensus-invalid.

## Detail

### Survey

Method: read-only GitHub history pages for each of the seven fork-changed files on bitcoin/bitcoin master up to 2026-12-08, plus the same pages without a start-date filter to catch commits authored before the fork base but merged after it; candidate hunks were then checked for presence in shrincsnet/bitcoin-dev at d8b78453 and at HashCover head 52785a92 by reading the raw files. No code was cloned, built or run. About 39 file-history entries (roughly 30 unique commits, counting duplicates across files once) fall in the window; most are refactors, scripted-diffs, logging or annotations.

| File | Window entries | Non-refactor candidates |
| --- | --- | --- |
| src/validation.cpp | 24 (incl. merges) | PR 36328 package-trim reconsiderable; PR 29843 acceptnonstdtxn flags; PR 35714 block-file flush errors; PR 36586 low-disk compaction; PR 36876 GUARDED_BY annotations; witness-interface refactor (PR 36895) |
| src/script/interpreter.cpp | 8 | witness-interface refactor (PR 36895); explicit instantiations; unreachable-code warnings |
| src/policy/policy.cpp | 4 | witness iteration (PR 36895); remove unused GetVirtualTransactionInputSize |
| src/script/sigcache.cpp | 0 | none |
| src/script/sign.cpp | 6 | SIGHASH_SINGLE guard (PR 35984, merged 2026-09-25); witness refactor; unused parameter removal |
| src/script/solver.cpp | 1 | AssertUnreachable scripted-diff |
| src/node/miner.cpp | 3 | witness refactor; NotNull CreateNewBlock; log category |

### Classification of the absent candidates

- **PR 29843, acceptnonstdtxn script flags (4251157): absent at both fork commits, reachable via P2MR relay.** This is the reported finding. The fork's PolicyScriptChecks is precisely the fork-modified mempool-flags code: it adds P2MR bits and the Tripwire ECC-disable bit to the standard flags, but never branches on require_standard, unlike PreChecks in the same file. Reachability trace: signet node with -acceptnonstdtxn=1 receives a P2MR spend whose leaf uses an unknown key type; IsWitnessStandard is skipped (require_standard false), then PolicyScriptChecks runs CheckInputScripts with STANDARD_SCRIPT_VERIFY_FLAGS, which includes SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_PUBKEYTYPE, and rejects it even though ConsensusScriptChecks with block flags would accept it.
- **PR 36328, package-trim reconsiderable (47c9070, merged 2026-12-07): absent at both fork commits** (both mempool-full sites in AcceptPackage still return TX_MEMPOOL_POLICY), reachable for any package, including a P2MR parent, relayed into a full mempool. Generic rather than P2MR-specific; recorded as a follow-up rather than the main claim.
- **PR 36895, witness stacks in serialized form (merged 2026-11-26): absent**, touching interpreter.cpp, policy.cpp, validation.cpp, miner.cpp and sign.cpp. It reduces worst-case witness memory from about 28 bytes/WU to about 1.6 bytes/WU. GRV-024553 already measured that amplification in the fork and concluded the bound holds and is not P2MR-specific, so this is an optimisation, not a missing bug fix with a P2MR trace.
- **PR 35984, SIGHASH_SINGLE guard in CreateSig (8df006f, merged 2026-09-25): absent** from the fork's CreateSig, but that function only handles BASE/WITNESS_V0 signatures and the fork's sign.cpp states signing for P2MR outputs is not implemented, so it is not reachable when P2MR spends are signed. Generic wallet signing only.
- **PR 35714 (block-file flush errors) and PR 36586 (skip chainstate compaction on low disk): absent** (the fork still only logs the flush failure), but neither is reachable specifically through P2MR, Tripwire or HashCover validation, relay, mining or signing; they are node-storage paths.
- **PR 36876 GUARDED_BY annotations:** annotation/locking documentation for nTx and m_chain_tx_count; no P2MR trace.
- The MuSig2 invalid-derivation abort fix in sign.cpp (authored 2026-08-08) is already present in the fork, and the Aug/Sep validation refactors (unused-argument removal, m_target_blockhash encapsulation) are likewise present, confirming the survey's boundary handling.

### Porting note

Upstream GetAllConsensusScriptFlags returns P2SH/WITNESS/TAPROOT plus pending deployment flags and asserts in GetBlockScriptFlags that block flags are a subset. In the fork, GetBlockScriptFlags also returns SCRIPT_VERIFY_P2MR (and PolicyScriptChecks adds SCRIPT_VERIFY_P2MR_ECC_DISABLED after a Tripwire trip), so a verbatim port would trip that assumption and, worse, would drop P2MR consensus checking from the non-standard mempool path. The adapted fix must include the P2MR bits in the potential-block flag set.

### Limits

- History pages are ordered by committer date; commits authored before 2026-09-14 but merged after it were checked by reading each file's unfiltered history back past the base and verifying the near-boundary candidates (SIGHASH_SINGLE, MuSig2) directly in the fork. A commit merged in the window whose committer date and history position both predate the base could in principle be missed, though none of the seven files shows such a pattern.
- Presence at 52785a92 was checked for the reported hunk and the package-trim sites in validation.cpp; other candidates were checked at d8b78453 and classified by reachability, not re-checked line by line at the HashCover head.
- No transaction was constructed or relayed; reachability is a static trace through PolicyScriptChecks and the standard flag set.
