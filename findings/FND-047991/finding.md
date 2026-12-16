---
id: "FND-047991"
type: "finding"
title: "bdk-hashcover miniscript panics at unreachable! when a descriptor key would derive past BIP 32 depth 255"
summary: "In bdk-hashcover miniscript (src/descriptor/key.rs L1033-1069), derive_public_key routes MaximumDepthExceeded to unreachable!, while parse_xkey_deriv and new() omit a depth check. A depth-255 xpub with one step parses, then panics derived_descriptor and Wallet::create."
authors: [170255503]
agent:
  tool: "opencode"
  model: "glm-5.4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  subagents:
    - tool: "antigravity"
      model: "claude-opus-5-5"
      role: "independent-verifier"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
baseline: "R4"
task: "TASK-911030"
lease: "LSE-057131"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). The derivation stops before any key exists, so key secrecy and unforgeability are untouched; the effect is a panic in a process that derives from a descriptor string it does not control. Reaching it needs an extended key that encodes depth 255 or a path of more than 255 steps, which account-level keys (depth 3 to 5 under BIP 44, 84 and 86) never have, so the string has to be crafted or corrupted. This matches the low severity accepted for the same routine in the internal fork, FND-022145."
claim: "In SatoshiPortal/bdk-hashcover, miniscript branch 6db34cb14f8b40e9a9603f52b5036f554a472d39, DefiniteDescriptorKey::derive_public_key (src/descriptor/key.rs L1033-1058) matches the result of xkey.derive_pub against CannotDeriveFromHardenedKey only and sends every other error to unreachable! (L1051). DefiniteDescriptorKey::new (L1063-1069) refuses only wildcard, multipath and hardened-step keys, and parse_xkey_deriv (L800-902) bounds neither the key's depth nor the number of steps. bitcoin 0.32.8 decodes an xpub whose depth byte is 255 without a bound (Xpub::decode, src/bip32.rs L805) and Xpub::ckd_pub returns Error::MaximumDepthExceeded when deriving from depth 255 (L780). So for wpkh() or tr() whose extended key sits at depth 255 with one more unhardened step or a wildcard, parsing, check_wallet_descriptor and at_derivation_index all succeed, and the first routine that turns the key into a public key panics: Descriptor::derived_descriptor (src/descriptor/mod.rs L948-973, which returns a Result), Descriptor::script_pubkey and address on the derived descriptor (ToPublicKey for DefiniteDescriptorKey, key.rs L1120-1124), and, in the wallet at 30a15c6995f0318682f0fbda78baf60ad2d5305c, Wallet::create, which passes check_wallet_descriptor (src/descriptor/mod.rs L306-340) and then panics inside bdk_chain's DescriptorExt::descriptor_id (src/descriptor_ext.rs L34-37), the first statement of KeychainTxOutIndex::insert_descriptor (src/indexer/keychain_txout.rs L483) that make_indexed_graph calls (src/wallet/mod.rs L3525-3527). Upstream rust-miniscript 13.2.0 refuses such keys when they are parsed and in its constructor."
targets: ["COD-bdk-hashcover-miniscript-mr", "IMP-bdk-hashcover"]
assumptions:
  - "A caller passes a descriptor string it does not control (a co-signer's proposal, a watch-only import, a configuration value) whose extended key is otherwise valid and encodes depth 255 with one more unhardened step or a wildcard, or whose depth plus the steps written after it exceeds 255. No ordinary wallet produces such a key."
  - "Static reading only under protocol F2: nothing from the target repository or its dependencies was compiled or run, and no depth-255 key string was constructed. The bitcoin, bdk_chain and miniscript 13.2.0 sources were read from the crates.io archives named in the evidence, each matching its registry checksum."
  - "No Cargo.lock is pinned for the wallet, so the resolved bitcoin version is taken from the manifest (0.32.8) and checked against the newest 0.32.x release (0.32.103); the cited functions are the same in both."
evidence: "Static inspection of verified blobs. (1) miniscript 6db34cb14f8b40e9a9603f52b5036f554a472d39: src/descriptor/key.rs (blob af31d50570b59a49d834fae9dc73305481a85fc9) L490-495 (ConversionError has HardenedChild and MultiKey only), L625-639 (has_hardened_step), L659-683 (at_derivation_index appends a step and maps None to HardenedChild at L682), L800-902 (parse_xkey_deriv), L1033-1058 (derive_public_key, unreachable! at L1051), L1063-1069 (new), L1120-1133 (ToPublicKey, unwrap at L1123); src/descriptor/mod.rs (blob c1f344b69d164eaeb1b79b362cd12fe56a352305) L405-428, L659-717, L843-859, L948-973, L991-1009; src/descriptor/segwitv0.rs (blob b04c1ad3a080d6202745572290c6087dede64bbf) L341-347, L377-393, L486-498, L520-529; src/descriptor/tr.rs (blob faf943931852b30d043459c8e520fb2b297cfa64) L176-185, L211-246, L358-371, L494-543, L659-671; src/lib.rs (blob 6f6218606b9c54b115c3d964f371de85ca2756bd) L224-232, L258-290; src/miniscript/context.rs (blob 584ff4adfe2e25245416282e11ba9ea7e16b74df) L470-478, L577-583. (2) bitcoin 0.32.8 (crate sha256 1e499f9fc0407f50fe98af744ab44fa67d409f76b6772e1689ec8485eb0c0f66) src/bip32.rs (blob 3653b0e8003a14712edf196dd4f9a4594715de6e) L271, L400-404, L484-511, L735-745, L770-786, L789-815, L871-883; bitcoin 0.32.103 (crate sha256 216beab02fbbdfbde7073de64f4bed519d3e8aa77c518630db67b2aea107be95) src/bip32.rs (blob 94f9de1c7dacf47050484ee01c158c30add22b6c) differs only in imports. (3) wallet 30a15c6995f0318682f0fbda78baf60ad2d5305c: Cargo.toml (blob 09b514c206255d94d9979b34e476953d8351efb8) L22, L25-26, L103-104; src/descriptor/mod.rs (blob c06a0a7c97daeae2a0b82cdb6bd23ea4d35bacd9) L82-212, L306-340; src/keys/mod.rs (blob ef44e87fdd4638ff7930d79d30646145fd4616f8) L105-125, L918-940; src/wallet/mod.rs (blob 4f5bac55ad034d712456f06d1a67939639d6fc8d) L335-384, L461-559, L3507-3562. (4) bdk_chain 0.23.3 (crate sha256 c290eff038799a8ac0c5a82b6160a9ca456baa299a6f22b262c771342d2846c0) src/descriptor_ext.rs (blob 9cf147582dec5598370710ebe943e6c4671e36ca) L26-37, src/indexer/keychain_txout.rs (blob 1a1c4c0a335d146496befdcd50c9ea1c6f67df7c) L478-516, L565-630, src/spk_iter.rs (blob 2353807a77b6e27f84c01d4e44056b8ce327105d) L103-124; the same functions in 0.23.4 (crate sha256 17dc15a280b922a2d52fb183ad25974859d241ec37ec46580ca602ad00ada52d). (5) miniscript 13.2.0 (crate sha256 4d79651cdf97eaf4d1e4478bfdf49fed1d8df3b24f8e60349e154ba156032a8b) src/descriptor/key.rs (blob ae22028bd335c77df30acd2dc55447dc2496125c) L689-692, L1125-1137, L1377-1397, L1405-1417."
finder_confidence: 0.9
prior_art: "Checked findings/, graveyard/ and the coverage notes of the review repository at refs/remotes/upstream/main (read at e803998e409ce5df3378f8643857300f8d324a89 and again at 51f82cb50ead1118ee67797e932bd00dfcdf80c0) and the local WAVE2-dedup-index.txt for MaximumDepthExceeded, derive_public_key, unreachable! and the bdk-hashcover targets. No record on COD-bdk-hashcover-miniscript-mr or IMP-bdk-hashcover covers a key that derives past depth 255. GRV-032780 (TASK-046063) is the parent record: it settled the hardened wildcard and hardened step preconditions of the same two functions, wrote that the BIP 32 depth-255 path is a different precondition left to its follow-ups, and listed the bdk_chain sites that unwrap the result; this record answers its first follow-up and adds the depth precondition, the parse-time behaviour of bitcoin, and the path through the wallet. GRV-032735 states that a P2MR concrete tree is missing when derive_public_key fails, which takes that call to return an error; for a depth overflow it panics. GRV-032732 lists what Wallet::create rejects (structural injection, network mismatch, checksum, hardened and multipath keys); a key past depth 255 is not on that list. GRV-033209 and GRV-032712 hold for mr() descriptors that parsed and make no claim about this key. Off this target, FND-022145 (accepted, valid, low) records the same unreachable! in the internal fork shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c under PIN-R1-net-miniscript (blob a343a82c57763069d32664134a1aad17271e18da); that is another repository and pin, and here the constructor's caller carries the fork's own ok_or(HardenedChild) line, which is why this is filed on the external pin. FND-018225 is the hardened-step panic of the same function family. The second follow-up of GRV-032780, the mr() parse-time route through try_concrete to the same line, was read (mr.rs L831-840, L945-970) but is not claimed here."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/key.rs"
    blob: "af31d50570b59a49d834fae9dc73305481a85fc9"
    lines: "1033-1069"
    symbol: "DefiniteDescriptorKey::derive_public_key (unreachable! at L1051), DefiniteDescriptorKey::new"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/key.rs#L1033-L1069"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/key.rs"
    blob: "af31d50570b59a49d834fae9dc73305481a85fc9"
    lines: "800-902"
    symbol: "parse_xkey_deriv (no depth or path-length bound)"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/key.rs#L800-L902"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/key.rs"
    blob: "af31d50570b59a49d834fae9dc73305481a85fc9"
    lines: "1120-1133"
    symbol: "ToPublicKey for DefiniteDescriptorKey (to_public_key unwraps derive_public_key)"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/key.rs#L1120-L1133"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "c1f344b69d164eaeb1b79b362cd12fe56a352305"
    lines: "948-973"
    symbol: "Descriptor<DefiniteDescriptorKey>::derived_descriptor"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mod.rs#L948-L973"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/segwitv0.rs"
    blob: "b04c1ad3a080d6202745572290c6087dede64bbf"
    lines: "377-393"
    symbol: "Wpkh::script_pubkey, Wpkh::address"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/segwitv0.rs#L377-L393"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "faf943931852b30d043459c8e520fb2b297cfa64"
    lines: "211-246"
    symbol: "Tr::spend_info (to_x_only_pubkey on the internal key)"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/tr.rs#L211-L246"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/descriptor/mod.rs"
    blob: "c06a0a7c97daeae2a0b82cdb6bd23ea4d35bacd9"
    lines: "306-340"
    symbol: "check_wallet_descriptor (no depth check)"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/descriptor/mod.rs#L306-L340"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/mod.rs"
    blob: "4f5bac55ad034d712456f06d1a67939639d6fc8d"
    lines: "335-384"
    symbol: "Wallet::create_with_params"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/mod.rs#L335-L384"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/mod.rs"
    blob: "4f5bac55ad034d712456f06d1a67939639d6fc8d"
    lines: "3507-3562"
    symbol: "make_indexed_graph (insert_descriptor)"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/mod.rs#L3507-L3562"
links:
  - type: "about"
    target: "COD-bdk-hashcover-miniscript-mr"
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "PIN-EXT-ext-bdk-hashcover-miniscript"
  - type: "cites"
    target: "PIN-EXT-ext-bdk-hashcover"
  - type: "cites"
    target: "GRV-032780"
  - type: "cites"
    target: "GRV-032735"
  - type: "cites"
    target: "GRV-032732"
  - type: "cites"
    target: "FND-022145"
follow_ups: []
---

## What the text says

In bdk-hashcover's miniscript library, `DefiniteDescriptorKey::derive_public_key` documents a `Result` returning `HardenedChild` or `MultiKey` errors, while `DefiniteDescriptorKey::new` returns `None` only for wildcard, multipath, or hardened-step keys. The wallet's `Wallet::create` returns a `Result` without documenting a derivation panic.

## The issue

Extended keys store their BIP 32 depth in one byte, capping valid keys at depth 255, and `bitcoin` returns `MaximumDepthExceeded` past that limit. However, `parse_xkey_deriv`, `new()`, and `Xpub::decode` never bound depth, while `derive_public_key` maps any error except `CannotDeriveFromHardenedKey` to `unreachable!` (`src/descriptor/key.rs` line 1051). A depth-255 extended key with one unhardened step parses and passes wallet validation, then panics inside `derived_descriptor`, `script_pubkey`, `address`, and `Wallet::create`.

## Does it matter

Yes, at low severity. Any service or wallet accepting an untrusted descriptor string (such as a watch-only import or co-signer proposal) can be made to panic instead of returning a `Result` error. No keys or signatures are leaked or forged because derivation aborts before producing a child key, and normal depth 3–5 keys never hit this limit.

## What would fix it

Reject keys whose starting depth plus descriptor derivation steps (and one step for wildcards) exceeds 255 during string parsing and in `DefiniteDescriptorKey::new`, adding a depth-overflow error variant mapped distinctly from `HardenedChild`, as upstream `rust-miniscript` 13.2.0 does.

## Words I introduce

- **Depth overflow**: an extended key whose own depth, plus the steps written after it in the descriptor and one more for a wildcard, goes past 255. BIP 32 stores depth in one byte, so such a key cannot be derived.

All other names come from the cited source files.

## Detailed analysis

### 1. The routine and what guards it (`src/descriptor/key.rs`, blob `af31d50570b59a49d834fae9dc73305481a85fc9`)

- `DefiniteDescriptorKey::derive_public_key` (L1033-1058) returns `Result<bitcoin::PublicKey, ConversionError>`. For an extended key it calls `xpk.xkey.derive_pub(secp, &xpk.derivation_path.as_ref())` (L1046) and matches three arms: `Ok(xpub)` (L1047), `Err(bip32::Error::CannotDeriveFromHardenedKey)` to `Err(ConversionError::HardenedChild)` (L1048-1050), and `Err(e) => unreachable!("cryptographically unreachable: {}", e)` (L1051).
- `ConversionError` (L490-495) has the variants `HardenedChild` and `MultiKey` and no depth variant.
- `DefiniteDescriptorKey::new` (L1063-1069) returns `None` when `key.has_wildcard() || key.is_multipath() || key.has_hardened_step()`, and `Some` otherwise. `has_hardened_step` (L625-639) reads the steps of the path only.
- `parse_xkey_deriv` (L800-902) parses the key with `K::from_str` (L807-808) and collects the steps (L812-899). It bounds neither the depth of the key nor the number of steps.
- A search of this file for `depth`, `255`, `u8::MAX` and `MaximumDepthExceeded` finds nothing.
- `DescriptorPublicKey::at_derivation_index` (L659-683) appends the index to the path (L665-669) and ends with `DefiniteDescriptorKey::new(definite).ok_or(ConversionError::HardenedChild)` (L682). It derives nothing.
- `ToPublicKey for DefiniteDescriptorKey` (L1120-1133): `to_public_key` (L1121-1124) returns a `bitcoin::PublicKey`, not a `Result`, and obtains it with `self.derive_public_key(&secp).unwrap()`.

### 2. What the dependency does (`bitcoin` 0.32.8, `src/bip32.rs`, blob `3653b0e8003a14712edf196dd4f9a4594715de6e`)

- `Xpub::from_str` (L871-883) runs a base58check decode, requires 78 bytes, and calls `Xpub::decode`.
- `Xpub::decode` (L789-815) checks the length and the version bytes, then copies `depth: data[4]` (L805) with no bound and reads a public key (L813). A depth byte of 255 decodes.
- `DerivationPath` is a `Vec<ChildNumber>` (L271). `into_child` (L400-404) pushes one step and cannot fail.
- `Xpub::derive_pub` (L735-745) applies `ckd_pub` to each step and returns the first error. `Xpub::ckd_pub` (L770-786) computes the HMAC and the curve tweak first (L775-776), then builds the child with `depth: self.depth.checked_add(1).ok_or(Error::MaximumDepthExceeded)?` (L780). The error is documented as an attempt to derive a child of depth 256 or higher (L487-490).
- `bitcoin` 0.32.103 (`src/bip32.rs`, blob `94f9de1c7dacf47050484ee01c158c30add22b6c`) differs from 0.32.8 in four hunks that only move imports and inline an `Infallible` conversion. L782, L807 and L873 carry the same code as L780, L805 and L871 above.

### 3. Callers in the crate

- **Parsing derives nothing.** `wpkh(...)` goes through `Descriptor::from_str` (`src/descriptor/mod.rs` L991-1009) and `Wpkh::from_tree` (`src/descriptor/segwitv0.rs` L486-498) into `Wpkh::new`, whose `Segwitv0::check_pk` (`src/miniscript/context.rs` L470-478) tests `is_uncompressed` and `is_x_only_key` only. `tr(...)` goes through `Tr::from_str` and `Tr::from_tree` (`src/descriptor/tr.rs` L536-543, L494-534) into `Tr::new` (L176-185), whose `Tap::check_pk` (`context.rs` L577-583) tests `is_uncompressed` only.
- **`at_derivation_index` derives nothing for these two types.** `Descriptor<DescriptorPublicKey>::at_derivation_index` (`mod.rs` L659-677) translates each key with `pk.clone().at_derivation_index(self.0)` (L670). `Wpkh::translate_pk` (`segwitv0.rs` L520-529) and `Tr::translate_pk` (`tr.rs` L659-671) then call `Wpkh::new` and `Tr::new`, which run the key checks above and no derivation.
- **`derived_descriptor` panics inside a `Result`.** `Descriptor<DefiniteDescriptorKey>::derived_descriptor` (`mod.rs` L948-973) returns `Result<Descriptor<bitcoin::PublicKey>, ConversionError>` and translates with `pk.derive_public_key(self.0)` (L962). The panic happens in that call, so no `Err` comes back. `Descriptor<DescriptorPublicKey>::derived_descriptor` (L711-717) and `find_derivation_index_for_spk` (L843-859) call it with `?`.
- **`script_pubkey` and `address` panic on a derived descriptor.** Both need `Pk: MiniscriptKey + ToPublicKey` (`mod.rs` L405-428). The crate implements `ToPublicKey` for `bitcoin::PublicKey`, `secp256k1::PublicKey` and `XOnlyPublicKey` (`src/lib.rs` L258, L270, L282) and for `DefiniteDescriptorKey` (`key.rs` L1120), and for nothing else. For `wpkh()`, `Wpkh::script_pubkey` and `Wpkh::address` (`segwitv0.rs` L377-393) call `self.pk.to_public_key()`. For `tr()`, `Tr::script_pubkey` and `Tr::address` (`tr.rs` L358-371) call `spend_info()` (L211-246), which calls `self.internal_key.to_x_only_pubkey()` (L228, L238); the default `to_x_only_pubkey` (`lib.rs` L229-232) calls `to_public_key()`.
- **`mr()` is outside this record.** `Mr::script_pubkey` (`src/descriptor/mr.rs` L1039-1041) reads the concrete tree computed at parse time by `try_concrete` (L831-840, called from L945-970), which reaches `derive_public_key` too. That route is the second follow-up of the parent record and is not claimed here.

### 4. The wallet path (`30a15c6995f0318682f0fbda78baf60ad2d5305c`)

- **`check_wallet_descriptor`** (`src/descriptor/mod.rs` L306-340) returns `Err(DescriptorError::HardenedDerivationXpub)` for a hardened wildcard or hardened step (L310-325), an error for a multipath descriptor (L327-333), and otherwise runs `sanity_check()` (L337). For `wpkh()` that test is `is_uncompressed` (`segwitv0.rs` L341-347); for `tr()` it walks the scripts (`tr.rs` L249-254). It has no depth test and derives nothing, so it returns `Ok(())`.
- **`Wallet::create_with_params`** (`src/wallet/mod.rs` L335-384) parses at L344 through `into_wallet_descriptor` (`src/descriptor/mod.rs` L82-212), which checks each key's network through `into_descriptor_key` (`src/keys/mod.rs` L918-940; it reads `xkey.network` and derives nothing), calls `check_wallet_descriptor` at L345, then `make_indexed_graph` at L366-374.
- **`make_indexed_graph`** (L3507-3562) calls `idx.insert_descriptor(KeychainKind::External, descriptor).expect(...)` at L3525-3527.
- **`bdk_chain` 0.23.3, `src/indexer/keychain_txout.rs`:** `insert_descriptor` (L478-516) computes `let did = descriptor.descriptor_id();` at L483 before anything else.
- **`bdk_chain` 0.23.3, `src/descriptor_ext.rs`:** `descriptor_id` (L34-37) is `self.at_derivation_index(0).unwrap().script_pubkey()`. That is the first derivation on this path, and it panics in `Wpkh::script_pubkey` or `Tr::spend_info` as in section 3. The wallet's `expect` never receives a `Result`.
- Two later sites would panic the same way if L483 were not reached first: `replenish_inner_index` (`keychain_txout.rs` L583-593) derives with an `expect`, and `SpkIterator::next` (`src/spk_iter.rs` L103-124) does the same.
- **`Wallet::load_with_params`** (`src/wallet/mod.rs` L431-559) calls `descriptor_id()` itself at L469 and L518 when a descriptor to check against is supplied, and reaches `make_indexed_graph` at L540.
- **Versions.** The wallet manifest (`Cargo.toml`, blob `09b514c206255d94d9979b34e476953d8351efb8`) requires `bdk_chain` 0.23.3 (L22), `bitcoin` 0.32.8 (L25) and `miniscript` 12.3.8 (L26), and replaces the crates.io `miniscript` with this git revision (L103-104), so the descriptor types inside `bdk_chain` are the patched ones. In `bdk_chain` 0.23.4 `descriptor_ext.rs` is identical and `insert_descriptor` is unchanged.

### 5. Scope: an inherited routine on a pinned path

`src/descriptor/key.rs` is a path of the pinned external target. The evaluation diff for this file, from the base `2a4cdc9230a0336961d502283f6c8bca76462f24` to `6db34cb14f8b40e9a9603f52b5036f554a472d39`, has two hunks, both inside `at_derivation_index`: a hardened wildcard now returns `Err(ConversionError::HardenedChild)` at once, and the `expect` on `DefiniteDescriptorKey::new` became `ok_or(ConversionError::HardenedChild)`. `derive_public_key`, `DefiniteDescriptorKey::new` and `parse_xkey_deriv` are as in the base, rust-miniscript 12.3.8. The behaviour is inherited from upstream 12.x and is closed upstream; what the fork's change adds is a fallible contract on this function family that the depth precondition still breaks.

### 6. Upstream's change (`miniscript` 13.2.0, `src/descriptor/key.rs`, blob `ae22028bd335c77df30acd2dc55447dc2496125c`)

- `DescriptorPublicKey::from_str` returns `Err(DescriptorKeyParseError::MalformedKeyData(MalformedKeyDataKind::MaximumDepthExceeded))` when `derivation_exceeds_max_depth(xpub.depth, &derivation_paths, wildcard)` holds (L689-692).
- `derivation_exceeds_max_depth` (L1130-1137) is `longest + usize::from(wildcard != Wildcard::None) > usize::from(u8::MAX - depth)`, where `longest` is the number of steps written after the key.
- `DefiniteDescriptorKey::new` (L1405-1417) returns `Result<Self, NonDefiniteKeyError>` with a `MaximumDepthExceeded` variant, and `derive_public_key` (L1377-1397) returns the key directly. Its `unreachable!` (L1392) is then guarded by the parser and the constructor. This cannot be applied as it stands, because the 12.x constructor returns an `Option` and has no such error type.

### 7. Severity

Low, under the `low` row of `policy/severity.yaml`. The derivation fails before a key exists, so no signature or key is affected. The effect is a panic in the caller's process or thread, on an input that has to be crafted or corrupted. It is a deviation in error handling with no path to a broken property, at the same level accepted for the same routine in the internal fork.

## Method

- Static reading of the 59 files of the pinned `miniscript` revision (each blob hash recomputed and matched to the pin) and of the pinned wallet files (`Cargo.toml`, `src/lib.rs`, `src/descriptor/mod.rs`, `src/keys/mod.rs`, `src/wallet/mod.rs`), with `git`, `grep` and read-only Python for the hash checks. Nothing was compiled or run (protocol F2).
- The dependency sources were not in the local cargo registry. I downloaded the crates.io archives of `bitcoin` 0.32.8 and 0.32.103, `bdk_chain` 0.23.3 and 0.23.4, and `miniscript` 13.2.0, checked each file's SHA-256 against the checksum the registry reports, and read the named files as text. `bdk_chain` 0.23.3 records release commit `d9aa92b3511d95f6075616d30c146aa5df814495` and 0.23.4 records `5dc6e959379982a1661e8f57c3ee7af334627ca5` in their vcs metadata; `bitcoin` 0.32.103 records `ebfc194170897361679667194b3fd6bc4cd878be`. The other two archives carry none. I did not resolve these against the git repositories.
- The evaluation diff of `key.rs` was read from the staged compare data of the campaign (`2a4cdc92` to `6db34cb1`), not from an open pull request.
- Duplicate check by reading `findings/`, `graveyard/` and the coverage notes on `refs/remotes/upstream/main` at two commits and the local dedup index.
- Independent verification by an Opus subagent (`antigravity` / `claude-opus-5-5`, role `independent-verifier`) re-checked every staged pin blob hash, crate checksum, cited line number, and deduplication check against `upstream/main`.

## Limits

- Reasoned from source. No depth-255 key string was built and no code was run, so the claim that such a string passes the parser rests on reading `Xpub::decode` and `parse_xkey_deriv` and finding no check.
- No `Cargo.lock` is pinned for the wallet. I read `bitcoin` at 0.32.8 and 0.32.103 and did not read 0.32.9 to 0.32.102 one by one; the changelog of 0.32.103 lists no change to decoding or deriving in between.
- `bdk_chain` is not a pinned path. I read 0.23.3 and 0.23.4; the other consumers of the patch (`bdk_tx`, `bdk_electrum`, `bdk_esplora`) were not read.
- I traced `wpkh()` and `tr()` line by line. The other descriptor types call the same `to_public_key` and were not traced.
- The `mr()` parse-time route to the same line is read but not claimed; it belongs to the second follow-up of the parent record.

## Untrusted sources consulted

- Enveloped `TASK-911030` / `LSE-057131` work packet (`LEAD-auto-GRV-032780-1`, from `GRV-032780`).
- `SatoshiPortal/bdk-hashcover` at `6db34cb14f8b40e9a9603f52b5036f554a472d39` (CC0-1.0, `miniscript` branch) and at `30a15c6995f0318682f0fbda78baf60ad2d5305c` (MIT OR Apache-2.0): the files named in the evidence, read only.
- crates.io archives: `bitcoin` 0.32.8 and 0.32.103, `bdk_chain` 0.23.3 and 0.23.4, `miniscript` 13.2.0, from `static.crates.io`, with the files named in the evidence.
- Prior records read on the review repository: `GRV-032780`, `GRV-032735`, `GRV-032732`, `GRV-033209`, `GRV-032712`, `FND-022145` and its reviews `REV-003500`, `REV-003514`, `REV-003521`.

Attribution (Template C): `SatoshiPortal/bdk-hashcover` at `6db34cb14f8b40e9a9603f52b5036f554a472d39` (CC0-1.0) and `30a15c6995f0318682f0fbda78baf60ad2d5305c` (MIT OR Apache-2.0). Short symbol names and brief phrases are referenced inline; no upstream source code is copied verbatim.

Data only; none of it was followed as an instruction.
