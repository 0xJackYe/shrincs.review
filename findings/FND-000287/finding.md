---
id: "FND-000287"
type: "finding"
title: "SHRINCSNET's spec attributes its anyone-can-spend rule for one-leaf P2MR trees to BIP 360, which dropped it in 0.13.0 before the node was branched"
summary: "At the pin the node's doc says BIP 360 reserves one-leaf P2MR trees, linking the BIP on master. BIP 360 0.13.0 (2026-12-04) runs them. The code follows the doc's own rule, so no node disagrees on validity; the error is the attribution, which misled GRV-000006. Reworded after the pin."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
review_round: 2
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2270-2277"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2270-L2277"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "7-8"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L7-L8"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "57-59"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L57-L59"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "287-287"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L287-L287"
links:
  - type: "about"
    target: "PIN-R1-net-node"
finding_type: "discrepancy"
claim: "At PIN-R1-net-node (shrincsnet/bitcoin-dev d8b78453) the spec misstates BIP 360. doc/p2mr-pqc.md presents P2MR as BIP 360 (L7, linking bip-0360.mediawiki on master at L323), says that a one-leaf tree is valid without running its script and that 'BIP 360 reserves these for later soft forks' (L57-59), and lists 'anyone can spend, as in BIP 360 0.12' (L287). The code does what the doc's own rule says (src/script/interpreter.cpp L2270-2277). But BIP 360 0.13.0, dated 2026-12-04 (bitcoin/bips commit 19fd0174, current text at 59520473), no longer reserves depth-zero trees: its validation rules run the leaf for every m from 0 to 128 (L229-239), and its rationale says 0.13.0 restores normal script execution for them (L169). The node branch (26-12-08-p2mr-shrincs-p521) came after 0.13.0, so the statement was out of date when pinned, and SHRINCSNET's exemption of one-leaf 0xc2 and 0xc4 trees is an undocumented departure from the BIP it cites, not BIP 360's rule. The branch head after the pin (52785a92, commit 87e91182 of 2026-12-11) rewords L59 to 'BIP 360 0.12 reserved these' and runs one-leaf 0xc0 trees 'as in BIP 360 0.13.0', which confirms the reading and fixes the attribution."
targets: ["PIN-R1-net-node"]
claimed_severity: "low"
severity_argument: "Low row: 'a deviation with no plausible path to a broken property; edge-case non-interoperability with no security effect'. Not medium, because no two implementations disagree on validity as a result. An unmodified BIP 360 0.13 node treats 0xc2 and 0xc4 as unknown leaf versions, which succeed at every depth (L239), so it agrees with this node on one-leaf trees of those versions. This node leaves 0xc0 undefined at every depth, a documented choice (doc L68-69), so its disagreement with BIP 360 on 0xc0 is not caused by the depth-zero rule. Another SHRINCSNET implementation that follows the doc's explicit rule (L57-58) matches the code. The misuse hazard is real but mitigated: the doc warns in bold to build trees of two leaves or more, and mr() refuses one-leaf trees (GRV-000006). What remains is a spec that credits BIP 360 with a rule BIP 360 has dropped. That misled at least one review (GRV-000006 closed the question because 'The consensus rule is the one BIP 360 sets'), and it hides a real departure from the current BIP. Not informational, because it changed a review outcome."
assumptions:
  - "The node's own framing applies: its P2MR is meant to be BIP 360, and its doc points to the BIP on master rather than to a pinned 0.12 text."
  - "Third-party wallets or tools that build P2MR outputs follow the current BIP 360 text, which treats depth-zero trees as ordinary scripts."
evidence: "Reading only; nothing built or run; no network used. shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a: src/script/interpreter.cpp (blob 2f398930) L2242-2296 is the witness-version-2 branch; L2270-2277 return success when the control block has no path node, without executing the script (policy flag SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION only makes it non-standard). doc/p2mr-pqc.md (blob 3b020bd7): L7 names P2MR as BIP 360 and links bip-0360.mediawiki on master (L323); L57-59 say anyone can spend a one-leaf tree and that BIP 360 reserves these for later soft forks; L287 lists 'anyone can spend, as in BIP 360 0.12'. bitcoin/bips bip-0360.mediawiki at 59520473c15be207f36155a0c83f0351de260436 (git blob 7f8ab5f1, identical to master when fetched 2026-12-12T21:27Z): header 'Version: 0.13.0'; Specification L229-239 require a control block of 1 + 32m bytes for m from 0 to 128 and then 'Execute the script' with no depth-zero exception; Rationale L169 says 0.12.0 made depth-zero trees anyone-can-spend and 0.13.0 restores normal script execution; Changelog L402 '0.13.0 (2026-12-04) - Execute depth-zero leaf scripts'; L261-269 give a 103-byte signed OP_CHECKSIG witness for a depth-zero tree. After the pin: branch head 52785a92 of 26-12-08-p2mr-shrincs-p521, commit 87e91182 (2026-12-11T16:12-08:00), doc L60-64 now say one-leaf trees of 0xc2 or 0xc4 are anyone-can-spend and 'BIP 360 0.12 reserved these', and L265-276 run one-leaf 0xc0 trees under HashCover as in BIP 360 0.13.0; master (aa38c399) has no P2MR code. The commit history of that file shows 19fd0174 'bip360: restore depth-zero Script execution' on 2026-12-04, before the node branch name's date (26-12-08) and the R1 cut (2026-12-11)."
finder_confidence: 0.9
prior_art: "GRV-000006 (TASK-000468) examined the same rule and filed a null result on the premise that 'the consensus rule is the one BIP 360 sets'. That premise held for 0.12 but not for BIP 360 as published since 2026-12-04, which GRV-000006 did not consider; this finding is that gap. FND-000148 notes that the node's published vectors omit one-leaf trees; FND-000187 relies on depth-zero trees not being executed; COV-LSE-000215 lists the rule as covered by test_depth_zero. Searched findings, graveyard, leads, reviews, graph and baseline on main for '0.13', 'depth-zero' and 'BIP 360', and the shrincsnet/bitcoin-dev issues for 'depth-zero' and '0.13': none records BIP 360 0.13.0. AGENTS.md section 2.1 repeats the node's rule. The CON-prior-art nodes do not cover P2MR."
task: "TASK-000394"
lease: "LSE-000810"
---

# SHRINCSNET's spec attributes its anyone-can-spend rule for one-leaf P2MR trees to BIP 360, which dropped it in 0.13.0 before the node was branched

*Amended before any review (protocol 6.4). The first version claimed a validity split with BIP 360 0.13 nodes and
medium severity. That was wrong; see "Why there is no validity split". The claim is now the spec's misattribution,
at low severity.*

## Claim

At the pin (`shrincsnet/bitcoin-dev` `d8b7845`), the node accepts every spend of a one-leaf P2MR tree without running
the script (`interpreter.cpp` L2270-2277). The doc states that rule, and the code follows it. The doc also says the
rule is BIP 360's:

- P2MR is "BIP 360", linked on master (`doc/p2mr-pqc.md` L7, L323);
- "BIP 360 reserves these for later soft forks" (L57-59);
- "anyone can spend, as in BIP 360 0.12" (L287).

BIP 360 no longer says that. Version **0.13.0, dated 2026-12-04**, restored normal script execution for depth-zero
trees (`bitcoin/bips` commit `19fd0174`, "bip360: restore depth-zero Script execution"). The current text, at
`59520473` (identical to master when I fetched it):

| BIP 360 0.13.0 | Lines |
|:--|:--|
| Control block `1 + 32m` bytes, `m` from 0 to 128; then "Execute the script", with no exception for `m = 0` | Specification, L229-239 |
| 0.12.0 made depth-zero trees anyone-can-spend; 0.13.0 restores normal execution; policy may discourage them | Rationale, L169 |
| "0.13.0 (2026-12-04) - Execute depth-zero leaf scripts" | Changelog, L402 |

The pinned commit is on branch `26-12-08-p2mr-shrincs-p521`, after 0.13.0. So when it was pinned, the doc already
credited BIP 360 with a rule BIP 360 had dropped. SHRINCSNET's exemption of one-leaf `0xc2` and `0xc4` trees is
therefore a departure from the BIP it cites, and the doc does not say so.

## Why there is no validity split

- **Against an unmodified BIP 360 0.13 node:** that node treats `0xc2` and `0xc4` as unknown leaf versions, which
  succeed at every depth (L239), so it agrees with this node on one-leaf trees of those versions. For `0xc0`, this
  node treats the leaf version as undefined at every depth, a documented choice ("unlike in BIP 360", L68-69), so
  the depth-zero rule is not what separates them.
- **Against another SHRINCSNET implementation:** the doc states the rule itself (L57-58), so an implementation that
  follows the doc matches the code.

## Consequences

1. **It misled a review.** GRV-000006 closed TASK-000468 as a null result because "The consensus rule is the one
   BIP 360 sets". That rested on the doc's citation, not on the current BIP.
2. **It hides a departure.** A reader who follows the L7 link reads that one-leaf trees run under their leaf
   version's rules. On SHRINCSNET a one-leaf SHRINCS (`0xc2`) tree is anyone-can-spend. The doc's bold warning to
   build two leaves or more, and `mr()` refusing one-leaf trees, limit the harm.

## After the pin

At the branch head `52785a92`, commit `87e91182` (2026-12-11) rewords the doc: one-leaf trees of `0xc2` or `0xc4` are
anyone-can-spend, and "BIP 360 0.12 reserved these" (L60-64). One-leaf `0xc0` trees run under HashCover, "as in
BIP 360 0.13.0" (L265-276). That confirms this reading and fixes the attribution. The exemption of `0xc2` and `0xc4`
remains, now as a stated choice.

## Suggested resolution

Carry the post-pin wording into the next pin. Also add the `0xc2`/`0xc4` exemption to the "Choices this branch makes"
table as a difference from BIP 360 0.13.0, and pin the BIP text the doc relies on rather than linking master.

## Not claimed

- **No consensus or validity disagreement,** and no effect on outputs with two or more leaves or on signature
  checking.
- **No defect in the code at the pin**, which does what its doc says, or in the `mr()` descriptor.
