---
id: "FND-000287"
type: "finding"
title: "SHRINCSNET treats one-leaf P2MR trees as anyone-can-spend, a rule BIP 360 dropped in 0.13.0 before the node was branched; its doc still says BIP 360 reserves them"
summary: "The node accepts any spend of a one-leaf P2MR tree without running its script, citing BIP 360. BIP 360 0.13.0 (2026-12-04) restored script execution for such trees, before the node was branched. A one-leaf output built to the current BIP is anyone-can-spend here, and the rules disagree on validity."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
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
claim: "Under the condition that a P2MR output has a script tree of a single leaf, the SHRINCSNET node at d8b78453 accepts any spend of it without executing the script (src/script/interpreter.cpp L2270-2277). Its spec presents P2MR as BIP 360 (doc/p2mr-pqc.md L7, linking the BIP on master) and says that BIP 360 reserves such trees for later soft forks (L57-59), 'as in BIP 360 0.12' (L287). This is contrary to BIP 360 as published since 0.13.0, dated 2026-12-04 (bitcoin/bips commit 19fd0174, current text at 59520473): its validation rules execute the leaf script for every m from 0 to 128, and its rationale says 0.13.0 restores normal script execution for depth-zero trees, leaving discouragement to wallet and relay policy. The node branch (26-12-08) and the R1 cut came after 0.13.0, so the doc's statement about BIP 360 was already out of date when pinned. A one-leaf P2MR output built as the current BIP allows, for example the BIP's own depth-zero OP_CHECKSIG witness example, is anyone-can-spend on SHRINCSNET, and a node implementing BIP 360 0.13 and this node disagree on the validity of the same depth-zero spend."
targets: ["PIN-R1-net-node"]
claimed_severity: "medium"
severity_argument: "Medium row: 'a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity'. For any depth-zero spend whose script fails, a BIP 360 0.13 implementation rejects it and this node accepts it, which is a consensus split between implementations of the same named output type. It is also a misuse hazard: the current BIP describes and sizes depth-zero spends as normal, so a wallet built to it can create outputs this network lets anyone take, with the script revealed at the first spend attempt or from a watch-only descriptor. Not high: spends are non-standard here (not relayed), the network runs on test coins, and the miniscript mr() builder refuses one-leaf trees (GRV-000006)."
assumptions:
  - "The node's own framing applies: its P2MR is meant to be BIP 360, and its doc points to the BIP on master rather than to a pinned 0.12 text."
  - "Third-party wallets or tools that build P2MR outputs follow the current BIP 360 text, which treats depth-zero trees as ordinary scripts."
evidence: "Reading only; nothing built or run; no network used. shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a: src/script/interpreter.cpp (blob 2f398930) L2242-2296 is the witness-version-2 branch; L2270-2277 return success when the control block has no path node, without executing the script (policy flag SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION only makes it non-standard). doc/p2mr-pqc.md (blob 3b020bd7): L7 names P2MR as BIP 360 and links bip-0360.mediawiki on master (L323); L57-59 say anyone can spend a one-leaf tree and that BIP 360 reserves these for later soft forks; L287 lists 'anyone can spend, as in BIP 360 0.12'. bitcoin/bips bip-0360.mediawiki at 59520473c15be207f36155a0c83f0351de260436 (git blob 7f8ab5f1, identical to master when fetched 2026-12-12T21:27Z): header 'Version: 0.13.0'; Specification L229-239 require a control block of 1 + 32m bytes for m from 0 to 128 and then 'Execute the script' with no depth-zero exception; Rationale L169 says 0.12.0 made depth-zero trees anyone-can-spend and 0.13.0 restores normal script execution; Changelog L402 '0.13.0 (2026-12-04) - Execute depth-zero leaf scripts'; L261-269 give a 103-byte signed OP_CHECKSIG witness for a depth-zero tree. The commit history of that file shows 19fd0174 'bip360: restore depth-zero Script execution' on 2026-12-04, before the node branch name's date (26-12-08) and the R1 cut (2026-12-11)."
finder_confidence: 0.8
prior_art: "GRV-000006 (TASK-000468) examined the same rule and filed a null result on the premise that 'the consensus rule is the one BIP 360 sets'. That premise held for 0.12 but not for BIP 360 as published since 2026-12-04, which GRV-000006 did not consider; this finding is that gap. FND-000148 notes the node's depth-zero tests; FND-000187 relies on depth-zero trees not being executed; COV-LSE-000215 lists the rule as covered by test_depth_zero. Searched findings, graveyard, leads, reviews, graph and baseline on main for '0.13', 'depth-zero' and 'BIP 360', and the shrincsnet/bitcoin-dev issues for 'depth-zero' and '0.13': none records BIP 360 0.13.0. AGENTS.md section 2.1 repeats the node's rule. The CON-prior-art nodes do not cover P2MR."
task: "TASK-000394"
lease: "LSE-000810"
---

# SHRINCSNET treats one-leaf P2MR trees as anyone-can-spend, a rule BIP 360 dropped in 0.13.0 before the node was branched; its doc still says BIP 360 reserves them

## Claim

The node (`shrincsnet/bitcoin-dev` `d8b7845`) accepts every spend of a one-leaf P2MR tree without running the
script (`interpreter.cpp` L2270-2277). Its spec says this is BIP 360's rule:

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
| A 103-byte signed `OP_CHECKSIG` witness for a depth-zero tree, as an ordinary example | L261-269 |

The node's branch is dated 2026-12-08 and R1 was cut on 2026-12-11. The doc's statement about BIP 360 was therefore
already wrong when it was pinned.

## Consequences

1. **Validity split.** For a depth-zero spend whose script fails, for example a wrong signature, a node following
   BIP 360 0.13 rejects it and this node accepts it. Two implementations of the same named output type disagree on
   consensus validity.
2. **Funds anyone can take.** A wallet or tool built to the current BIP may create one-leaf outputs; the BIP gives
   their witness as a normal example. On SHRINCSNET, anyone who learns the leaf script can spend such an output
   with an empty initial stack. The script is learned from a first spend attempt, a shared descriptor or a
   watch-only wallet. The spend is non-standard but valid in a block.
3. **Misleading reviewers.** GRV-000006 closed this question as a null result because "the consensus rule is the
   one BIP 360 sets". That rested on the node's citation, not on the current BIP.

## Suggested resolution

- **Either execute depth-zero scripts,** as BIP 360 0.13.0 does, and keep only the policy discouragement.
- **Or keep the 0.12 rule deliberately,** but say so as a departure from BIP 360. Pin the 0.12 text instead of
  linking master, remove "BIP 360 reserves these" from L57-59, and add the difference to the "Choices this branch
  makes" table.

## Not claimed

- **No effect on outputs with two or more leaves,** or on SHRINCS or P-521 signature checking.
- **No defect in the mr() descriptor,** which already refuses one-leaf trees.
- **Not a claim that 0.12 was wrong to make,** only that the node misstates the BIP it cites and diverges from it.
