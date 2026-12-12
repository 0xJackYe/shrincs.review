---
id: "FND-000271"
type: "finding"
title: "The mr() descriptor accepts script trees with no PQC leaf, whose outputs the Tripwire later makes unspendable"
summary: "rust-miniscript-dev's mr() refuses a one-leaf tree as anyone-can-spend but accepts trees whose leaves are all of the ECC leaf version 0xc4. Once the Tripwire trips, no later block may spend through 0xc4, so such outputs are frozen. The node's spec says every output is expected to have a PQC leaf."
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
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "54-58"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L54-L58"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "914-928"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L914-L928"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "982-982"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L982-L982"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "162-165"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L162-L165"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "196-204"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L196-L204"
links:
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "about"
    target: "PIN-R1-net-node"
finding_type: "discrepancy"
claim: "Under the condition that a wallet builds an output from an mr() descriptor whose leaves are all p521(...) keys, for example mr({pk_mr(p521(P)),pk_mr(p521(Q))}), rust-miniscript-dev at 5365f5e accepts it and yields a P2MR address. Mr::new rejects only a single-leaf tree and trees deeper than 128 (mr.rs L914-928), and Mr::sanity_check always returns Ok (L982). The node's specification says a script is in one leaf-version world or the other, that disabling the ECC leaf version disables every ECC-only spending path at once, and that every output is expected to have a PQC leaf as well (doc/p2mr-pqc.md L162-165). After the Tripwire trips, every later block is invalid if it spends through the ECC leaf version (L196-198). An output whose tree has no 0xc2 leaf then has no valid spending path, and its coins are frozen. The library guards the analogous anyone-can-spend hazard of a one-leaf tree (L57-58) but not this one."
targets: ["PIN-R1-net-miniscript", "PIN-R1-net-node"]
claimed_severity: "medium"
severity_argument: "Medium row: 'a misuse hazard the spec does not guard against'. The node's spec states the rule only as an expectation (L165), and the descriptor library, the layer that turns user intent into addresses, does not enforce or flag it. The consequence is permanent loss of the output once the Tripwire trips. Before that, the output has no post-quantum spending path, so whoever breaks P-521 can spend it first. Not high: it needs a descriptor with no PQC leaf, which the documented examples do not use, and SHRINCSNET runs on test coins."
assumptions:
  - "Wallets and tools that use rust-miniscript-dev turn mr() descriptors into receive addresses without their own check for a PQC leaf."
  - "The Tripwire can trip on SHRINCSNET (on test networks, also through -testp2mrtripwirekey), as the node's spec describes."
evidence: "Reading only; nothing built or run; no network used. rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c, src/descriptor/mr.rs (blob 0c4f5d64): module docs L54-58 warn that a single-leaf tree is spendable by anyone and say Mr therefore requires two leaves; MrLeaf::multi forbids mixing leaf versions within one leaf only (L527-547); MrTree::from_tree accepts any binary tree of leaves (L812-827); Mr::new checks only height 0 and the maximum depth (L914-928); FromStr and Descriptor parsing go through Mr::new (L1074-1101); Mr::sanity_check returns Ok(()) unconditionally (L982), and Descriptor::sanity_check calls it (src/descriptor/mod.rs L301). Nothing in the file checks that some leaf has the PQC version. The unit tests reject a one-leaf tree and a mixed-version leaf (L1236-1245) but have no case for an ECC-only tree. shrincsnet/bitcoin-dev doc/p2mr-pqc.md at d8b78453 (blob 3b020bd7): L162-165 (a script is in one world or the other; disabling the ECC leaf version disables every ECC-only path; every output is expected to have a PQC leaf), L196-198 (after the tripping block, any spend through the ECC leaf version makes a block invalid), L202-204 (ECC-only spending ends when P-521 breaks, so that a later soft fork disabling the ECC leaf version takes nothing from anyone who followed the PQC-leaf rule)."
finder_confidence: 0.8
prior_art: "Searched findings, coverage notes, graveyard, leads, reviews and graph nodes on main for 'ECC-only', 'no PQC leaf', 'PQC leaf as well', and Tripwire together with unspendable or frozen: the only hit is COV-LSE-000215, which covers the Tripwire output itself being unspendable without its key, a different matter. No record covers mr() accepting trees without a PQC leaf. TASK-000417 (this task) had no earlier lease. The CON-prior-art nodes do not cover descriptors."
task: "TASK-000417"
lease: "LSE-000747"
---

# The mr() descriptor accepts script trees with no PQC leaf, whose outputs the Tripwire later makes unspendable

## Claim

`rust-miniscript-dev` (`5365f5e`, `src/descriptor/mr.rs`) builds P2MR outputs from descriptors such as:

```text
mr({pk_mr(p521(P)),pk_mr(p521(Q))})
```

Every leaf here is of the ECC leaf version `0xc4`. The library accepts the descriptor and derives its address:

- `Mr::new` rejects a tree of one leaf and a tree deeper than 128, nothing else (L914-928);
- `Mr::sanity_check` returns `Ok(())` unconditionally (L982);
- the only leaf-version rule is that keys inside one leaf must not mix versions (L527-547).

## Why it matters

The node's specification (`doc/p2mr-pqc.md`, `d8b7845`) puts each script in one of two worlds. It says that
disabling the ECC leaf version disables every ECC-only spending path at once, and that **every output is expected
to have a PQC leaf as well** (L162-165). The Tripwire then does exactly that: from the block after it trips, any
spend through the ECC leaf version makes the block invalid (L196-198).

For an output whose tree has no `0xc2` leaf:

| When | What can spend it |
|:--|:--|
| Before P-521 is broken | its owners, through a `0xc4` leaf |
| P-521 broken, Tripwire not yet tripped | whoever breaks P-521, first |
| After the Tripwire trips | nobody: no valid spending path is left |

The library already refuses the analogous hazard: a one-leaf tree, which BIP 360 makes anyone-can-spend, is
rejected with an explanation (L57-58, L919-924). An ECC-only tree passes with no warning.

## Failure path

1. A user or integrator writes a P-521-only descriptor, for example to keep witnesses small, or by mistake when
   replacing the PQC key of a two-leaf template.
2. The wallet derives the address through `mr()` and receives coins.
3. The Tripwire trips (on SHRINCSNET, or on a test network with `-testp2mrtripwirekey`).
4. The coins cannot be spent: every leaf is `0xc4`, and every block that spends through `0xc4` is invalid.

## Suggested resolution

- Reject, in `Mr::new` or `Mr::sanity_check`, any tree with no leaf of the PQC version, with a message like the
  single-leaf one. Keep an explicit escape hatch (a separate constructor) for the rare deliberate use, such as the
  Tripwire output itself, which is ECC-only by design.
- Add the case to the unit tests next to the single-leaf rejection (L1242-1245).
- Mention the rule in the module's "What to know" list (L54-70).

## Not claimed

- **No consensus bug.** The node's behaviour is as specified; the Tripwire is meant to end ECC-only spending.
- **No effect on SHRINCS signatures** or on outputs that have a PQC leaf.
- **Not about the Tripwire output itself,** which is ECC-only on purpose and is not built through this API.
