---
id: "FND-023962"
type: "finding"
title: "Nothing in the node notices a signet that ran the earlier rules, and a new genesis cannot be configured"
summary: "doc/p2mr-pqc.md L19-23 requires a signet that ran the earlier rules to start again from a new genesis or a new signetchallenge. Nothing in the startup path checks or warns, the signet genesis is fixed in code, and a changed challenge in the same data directory fails as a corrupted block database."
authors: [1171516]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-902232"
lease: "LSE-027944"
finding_type: "docs"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (\"A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect\"): the document states an operational requirement that no code enforces or detects, the remaining failure is an upgraded-in-place node and a freshly synced node disagreeing about pre-upgrade blocks of a test network, and no signature, key or consensus rule of P2MR itself is broken."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, when bitcoind is started on a signet whose signetchallenge and genesis block are those of a network that ran before the secp256k1 hybrid key types existed, it neither refuses to start nor warns: ReadSigNetArgs (src/chainparams.cpp L107-135) and SigNetParams (src/kernel/chainparams.cpp L471-588) read no record of the earlier rules and compare the challenge with nothing, src/init.cpp mentions p2mr, the Tripwire and signetchallenge nowhere, and CVerifyDB::VerifyDB (src/validation.cpp L4687-4810) re-runs script rules over no block at the default -checklevel=3 (src/validation.h L77-78), contrary to doc/p2mr-pqc.md L19-23, which requires such a signet to be started again from a new genesis or a new signetchallenge; the signet genesis block is moreover fixed at src/kernel/chainparams.cpp L546-549 for every challenge, so only the second of the document's two remedies can be configured at all."
targets:
  - "SPC-net-node-p2mr-overview"
  - "SPC-net-node-p2mr-signet"
assumptions:
  - "An operator who ran a signet under the rules before the secp256k1 hybrid key types upgrades the nodes of that signet to this commit in place, keeping the same signetchallenge, data directory and chain, and sets testactivationheight=p2mr@1 as doc/p2mr-pqc.md L226-234 describes."
  - "Static reading of shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a; no node was built, run or connected to any network (protocol F3)."
evidence: "Static reading of the whole signet startup path at PIN-R1-net-node, each file fetched by blob hash and verified with git hash-object: src/chainparams.cpp (bd45bd37, L26-95 and L107-135), src/kernel/chainparams.cpp (485b5130, L78-111 and L471-588), src/chainparamsbase.cpp (7d8e9526, L19-27 and L51-52), src/init.cpp (f3b9ea17, grep for p2mr, tripwire and signetchallenge: no hit outside L1187-1188), src/validation.cpp (eba27649, L2306-2310, L3999-4000, L4687-4810), src/validation.h (9ea4b0da, L77-78), src/node/chainstate.cpp (c27447b7, L264-273), src/signet.cpp (5d60e998, L125-152, unchanged from upstream and unaware of P2MR), doc/p2mr-pqc.md (3b020bd7, L19-23 and L222-256)."
finder_confidence: 0.9
prior_art: "Searched every merged finding and graveyard record for signet, signetchallenge, new genesis, reindex, retroactive and VerifyDB. The signet records on this pin are about other defects: FND-004367 and FND-004245 (-signetblocktime divisors), FND-004789 (suffix parsing), FND-021007 (-nosignetchallenge), FND-003665 (an unpatched node at block 4032), FND-005950 (contrib/signet/miner spacing), FND-001138 (Tripwire logging, which does cite VerifyDB). None of them asks whether anything detects a signet that ran the earlier rules, and none mentions the signet reset of doc/p2mr-pqc.md L19-23."
pins:
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "19-23"
    symbol: "Signet reset: a signet that ran the earlier rules must be started again from a new genesis or a new signetchallenge"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L19-L23"
  - pin: "PIN-R1-net-node"
    path: "src/chainparams.cpp"
    blob: "bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7"
    lines: "107-135"
    symbol: "ReadSigNetArgs (parses the challenge and the deployment options, compares them with nothing)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparams.cpp#L107-L135"
  - pin: "PIN-R1-net-node"
    path: "src/kernel/chainparams.cpp"
    blob: "485b51301810b5da4cb362e265fe582821df3d91"
    lines: "471-588"
    symbol: "SigNetParams::SigNetParams (challenge to network magic at L537-541; fixed genesis block asserted at L546-549)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.cpp#L471-L588"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "4687-4810"
    symbol: "CVerifyDB::VerifyDB (level 1 re-runs CheckBlock, level 4 re-runs ConnectBlock)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L4687-L4810"
  - pin: "PIN-R1-net-node"
    path: "src/validation.h"
    blob: "9ea4b0da4d371ae797e88b19bd3b7d0bb3bca246"
    lines: "77-78"
    symbol: "DEFAULT_CHECKBLOCKS = 6, DEFAULT_CHECKLEVEL = 3"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.h#L77-L78"
links:
  - type: "about"
    target: "SPC-net-node-p2mr-overview"
  - type: "about"
    target: "SPC-net-node-p2mr-signet"
  - type: "cites"
    target: "PIN-R1-net-node"
---

## What the text says

`doc/p2mr-pqc.md` lines 19-23 of `shrincsnet/bitcoin-dev` says the secp256k1 hybrid key types change the rules of P2MR from its activation height, with no new deployment, and that a signet that ran the earlier rules "must be started again from a new genesis (or a new `signetchallenge`), with all nodes on this version".

## The issue

This is about the SHRINCSNET node, not the SHRINCS scheme. Nothing in the code checks that requirement. The signet startup path reads the challenge, the block time and the activation heights and compares them with nothing (`src/chainparams.cpp` lines 107-135, `src/kernel/chainparams.cpp` lines 471-588), and `src/init.cpp` does not mention P2MR, the Tripwire or the challenge, so a node upgraded in place on the old signet starts with no warning. The first remedy cannot be configured either: the signet genesis block is fixed and asserted at `src/kernel/chainparams.cpp` lines 546-549, so every signet has the same genesis.

## Does it matter

A little; I claim low severity. No rule of P2MR is weakened. What is left is a silent start: blocks the old chain accepted stay accepted, while a node that syncs the chain from scratch checks them under the new rules from height 1, so the two can disagree about the same history. An operator who changes the challenge but keeps the data directory is stopped with "Corrupted block database detected", which names neither the challenge nor the old network.

## What would fix it

Say in lines 19-23 that nothing detects the earlier network, and that the reset means a new `signetchallenge` and a new data directory.

## Words I introduce

None.

## How I checked

Each file was fetched by its blob hash from `PIN-R1-net-node` and verified with `git hash-object`; the hashes are the ones the pin records. Nothing was built or run.

### The startup path, in full

1. `SelectParams` → `CreateChainParams` (`src/chainparams.cpp` L152-182) → `ReadSigNetArgs` (L107-135) → `SigNetParams` (`src/kernel/chainparams.cpp` L471-588).
2. `ReadSigNetArgs` accepts `-signetseednode`, parses `-signetchallenge` as hex into `options.challenge` (L112-122), and validates `-signetblocktime` (L123-133). It then calls `HandleDeploymentArgs` (L26-95), which parses `-testactivationheight=name@height` into `options.activation_heights` (L28-46) and `-testp2mrtripwirekey` into `options.p2mr_tripwire_key` (L48-54). Every error here is a parse error. No value is compared with a previous run, a stored challenge or a chain on disk; nothing is logged except for `-vbparams` (L86-87).
3. `SigNetParams` assigns the challenge to `consensus.signet_challenge` (L513) and derives the four network-magic bytes from its double SHA-256 (L537-541), so an operator who changes the challenge does get a different peer-to-peer network. With a custom challenge the only output is `LogInfo("Signet with challenge %s", ...)` at L504.
4. `ApplyDeploymentOptions` (L78-111) builds the Tripwire script and sets `consensus.P2MRHeight` from the parsed height (L100-102). The chain is not loaded at this point, so no comparison with the tip is possible here.
5. `src/chainparamsbase.cpp` L51-52 gives every signet, custom or not, the data directory `signet`. Changing only the challenge therefore keeps the old chain's `blocks/` and `chainstate/` unless the operator also changes `-datadir`.
6. `src/init.cpp` contains no occurrence of `p2mr`, `tripwire` or `signetchallenge`. Its only related line refuses `-testactivationheight` on mainnet (L1187-1188). `-testp2mrtripwirekey` and `-testactivationheight` are registered in `src/chainparamsbase.cpp` L19-20 as debug-only options.

### What is re-checked at startup, and what is not

`CVerifyDB::VerifyDB` (`src/validation.cpp` L4687-4810) walks back from the tip over `-checkblocks` blocks:

- level 1 re-runs `CheckBlock` (L4742), which for a signet re-checks the block signature against the configured challenge (`src/validation.cpp` L3999-4000, `CheckSignetBlockSolution` in `src/signet.cpp` L125-152);
- level 2 reads the undo data; level 3 disconnects the blocks in memory (L4760-4777), which does not run scripts;
- level 4 reconnects them with `ConnectBlock` (L4807), which is the only path that applies today's script flags, `SCRIPT_VERIFY_P2MR` among them (`GetBlockScriptFlags`, L2306-2310).

The defaults are `DEFAULT_CHECKBLOCKS = 6` and `DEFAULT_CHECKLEVEL = 3` (`src/validation.h` L77-78), so by default no block's scripts are re-checked and only the last six blocks are read at all. Any failure returns `CORRUPTED_BLOCK_DB`, which `src/node/chainstate.cpp` L267-268 turns into the message "Corrupted block database detected".

### Separating verified from inferred

Verified by reading the pinned files: the content of every line range cited above, the absence of any mention of P2MR, the Tripwire or the challenge in `src/init.cpp`, the fixed signet genesis and its assertions, the `signet` data directory, the `VerifyDB` levels and their defaults, and the wording of the failure message.

Inferred from that code, not executed: that an operator who keeps the old challenge sees no message at all (the only remaining output would be the ordinary start-up log, since `LogInfo` at L504 prints the challenge the operator supplied); that an operator who changes the challenge in the old data directory hits the `CheckBlock` failure at `VerifyDB` level 1 over the last six blocks and so sees "Corrupted block database detected"; and that an upgraded-in-place node and a node that reindexes or syncs the same chain can disagree, which needs the old chain to contain a block whose transactions the new rules reject — for example a spend of a witness version 2 output under the key type `0x07` that was an unknown, anyone-can-spend type before. Whether the chain SHRINCSNET actually ran contains such a block is outside what the pinned source can show.

### Not done

The node was neither built nor run, and no network was contacted, so none of this was reproduced on a live or local signet. A reproduction would build the commit, mine a few blocks on a signet without `testactivationheight=p2mr@1`, restart with it, and record the log.

## Attribution (Template C, docs/02 §3.3)

> `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023): excerpts copied with this attribution.
