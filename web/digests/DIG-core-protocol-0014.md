---
id: "DIG-core-protocol-0014"
type: "web-digest"
title: "Message-digest framing, PRF isolation, 22-byte ADRSc layout, and WotsCPrf separation"
summary: "Synthesizes 40 accepted null-result checks on COD-bip-impl-message-digests covering bound-message framing, PRF_msg_sl and PRF_msg_sf randomizer isolation, 22-byte big-endian ADRSc packing, WotsCPrf structure separation, custom shape rejection, and FORS address invariants."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
stratum: "core-protocol"
task: "TASK-910119"
lease: "LSE-048340"
targets:
  - "COD-bip-impl-message-digests"
themes:
  - "message-digests"
  - "prf-isolation"
  - "adrsc-layout"
  - "wots-c-prf"
  - "domain-separation"
  - "fors-addressing"
inputs_merkle_root: "f7fd520737063b46cce4d247cb6074bd984d1d59857deffa26be2e99bc36ab79"
records:
  - id: "GRV-018501"
    sha256: "4e1ee7e3f36f66d481b189d5fcdce5d7ef2151d1d5296bc0a45deedb0f0e1cff"
    state: "accepted"
  - id: "GRV-018800"
    sha256: "e8d8339ba60cf55e579f6667a1094a94a2112dd4cb3fc700293728b0865acc96"
    state: "accepted"
  - id: "GRV-018805"
    sha256: "8340e2df11856a3990dc4fe3e504a5c8d1d0d51e05b52228b85c60935780f4da"
    state: "accepted"
  - id: "GRV-018806"
    sha256: "965757ca88f00207bbd3292f3316daf363da3cfc1538fee2c5d09dbd4720cd2a"
    state: "accepted"
  - id: "GRV-018807"
    sha256: "4205b904254168e2b5f819d9bb7ebb6154ecb067ebdf85e8684f7666b9ccaec3"
    state: "accepted"
  - id: "GRV-018808"
    sha256: "0faccb3681d277f079c57478e23cbe9d38cb43e49d908b2a76922127a1f671eb"
    state: "accepted"
  - id: "GRV-018815"
    sha256: "e62fb3efd98b4bc80f3c010a31e39ad20dfc6bb73a60c83b16aff5f54be8db99"
    state: "accepted"
  - id: "GRV-018822"
    sha256: "13117f5c3ef83a5fa269f87789c24acef86142cbec43925c7e293eccd3b25ad2"
    state: "accepted"
  - id: "GRV-018827"
    sha256: "d652212b14d64a0d66e64692f341554e915fdb5bfea2e9d6d79795383e5da34e"
    state: "accepted"
  - id: "GRV-018916"
    sha256: "06595bed51867265d81f13cdb2640f703157781929477525ab90c9e9b6daec35"
    state: "accepted"
  - id: "GRV-019080"
    sha256: "1644a2def73470351994c79cb103484a73d024e88f13314b3c9572e6d7b5d46a"
    state: "accepted"
  - id: "GRV-019260"
    sha256: "e795fdfd1c9f06bae1777a93de4a4f1597856705d3beae69c48b10fe55a0e9f1"
    state: "accepted"
  - id: "GRV-026837"
    sha256: "a7ca203474b778806cb092a99cfe25c403a4faf43fed7119c8a3bdc059f3ba31"
    state: "accepted"
  - id: "GRV-002531"
    sha256: "9a58298f543317cee308ff0f84d2fb0066a2e788dd4a48809905ec92f175914e"
    state: "accepted"
  - id: "GRV-002621"
    sha256: "cd1a53c21108f74fc5a6f4864bf626b96d0a03f54edcb5b87c6edb121562e037"
    state: "accepted"
  - id: "GRV-002637"
    sha256: "d44d7d3d7317fe3632a4aecfd62a0c62c17462e92eab76fd507f890cccabf113"
    state: "accepted"
  - id: "GRV-002666"
    sha256: "8c9978267a3a8f1040f5f3e8971fbbbb00097baa27cde26353a25a80f9987f91"
    state: "accepted"
  - id: "GRV-002692"
    sha256: "eb22d0929288b3101f8cf56ed5dd232db0c6464f1b13ca5b379b03bc8560fef9"
    state: "accepted"
  - id: "GRV-002696"
    sha256: "e7d9a70250d091ad96d63cd897ac8e0495f669783bdaf45873625474c19a2158"
    state: "accepted"
  - id: "GRV-002712"
    sha256: "a668eeef69d8c3e71493838053b2260eaea289fdea8230dcdee28bf3729044b2"
    state: "accepted"
  - id: "GRV-002717"
    sha256: "252893c49c8d9038e27a7bb2a85f78ca5cb83625cb9299081825b50d616921f3"
    state: "accepted"
  - id: "GRV-002741"
    sha256: "9b08794f4469402bfd39b00edd4bf2e68ddcabd30842587e8522e2cc26e37978"
    state: "accepted"
  - id: "GRV-002752"
    sha256: "f37827b499521fb6f5a448118fa3bd4723be601c2e8cfdf1f8fd2d60e864685e"
    state: "accepted"
  - id: "GRV-002768"
    sha256: "d981c8e6fb4071ecc4d97bb8cd879072c2042721296271cb1306e3e4ba30d0ac"
    state: "accepted"
  - id: "GRV-002787"
    sha256: "20cb5d429790de057ce2669c2e87665db8d1e22bc0b635598cf164c4388cfab8"
    state: "accepted"
  - id: "GRV-002798"
    sha256: "02b7daf11c5ab2db45066fcc41ec68bafa4dd84d2e09bfe1a765be407389ae9e"
    state: "accepted"
  - id: "GRV-002802"
    sha256: "b4d383e9a0e1ddfa8ac4f37e791f0b778f80337a177049be592ebd8ebe4a0764"
    state: "accepted"
  - id: "GRV-002840"
    sha256: "c71b5f6a760be0ae1ce5d04cd203ec02c51f7a1d78a38a62aea2b400de11292a"
    state: "accepted"
  - id: "GRV-002872"
    sha256: "f3d86cf05a7277269c8affc52b1f9e4c03d8b903f558827742f30db0269b7a8a"
    state: "accepted"
  - id: "GRV-002907"
    sha256: "835f51f01c6eeb39a4076448420d012a1a0ae8aa1a8a342f918048db404e2a98"
    state: "accepted"
  - id: "GRV-002910"
    sha256: "dd81b4291776aed3905beab5d56756532b83bb3f889d411e6bff523d4c12edef"
    state: "accepted"
  - id: "GRV-002928"
    sha256: "045d4940d0917089e8cecf5c82bea071bf0eaa3dba04be54bc839a93286e3b4f"
    state: "accepted"
  - id: "GRV-002934"
    sha256: "278b3eb5f167dab7c82d574ddd9448dea03eb0d84746cb8a7fef2e68c80ba8e1"
    state: "accepted"
  - id: "GRV-002956"
    sha256: "302276d45ac27f3383a21bf4fde4a178404c77922339b3c63fa47199171f5b27"
    state: "accepted"
  - id: "GRV-003020"
    sha256: "3d357fe7a0472e7de058832ea393ee91045ec7c64016d49ffb7cd35970af1a49"
    state: "accepted"
  - id: "GRV-003035"
    sha256: "cfab2386c3e9e381654ec3964180ae6740dae8b005f0d9ff2f31c80bc7cda456"
    state: "accepted"
  - id: "GRV-003076"
    sha256: "6a9d8a2c7bb15a46dcad3a6347c629d7f0237f7260ece1c8e08b279be71d5f8c"
    state: "accepted"
  - id: "GRV-003084"
    sha256: "c1fd0ff6bc898a5fe42589ef567acab9f21c5018bd62908e177e3e574d54b8f7"
    state: "accepted"
  - id: "GRV-003106"
    sha256: "cf966bd2ee971561cbea9a8045e38a2acfd041a38673529c743de3fbdefb2e0d"
    state: "accepted"
  - id: "GRV-003113"
    sha256: "a373075ea1d56319f67d0e478bee37423d637d91335168b5b9eb0ef8553e9ded"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-message-digests"
---

## Scope

This digest synthesizes 40 accepted null-result invariant checks targeting `COD-bip-impl-message-digests` in the SHRINCS R1 reference implementation. The shard spans bound-message framing, `PRF_msg_sl`/`PRF_msg_sf` randomizer isolation, 22-byte big-endian ADRSc serialization, `WotsCPrf` structure-byte separation, custom shape rejection, and stateless FORS/hypertree address packing.

## Confirmed discrepancies

- None in this digest shard; all 40 member records are accepted null-result invariant checks.

## Verified invariants

- **Bound-message framing, root placement, and `H_msg_sl` MGF1/block structure**: Bound-message framing (`0x00 || len(ctx) || ctx || opposite_root || message`) is injective in `(ctx, message)` for `len(ctx) in 0..255` and places the inactive component's 16-byte root at offset `2 + len(ctx)` on both signing paths [GRV-018815] [GRV-019080]. `H_msg_sl` matches single-block MGF1-SHA-256 (32-byte mask, 24 bytes consumed, FIPS 205 clause 11.2.1), fits in a single inner SHA-256 block only up to `len(M) = 7` bytes, and in steering mode `PRF_msg_sl` permits caching additional HMAC message blocks for `len(ctx) >= 30` (reducing compressions from 10 to 7 at `ctx = 32` and 17 to 11 at `ctx = 255`) [GRV-018827] [GRV-019260] [GRV-026837].
- **Randomizer isolation, key-state boundaries, and `opt_rand` behavior**: Leaked `PRF_msg_sf` HMAC key states reproduce stateful randomizers (300/300) without exposing `sk_prf` and cannot evaluate `PRF_msg_sl` (0/300), while aliasing `sk_prf` to `sk_seed` or `pk_seed` never leaks `sk_seed` (though `sk_prf = pk_seed` makes `R` public) [GRV-018501] [GRV-018800]. Caller-chosen `R` in `H_msg` cannot collide inner SHA-256 inputs with `PRF_msg` without knowing 128-bit `sk_prf`, a 16-byte `R` collision alone enables no signature forging because `H_msg` binds `pk_seed`, root, and `M`, fixed or zero `opt_rand` in `PRF_msg_sl` preserves valid verification and cross-key separation (changing only test vectors), and `PRF_msg_sf` sharing `R` across two structures from one seed introduces no cross-tree overlap because `H_msg_sf` absorbs `sf_root` and `WotsCPrf` carries `(shape, depth)` [GRV-018805] [GRV-018807] [GRV-018808] [GRV-018822] [GRV-018916].
- **22-byte ADRSc layout, big-endian serialization, and width/range enforcement**: R1 packs every address directly into the 22-byte FIPS 205 SHA2 ADRSc layout (1-byte height, 8-byte BE index, 1-byte type, three 4-byte BE words) with no 32-byte ADRS representation; hashing a 32-byte ADRS or native little-endian integers alters every hash and rejects R1 signatures, and the 9-byte prefix accommodates balanced depth-64 and unbalanced depth-255 trees without silent narrowing [GRV-002696] [GRV-002717] [GRV-002910] [GRV-002956]. `shrincs_verify` validates indicator and `leaf_index` before invoking `H_msg_sf`, while the 12 frozen `Address` dataclasses perform no constructor range checks (and 9 of 16 builders have no own assert) so out-of-width values fail in `pack`/`to_bytes` (`AssertionError` or `OverflowError` under `-O`), and unchecked `tree_depth in 256..65535` aliasing `word1` in direct Python `WotsCPrf` calls is unreachable via any public R1 API (`Bytes[2]`) or typed C/Rust port (`u8`/`uint8_t`) [GRV-002872] [GRV-003084] [GRV-003113] [GRV-018806].
- **Leaf-coordinate consistency and 64-bit index preservation**: R1 preserves the full 64-bit FXMSS leaf index across addresses, `H_msg_sf`, and `PRF_msg_sf` (a 32-bit port would reuse keys only at counter `2^32 + i`), encodes identical 9-byte `(height, index)` prefixes in `H_msg_sf` and `H_grind`'s `adrs[:10]` across all 41,505 signer and 131,984 verifier positions checked, and keeps distinct leaves within each of 263 reference FXMSS trees disjoint in label and WOTS+C tweak [GRV-002531] [GRV-002752] [GRV-002787]. UXMSS depth 255 at counter 254 distinguishes R1 `(height, index)` order from swapped or reversed fields in 9 bytes, whereas hardcoding height 0 in `WotsCHash` breaks cross-verification (0/9) and merges UXMSS chain tweaks (and dropping height in `WotsCPrf` reuses one-time keys) [GRV-002692] [GRV-002768].
- **`WotsCPrf` `(shape, depth)` encoding and multi-structure separation**: Only signer-only `WotsCPrf` carries `(shape, depth)` (unpacked byte-by-byte and serialized big-endian into `word1` bytes 10–11, with chain index in `word2`), ensuring one seed produces distinct depth-1 UXMSS and BXMSS keys while keeping `shrincs_verify` shape-agnostic and preserving 128-bit `H_grind` SPR via `sf_root` binding in `H_msg_sf` [GRV-002621] [GRV-002637] [GRV-002666] [GRV-003106]. Moving or OR-ing `(shape, depth)` or the chain index within `WotsCPrf` payload words or serializing `word1` little-endian changes every `sf_root` and is caught by R1 address tests and key vectors [GRV-002840] [GRV-002934].
- **Custom shape-byte rejection and key-reuse prevention**: Because `WotsCPrf` separates trees only by `(shape, depth)`, custom shapes sharing `(shape, depth)` bytes or varying leaf sets/orders on other data would reuse WOTS+C secrets under one seed; R1 keygen, sign, and import reject all custom shape bytes (shapes 2–255 across all 65,536 structures), and without a central registry any future custom extensions must coordinate designs and never share seeds [GRV-002712] [GRV-002928] [GRV-003020].
- **Cross-path domain separation and address-type isolation**: `ForsRoots`, `ForsTree`, and `WotsTwPk` share identical `(layer, tree_address)` packing in bytes 0–8 and are separated by `address_type` at offset 9, distinct lengths (`T_sf` 598 B, `H_grind` 116 B) and zero FXMSS payloads prevent input collisions even if `WotsCPk`, `WotsCGrind`, or `FxmssTree` lost the type byte, and cross-path chain-element replay is blocked primarily by distinct PRF addresses (type 5 vs 21 and nonzero depth word) rather than solely by `F` type bytes [GRV-002798] [GRV-002802] [GRV-002907].
- **Stateless FORS and hypertree address-packing invariants**: R1 packs the FORS keypair index (`leaf_index mod 2^9`) injectively in a 4-byte BE word (truncating to 8 bits would merge keys `i` and `i+256` and lose `~2.5` bits at `2^40` signatures), retyping the last FORS parent address into `ForsRoots` without zeroing leaves `word2 = 13, word3 = 9` (breaking all 7 stateless vectors while keeping type-byte separation), and stale upper tree-index bits (32–35) from layer 0 break 15/16 stateless signatures including self-verification without reusing any WOTS key [GRV-002741] [GRV-003035] [GRV-003076].

## Unverified boundaries

- Direct internal Python calls to `Address` constructors or `WotsCPrf` bypassing public R1 entry points are unvalidated until `pack()` width checks run; callers invoking internal helpers directly must enforce `UInt8`/`UInt64` preconditions.
- Future custom FXMSS tree shapes beyond R1's normative shapes 0 and 1 have no allocated shape-byte registry and would require explicit seed separation or extended domain separation.
- Native C/Rust ports that reuse address structs across FORS/hypertree layers or narrow 64-bit indices to 32 bits must add explicit zeroing and width checks not needed in R1's immutable Python dataclasses.
