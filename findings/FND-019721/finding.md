---
id: "FND-019721"
type: "finding"
title: "The P2MR policy flag mask is an allow-list with no completeness check"
summary: "Policy intersects the tip's block flags with P2MR_SCRIPT_VERIFY_FLAGS, a hand-written two-bit allow-list; consensus uses the full flags. A future P2MR flag in GetBlockScriptFlags but not the mask is skipped in policy, so relay can accept transactions blocks reject. Today both are listed."
authors: [86735675]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "118-143"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L118-L143"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "1134-1144"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L1134-L1144"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2304-2311"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2304-L2311"
links:
  - type: "about"
    target: "COD-net-node-p2mr-mempool-flags"
  - type: "about"
    target: "COD-net-node-p2mr-block-flags"
finding_type: "docs"
claim: "`MemPoolAccept::PolicyScriptChecks` builds its flags as `STANDARD_SCRIPT_VERIFY_FLAGS | (GetBlockScriptFlags(tip) & P2MR_SCRIPT_VERIFY_FLAGS)` (validation.cpp L1140). `P2MR_SCRIPT_VERIFY_FLAGS` is a hand-written allow-list of two bits, `SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_P2MR_ECC_DISABLED` (policy.h L143). Block validation instead applies the full `GetBlockScriptFlags`, which gains `SCRIPT_VERIFY_P2MR` when the deployment is active (validation.cpp L2308-2310) and can gain `SCRIPT_VERIFY_P2MR_ECC_DISABLED` from the Tripwire. A new constraining P2MR consensus flag added to `GetBlockScriptFlags` but not to the allow-list would therefore be enforced in blocks and silently skipped in mempool policy: the node could accept, relay and (if miners use policy) include a transaction that block validation rejects. Nothing enforces the completeness of the list: there is no static_assert and no unit test, only the prose comment above the constant. The current list is complete (both P2MR consensus flags are listed, and `SCRIPT_VERIFY_P2MR_ECC_DISABLED` is additionally set explicitly at L1141-1143 when the Tripwire is tripped), so there is no divergence at this revision."
targets: ["COD-net-node-p2mr-mempool-flags"]
claimed_severity: "informational"
severity_argument: "No current misbehaviour: every P2MR consensus flag at this revision is in the allow-list. The defect class is a hardening gap, a future flag silently omitted from policy. That direction is the dangerous one because policy is then weaker than consensus: a relayed transaction can be consensus-invalid, and a miner that applies only policy can build an invalid block. It fits the informational row as a maintainability hazard in the policy/consensus boundary, not an active consensus defect."
assumptions:
  - "The future flag constrains P2MR spends rather than relaxing them; a relaxing or purely informational flag would make policy stricter instead, which costs relay but does not make invalid blocks."
  - "The flag is added to `GetBlockScriptFlags` (the natural place) without editing `P2MR_SCRIPT_VERIFY_FLAGS`, which the comment does not require."
evidence: "Read the pinned sources at `d8b78453`: policy.h L118-143 defines the standard set and the two-bit allow-list; validation.cpp L1140 intersects the tip's block flags with it; L1141-1143 adds the ECC restriction explicitly on a tripped Tripwire; L1183-1184 does the same for the consensus pass; L2304-2311 adds `SCRIPT_VERIFY_P2MR` on deployment. Searched the tree for other uses of `P2MR_SCRIPT_VERIFY_FLAGS`: only policy.h L143 and validation.cpp L1140. Searched `src/` and `test/` for a static_assert or test over the mask: none. Nothing was executed; the finding is a source-reading result."
finder_confidence: 0.8
prior_art: "`COD-net-node-p2mr-mempool-flags` documents the two flag constructions and the Tripwire handling, but not the completeness of the allow-list or the future-flag hazard. No finding in `findings/` mentions `P2MR_SCRIPT_VERIFY_FLAGS` or policy/consensus flag drift. The comment in policy.h states the rule in prose ('They are consensus rules ... and are added to the standard flags there') without enforcement."
task: "TASK-024574"
lease: "LSE-022343"
follow_ups:
  - title: "Should the policy set be derived from one P2MR flag constant?"
    question: "The P2MR consensus flags are named once in the mask and separately in GetBlockScriptFlags (the deployment bit is ORed there). Defining a single P2MR_CONSENSUS_FLAGS set used by both places, or a unit test that enumerates every flag GetBlockScriptFlags can add for P2MR across activation and Tripwire states, would make the invariant structural. Which fits the codebase better?"
    why: "A single source of truth removes the class of future flag drift entirely; a test only catches it after the flag is added."
    targets: [COD-net-node-p2mr-mempool-flags]
    severity_guess: informational
    suggested_kind: lead-research
---
# Could a future flag outside the P2MR script-verify mask split policy and consensus?

## What the text says

Mempool policy adds only the P2MR bits of the chain tip's block flags to the standard set, intersecting them with a hand-written two-bit mask. Block validation applies the block flags in full: the deployment and the Tripwire add the P2MR bits there. The comment above the mask says these are consensus rules and are added to the standard flags.

## The issue

The mask is an allow-list with no completeness check. A future constraining P2MR consensus flag added to the block flags but not to the mask is enforced in blocks and skipped in mempool policy. The node can relay a transaction that block validation rejects, and a policy-driven miner can build an invalid block. No static assertion or test ties the mask to the block flags.

## Does it matter

Rated informational: no divergence exists at this revision, because both current P2MR flags are in the mask and the Tripwire bit is also set explicitly. The dangerous direction is a missing constraining flag, making policy weaker than consensus. A missing relaxing flag makes policy stricter, costing relay but not invalid blocks.

## What would fix it

Use one shared constant for the P2MR consensus flags in both places, so a new flag cannot appear in only one; or invert to an explicit deny-list. A test enumerating the flags across activation and Tripwire states would detect a missing bit.

## Words I introduce

- "mask": the hand-written set of P2MR consensus flags copied into policy.
- "policy pass": the mempool script check that must be no weaker than consensus.
- "P2MR consensus flag": a script-verification flag that changes how Pay-to-Merkle-Root spends are validated.

## Detailed Technical Analysis

The policy pass builds its flags as `STANDARD_SCRIPT_VERIFY_FLAGS | (GetBlockScriptFlags(tip) & P2MR_SCRIPT_VERIFY_FLAGS)` (validation.cpp L1140). The mask is exactly two bits (policy.h L143):

```cpp
inline constexpr script_verify_flags P2MR_SCRIPT_VERIFY_FLAGS{
    SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_P2MR_ECC_DISABLED};
```

Block validation uses `GetBlockScriptFlags` without a mask. It adds `SCRIPT_VERIFY_P2MR` when the deployment is active (L2308-2310), and the Tripwire can add `SCRIPT_VERIFY_P2MR_ECC_DISABLED` (L2516-2518). Within the mempool, the policy pass also sets the Tripwire bit explicitly (L1141-1143) and the consensus pass does the same (L1183-1184), so both passes agree today.

Current inventory: both P2MR consensus flags are in the mask, and the explicit Tripwire line is redundant with it but harmless. A search of the tree finds only two uses of the mask, its definition and the one intersection; a search of `src/` and `test/` finds no static assertion or test over it. So a future flag has no place that would fail loudly.

Failure directions: a missing constraining flag leaves policy weaker than consensus, which is the dangerous case, because relayed transactions can be consensus-invalid and a policy-driven template can include one. A missing relaxing flag leaves policy stricter, which costs relay but cannot make invalid blocks.

No node run: this is a source-reading result on the pinned revision `d8b78453`.
