---
id: "FND-029328"
type: "finding"
title: "SHRINCSNET node: a stateless SHRINCS spend cannot fit the 1,000-vbyte limit for a TRUC child transaction"
summary: "The SHRINCSNET node keeps Bitcoin Core's 1,000 vB cap on a transaction that spends an unconfirmed TRUC parent. The smallest such spend with a stateless SHRINCS signature is about 1,562 vB, so the recovery path, and stateful signatures from 3,533 bytes up, cannot fee-bump that way."
authors: [2301075]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-906975"
lease: "LSE-034576"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "The low row of policy/severity.yaml: an edge-case non-interoperability with no security effect. No property breaks and no funds are locked: the spend is valid and standard as an ordinary transaction, and other fee-bumping methods remain. What fails is one relay pattern (a TRUC child, as used with pay-to-anchor outputs) for exactly the signatures SHRINCS offers as its recovery path."
claim: "In shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a, a transaction that spends an unconfirmed version-3 (TRUC) parent is rejected from the mempool if its sigop-adjusted virtual size exceeds TRUC_CHILD_MAX_VSIZE = 1,000 (src/policy/truc_policy.h lines 30-34, enforced in src/policy/truc_policy.cpp). The same node raises the leaf version 0xc2 element limit to 6,000 bytes so that a 5,778-byte stateless SHRINCS signature fits. A one-input, one-output child that spends a P2MR output through a single-key 0xc2 leaf has a virtual size of about 1,562 vB with a stateless SHRINCS signature (1,612 and 1,636 vB for the two hybrid key types), and over 1,000 vB for every stateful signature of 3,533 bytes or more. Such a child can never be a TRUC child, contrary to the design intent that stateless signing is always an available replacement for stateful signing (SHRINCS.md, Isn't statefulness unsafe?), and doc/p2mr-pqc.md does not mention the limit."
targets:
  - "SPC-net-node-p2mr-standardness"
  - "COD-net-node-p2mr-policy"
  - "COD-net-node-p2mr-deployment-options"
assumptions:
  - "A wallet wants to fee-bump with a TRUC child (BIP 431), for example by spending a pay-to-anchor output of a TRUC parent together with one of its own P2MR outputs, or by spending a TRUC parent's change."
  - "The wallet signs that P2MR input with a stateless SHRINCS signature (state lost or uncertain), or statefully at a counter deep enough that the signature is 3,533 bytes or more."
  - "Default policy of the pinned node; -acceptnonstdtxn is off. Sizes come from doc/p2mr-pqc.md and src/script/interpreter.h at the same commit."
evidence: "evidence/truc_child_vsize.py computes the virtual size of the smallest such child (one input, one 34-byte-script output, two-leaf tree, one-key leaf) for each SHRINCS signature size; evidence/truc_child_vsize.out is its output. Constants are from src/policy/truc_policy.h lines 30-34 and src/script/interpreter.h lines 276-295. Static analysis plus arithmetic; nothing was run against a node."
finder_confidence: 0.85
prior_art: "Searched findings, graveyard and leads on main for TRUC, TRUC_CHILD_MAX_VSIZE, CPFP, v3 and pay-to-anchor. FND-021204 and FND-021702 are about bdk-dev's TRUC wallet checks, FND-021555 about the TRUC descendant count after reorgs, and FND-022308 about 1p1c orphan handling with bloated 0xc2 parents. None compares the 1,000 vB child cap with SHRINCS signature sizes."
pins:
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.cpp"
    blob: "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
    lines: "320-341"
    symbol: "IsWitnessStandard, P2MR branch (no 0xc2 size policy beyond consensus)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp#L320-L341"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "71-74"
    symbol: "DEFAULT_CLUSTER_LIMIT, DEFAULT_CLUSTER_SIZE_LIMIT_KVB"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L71-L74"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    symbol: "P2MR specification (no mention of version-3 or package limits)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "276-295"
    symbol: "P2MR leaf version 0xc2 rules, MAX_P2MR_PQC_SCRIPT_ELEMENT_SIZE"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h#L276-L295"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "314-321"
    symbol: "Isn't statefulness unsafe?"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L314-L321"
links:
  - type: "about"
    target: "SPC-net-node-p2mr-standardness"
  - type: "about"
    target: "COD-net-node-p2mr-policy"
  - type: "about"
    target: "COD-net-node-p2mr-deployment-options"
  - type: "cites"
    target: "PIN-R1-net-node"
---

## What the text says

The SHRINCSNET node keeps Bitcoin Core's rule that a transaction spending an unconfirmed version-3 (TRUC) parent
may be at most 1,000 vbytes (src/policy/truc_policy.h, lines 30-34). It allows 6,000-byte stack elements in leaf
version 0xc2, so a 5,778-byte stateless SHRINCS signature fits (src/script/interpreter.h, lines 276-295). SHRINCS.md
("Isn't statefulness unsafe?") says a signer unsure of its state must sign statelessly, which is always possible.

## The issue

This is about the SHRINCSNET node, not the SHRINCS scheme. The smallest spend of a P2MR output with a stateless
SHRINCS signature is about 1,562 vbytes, and 1,612 or 1,636 with the hybrid key types. So it can never spend an
unconfirmed version-3 transaction. Stateful signatures of 3,533 bytes or more have the same problem. The node's P2MR
document does not mention this.

## Does it matter

Spending a version-3 parent, for example its pay-to-anchor output, is the intended way to add fees later. A wallet
holding only P2MR coins that has lost its signing state cannot do it. No funds are locked: the spend is valid and
relays as an ordinary transaction once the parent confirms. It is a gap in exactly the situation the stateless path
exists for.

## What would fix it

Allow a larger child, such as 2,000 vbytes, when it spends leaf version 0xc2, or document the limit so wallets keep
a coin with a small signature for fee bumping.

## Words I introduce

- vbyte: the virtual size unit Bitcoin Core uses for fees and size limits; one vbyte is four weight units.

## Technical details

The evidence script `evidence/truc_child_vsize.py` builds the smallest child: version, one input, one output with a
34-byte script, locktime, and a witness of the signature, the leaf script `<key> OP_CHECKSIG` and a 33-byte control
block (two leaves). Its output (`evidence/truc_child_vsize.out`):

| Key type and signature | Signature bytes | Child vsize | Under 1,000 vB? |
|---|---:|---:|---|
| 0x01 SHRINCS, stateful, counter 0 | 549 | 255 | yes |
| 0x01 SHRINCS, stateful, depth 64 | 1,564 | 508 | yes |
| 0x01 SHRINCS, stateful, largest | 4,620 | 1,272 | no |
| 0x01 SHRINCS, stateless | 5,778 | 1,562 | no |
| 0x03 SHRINCS + P-521, stateless | 5,910 | 1,612 | no |
| 0x07 SHRINCS + P-521 + secp256k1, stateless | 5,974 | 1,636 | no |

The first 0x01 signature size that no longer fits is 3,533 bytes. Sigop adjustment is ignored; it can only raise the
virtual size.

Where the limit is enforced (not in the pin's path list, so cited here by permalink: `https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/truc_policy.cpp`, blob `2ecb763e6c30efc029b991766e4fffa3a61fc6a5`; `src/policy/truc_policy.h` blob `fb1d718bfeb85a5d64a01c5266633bd9fd149cf5`): `SingleTRUCChecks` (src/policy/truc_policy.cpp lines 196-228) rejects a version-3
transaction whose virtual size exceeds `TRUC_CHILD_MAX_VSIZE` when it has an unconfirmed version-3 parent, and
`PackageTRUCChecks` (lines 85-96) applies the same limit inside a package. A non-version-3 transaction cannot spend an
unconfirmed version-3 output at all under BIP 431, so there is no other way to make this spend while the parent is
unconfirmed.

The other relay features the question lists are present in this node's base and do not conflict with SHRINCS sizes:
the cluster limits (64 transactions, 101 kvB, src/policy/policy.h lines 71-74) hold about 69 stateless signatures,
the package weight limit is 404,000, and pay-to-anchor spends carry no signature. The version-3 parent limit of
10,000 vB allows about six stateless inputs.

Not done: no regtest run. A functional test would build a version-3 parent with a pay-to-anchor output and a child
that also spends a P2MR output signed statelessly, and check that `testmempoolaccept` on the package reports
`TRUC-violation` for the child's size.
