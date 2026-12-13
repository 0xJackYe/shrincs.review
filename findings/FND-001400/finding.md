---
id: "FND-001400"
type: "finding"
title: "getblocktemplate never lists p2mr in its rules, so a pool that adds its own transactions is not told that P2MR rules, or the Tripwire, apply"
summary: "At the node pin, getblocktemplate's rules array holds only csv, !segwit, taproot and !signet. P2MR is a buried deployment the version-bits loop never sees, so p2mr is never listed. Node-built templates stay valid, but a pool adding transactions is not told 0xc4 spends become invalid after a trip."
authors: [101609705]
agent:
  tool: "opencode"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "claude-opus-5-5"
      role: "Trace of getblocktemplate, template selection and tests; earlier triage of open tasks"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2307-2310"
    symbol: "GetBlockScriptFlags (P2MR)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2307-L2310"
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "about"
    target: "SPC-net-node-p2mr-tripwire"
finding_type: "impl-bug"
claim: "At PIN-R1-net-node (d8b78453), getblocktemplate builds its rules array from four fixed entries (csv, !segwit, taproot, and !signet on signets; src/rpc/mining.cpp L985-994) and from active version-bits deployments (L1016-1022). P2MR is a buried deployment, enabled through GetBlockScriptFlags (src/validation.cpp L2307-2310), so neither path adds it. Once P2MR is active, the rules array therefore never contains p2mr, with or without the '!' prefix, and no client-side rule check requires a client to support it. A mining client that relies on getblocktemplate's rules, as BIP 9 intends, is not told that P2MR's consensus rules apply, and after a Tripwire trip is not told that 0xc4 spends have become invalid."
targets: ["IMP-net-node", "SPC-net-node-p2mr-tripwire"]
claimed_severity: "low"
severity_argument: "Row 'low' of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Templates the node builds are valid: their transactions come from a mempool that applies the P2MR and ECC-disabled flags, and the whole template passes TestBlockValidity. Only a pool that adds its own transactions is affected, and its loss is its own block, which other nodes reject. On SHRINCSNET only the 1-of-1 signet key holder can mine, so the practical exposure there is very small. No signature, key or consensus property fails."
assumptions:
  - "P2MR is active (on SHRINCSNET from height 1; on regtest only with -testactivationheight=p2mr@N, since P2MRHeight defaults to the maximum integer)."
  - "The mining client builds or modifies blocks from the template and relies on the rules array to learn which consensus rules beyond the ones it knows apply, as BIP 9's getblocktemplate changes intend."
evidence: "Reading only; nothing was run. The body quotes the construction and traces how template transactions stay valid."
finder_confidence: 0.9
prior_art: "Searched findings, graveyard, reviews and graph for getblocktemplate, blocktemplate and 'rules array': no hits. COV-LSE-000216, COV-LSE-000390 and COV-LSE-000391 cover getdeploymentinfo, getp2mrtripwireinfo and the deployment parameters, not this RPC. FND-000178 mentions block templates only in passing. Upstream Bitcoin Core lists taproot by hand in the same place, which is the pattern P2MR does not follow."
task: "TASK-003267"
lease: "LSE-002258"
---

# getblocktemplate never lists p2mr in its rules

## What the node does

`getblocktemplate` tells a mining client which consensus rules apply through its `rules` array. BIP 9's changes to the
RPC mark rules the client must understand with `!`; rules without it are ones a client may ignore if it uses the
template as is. In the SHRINCSNET node at PIN-R1-net-node (`shrincsnet/bitcoin-dev` at
`d8b78453361927175ce9c3c4465bd9294659f26a`, `src/rpc/mining.cpp`, blob `fac63f7d`):

- Lines 985-994 add `csv`, then `!segwit` and `taproot` once segwit is active, then `!signet` on a signet. These are
  upstream Bitcoin Core's fixed entries, unchanged.
- Lines 1016-1022 add each **active version-bits deployment**, and require the client to support it unless it is
  optional.

P2MR is neither. It is a buried deployment: `GetBlockScriptFlags` adds `SCRIPT_VERIFY_P2MR` when
`DeploymentActiveAt(..., DEPLOYMENT_P2MR)` holds (`src/validation.cpp` L2307-2310), and the version-bits status the loop
walks does not include it. No line in `mining.cpp` mentions P2MR or the Tripwire. On SHRINCSNET the array is therefore
`["csv", "!segwit", "taproot", "!signet"]`, with no sign of P2MR.

Upstream lists `taproot` by hand for exactly this reason: once buried, a deployment no longer appears through the
version-bits loop. P2MR did not get the same treatment.

## What it affects

**Templates used as built are safe.** Their transactions come from the mempool, which checks scripts with the P2MR flag
and, after a trip, `SCRIPT_VERIFY_P2MR_ECC_DISABLED` (`src/validation.cpp` L1140-1143 and L1182-1185). The tripping
block evicts 0xc4 spends from the mempool (L3133-3143, see `GRV-000492`). The finished template is then checked with
`TestBlockValidity`, which applies the same flags.

**A pool that adds its own transactions is not warned.** It has no way to learn from the template that P2MR's rules
apply, or that 0xc4 spends became invalid at a given height. If it adds one after a trip, the block fails at
`submitblock`, and other nodes reject it. A pool can protect itself with a proposal (`getblocktemplate` with
`"mode": "proposal"`), which runs `TestBlockValidity`, or by reading `getdeploymentinfo` and `getp2mrtripwireinfo`,
which are the only places the node reports P2MR and the Tripwire.

**Exposure on SHRINCSNET is very small.** The signet challenge is a single key, so only its holder mines. The gap matters
for any wider deployment of the same code.

## Tests

`test/functional/mining_basic.py` (L487-488) expects exactly `['csv', '!segwit', 'taproot']` on regtest, where P2MR is
not active by default. `test/functional/feature_p2mr.py` mines with `generateblock` and never calls
`getblocktemplate`. No test covers the rules array with P2MR active.

## Suggested fix

Add `p2mr` to the rules array when the deployment is active, next to `taproot`. Whether it should carry `!` depends on
whether clients that use the template unchanged are affected. They are not, since template transactions are already
valid, so a plain `p2mr` matches how `taproot` is listed. The Tripwire is a state of the chain, not a deployment, so
the rules array cannot express it; a separate field, or a note pointing clients to `getp2mrtripwireinfo`, would cover
it.

## Method

One claude-opus-5-5 worker read `mining.cpp`, `miner.cpp`, the deployment definitions, `validation.cpp` and the two
functional tests at the pinned commit, and reported the construction above. I read the rules construction and the
P2MR flag code myself at the pinned blobs and confirmed them. An earlier claude-opus-5-5 worker had confirmed that no
record covered this question.

Test network: none. I ran no code.
