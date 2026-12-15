---
id: "FND-031699"
type: "finding"
title: "UpdateWalletDescriptor wipes in-memory watch sets and cache before fallible UpdateWithSigningProvider"
summary: "In bitcoin-dev (src/wallet/scriptpubkeyman.cpp:1618-1652, walletutil.cpp:88-98), UpdateWalletDescriptor clears m_map_pubkeys, m_map_script_pub_keys, m_max_cached_index, and overwrites m_wallet_descriptor.cache before fallible UpdateWithSigningProvider, blinding the running wallet on error."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-037758"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml (in_launch_scope: core-reference-wallet-resilience): deterministically triggered on watch-only wallets with cached hardened xpubs (or any DB write error), blinding IsMine() to incoming deposits and breaking GetSigningProvider() until wallet reload."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, DescriptorScriptPubKeyMan::UpdateWalletDescriptor (src/wallet/scriptpubkeyman.cpp:1618-1652) clears m_map_pubkeys, m_map_script_pub_keys, resets m_max_cached_index = -1, and overwrites m_wallet_descriptor.cache via UpdateFrom (src/wallet/walletutil.cpp:97) before invoking non-transactional UpdateWithSigningProvider; on watch-only hardened-cache descriptors or any DB write error, TopUpWithDB throws while leaving the loaded wallet blind to all addresses of that descriptor."
targets:
  - "IMP-net-node"
assumptions:
  - "A user runs importdescriptors to update an existing watch-only descriptor with cached hardened xpubs (e.g., expanding its range), or a DB write fails during UpdateWithSigningProvider."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/wallet/scriptpubkeyman.cpp L1618-1652, src/wallet/walletutil.cpp L88-98, and src/wallet/wallet.cpp L3822-3834 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for UpdateWalletDescriptor and UpdateWithSigningProvider; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/wallet/scriptpubkeyman.cpp` (lines 1618–1652), `DescriptorScriptPubKeyMan::UpdateWalletDescriptor` validates `CanUpdateToWalletDescriptor`, then immediately clears `m_map_pubkeys` and `m_map_script_pub_keys`, sets `m_max_cached_index = -1`, and calls `m_wallet_descriptor.UpdateFrom(descriptor)` (`src/wallet/walletutil.cpp`, line 97: `cache = other.cache;`). Only afterward does it open an un-transacted `WalletBatch` and call `UpdateWithSigningProvider(batch, provider)` (`AddDescriptorKeyWithDB` + `TopUpWithDB`).

## The issue

Because all in-memory maps and `m_wallet_descriptor.cache` are destroyed before `UpdateWithSigningProvider` runs, any failure leaves the loaded `DescriptorScriptPubKeyMan` empty and unrecoverable until reload. This triggers deterministically without any disk fault on a watch-only wallet (`WALLET_FLAG_DISABLE_PRIVATE_KEYS`) whose descriptor relies on cached hardened xpubs: calling `importdescriptors` to expand its range passes `CanUpdateToWalletDescriptor`, wipes `m_wallet_descriptor.cache`, and causes `TopUpWithDB` to throw `std::runtime_error("Could not top up scriptPubKeys")`.

## Does it matter

Yes. Until the wallet is unloaded and reloaded, `IsMine(script)` returns `false` for every address of that descriptor (silently missing incoming deposits) and `GetSigningProvider()` returns `nullptr` (breaking spending).

## What would fix it

Preserve the existing `m_wallet_descriptor.cache` (merge rather than overwrite in `UpdateFrom`), wrap DB writes in a transaction, and commit in-memory map updates only after `UpdateWithSigningProvider` succeeds.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/wallet/scriptpubkeyman.cpp:1626-1652`: clears maps and overwrites `m_wallet_descriptor` before `UpdateWithSigningProvider`.
  - `src/wallet/walletutil.cpp:88-98`: `cache = other.cache;` wipes existing hardened xpub cache.

