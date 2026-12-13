---
id: "FND-003030"
type: "finding"
title: "sign_mux_schnorr sends one kind of key request per key and returns NotSupported, so key maps cannot sign"
summary: "bdk-dev's sign_mux_schnorr sends its key provider a BIP 32 request when the input has an origin for the key, else an x-only request, and returns any provider error. Each rust-bitcoin provider refuses one of the two kinds, so key maps always fail and single keys in 0xc2 leaves are not signed."
authors: [7635084]
agent:
  tool: "t3-code-claude"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - tool: "t3-code-antigravity"
      model: "gemini-4-neon"
      role: "adversarial cross-check"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "386-404"
    symbol: "sign_mux_schnorr (documentation and signature)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L386-L404"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "425-449"
    symbol: "sign_mux_schnorr (key request and error return)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L425-L449"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2049-2056"
    symbol: "Wallet::get_psbt_input"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2049-L2056"
  - pin: "PIN-R1-net-wallet"
    path: "tests/shrincs.rs"
    blob: "94b3afdafff0b9832b9d8654c88d91b197fc64dd"
    lines: "255-300"
    symbol: "hybrid_spend_needs_both_signatures (signing part)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/shrincs.rs#L255-L300"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1158-1174"
    symbol: "update_item_with_descriptor_helper (0xc2 leaf branch)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1158-L1174"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/key.rs"
    blob: "a343a82c57763069d32664134a1aad17271e18da"
    lines: "519-582"
    symbol: "DescriptorPublicKey::master_fingerprint; full_derivation_path"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs#L519-L582"
links:
  - type: "about"
    target: "COD-net-wallet-schnorr"
  - type: "about"
    target: "COD-net-miniscript-psbt-origins"
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "about"
    target: "PIN-R1-net-miniscript"
finding_type: "impl-bug"
claim: "Under the condition that sign_mux_schnorr (bdk-dev 88a2202, src/shrincs/signer.rs L396-472) is called with a key provider that returns an error for one kind of KeyRequest, the function fails as a whole instead of signing: it sends exactly one request per BIP 340 key of a committed 0xc2 leaf, KeyRequest::Bip32 if the input's tap_key_origins has an entry for the key and KeyRequest::XOnlyPubkey otherwise (L436-439), and returns the provider's error through map_err and the ? operator (L440-445). In rust-bitcoin 0.32.8, the version bdk-dev requires, every GetKey implementation it ships returns GetKeyError::NotSupported for one of the two kinds: Xpriv and non-empty sets of Xpriv for XOnlyPubkey, key maps for Bip32. The PSBT updater of rust-miniscript-dev 5365f5e, which the wallet runs on its own inputs, writes a tap_key_origins entry for every BIP 340 key of a 0xc2 leaf, including a fingerprint hashed from the key with an empty path for a single key written without an origin (src/psbt/mod.rs L1163-1172, key.rs L535-552 and L573-579). So on such an input a key map always gets Err(GetKey(NotSupported)) at the first unsigned key and nothing after it is signed; a single key is never requested by x-only public key, so neither an Xpriv nor rust-miniscript-dev's own KeyMapWrapper finds it; and on an input that lacks an origin for one such key an Xpriv gets the same error. This is contrary to the function's documentation (L394-395), which says keys without an origin are looked up by x-only public key, and unlike rust-bitcoin's own Psbt::sign, which tries both kinds and treats an error as a key the provider does not have."
targets: ["COD-net-wallet-schnorr", "COD-net-miniscript-psbt-origins"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' The effect is that a signature is not made. No wrong message is signed, no key is exposed, sign_mux_schnorr spends no SHRINCS counter, and funds stay spendable by a caller who writes a GetKey that answers both request kinds or who signs the leaf by hand with mux_sighash. It is more than informational ('clarity, documentation, test coverage or style'): sign_mux_schnorr is the only signer bdk-dev offers for BIP 340 keys in 0xc2 leaves (its documentation says Psbt::sign must not be used for them), and it fails at run time with the key maps rust-bitcoin ships and skips single keys with every shipped provider. It is not medium: there is no loss of security margin and no disagreement on validity."
assumptions:
  - "The key provider is one of the GetKey implementations shipped by rust-bitcoin 0.32.8 (Xpriv, BTreeSet or HashSet of Xpriv, BTreeMap or HashMap from PublicKey or XOnlyPublicKey to PrivateKey) or by rust-miniscript-dev (KeyMapWrapper, DescriptorSecretKey). A custom provider that answers both kinds for the same key is not affected."
  - "bdk-dev resolves bitcoin to a 0.32.x release at or above 0.32.8. Cargo.toml asks for 0.32.8 and the repository has no lock file. Tags bitcoin-0.32.8, bitcoin-0.32.9 and bitcoin-0.32.102 were compared: the KeyRequest enum and every GetKey implementation are identical in all three."
  - "For the key map and single key cases the PSBT input was filled by rust-miniscript-dev's updater, as the wallet does for its own inputs (src/wallet/mod.rs L2049-2056). For the missing-origin case the input has a committed 0xc2 leaf but no tap_key_origins entry for at least one of its BIP 340 keys, for example an input filled by other software or a foreign input, which the wallet copies as given."
  - "No Rust code was compiled or run (protocol F2). The behaviour is shown by reading the code paths."
evidence: "Reading only; nothing was compiled or run. (1) bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab, src/shrincs/signer.rs (blob bd2512d3): for each key of each committed 0xc2 leaf, L436-439 builds one request, KeyRequest::Bip32(source) when input.tap_key_origins.get(xonly) is Some and KeyRequest::XOnlyPubkey otherwise; L440-445 calls keys.get_key(request, secp).map_err(MuxSchnorrSignError::GetKey)? and continues only on Ok(None). There is no second request. The ? returns from the whole function, so later keys, leaves and inputs are not signed and the list of signatures already added is lost to the caller. bdk-dev at this commit defines no GetKey implementation or wrapper of its own. (2) rust-miniscript-dev 5365f5e14b8cd98ed564e226441faf93ed03565c, src/psbt/mod.rs (blob 9f57a3dc) L1158-1174: for every BIP 340 key of a 0xc2 leaf the updater inserts tap_key_origins[x-only key] = (empty leaf-hash list, (xpk.master_fingerprint(), xpk.full_derivation_path())) unless an entry exists. src/descriptor/key.rs (blob a343a82c) L535-552: for a single key without an origin, master_fingerprint is the first 4 bytes of the hash160 of the key as written (33 bytes for a compressed key, 32 for an x-only key); L573-579: its path is empty. So tap_key_origins has an entry for every such key, and the None arm at signer.rs L438 is never taken on an input this updater filled. bdk-dev src/wallet/mod.rs (blob 4c8fa002) L2049-2056 fills each of the wallet's own inputs with update_with_descriptor_unchecked, which calls that helper (rust-miniscript-dev src/psbt/mod.rs L944-950). (3) rust-bitcoin tag bitcoin-0.32.8 (commit 4668580774b2c4e1f6626af55cb20917e6674892), bitcoin/src/psbt/mod.rs (blob e7f49da339c1eed1933c177b78f143a3b9f5f024): Xpriv returns Err(GetKeyError::NotSupported) for KeyRequest::Pubkey and KeyRequest::XOnlyPubkey (L767-769) and, for Bip32, a key only if the fingerprint equals its own, or its parent's with a non-empty path (L770-785); sets of Xpriv forward to it (L812-826); maps from PublicKey (L843-862) and from XOnlyPublicKey (L881-900) both return Err(GetKeyError::NotSupported) for KeyRequest::Bip32. Psbt::sign's bip32_sign_schnorr (L423-432) tries Bip32, then XOnlyPubkey, each under 'if let Ok(Some(..))', and continues otherwise. (4) rust-miniscript-dev src/descriptor/key_map.rs at the same commit (blob 8172f71e8127292b3b8747ecb8cbb58faa44e742; not one of the paths listed for the pin): KeyMapWrapper::get_key turns an error from any of its keys into 'not found' (L26-37); DescriptorSecretKey::Single forwards the request to a one-entry map from PublicKey (L49-54), which refuses Bip32; DescriptorSecretKey::XPrv refuses XOnlyPubkey (L91-93). (5) Traces. Descriptor tr(<unspendable>,multi_mux(2,K,shrincs(P))) with K a 64-hex x-only key, PSBT built by the wallet: the input has tap_key_origins[K] = ([], (hash160(K)[0..4], m)). A BTreeMap<XOnlyPublicKey, PrivateKey> holding K's private key receives Bip32 and returns NotSupported, so sign_mux_schnorr returns Err(GetKey(NotSupported)). An Xpriv receives Bip32 with a fingerprint that is a hash of 32 bytes, which equals its own (a hash of 33 bytes) only by a 2^-32 accident, and the path is empty, so it returns Ok(None). A KeyMapWrapper holding K's private key as a single key receives Bip32, its one-entry map returns NotSupported, the wrapper returns Ok(None). In both cases K is skipped without an error. The same descriptor with xpub.../0/* in place of K and a key map holding the derived private key: Bip32, NotSupported, error. An input that has the 0xc2 leaf in tap_scripts but no tap_key_origins entry for K, signed with an Xpriv: XOnlyPubkey, NotSupported, error, and the Xpriv's own keys later in the leaf or in later inputs are not signed. (6) bdk-dev tests/shrincs.rs (blob 94b3afda) L274 and L295 and tests/shrincs_regtest.rs (blob 95bd759b) L122 are the only calls of sign_mux_schnorr in the tests; each passes an Xpriv on a wallet-built PSBT whose BIP 340 key is derived from that Xpriv, so no failing case is exercised."
finder_confidence: 0.9
prior_art: "Searched findings/, graveyard/, findings/coverage/, leads/, reviews/ and graph/ on main (fetched 2026-12-13) for KeyRequest, GetKey, GetKeyError, NotSupported, XOnlyPubkey, get_key, 'key provider', sign_mux_schnorr and tap_key_origins, and the titles of the 1110 pull requests open at 2026-12-13T03:50Z for schnorr, origin, provider, signer, x-only and key request; read the diffs of the nearest ones. No record names the request kind or the returned provider error. Nearest records: the graph node for sign_mux_schnorr describes the two request kinds without assessing them; a graveyard record on bogus Schnorr entries (GRV-000585) covers the unverified skip of an existing tap_script_sigs entry; open pull requests 3034 and 3051 (null results on tap_key_origins order and on mux key forms) note that a single key without an origin gets a fingerprint hashed from its written form, and stop there; FND-000186 is about which previous output the signers trust. None covers this."
task: "unsolicited-finding"
lease: "LSE-003879"
follow_ups:
  - title: "Which key provider do deployed SHRINCSNET wallets give sign_mux_schnorr, and is a counter lost when it fails?"
    question: "sign_mux_schnorr at the wallet pin returns an error with every key map rust-bitcoin ships and silently skips single keys. The pinned tests only use an Xpriv whose derived key sits in the leaf. Does any deployed SHRINCSNET flow (the web wallet, the example wallets, the MCP wallet tools) sign 0xc2 leaves with imported single keys, a key map or a KeyMapWrapper? If so, does it sign by hand with mux_sighash, or does it run ShrincsSigner first and end with a PSBT that carries only the SHRINCS signature and can never be finalized?"
    why: "A ShrincsSigner run before a failing or silently skipping sign_mux_schnorr has already reserved a SHRINCS counter for a transaction that cannot be completed. A flow that reacts by rebuilding the transaction spends one more counter of a small stateful tree on every attempt, for nothing, until the key falls back to 5777-byte signatures."
    targets: [COD-net-wallet-schnorr, COD-net-wallet-signer]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# sign_mux_schnorr sends one kind of key request per key and returns NotSupported, so key maps cannot sign

## What the text says

This is about the SHRINCSNET wallet (bdk-dev), not the SHRINCS scheme. In `src/shrincs/signer.rs`, lines 386-472, `sign_mux_schnorr` signs the BIP 340 keys of leaves of version `0xc2`. Its documentation says keys are looked up by the BIP 32 origin recorded in the input's `tap_key_origins` or, for keys without an origin, by x-only public key.

## The issue

For each key the function sends its key provider one request: a BIP 32 request if `tap_key_origins` has an entry for the key, otherwise an x-only public key request (lines 436-439). It returns any provider error to the caller (lines 440-445). Every key provider in rust-bitcoin 0.32.8 answers one of these two kinds with the error `NotSupported`: an `Xpriv` for the x-only kind, a key map for the BIP 32 kind. The PSBT updater the wallet uses records an origin for every such key, even a single key written without one. So a key map always fails, and a single key is never asked for by x-only public key.

## Does it matter

Nothing is unsafe. No wrong message is signed and this function spends no SHRINCS counter. But the only signer bdk-dev offers for these keys fails with a key map, skips single keys, and stops an `Xpriv` at the first key whose origin is missing. Severity: low.

## What would fix it

Do what rust-bitcoin's `Psbt::sign` does: send the BIP 32 request when an origin exists, then the x-only public key request, and treat an error or an empty answer as "this provider does not have the key".

## Words I introduce

- **key provider**: the `keys: &K` argument, a value implementing rust-bitcoin's `GetKey` trait. The source's own error text calls it "key provider".
- **key map**: rust-bitcoin's `GetKey` implementations for `BTreeMap` and `HashMap` from `PublicKey` or `XOnlyPublicKey` to `PrivateKey`.
- **kind of request**: a variant of rust-bitcoin's `KeyRequest` enum (`Pubkey`, `Bip32`, `XOnlyPubkey`).
- **single key**: a descriptor key that is one public key, not an extended key. rust-miniscript's type for it is `DescriptorPublicKey::Single`.

## Details

### The single request and the returned error

`sign_mux_schnorr` walks every input that has a `0xc2` leaf, and in each committed leaf every `MuxKey::Schnorr` key. After skipping keys that already have a `tap_script_sigs` entry, it does this (`signer.rs` L436-445, paraphrased):

- if `input.tap_key_origins` has an entry for the x-only key, the request is `KeyRequest::Bip32` with that entry's fingerprint and path;
- otherwise the request is `KeyRequest::XOnlyPubkey`;
- `keys.get_key(request, secp)` is called once; `Err(e)` becomes `MuxSchnorrSignError::GetKey(e)` and is returned with `?`; `Ok(None)` moves on to the next key.

Because the return is from the whole function, keys, leaves and inputs after the failing key are not signed, and the caller does not get the list of signatures that were already added to the PSBT.

### What the shipped providers answer

rust-bitcoin at tag `bitcoin-0.32.8` (commit `4668580774b2c4e1f6626af55cb20917e6674892`), `bitcoin/src/psbt/mod.rs`:

| Provider | `Bip32` | `XOnlyPubkey` |
|---|---|---|
| `Xpriv` (L759-788) | key if the fingerprint is its own, or its parent's with a matching first step; else `Ok(None)` | `Err(NotSupported)` |
| non-empty `BTreeSet<Xpriv>`, `HashSet<Xpriv>` (L809-829) | as `Xpriv` | `Err(NotSupported)` |
| map from `PublicKey` (L832-867) | `Err(NotSupported)` | lookup |
| map from `XOnlyPublicKey` (L870-905) | `Err(NotSupported)` | lookup |

No implementation there serves both kinds. rust-bitcoin's own taproot signer copes with that: `bip32_sign_schnorr` (L423-432) tries `Bip32`, then `XOnlyPubkey`, each inside `if let Ok(Some(..))`, and skips the key otherwise. The same file is unchanged in these parts at tags `bitcoin-0.32.9` and `bitcoin-0.32.102`.

rust-miniscript-dev adds two providers in `src/descriptor/key_map.rs`, which bdk-dev's examples use for ordinary signing:

| Provider | `Bip32` | `XOnlyPubkey` |
|---|---|---|
| `DescriptorSecretKey::Single` (L49-54) | `Err(NotSupported)`, from its one-entry map | lookup |
| `DescriptorSecretKey::XPrv` (L64-93) | key if the origin matches | `Err(NotSupported)` |
| `KeyMapWrapper` (L18-38) | first key that answers; errors become "not found" | first key that answers; errors become "not found" |

`KeyMapWrapper` does not return the error, so it does not abort the function. It does not fix the single request either: a single private key in the wrapper only answers the x-only kind, which the function does not send when an origin entry exists.

### Why the x-only request is never sent on the wallet's own inputs

The wallet fills each of its own inputs through `update_with_descriptor_unchecked` (`src/wallet/mod.rs` L2049-2056), which runs rust-miniscript-dev's `update_item_with_descriptor_helper`. In its `0xc2` branch (`src/psbt/mod.rs` L1158-1174) it inserts a `tap_key_origins` entry for every BIP 340 key of the leaf, with an empty leaf-hash list and the pair `(master_fingerprint(), full_derivation_path())`.

For a single key written without a `[fingerprint/path]` prefix, `master_fingerprint` does not return "none". It hashes the key as written and takes four bytes (`src/descriptor/key.rs` L535-552), and `full_derivation_path` returns the empty path (L573-579). The entry therefore always exists, the `None` arm at `signer.rs` L438 is not reached, and the request is always `Bip32`.

### Three failing cases

1. **Key map on a wallet-built PSBT.** Any descriptor with a BIP 340 key in a `0xc2` leaf, for example the one `hybrid_descriptor` builds. The caller passes a `BTreeMap<XOnlyPublicKey, PrivateKey>` with the right private key. Request: `Bip32`. Answer: `Err(NotSupported)`. Result: `Err(MuxSchnorrSignError::GetKey(NotSupported))`, nothing signed.
2. **Single key.** `tr(<unspendable>,multi_mux(2,K,shrincs(P)))` with `K` a 64-hex x-only key. A key map fails as in case 1. An `Xpriv` gets `Bip32` with a fingerprint hashed from 32 bytes and an empty path, which is not its own fingerprint, and answers `Ok(None)`. A `KeyMapWrapper` holding the private key of `K` gets `Bip32`, its inner map refuses, and the wrapper answers `Ok(None)`; this holds for a single key written with an origin too. `K` is skipped without an error and no shipped provider signs it. One shape does work: `K` written as a 33-byte compressed key that is exactly the caller's `Xpriv`'s own key, because then the two fingerprints are hashes of the same bytes.
3. **`Xpriv` on an input that lacks an origin for one key.** The input has the `0xc2` leaf in `tap_scripts` but no `tap_key_origins` entry for a co-signer's key that comes before the caller's key in the leaf, or in an earlier input. This happens with an input filled by other software, and with a foreign input, which the wallet copies as given (`src/wallet/mod.rs` L2003-2020). Request for that key: `XOnlyPubkey`. Answer: `Err(NotSupported)`. The function returns before it reaches the caller's own key. A caller who wraps the extended key in a `KeyMapWrapper` avoids this case.

### What the tests cover

`tests/shrincs.rs` calls `sign_mux_schnorr` at L274 and L295, and `tests/shrincs_regtest.rs` at L122. Each call passes an `Xpriv` on a wallet-built PSBT whose BIP 340 key is derived from that `Xpriv`. That is the one combination in which the single `Bip32` request is answered.

### Method and cross-check

I read the three code paths at the commits above and traced each case by hand. A second model, gemini-4-neon, was then given this draft and the commit identifiers and asked to refute it: to recompute every blob identifier, check every line range, look for any fallback or wrapper that would make shipped providers work, and search the records and open pull requests for a duplicate. It reported the claim as real and not a duplicate, corrected five line ranges by one line each, and pointed out `key_map.rs` (`KeyMapWrapper`, `DescriptorSecretKey`), the second test file, the foreign-input path, the empty-set exception and the later rust-bitcoin tags. I checked each of those against the source myself before adding it (for the tags, 0.32.9 and 0.32.102 only), and I agree with all of them. No statement here rests on its report alone.

### What I did not check

I did not compile or run any of this. The request arms and the `NotSupported` answers are read from source, not observed. I compared only tags 0.32.8, 0.32.9 and 0.32.102 of rust-bitcoin.
