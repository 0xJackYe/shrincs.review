---
id: "FND-035161"
type: "finding"
title: "No node test mines a spend through the ECC leaf version after the Tripwire spend in the block that trips it"
summary: "In shrincsnet/bitcoin-dev (d8b78453) the tripping block may hold 0xc4 spends anywhere. The only block-level test puts the 0xc4 spend before the Tripwire spend. Disabling 0xc4 for transactions after the Tripwire spend in that block, a consensus change, leaves every node test green."
authors: [657954]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "TASK-905258"
lease: "LSE-043124"
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "196-199"
    symbol: "The Tripwire: later blocks may not spend through the ECC leaf version; the tripping block may"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L196-L199"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2511-2518"
    symbol: "Chainstate::ConnectBlock: ECC-disabled flag fixed from the UTXO set before the block"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2511-L2518"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2606-2648"
    symbol: "Chainstate::ConnectBlock: per-transaction script check, Tripwire detection after it, marker after the loop"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2606-L2648"
  - pin: "PIN-R4-net-node"
    path: "test/functional/feature_p2mr.py"
    blob: "3e9387acd9aec9119c7053ecd25b466d0b985882"
    lines: "583-600"
    symbol: "P2MRTest.test_tripwire: the tripping block is mined as [0xc4 spend, Tripwire spend]"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py#L583-L600"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/p2mr.py"
    blob: "c60c44d37441c2a1f128e05fe415a28bc49f39b3"
    lines: "179-183"
    symbol: "p2mr_tripwire_script: the Tripwire output has two 0xc4 leaves"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/p2mr.py#L179-L183"
  - pin: "PIN-R4-net-node"
    path: "src/test/p2mr_tests.cpp"
    blob: "ca0e2ed550a0428f227bc8214aacd1a8085b41d5"
    lines: "84-93"
    symbol: "script-level checks with SCRIPT_VERIFY_P2MR_ECC_DISABLED set directly; no block is connected"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p2mr_tests.cpp#L84-L93"
links:
  - type: "about"
    target: "COD-net-node-p2mr-block-flags"
  - type: "about"
    target: "SPC-net-node-p2mr-tripwire"
  - type: "about"
    target: "PIN-R4-net-node"
  - type: "cites"
    target: "GRV-001811"
  - type: "cites"
    target: "GRV-001122"
  - type: "cites"
    target: "GRV-018623"
  - type: "cites"
    target: "FND-028077"
finding_type: "vector-gap"
claim: "In shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node), doc/p2mr-pqc.md L196-199 makes every block after the tripping block invalid if it spends through the ECC leaf version (0xc4), and lets the tripping block itself have such spends, with no condition on their position. Chainstate::ConnectBlock implements this by fixing SCRIPT_VERIFY_P2MR_ECC_DISABLED once, from the UTXO set before the block (src/validation.cpp L2516-2518), and by noticing the Tripwire spend only after each transaction's script check (L2628-2635). No pinned test places a 0xc4 spend after the Tripwire spend in the tripping block. The only test that connects a tripping block, test/functional/feature_p2mr.py L583-592, mines it as [0xc4 spend, Tripwire spend]; src/test/p2mr_tests.cpp sets the flag directly at script level; test/functional/rpc_blockchain.py runs without P2MR. So a change that sets SCRIPT_VERIFY_P2MR_ECC_DISABLED in flags as soon as the Tripwire spend is seen inside the loop leaves every unit, fuzz and functional test in the repository passing, although it makes a tripping block with a 0xc4 spend after the Tripwire spend invalid: a consensus change that splits changed and unchanged nodes at such a block."
targets:
  - "COD-net-node-p2mr-block-flags"
  - "SPC-net-node-p2mr-tripwire"
  - "PIN-R4-net-node"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml, row informational: 'Clarity, documentation, test coverage or style. No known effect on any property.' The pinned code follows the documented rule; the defect is a test-coverage gap that would let a later edit change the consensus rule for one block order without any test failing."
assumptions:
  - "Static reading only at PIN-R4-net-node (d8b78453); nothing was built or run. The test suites were read from a sparse fetch of test/functional/ and src/test/ at that exact commit."
  - "The change considered is the one the question names: the flag update moved into the transaction loop of ConnectBlock, after the Tripwire spend's own script check, so that later transactions in the same block are checked with the flag set."
evidence: "Read src/validation.cpp (blob eba27649) L2508-2518, L2556-2648 and the CScriptCheck constructor in src/validation.h (blob 9ea4b0da) L343-350, which copies the flags it is given, so a mid-loop change reaches every later transaction's checks, queued or inline. Read test/functional/feature_p2mr.py (blob 3e9387ac, 680 lines) L183-199 and L560-656, test/functional/test_framework/p2mr.py (blob c60c44d3) L179-183, and src/test/p2mr_tests.cpp (blob ca0e2ed5) L84-93, L141-146 and L255-287. Read src/rpc/mining.cpp (blob fac63f7d) generateblock L336-420: it builds a template with use_mempool = false, checks it holds only the coinbase (L417) and appends the given transactions in order (L420). Fetched every file under test/ and every src/**/test/ directory at d8b78453 and searched them for tripwire, getp2mrtripwireinfo, testp2mrtripwirekey, IsP2MRTripwireTripped and P2MR_ECC_DISABLED: only feature_p2mr.py, rpc_blockchain.py (RPC on a chain without P2MR, L482-489), p2mr_tests.cpp and fuzz/rpc.cpp (RPC name list) match. Traced the change through every block feature_p2mr.py connects (detail below)."
finder_confidence: 0.9
prior_art: "GRV-001122 and GRV-018623 establish that the tripping block may hold 0xc4 spends before and after the Tripwire spend; GRV-018623 reports both orders accepted on regtest. GRV-001122's Tests section already states that no test places a 0xc4 spend after the Tripwire spend; this record adds the trace showing that moving the flag into the loop survives the whole suite, the generateblock order evidence, and the minimal test change. GRV-001811 raised this question as follow-up LEAD-auto-GRV-001811-2 (this task). FND-028077 is the accepted finding for the analogous gap in DisconnectBlock. An earlier attempt on this task (PR 32211, a graveyard null result) was closed unmerged after its lease was released. Open PR 30221 (FND-033493) covers Tripwire mempool-drop and relay edits, not ConnectBlock block order. None files this block-order test gap as a finding. Checked with MCP search, duplicate_check and context_pack for COD-net-node-p2mr-block-flags and SPC-net-node-p2mr-tripwire, and an open-PR search."
---

# No node test mines a spend through the ECC leaf version after the Tripwire spend in the block that trips it

## What the text says

The node's P2MR guide says that once a block spends the Tripwire output, every later block is invalid if it spends through the ECC leaf version. The block that trips it may still have such spends, and the guide sets no condition on where in that block they appear.

## The issue

The block check follows this rule. It decides at the start of the block whether the ECC leaf version is disabled, and notices the Tripwire spend only after that transaction has been checked. But no test covers a spend through the ECC leaf version placed after the Tripwire spend in the tripping block. The one test that trips the Tripwire puts that spend first. Other tests check scripts with the flag set by hand.

## Does it matter

Nothing is wrong at this commit. But a later edit could switch the ECC leaf version off for the rest of the tripping block as soon as the Tripwire spend is seen. All tests would still pass, yet nodes with and without the edit would disagree about a tripping block that has that order. Severity: informational.

## What would fix it

Add one more spend through the ECC leaf version after the Tripwire spend in the test's tripping block, so that the block reads: spend, Tripwire spend, spend. That keeps the current case and adds the missing one.

## Words I introduce

- **Tripping block**: the first block that spends an output with the Tripwire script (the guide's "the block that trips it").
- **0xc4 spend**: a spend through the ECC leaf version, whose leaf version byte is 0xc4.

## Detail

All references are to `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`
(`PIN-R4-net-node`, MIT). The repository is first-party to SHRINCSNET.

### What the code does

- **The flag.** `Chainstate::ConnectBlock` computes `tripwire_tripped` from the UTXO set *before*
  the block (`src/validation.cpp` 2516). If it is set, `SCRIPT_VERIFY_P2MR_ECC_DISABLED` is added to
  `flags` for the whole block (2518). For the tripping block itself it is not set.
- **The order inside the loop.** For each transaction (loop at 2556-2642), inputs are checked first.
  Then the scripts are checked with `flags` (2606-2626). Only after that does the code look for an
  input that spends the Tripwire script and set `trips_tripwire` (2628-2635). The marker coin is
  written after the loop (2643-2648). `flags` never changes inside the loop, so every transaction in
  the tripping block, before or after the Tripwire spend, is checked without the ECC-disabled flag.
- **Why a mid-loop change would reach later transactions.** `CScriptCheck` copies the flags it is
  given (`src/validation.h` 343-350), and `CheckInputScripts` builds the checks from the `flags` passed
  for each transaction. A line such as `if (trips_tripwire) flags |= SCRIPT_VERIFY_P2MR_ECC_DISABLED;`
  placed after 2635 would therefore apply to every later transaction in the block, both the queued
  and the inline checks.

### What the tests cover

A search of every file under `test/` and every `src/**/test/` directory at the pinned commit (330
functional-test Python files, 338 C++ test files) finds only four files that mention the Tripwire or the ECC-disabled flag:

1. **`test/functional/feature_p2mr.py`** (`test_tripwire`, 560-642) is the only test that connects a
   tripping block. It builds `in_block`, a 0xc4 spend, and `trip`, the Tripwire spend (585-590), and
   mines them with `self.mine([in_block, trip])` (592). `mine()` passes the list to `generateblock`
   (188-190), which builds an empty template without the mempool and appends the given
   transactions in order (`src/rpc/mining.cpp` 382-397, 411, 417-420). So the block is coinbase,
   0xc4 spend, Tripwire spend. The Tripwire spend
   is itself a 0xc4 spend: the Tripwire output has two leaves, both `<K> OP_CHECKSIG` of the ECC leaf
   version (`test/functional/test_framework/p2mr.py` 179-183; the guide says the same).
2. **`src/test/p2mr_tests.cpp`** checks scripts with `SCRIPT_VERIFY_P2MR_ECC_DISABLED` set by hand
   (84-93, 141-146), plus the Tripwire key, script and marker outpoint (`tripwire`, 255-287). It never
   connects a block.
3. **`test/functional/rpc_blockchain.py`** calls `getp2mrtripwireinfo` on a chain without P2MR
   (482-489).
4. **`src/test/fuzz/rpc.cpp`** lists `getp2mrtripwireinfo` among the RPCs that are safe to fuzz
   (128).

### Tracing the moved-flag change through the functional test

Suppose the flag is set inside the loop right after the Tripwire spend is noticed:

- **The tripping block (592).** The 0xc4 spend `in_block` comes first and is checked without the
  flag. The Tripwire spend comes second. Its scripts are checked before it is noticed (2606-2626,
  then 2628), so it is also checked without the flag. Only then does the flag change, and no
  transaction follows. The block connects, and the assertions at 594-600 (tripped, height, UTXO
  count) hold.
- **Later blocks (601-619).** They start with `tripwire_tripped` true, so they are unchanged.
- **Restart (621-626).** Whatever block checks the restart runs, any reconnection of the tripping
  block replays the same order, so it passes the same way.
- **Reorganization (628-638).** `invalidateblock` and `reconsiderblock` reconnect the same block in
  the same order, with the same result.

So the change passes the test. The same holds for the unit tests, which never connect a block. A
neighbouring change *would* fail: if the flag were set before the Tripwire spend's own scripts were
checked, or for the whole tripping block, the Tripwire spend (a 0xc4 spend) or `in_block` would be
rejected at 592. The current test does pin "0xc4 spends before the Tripwire spend, and the Tripwire
spend itself, are valid". It does not pin "0xc4 spends after the Tripwire spend are valid".

### Is one more block in the opposite order enough?

Yes, if three conditions hold:

1. The block must be a tripping block, so it has to be mined while the Tripwire is not yet tripped.
   For example, it could be the existing block at 592, or a block mined after `invalidateblock` at
   630 and before `reconsiderblock`.
2. It must hold a 0xc4 spend after the Tripwire spend. A second Tripwire output is also a 0xc4 spend,
   but a plain 0xc4 spend, such as one through the `ecc_p521` leaf, shows the rule more clearly.
3. The test must expect the block to be accepted. `generateblock` raises on an invalid block, so
   mining it is enough.

The smallest change keeps the current order and adds a third transaction: mine
`[in_block, trip, after]`, where `after` is a 0xc4 spend of one of the coins funded at 574 (`coins[6]` and `coins[7]` are not used). That
covers both positions in one block.

### Scope

This does not claim that the node behaves wrongly. GRV-018623 reports both orders accepted on
regtest, as the code says it should. The finding is only that the suite would not
notice if that behaviour changed.

## Untrusted sources consulted

- Follow-up `LEAD-auto-GRV-001811-2` (question and why text, enveloped) and task `TASK-905258`
  scope; data only.
- `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`: `src/validation.cpp`,
  `src/validation.h`, `doc/p2mr-pqc.md`, `test/functional/feature_p2mr.py`,
  `test/functional/test_framework/p2mr.py`, `src/test/p2mr_tests.cpp`, and a search of all of
  `test/functional/` and `src/test/`; read only.
- Records GRV-001811, GRV-001122, GRV-018623 and FND-028077.

## Live-network testing

not-applicable: static reading only; no node, network or regtest instance was used, and nothing was
built or run.

## Follow-up questions

none.
