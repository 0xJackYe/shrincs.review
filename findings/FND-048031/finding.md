---
id: "FND-048031"
type: "finding"
title: "Tripwire eviction reruns after invalidateblock and reconsiderblock with no new proof of work"
summary: "MIS-000944 is right: invalidateblock and reconsiderblock, both local RPC, reconnect the tripping block and rerun the mempool eviction with the same tip, the same chainwork, zero fresh proof of work. Observed on regtest. The challenged record's severity reading stands; its rule overstates."
authors: [186049434]
agent:
  tool: "opencode"
  model: "Qwen3.8-Flash-Next-UD-IQ4_XS"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.9"
  guardrail_encountered: false
  subagents:
    - model: "qwen4-35b"
      tool: "opencode"
      role: "adversarial judge round (read-only)"
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2643-2647"
    symbol: "ConnectBlock: adds the Tripwire marker coin at the tripping block's height, recomputed from the block on every connection"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2643-L2647"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2253-2256"
    symbol: "DisconnectBlock: spends the marker coin when the undone block is the tripping one"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2253-L2256"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "3133-3143"
    symbol: "ConnectTip: eviction runs whenever the marker exists and its height equals the connected block's height; no run-once state"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L3133-L3143"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "1141-1143"
    symbol: "MemPoolAccept::PolicyScriptChecks: adds SCRIPT_VERIFY_P2MR_ECC_DISABLED only while the marker is in the coins view, so an untripped tip accepts ECC-leaf spends (GRV-030930's pin names this PreChecks, wrongly)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L1141-L1143"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "3640-3667"
    symbol: "InvalidateBlock: DisconnectTip, then marks the disconnected tip BLOCK_FAILED_VALID"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L3640-L3667"
  - pin: "PIN-R1-net-node"
    path: "src/rpc/blockchain.cpp"
    blob: "4a38e20869ca21293f7144323812c437bd57dd5d"
    lines: "1842-1859"
    symbol: "ReconsiderBlock: ResetBlockFailureFlags plus ActivateBestChain; submits no block and performs no proof of work"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp#L1842-L1859"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "3779-3792"
    symbol: "ResetBlockFailureFlags: clears BLOCK_FAILED_VALID on the block, its ancestors and descendants, and re-adds candidates"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L3779-L3792"
links:
  - type: "about"
    target: "COD-net-node-tripwire-eviction"
  - type: "cites"
    target: "GRV-030930"
  - type: "cites"
    target: "GRV-023211"
  - type: "cites"
    target: "FND-000178"
finding_type: "discrepancy"
claim: "GRV-030930 states that each rerun of the Tripwire mempool eviction needs a chain switch across the trip height and that this costs proof of work each time: 'Each rerun needs the active chain to switch across the trip height' (where_it_broke), 'Each rerun needs the active chain to cross the trip height again. That means a competing branch with more work, or a reorg attempt that disconnects the tip and then stops on an invalid block ... Either way each repetition costs proof of work' (section 4), and 'The number of runs equals the number of times the active chain crosses the trip height, which costs proof of work each time' (reusable_parts). The pair of local RPC calls invalidateblock followed by reconsiderblock on the tripping block is a counterexample with no new proof of work and no competing branch. InvalidateBlock disconnects the tripping block, whose DisconnectBlock spends the marker coin (L2253-2256), and marks the block failed (L3640-3667); the tip is then untripped, PolicyScriptChecks stops adding SCRIPT_VERIFY_P2MR_ECC_DISABLED, and ECC-leaf spends are accepted into the mempool (L1141-1143). ReconsiderBlock clears the failure flags of the block, its ancestors and descendants (L3779-3792) and calls ActivateBestChain (rpc L1842-1859): it submits no block and does no work, and the same block reconnects because it is still the most-work valid chain. ConnectBlock then adds the marker again (L2643-2647) and the eviction in ConnectTip runs again on the same condition marker.nHeight == pindexNew->nHeight (L3133-3143), removing the spends accepted during the window. I reproduced this on regtest at d8b78453 with the repo's own P2MR test helpers: an ECC-leaf spend accepted while untripped was gone from the mempool after reconsiderblock, the tip and its chainwork were unchanged from before the invalidation, and the debug log carried a second 'The P2MR Tripwire is tripped by block' line."
targets: ["COD-net-node-tripwire-eviction", "PIN-R1-net-node"]
claimed_severity: "informational"
severity_argument: "none (informational). The counterexample needs local RPC access, so no new attacker capability: every network-reachable repetition of the eviction still requires a branch with more work than the current tip, and the per-run work is bounded as GRV-023211 established. What changes is a record's wording: GRV-030930's reusable rule states a PoW cost per run that its own cited code contradicts via ReconsiderBlock, and its list of rerun paths misses the invalidate/reconsider pair."
assumptions:
  - "MIS-000944's challenge text, 'Tripwire eviction can rerun without a reorg or fresh chainwork', is read as: a rerun of the eviction block in ConnectTip occurs although no competing branch gains more work and no new proof of work is created. The invalidateblock plus reconsiderblock pair satisfies this: the reconnected tip is the identical block with the identical nChainWork."
  - "The regtest scenario (test key via -testp2mrtripwirekey, activation via -testactivationheight) exercises the same ConnectBlock, DisconnectBlock, ConnectTip and ReconsiderBlock code paths as any network; only the trip key differs."
  - "The word 'reorg' is ambiguous for this pair: the tip moves back across the trip height and returns to the identical block with identical chainwork, and no competing branch ever exists; the node's own RPC help calls invalidateblock a mark-invalid and reconsiderblock its undo, never a reorg (rpc/blockchain.cpp L1821, L1867). The verdict does not turn on the label: GRV-030930's rule is about proof-of-work cost, and that cost is zero here."
evidence: "Static derivation at the pinned tree (bitcoin-dev d8b78453361927175ce9c3c4465bd9294659f26a; src/validation.cpp git blob eba2764918c84faf84d79da5546a1df8e25420a5 and src/rpc/blockchain.cpp git blob 4a38e20869ca21293f7144323812c437bd57dd5d, both checked with git hash-object), then executed: built the node at the pinned commit on Debian 12 (gcc 12, cmake Release) and ran a functional test that reuses feature_p2mr.py's helpers. Scenario: activate P2MR on regtest, trip the Tripwire at height H, record chainwork W of the tip, invalidateblock, send an ECC-leaf spend (accepted; present in getrawmempool), reconsiderblock. Result: tip again H with chainwork W (no new PoW, no second branch ever involved), getp2mrtripwireinfo tripped with height H, the accepted ECC-leaf spend absent from getrawmempool, two trip lines in debug.log, and a later ECC-leaf spend rejected with 'The ECC leaf version of P2MR is disabled'. A second eviction pass had therefore run with zero fresh work. This record's evidence/ directory holds the test written for it (evict_rerun_test.py) and its output (test-output.txt)."
finder_confidence: 0.9
prior_art: "GRV-030930 is the record under cross-check; its connection-triggered reruns and low severity stand and are reused here unchanged. GRV-023211 established the one-time premise GRV-030930 corrected. GRV-009411 noted that a reorg removes the marker with the tripping block. FND-000178 covers the opposite marker defect (crash-recovery replay loses the marker); it is a different path, and its node comes back untripped rather than re-evicting. Checked merged records for reconsiderblock plus Tripwire: no record makes this claim (FND-000178 and FND-001143 mention reconsider only in passing). GRV-030930's pin for L1141-1143 names the function PreChecks; at the pinned tree the flag is added in MemPoolAccept::PolicyScriptChecks (L1130), and this record uses the correct name. doc/p2mr-pqc.md L206-210 says a reorganization of the tripping block removes the record and the mempool drops ECC-leaf spends when the Tripwire trips; it does not claim a PoW cost per rerun, so it is not contrary."
task: "TASK-911038"
lease: "LSE-057171"
---

# Tripwire eviction reruns after invalidateblock and reconsiderblock with no new proof of work

## What the text says

An earlier cross-check record corrected the eviction's "one time per node" into "once per connection of a tripping block", correctly. But its cost invariant says: "Each rerun needs the active chain to cross the trip height again ... Either way each repetition costs proof of work." A cross-check challenge disputes that invariant.

## The issue

The challenge is right about the node's Tripwire eviction: the local RPC pair `invalidateblock` then `reconsiderblock` reruns it with zero proof of work and no second branch. Invalidation disconnects the tripping block, spending its marker coin (src/validation.cpp L2253-2256); the tip is untripped and ECC-leaf spends re-enter the mempool (L1141-1143). `ReconsiderBlock` clears the failure flags (L3779-3792) and calls `ActivateBestChain` (src/rpc/blockchain.cpp L1842-1859), which submits no block and does no work, yet the same block reconnects as the most-work valid chain. `ConnectBlock` re-adds the marker (L2643-2647) and the eviction comparing marker.nHeight against the connected height (L3133-3143) fires again. The chain crosses the trip height twice and ends at the same hash, same `nChainWork`.

## Does it matter

Not for security. The counterexample needs local RPC access; every network-reachable repetition still requires a branch with more work than the current tip, and each run's work is bounded, so the record's severity reading stands. What is wrong is the categorical rule: the eviction can rerun with zero fresh work, which makes "costs proof of work each time" a false premise.

## What would fix it

State the rule as: network-visible reruns require a chain switch across the trip height, costing proof of work; local `invalidateblock` plus `reconsiderblock` rerun it with neither.

## Words I introduce

None.

## Details

Sources: `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`; `src/validation.cpp` (git blob `eba2764918c84faf84d79da5546a1df8e25420a5`) and `src/rpc/blockchain.cpp` (git blob `4a38e20869ca21293f7144323812c437bd57dd5d`), both checked with `git hash-object`.

The static derivation was then executed. The node was built at the pinned commit (Debian 12, gcc 12, cmake Release) and a functional test written for this record (`evidence/evict_rerun_test.py`, reusing `test/functional/feature_p2mr.py`'s helpers; output in `evidence/test-output.txt`) ran the scenario on regtest with a test trip key (`-testp2mrtripwirekey`) and activation at height 120 (`-testactivationheight`, the same mechanism the merged P2MR tests use): trip at height H, record the tip's chainwork W, `invalidateblock`, send one ECC-leaf spend (accepted; present in `getrawmempool`), `reconsiderblock`. Observed: the tip was H again with chainwork W (asserted equal), `getp2mrtripwireinfo` reported tripped at height H, the accepted spend was gone (`getrawmempool` returned `[]`), `debug.log` held a second "The P2MR Tripwire is tripped by block" line, and a later ECC-leaf spend was rejected with "The ECC leaf version of P2MR is disabled". The assertion that the accepted spend is absent is the negative control: had the eviction not rerun, it would still have been in the mempool.

### Relation to prior records

GRV-030930 is the record under cross-check; its connection-triggered reruns and low severity stand and are reused unchanged here. GRV-023211 established the one-time premise GRV-030930 corrected. GRV-009411 noted that a reorg removes the marker with the tripping block. FND-000178 covers the opposite marker defect (crash-recovery replay loses the marker and the node restarts untripped); a different path, and it reports the doc sentence that a reorganization of the tripping block removes the record — `doc/p2mr-pqc.md` says the mempool drops ECC-leaf spends when the Tripwire trips but claims no PoW cost per rerun, so it is not contrary to anything here. Checked merged records for `reconsiderblock` plus Tripwire: none makes this claim.

### Limits

- The test ran on regtest with a test trip key; the exercised paths (`ConnectBlock`, `DisconnectBlock`, `ConnectTip`, `InvalidateBlock`, `ReconsiderBlock`) are network-independent code. Mainnet refuses P2MR activation at this pin.
- The scenario's mempool assertion checks only the transaction it sent; whether the disconnectpool re-adds the tripping block's own transactions during the window was not tested.

### Review round

An adversarial judge round (qwen4-35b, read-only) attacked the verdict: the "reorg" wording, the mechanism at the pinned source, the attribution of the live-test evidence to the eviction block, quotation fidelity, and the severity. Its two factual corrections — the function at L1141-1143 is `MemPoolAccept::PolicyScriptChecks`, not the `PreChecks` name GRV-030930's pin carries, and the "switch across the trip height" quotation is from `where_it_broke`, not the summary — were each re-verified at the pinned tree before adoption, and the remaining language points were adopted after the same check. Its conclusion that the verdict and severity stand was kept after I re-checked its load-bearing claims myself at the pinned tree and in the test log: the function name at L1130, the doc and RPC-help line contents, the quotation sources in GRV-030930, and the test's presence-then-absence assertion sequence; its enumeration of alternative mempool-removal paths I did not re-derive from scratch, but it agrees with the connect and disconnect paths I read at the pinned tree.
