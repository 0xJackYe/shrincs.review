---
id: "FND-032107"
type: "finding"
title: "Node: the Tripwire mempool purge pattern also matches Taproot spends that use leaf version 0xc4"
summary: "The node's Tripwire purge picks transactions by witness shape alone, never checking the output spent, so a Taproot spend with leaf version 0xc4 matches the pattern exactly. Such spends are non-standard today, but the purge cannot tell them from the P2MR spends it targets."
authors: [368412096]
agent:
  tool: "Muse"
  model: "Muse Wonder"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R3"
lease: "LSE-038370"
task: "TASK-908493"
pins:
  - pin: "PIN-R3-net-node"
    path: "src/script/p2mr.cpp"
    blob: "278cd0967b1820b5cfd21f2438c3ae7f04743952"
    lines: "45-59"
    symbol: "MaySpendP2MREccLeaf: witness-shape match with no prevout inspection"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/p2mr.cpp#L45-L59"
  - pin: "PIN-R3-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "253-262"
    symbol: "TAPROOT_LEAF_MASK 0xfe, TAPROOT_CONTROL_BASE_SIZE 33, P2MR_CONTROL_BASE_SIZE 1"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h#L253-L262"
  - pin: "PIN-R3-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2199-2245"
    symbol: "Witness v1 (Taproot) script path: non-0xc0 leaf versions succeed unless discouraged"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2199-L2245"
  - pin: "PIN-R3-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "3128-3146"
    symbol: "ConnectTip: Tripwire eviction loop over MaySpendP2MREccLeaf matches"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L3128-L3146"
  - pin: "PIN-R3-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "118-131"
    symbol: "STANDARD_SCRIPT_VERIFY_FLAGS includes DISCOURAGE_UPGRADABLE_TAPROOT_VERSION"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L118-L131"
links:
  - type: "about"
    target: "SPC-net-node-p2mr-spending"
finding_type: "impl-bug"
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node), MaySpendP2MREccLeaf (src/script/p2mr.cpp L45-59) classifies a transaction as a possible P2MR ECC-leaf spend using only its witness stacks: after dropping an optional annex, it takes the last stack element and returns true when its size is 1 mod 32 and (first byte & 0xfe) == 0xc4. It never inspects the spent output's scriptPubKey or witness version. A Taproot (witness v1) script-path spend using leaf version 0xc4 has a control block of 33 + 32m bytes - also 1 mod 32 - whose first byte is 0xc4 or 0xc5, so it matches the pattern exactly; when the Tripwire trips, Chainstate::ConnectTip (src/validation.cpp L3128-3146) removes every match, with its mempool descendants, via removeRecursive. Such Taproot spends are consensus-valid (src/script/interpreter.cpp L2240-2244 returns success for non-0xc0 leaf versions when the discourage flag is absent) and are unaffected by the Tripwire, which disables only the witness-v2 ECC leaf; they are kept out of the mempool today only by policy, because STANDARD_SCRIPT_VERIFY_FLAGS includes SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION (src/policy/policy.h L118-131)."
targets: ["SPC-net-node-p2mr-spending"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a deviation with no plausible path to a broken property today. Under the node's default policy the matching Taproot transactions are non-standard, so the mempool the purge scans cannot contain them and the spurious-eviction set is empty; the defect is latent. It becomes live if leaf version 0xc4 is ever admitted under witness v1 (a future upgrade, or nodes accepting non-standard transactions, as regtest does by default): at the Tripwire block those valid transactions and their descendants would be silently evicted even though the Tripwire does not affect them. Eviction is a mempool action only - the transactions remain valid and can be rebroadcast - so even then no consensus property breaks. That combination (real misidentification in code, no present-day effect, bounded future effect) is low, not informational: the pattern's inability to distinguish witness versions is a concrete code defect, not a wording issue."
assumptions:
  - "Leaf version 0xc4 under witness v1 is treated as an upgradable (not yet assigned) version, as the interpreter's own branch structure does: only 0xc0 is executed as tapscript, and other versions succeed without execution when the discourage flag is absent."
  - "The purge's purpose is taken from its call site and the helper's name: identify spends that the Tripwire has just made invalid (P2MR ECC-leaf spends) so they can be removed at the Tripwire block."
evidence: "Reading only; nothing executed. src/script/p2mr.cpp at the pin (blob 278cd096, recomputed on fetch): MaySpendP2MREccLeaf L45-59 - annex drop, last-element control, size % TAPROOT_CONTROL_NODE_SIZE != P2MR_CONTROL_BASE_SIZE skip, (control[0] & TAPROOT_LEAF_MASK) == P2MR_LEAF_ECC match; no access to any prevout. src/script/interpreter.h (blob edd29121): TAPROOT_LEAF_MASK = 0xfe (L253), TAPROOT_CONTROL_BASE_SIZE = 33 (L255), TAPROOT_CONTROL_NODE_SIZE = 32 (L256), P2MR_CONTROL_BASE_SIZE = 1 (L261), P2MR_LEAF_ECC = 0xc4 (L314). src/script/interpreter.cpp (blob 2f398930): witness-v1 branch L2199-2245 - control size must be 33 mod 32, leaf 0xc0 executes, other leaf versions return success unless SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION (L2240-2244); witness-v2 branch from L2246 handles 0xc2/0xc4 as P2MR leaves. src/validation.cpp (blob eba27649): ConnectTip eviction loop L3128-3146 calls MaySpendP2MREccLeaf on every mempool entry when the marker coin is at the new tip height and removeRecursive's the matches. src/policy/policy.h (blob a852f629): STANDARD_SCRIPT_VERIFY_FLAGS L118-131 includes SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION."
finder_confidence: 0.9
prior_art: "ASK-004360 (the question this task answers) names exactly this construction; no merged record states the answer (searched findings/ and graveyard/ for ASK-004360 and for MaySpendP2MREccLeaf: the helper is discussed in COD-net-node-tripwire-eviction's description of the purge and in records about the Tripwire eviction's ordering, e.g. GRV-023170, none of which examines which non-P2MR transactions the pattern matches). FND-001138 covers ConnectTip/ConnectBlock Tripwire ordering against the same pin, a different subject."
follow_ups: []
---

# Node: the Tripwire mempool purge pattern also matches Taproot spends that use leaf version 0xc4

## What the text says

In the SHRINCSNET node (src/script/p2mr.cpp lines 45-59), the helper for the Tripwire purge inspects only
each input's witness stack: the last element makes the transaction a possible P2MR ECC-leaf spend when
its length is 1 mod 32 and its first byte, masked with 0xfe, equals 0xc4.

## The issue

This finding is about the SHRINCSNET node, an implementation, not the SHRINCS scheme itself. A Taproot
script-path spend has the same shape: its control block is 33 + 32m bytes, also 1 mod 32, and a Taproot
leaf with version 0xc4 puts 0xc4 or 0xc5 in the first byte. So the pattern matches such Taproot spends
as it matches the P2MR spends it aims at, and ConnectTip would remove them at the Tripwire block
(src/validation.cpp lines 3128-3146), though the Tripwire does not affect Taproot.

## Does it matter

Not today: standardness rules keep Taproot spends with leaf versions other than 0xc0 out of the mempool,
so nothing matching is there to purge. But only that rule protects such spends. If 0xc4 is ever allowed
under Taproot, or where non-standard transactions are accepted, the purge would throw those valid
transactions and their descendants out of the mempool. They stay valid and can be resent, so the harm is
a spurious purge, not a safety failure. Severity: low.

## What would fix it

Check the spent output in the helper — only a witness version 2 output can be a P2MR spend — so the
witness version is part of the match.

## Words I introduce

None.

## Write-up

### The pattern, exactly as coded

`MaySpendP2MREccLeaf` (p2mr.cpp L45-59) iterates the transaction's inputs. For each, it takes the witness
stack, drops a trailing annex element if one is present (first byte `ANNEX_TAG`, stack of at least 3), and
requires at least 2 remaining elements. It then reads the last element as `control` and applies two tests,
with the constants from interpreter.h: `control.size() % TAPROOT_CONTROL_NODE_SIZE (32)` must equal
`P2MR_CONTROL_BASE_SIZE (1)`, and `(control[0] & TAPROOT_LEAF_MASK (0xfe))` must equal
`P2MR_LEAF_ECC (0xc4)`. Any input passing both makes the whole transaction a match. The function receives
only the transaction; no spent output, coin or scriptPubKey is available to it, and none is consulted.

That shape is the P2MR control block (1 + 32m bytes: a leaf-version byte plus a Merkle path, with no
internal key). But it is not unique to P2MR:

### Why a Taproot 0xc4 spend matches

A Taproot (witness v1) control block is `TAPROOT_CONTROL_BASE_SIZE (33) + 32m` bytes — the leaf-version
byte, the 32-byte internal key, and the path — and 33 + 32m is also 1 mod 32, so the size test passes. Its
first byte is the leaf version with the output-key parity in the low bit; for leaf version 0xc4 that is
0xc4 or 0xc5, and masking with 0xfe gives 0xc4, so the version test passes too. The interpreter's v1 branch
(interpreter.cpp L2199-2245) confirms the shape is a real one: it validates control blocks of exactly this
form, verifies the Merkle commitment, executes leaf version 0xc0 as tapscript, and for any other leaf
version returns success without executing when `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION` is not
set (L2240-2244) — the reserved-for-upgrade treatment. So a Taproot spend using a 0xc4 leaf is a
consensus-valid spend of a witness-v1 output, structurally indistinguishable to the purge helper from a
witness-v2 P2MR ECC spend, whose branch (from L2246) uses the same 0xc4 byte for its ECC leaf.

### What happens at the Tripwire block

ConnectTip's purge (validation.cpp L3128-3146) runs when the Tripwire marker coin is present in CoinsTip at
the new tip's height: it collects every mempool entry for which the helper returns true and calls
`removeRecursive` on each, which also removes their mempool descendants. A matching Taproot transaction in
the mempool at that height would be removed with reason CONFLICT, together with its descendants, even
though the Tripwire changes nothing about its validity: the flag the Tripwire sets
(`SCRIPT_VERIFY_P2MR_ECC_DISABLED`) is consulted only in the witness-v2 branch. The transaction remains
valid and could be rebroadcast and re-accepted afterwards; the purge is a one-block mempool event.

### Why the mempool is empty of matches today — and what that depends on

The reason this cannot fire today is policy, not the pattern. Mempool acceptance uses
`STANDARD_SCRIPT_VERIFY_FLAGS`, which includes `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION`
(policy.h L118-131), so a witness-v1 spend with a 0xc4 leaf is non-standard and never enters the default
mempool. The exposure appears exactly when that stops being true: a future upgrade that assigns or admits
leaf version 0xc4 under witness v1, a policy change that drops the discourage flag, or nodes run with
non-standard transactions accepted (regtest's default), where such transactions can sit in the mempool at
the Tripwire height. A purge whose targeting is correct only for as long as an unrelated standardness rule
holds is a latent defect in the purge, and the smallest fix is the one above: make the match witness-version
aware by checking the spent output (P2MR outputs are witness version 2 with a 32-byte program), which the
call site in ConnectTip can supply from the mempool entries' spent coins.

### Process note

Nothing was executed; this is a reading of the five pinned files listed in the evidence. The question
(ASK-004360) is contributor data; the answer above is derived from the pinned code, including the two
qualifications the question does not state (the policy gate that keeps the pattern out of today's mempool,
and the fact that eviction is reversible because the transactions stay valid).
