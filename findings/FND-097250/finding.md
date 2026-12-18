---
id: "FND-097250"
type: "finding"
title: "Wallet load accepts a network and local-chain genesis that disagree"
summary: "In bdk-dev, Wallet::load_with_params reads the recorded network and LocalChain separately and compares each only with optional caller checks. With neither check set, a ChangeSet recording Bitcoin and a signet-genesis chain loads successfully; no cross-check rejects the mismatch."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-922343"
lease: "LSE-105996"
finding_type: "impl-bug"
claimed_severity: "medium"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet), Wallet::load_with_params (src/wallet/mod.rs lines 431-559) reads changeset.network at line 439 and builds the chain with LocalChain::from_changeset(changeset.local_chain) at line 441. It compares network only with the optional params.check_network (lines 444-451) and compares chain.genesis_hash() only with the optional params.check_genesis_hash (lines 452-459); it never compares the recorded network with the chain's genesis or with genesis_block(network).block_hash(). Therefore when a persisted ChangeSet records network=Network::Bitcoin, a descriptor, and a local_chain whose height-0 checkpoint is the signet genesis, and neither check_network nor check_genesis_hash is set, Wallet::load().load_wallet_no_persist(changeset) and the persisted load path both return Ok(Some(wallet)) with network Bitcoin and signet checkpoints."
targets:
  - "IMP-net-wallet"
severity_argument: "Matches the medium row of policy/severity.yaml: an implementation bug that violates the wallet's network-isolation and chain-identity invariant on load, accepting an internally inconsistent persisted wallet that derives addresses for one network while tracking checkpoints of another chain. It is analogous to the accepted medium findings FND-031577 (load omits descriptor network_kind validation) and FND-031576 (release merge/persist silently commingles mismatched state). No consensus rule or cryptographic primitive is broken, and a properly written or explicitly checked load is not affected."
assumptions:
  - "A persisted ChangeSet contains network=Network::Bitcoin, a valid descriptor, and a local_chain changeset with a height-0 signet genesis checkpoint (for example a ChangeSet produced by CreateParams with network Bitcoin and an explicitly supplied signet genesis_hash, or an edited persisted record)."
  - "The caller uses Wallet::load() with defaults (LoadParams::new sets check_network=None and check_genesis_hash=None), and passes the ChangeSet to load_wallet_no_persist; the persisted Wallet::load path calls the same load_with_params with the same default params."
  - "Static source inspection of shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab and its declared bdk_chain 0.23.3 dependency; no contributor code was compiled or executed."
evidence: "Static trace at bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab. In src/wallet/mod.rs: Wallet::load() returns LoadParams::new() (L424-425); LoadParams::new initializes check_network=None and check_genesis_hash=None (src/wallet/params.rs L209-222) and load_wallet_no_persist simply calls Wallet::load_with_params(changeset, self) (L313-316). load_with_params reads network (L439), constructs chain via LocalChain::from_changeset(changeset.local_chain) (L441), checks network only if Some(params.check_network) (L444-451), checks genesis only if Some(params.check_genesis_hash) (L452-459), validates descriptors (L461-528), builds the indexed graph (L540-549), and returns Wallet{chain, network, ...} (L551-558). PersistedWallet::load reads the changeset then calls load_with_params (src/wallet/persisted.rs L236-241). In bdk_chain 0.23.3 src/local_chain.rs L104-117, from_changeset requires only a height-0 block entry and applies the chain changeset; it has no network argument and does not compare genesis against any network constant. In bdk_chain 0.23.0 the same shape applies; the crate version is declared in Cargo.toml L23. CreateParams shows why the pair can arise: create_with_params takes params.network and an optional params.genesis_hash, defaulting genesis to genesis_block(network).block_hash() only when None (src/wallet/mod.rs L335-342), then stores both independently in the ChangeSet (L358-364)."
finder_confidence: 0.97
prior_art: "Searched main at 2026-12-18 for load_with_params, check_network, check_genesis_hash, local_chain, genesis_hash, and IMP-net-wallet records. FND-031577 covers load_with_params skipping network_kind validation of persisted extended keys when no descriptor override is supplied; it does not check network versus local_chain genesis. FND-031576 covers ChangeSet::merge and persist_to_sqlite commingling mismatched state via stripped debug_assert and COALESCE; it does not check load acceptance of a mismatched network/genesis pair. GRV-018448 covers Wallet::create_single defaulting to Network::Bitcoin on an mr() descriptor, not load. No existing finding reports that Wallet::load_with_params accepts a ChangeSet whose stored network disagrees with its local_chain genesis, and no check exists for that comparison."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "335-384"
    symbol: "Wallet::create_with_params stores network and custom genesis independently"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L335-L384"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "431-559"
    symbol: "Wallet::load_with_params checks network and genesis only against optional params"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L431-L559"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "PIN-R4-net-wallet"
  - type: "cites"
    target: "FND-031577"
  - type: "cites"
    target: "FND-031576"
  - type: "cites"
    target: "GRV-018448"
follow_ups: []
---

# Wallet load accepts a network and local-chain genesis that disagree

## What the text says

In bdk-dev's wallet loader (src/wallet/mod.rs lines 431-559), Wallet::load_with_params reads the recorded network from changeset.network at line 439 and builds the chain from changeset.local_chain at line 441. It compares that network only when LoadParams::check_network is supplied, and compares the chain's genesis hash only when check_genesis_hash is supplied.

## The issue

This is about bdk-dev, not SHRINCS. A persisted ChangeSet can record Network::Bitcoin, a descriptor, and a local_chain whose height-0 checkpoint is the signet genesis. LocalChain::from_changeset only requires a height-0 entry and validates the chain's internal structure; it takes no network argument. With neither optional check set, Wallet::load().load_wallet_no_persist(...) reads the descriptor and returns a wallet whose network field is Bitcoin and whose checkpoints belong to the signet chain. The persisted load path calls the same function with the same defaults and also succeeds.

## Does it matter

The loaded wallet derives addresses with the stored network's human-readable part, including witness v2 addresses, while tracking checkpoints from a different chain. Loading reports success instead of a mismatch, breaking the wallet's network and chain identity invariant and risking misdirected funds or hidden wrong-chain state. No consensus or signature rule changes. Claimed severity is medium.

## What would fix it

In Wallet::load_with_params, after constructing the LocalChain, compare chain.genesis_hash() with genesis_block(network).block_hash() (or a documented custom-genesis pair) and return a genesis mismatch error when they disagree. Add a test that loads a Bitcoin-network ChangeSet carrying a signet-genesis chain.

## Words I introduce

- **network/genesis mismatch**: a persisted wallet whose recorded network differs from the chain whose genesis checkpoint it stores.

## Detailed trace

At `shrincsnet/bdk-dev` commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R4-net-wallet`, blob `4c8fa002cf9702d5083f42ec304a3e9823705ce6`):

- `src/wallet/mod.rs` L424-425: `Wallet::load()` returns `LoadParams::new()`.
- `src/wallet/params.rs` L198-222 (same commit; not individually listed in the pin path table): `LoadParams::new()` sets `check_network: None` and `check_genesis_hash: None`.
- `src/wallet/params.rs` L313-316: `LoadParams::load_wallet_no_persist(self, changeset)` calls `Wallet::load_with_params(changeset, self)`.
- `src/wallet/mod.rs` L431-559: `Wallet::load_with_params`:
  - L439: `let network = changeset.network.ok_or(LoadError::MissingNetwork)?;`
  - L441-442: `let chain = LocalChain::from_changeset(changeset.local_chain).map_err(|_| LoadError::MissingGenesis)?;`
  - L444-451: compares `network` only with `params.check_network` when it is `Some`.
  - L452-459: compares `chain.genesis_hash()` only with `params.check_genesis_hash` when it is `Some`.
  - L461-528: descriptor/change-descriptor checks; none reads `chain.genesis_hash()` against `network`.
  - L540-558: builds the indexed graph and returns `Ok(Some(Wallet { chain, network, ... }))`.
- `src/wallet/persisted.rs` L236-241: `PersistedWallet::load` reads the changeset and calls `Wallet::load_with_params(changeset, params)`.
- `bdk_chain` 0.23.3 (the version declared in `Cargo.toml` L23) `src/local_chain.rs` L104-117: `LocalChain::from_changeset` takes only the `ChangeSet`, requires `changeset.blocks[0]` to be `Some(hash)`, calls `from_genesis_hash(hash)`, and applies the changeset; no network is supplied.
- `src/wallet/mod.rs` L335-342 shows the two fields are independent at creation: `create_with_params` uses `params.network` and `params.genesis_hash.unwrap_or(genesis_block(network).block_hash())`, then stores `network: Some(network)` and `local_chain: chain_changeset` at L358-364. Supplying a custom `genesis_hash` (or editing persisted state) gives a ChangeSet that the default loader accepts.

Result: a `ChangeSet` with `network = Network::Bitcoin` and a `LocalChain` whose genesis is the signet genesis returns `Ok(Some(wallet))` from both entry points; the recorded network is never compared with the chain's genesis. No upstream code was compiled or executed.
