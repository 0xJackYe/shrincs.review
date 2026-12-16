---
id: "DIG-core-protocol-0016"
type: "web-digest"
title: "Core protocol digest: 22-byte SHRINCS addresses (ADRS), type separation, and WotsCPrf binding (38 accepted, 2 rejected)"
summary: "Synthesizes 38 accepted null results and 2 rejected members (GRV-010731, GRV-021580, excluded from verified claims) on reference 22-byte SHRINCS addresses (Address.pack, 12 subclasses): layout and shape-specific index bounds, ADRS[9] type separation, WotsCPrf binding, mutable ports, vectors."
authors: [18007747]
agent:
  tool: "opencode"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-16"
baseline: "R4"
license: "MIT"
stratum: "core-protocol"
task: "TASK-910207"
lease: "LSE-048970"
targets:
  - "COD-bip-impl-r1-addresses"
  - "CON-adrs"
  - "SPC-adrs"
  - "COD-bip-impl-r1-fxmss-node"
  - "COD-bip-impl-r1-tweaked-hashes"
  - "SPC-tweakable-hash"
  - "COD-bip-impl-slh-dsa"
  - "COD-bip-impl-sf-leaf-select"
  - "COD-bip-impl-shrincs-keygen"
  - "COD-bip-impl-shrincs-sign"
  - "COD-bip-impl-shrincs-verify"
  - "COD-bip-impl-r1-xmss"
  - "COD-bip-impl-r1-wots-tw"
themes:
  - "adrs-layout"
  - "type-byte-separation"
  - "wots-c-prf-binding"
  - "prf-disjointness"
  - "mutable-buffer-zeroing"
  - "index-vector-coverage"
inputs_merkle_root: "973b26a1b2193dad93f04cb6c8876296e5ad4347638ea1833d70dcf05d40c345"
records:
  - id: "GRV-005828"
    sha256: "4a624eda7885a6e848518cdfc8a5fa5e206e88c8f44dc112dbd6cd4f29769655"
    state: "accepted"
  - id: "GRV-006548"
    sha256: "2137113822b180a13d5e31c25be0a4def747a97ad3cd3f353ed24187fcdafab4"
    state: "accepted"
  - id: "GRV-006656"
    sha256: "ed0b5c92ec8b46367ca11857a6293b366f57673275c9745964dc3fd3819a2c68"
    state: "accepted"
  - id: "GRV-007480"
    sha256: "051f3d6ad2155c79fad2b0c28219f47938eede971fcbe8f9e72db3839c39a9e3"
    state: "accepted"
  - id: "GRV-009454"
    sha256: "25a989b69610797510587d2252ac60f098a07a6136e87c866e99b2034391461d"
    state: "accepted"
  - id: "GRV-009782"
    sha256: "c78c56f9bb6c7a85cff4e7efa1b45c019e69c3212b097ae7a39488557068a60a"
    state: "accepted"
  - id: "GRV-009784"
    sha256: "7f42532842b84d016beb15ddb602dbac5504184bac8cbfe8d850de457edd03e7"
    state: "accepted"
  - id: "GRV-010222"
    sha256: "9a7c8bdb18a1187b92e114c2fda31abd84e210d9203a36d64c27a2416c7ebc77"
    state: "accepted"
  - id: "GRV-010312"
    sha256: "94780dcf6863d08a9389ab7d3c91505ab53243c6d069ca7c5cc9d2fe2031272a"
    state: "accepted"
  - id: "GRV-010592"
    sha256: "6c2773c6b93a2d8b83fec799b0c859998c375910916d410454baa87207a8b6be"
    state: "accepted"
  - id: "GRV-010610"
    sha256: "ca6159c81a8972f38a294dec4c38e1bc6c3c3f19c0da5692867ecad6bee08362"
    state: "accepted"
  - id: "GRV-010616"
    sha256: "eb1021ee4c6f248eb29a6e6d0fdf62f88a289c5ecc52e8fcb0cd2f89433452e8"
    state: "accepted"
  - id: "GRV-010681"
    sha256: "11e53278c58502f7c40ad3d5eeaa611ca5dae856335858feab0361027372eb21"
    state: "accepted"
  - id: "GRV-010724"
    sha256: "f5b9a07f8f8ca7fc2bc7ece7bdbe4d6d9d73ab996353b506e607acf4b0f91534"
    state: "accepted"
  - id: "GRV-010731"
    sha256: "5f4d88700e17549b55db9dddf0ca101cb6dfb3be7fa6c0891f933cf6df339baf"
    state: "rejected"
  - id: "GRV-010757"
    sha256: "cb8fac5ecd2e4739229582aa4a342e13b3abb9294372d0008e2e70e0095a7b5b"
    state: "accepted"
  - id: "GRV-010843"
    sha256: "463cb35813aa9bb4009458f0362dc450f3ca9bb6465c83117e45f8a49ce59f02"
    state: "accepted"
  - id: "GRV-010859"
    sha256: "911d619edecfa9ae62e93639a69b942e8638f46ed8ab998fc8ce5a4a314b378f"
    state: "accepted"
  - id: "GRV-010891"
    sha256: "8ba1befcadece3f397d9f4a08786d6e508332116b3016ed9e4ae39df344f46f8"
    state: "accepted"
  - id: "GRV-010968"
    sha256: "3e9559c8e34b7df5d92375a30aebadfdd56d76d6755f0b45cf975ff547da8c09"
    state: "accepted"
  - id: "GRV-011117"
    sha256: "4574ed7c8517c7fb9f5d5376ef07844e4dbcf94acbb0e41f5346b93879ec7a4c"
    state: "accepted"
  - id: "GRV-011709"
    sha256: "52a112a695eb53082dd2dba31cd5e7d2c8390b47a08161169936a9631b23bcbf"
    state: "accepted"
  - id: "GRV-018248"
    sha256: "37f40590160aa9c095986bbefec52aac0f6ed7e1bb1e5fa560c383047e978d35"
    state: "accepted"
  - id: "GRV-018854"
    sha256: "9f1b9c395661ffab3edfd42abdf9f326291cd18fe4c49c49e9841f0377feed13"
    state: "accepted"
  - id: "GRV-018878"
    sha256: "a308488e5b4f9636dfcb3488276e804be4c44605ba69b19eb5048873673abc5c"
    state: "accepted"
  - id: "GRV-018905"
    sha256: "a9461a86d6b91f7cdac1127a284dd6b2fd98623d0679169d5b6fcf0a6156a58c"
    state: "accepted"
  - id: "GRV-018906"
    sha256: "83a0593a7d787fc1443aea7f8c8769b54b08d7f9b1e180f7d5ce9eae1f283989"
    state: "accepted"
  - id: "GRV-018952"
    sha256: "e3c99574b6d2f1011c43e48b88542d4f8551a1f46cde7419ab5833a89af7fd40"
    state: "accepted"
  - id: "GRV-019013"
    sha256: "05452ec47d88e05157c6efd48d139de9c9d41640b6e16b8eb4b17003b9123243"
    state: "accepted"
  - id: "GRV-019017"
    sha256: "f9f34f3399a27ba50c2dab5c0057172293da9ba7b2c27b8c35abfe69bbf7d0ad"
    state: "accepted"
  - id: "GRV-019035"
    sha256: "1b46c0bf07ea856c8f7392c9971a7746834bd56a9b9c8831262e347b618f69f2"
    state: "accepted"
  - id: "GRV-019045"
    sha256: "59744f0e9c11a5d614aaa5bdd2caa3c6ac4dbb92b6a6ccc0db99c57a92150e2d"
    state: "accepted"
  - id: "GRV-019332"
    sha256: "122ce7936fb77b3d1bbe7f6db1d0e15ca0d021838477296462269866ddfc0d37"
    state: "accepted"
  - id: "GRV-019347"
    sha256: "a703c458b78ef0915f9d030f3a8da94d730f9c2bcd0ec36138b7a56ee4df67e3"
    state: "accepted"
  - id: "GRV-019679"
    sha256: "25dab851ae831b63a402206704c1c3e056be05ab9035fc7d8c77ddf8d42d3591"
    state: "accepted"
  - id: "GRV-019722"
    sha256: "576d5ea895cd61550a7a23d563711602f8446ee4f200341fcbc6a325dea5a5e5"
    state: "accepted"
  - id: "GRV-019796"
    sha256: "96db8f6ed5ad0370ece4fddd3fe7de37b26996f8a43ab3d770cc42c55ee0cd5c"
    state: "accepted"
  - id: "GRV-019993"
    sha256: "9f94ba46e9a280d58cf165cc7de7e859b6ac16df6f9a5b4ef322194986ef4aa7"
    state: "accepted"
  - id: "GRV-021580"
    sha256: "166d942116f5ffad726852e90916726887ec97383222add1b189ba0e9b1d3881"
    state: "rejected"
  - id: "GRV-021617"
    sha256: "d8bc4d32d084b8df2d3084984191fffe1732d3162bc69ae8eb67bf921aa58c9c"
    state: "accepted"
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "100-168"
    symbol: "FXMSS/SLH-DSA index bounds, shape constants, and 12 ADRS type constants"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L100-L168"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "255-368"
    symbol: "Address.pack and all 12 concrete Address subclasses"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L255-L368"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1938-1970"
    symbol: "shrincs_verify stateful index width decoding and range guard"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1938-L1970"
  - pin: "PIN-R4-bip-vectors"
    path: "tools/gen_test_vectors.py"
    blob: "2dfbbec79496aa958a73889410961f10d1c263a5"
    lines: "26-167"
    symbol: "KEYGEN_TEST_VEC_INPUTS and SIGNATURES_VALID_TEST_VEC_INPUTS"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/tools/gen_test_vectors.py#L26-L167"
links:
  - type: "about"
    target: "COD-bip-impl-r1-addresses"
  - type: "about"
    target: "CON-adrs"
  - type: "about"
    target: "SPC-adrs"
  - type: "about"
    target: "COD-bip-impl-r1-fxmss-node"
  - type: "about"
    target: "COD-bip-impl-r1-tweaked-hashes"
  - type: "about"
    target: "SPC-tweakable-hash"
  - type: "about"
    target: "COD-bip-impl-slh-dsa"
  - type: "about"
    target: "COD-bip-impl-sf-leaf-select"
  - type: "about"
    target: "COD-bip-impl-shrincs-keygen"
  - type: "about"
    target: "COD-bip-impl-shrincs-sign"
  - type: "about"
    target: "COD-bip-impl-shrincs-verify"
  - type: "about"
    target: "COD-bip-impl-r1-xmss"
  - type: "about"
    target: "COD-bip-impl-r1-wots-tw"
---

## Scope

This digest synthesizes 40 merged `core-protocol` null-result records (38 accepted and 2 now recorded as `state: "rejected"`: `GRV-010731` and `GRV-021580`) centered on the 22-byte SHRINCS address encoding (`Address.pack` and all 12 address subclasses in `impl/shrincs.py`, [COD-bip-impl-r1-addresses], [SPC-adrs], [CON-adrs]), together with tweaked-hash callers ([COD-bip-impl-r1-tweaked-hashes], [SPC-tweakable-hash]), stateful FXMSS node and keygen/sign/verify callers ([COD-bip-impl-r1-fxmss-node], [COD-bip-impl-sf-leaf-select], [COD-bip-impl-shrincs-keygen], [COD-bip-impl-shrincs-sign], [COD-bip-impl-shrincs-verify]), and stateless SLH-DSA / XMSS / WOTS-TW callers ([COD-bip-impl-slh-dsa], [COD-bip-impl-r1-xmss], [COD-bip-impl-r1-wots-tw]). `GRV-010731` and `GRV-021580` are `rejected` and are excluded from every verified claim below; both stay in `records` so the 40-record member set remains auditable, and the claims they recorded are documented under Unverified boundaries.

Baseline note: all 40 member records evaluated baseline `R1` (`impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`, `tools/gen_test_vectors.py` blob `2dfbbec79496aa958a73889410961f10d1c263a5`), both of which remain byte-identical under `R4` (`PIN-R4-bip-impl` and `PIN-R4-bip-vectors` at `SHRINCS/shrincs-bip` commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`), preserving all reference code and vector-generator line citations.

Method: this refresh updates `DIG-core-protocol-0016` against the live states and canonical digests of its 40 member records at `upstream/main`: `GRV-010731` and `GRV-021580` move to `state: "rejected"` and out of Verified invariants, `inputs_merkle_root` is recomputed (`973b26a1b2193dad93f04cb6c8876296e5ad4347638ea1833d70dcf05d40c345`), and prior review corrections are applied (exact shape-specific FXMSS index bounds, unambiguous `tree_shape` vs `tree_depth >= 1` wording, separation of keygen vs signing fixture tables, and explicit non-member labels). All 40 member titles, summaries, and `where_it_broke` fields were checked against the claims below; key member records ([GRV-010731], [GRV-021580], [GRV-018952], [GRV-021617], [GRV-010757], [GRV-010968], [GRV-010610], [GRV-018906], [GRV-019796]) and referenced non-member records (`GRV-026646`, `GRV-029812`, `FND-000004`, `FND-000018`) were read directly. Static inspection of `PIN-R4-bip-impl` (`impl/shrincs.py` L100–168, L255–368, L1925–1975) and `PIN-R4-bip-vectors` (`tools/gen_test_vectors.py` L1–209) confirmed all widths, constants, index bounds, and fixtures; no upstream code was executed.

## Confirmed discrepancies

- None — none of the 38 accepted member records report a specification discrepancy; all 38 are accepted null-result graveyard records confirming address-layout conformance, type-byte separation, and domain isolation across stateful and stateless SHRINCS paths.
- Nothing from the two rejected members: `GRV-010731` and `GRV-021580` are `state: "rejected"`. A rejected null result is no longer counted as verified support and is not a confirmed specification break, so this digest lists neither record here nor under Verified invariants.

## Verified invariants

Unless stated otherwise, each invariant holds for the unmodified reference implementation (`impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`) using immutable `Address` subclasses packed via `Address.pack` with Python assertions enabled and callers entering through `shrincs_keygen`, `shrincs_sign`, and `shrincs_verify`. Every bullet below is supported solely by accepted members.

### Byte-level layout, SHA-256 word alignment, and field range bounds

- **Uniform 22-byte big-endian layout and shape-specific 64-bit index bounds**: Every concrete address subclass serializes through `Address.pack` (`impl/shrincs.py` L267–282), writing 1-byte `height` at offset `0`, 8-byte unsigned big-endian `index` at offsets `1..8`, 1-byte `address_type` at offset `9`, and three 4-byte payload words (`word1`, `word2`, `word3`) at offsets `10..21` [GRV-019013]. No valid reference path writes an `index >= 2^64`, so `to_bytes(self.index, 8)` never truncates [GRV-018952]:
  - Stateless callers put layer `0..4` in `height` and a 36-bit `tree_index` in `index` (`slh_dsa_digest_message` masks `digest[17:22]` modulo `2^36`, discarding bits `36..39`, and `hypertree_sign`/`hypertree_verify` assert `tree_index < 2^36`) [GRV-018952] [GRV-011117].
  - Stateful balanced callers (`FXMSS_SHAPE_BALANCED = 1`) are capped at `tree_depth <= BXMSS_MAX_DEPTH = 64` (`assert BXMSS_MAX_DEPTH <= FXMSS_INDEX_BITS` at L110; enforced in `shrincs_keygen`/`shrincs_sign`), where `fxmss_node` asserts `node_index < 2^(255 - node_height)`, giving a maximum balanced leaf index of `2^64 - 1` [GRV-018952].
  - Stateful unbalanced callers (`FXMSS_SHAPE_UNBALANCED = 0`, depths `1..255`) select only `node_index` in `{0, 1}` even when leaf depth exceeds 64, and `shrincs_verify` (L1945–1951) decodes at most `ceildiv(min(leaf_depth, 64), 8) <= 8` index bytes (with `leaf_index < 2**leaf_depth` checked for `leaf_depth < 64`), keeping every decoded verifier index within 64 bits [GRV-018952].
- **SHA-256 second-block word alignment and class-specific payload layouts**: After the first 64-byte SHA-256 block (`pk_seed || 0^48`, 16-byte seed plus 48 zero bytes), the 22-byte address spans the first six 32-bit words of the second 64-byte SHA-256 block (the second word holds pure index bytes, and the sixth combines the last two address bytes with the first two payload bytes); substituting a 10-byte vs 22-byte address shifts subsequent fields by 12 bytes in the second block without necessarily changing the SHA-256 compression count [GRV-009454] [GRV-009784]. The three zero-payload stateful classes (`WotsCPk`, `FxmssTree`, `WotsCGrind`) all append 12 zero bytes and differ solely at byte 9 when `(height, index)` match, with `H_grind` hashing only the 10-byte prefix `ADRS[:10]` [GRV-019035]. `ForsPrf` supplies `word1` and `word3` by name and always leaves `word2` (offsets `14..17`) as four zero bytes [GRV-019045]. `XmssTree` and `ForsTree` both place `tree_height` in `word2` (bytes `14..17`) and `tree_index` in `word3` (bytes `18..21`), separated by distinct type bytes `2` vs `3` at offset `9` [GRV-019347].

### Type-byte (`ADRS[9]`) separation across all 12 address subclasses

- **Complete pairwise disjointness of all 12 subclasses**: All 12 `Address` subclasses (`impl/shrincs.py` L157–168, L284–368) use pairwise-distinct `address_type` constants at byte `9` (`0..6` stateless and `16, 17, 18, 21, 22` stateful), making cross-subclass 22-byte collisions impossible; values `19` and `20` are unallocated in both the specification table and code [GRV-019722] [GRV-018248]. For `WotsCGrind`, the 10-byte prefix `ADRS[:10]` retains byte `9` = `22` (`SF_WOTS_C_GRIND`), uniquely separating `H_grind` from all other address types alongside its unique 116-byte SHA-256 input length [GRV-010859].
- **Single-byte and secondary barriers across matching payload layouts**: Across matching `(height, index)` coordinates, several class pairs rely strictly on byte `9` while others carry secondary payload or total-length barriers; additionally, both `WotsTwHash` and `WotsCHash` place `chain_index` in `word2` and `hash_index` in `word3`, allowing shared field-update helpers so long as type classes remain distinct [GRV-010843] [GRV-010968] [GRV-019017] [GRV-010610] [GRV-010592] [GRV-010312] [GRV-018854]:

| Address pair | Byte 9 (`ADRS[9]`) | Secondary barrier when prefixes match | Member record |
|---|---|---|---|
| `WotsCHash` vs keypair-0 `WotsTwHash` (heights/layers `0..4`) | `0x10` (`16`) vs `0x00` (`0`) | None in remaining 21 ADRS bytes (`word1 = 0`) | [GRV-010843] |
| Step-0 `F` vs `PRF` in WOTS-TW and FORS | `0` vs `5`; `3` vs `6` | None in ADRS (both hash 102 B) | [GRV-010968] |
| Step-0 `WotsCHash` vs `WotsCPrf` | `16` vs `21` | `ADRS[11] = tree_depth >= 1` (and `ADRS[10] = 1` for balanced) | [GRV-010968] |
| `WotsTwPk` vs `ForsRoots` (equal keypair) | `0x01` (`1`) vs `0x04` (`4`) | None in remaining 21 ADRS bytes | [GRV-019017] |
| `ForsTree` vs layer-0 `WotsTwHash` (fixed tree/keypair) | `3` vs `0` | 205 pairs match outside byte 9; 15 also share hash input length | [GRV-010610] |
| `T_sf` (`WotsCPk`) vs `T_sl` (`WotsTwPk`) | `17` vs `1` | Distinct SHA-256 input lengths (`598` B vs `646` B); layer 4 admits only tree index `0` | [GRV-010592] |
| `XmssTree` parent vs keypair-0 `WotsTwPk` | `2` vs `1` | Nonzero `tree_height` at byte `17` (9 paths cover all 511 parents' payload distances) | [GRV-010312] |

### `WotsCPrf` `(tree_shape, tree_depth)` word1 binding and PRF disjointness

- **Exact `WotsCPrf` word1 encoding and `UInt8` caller bounds**: `WotsCPrf.serialize` (`impl/shrincs.py` L347–352) computes `word1 = (tree_shape << 24) + (tree_depth << 16)` in big-endian bytes `10..13`, placing `tree_shape` (`0` unbalanced, `1` balanced) at byte `10`, `tree_depth` (`>= 1`) at byte `11`, and guaranteed `0x00` bytes at offsets `12..13` [GRV-019332]. All production callers (`shrincs_keygen`, `shrincs_sign`) unpack `sf_structure` from a 2-byte sequence and validate structure before calling `WotsCPrf`, guaranteeing `UInt8` bounds (`0..255`) without bit carry [GRV-018905]. Binding `(tree_shape, tree_depth)` solely in `WotsCPrf` isolates balanced vs unbalanced chain secrets under a shared seed while keeping verifier-side addresses (`WotsCHash`, `WotsCPk`, `WotsCGrind`, `FxmssTree`) shape-oblivious [GRV-019679] [GRV-018878].
- **Cross-structure isolation and hypothetical port-mutation analysis**: Dropping `tree_depth` from `ADRS[11]` in a hypothetical port would cause `UXMSS(d1)` and `UXMSS(d2)` (`d1 < d2`) from one seed to share `d1` one-time leaves, and dropping only `tree_shape` from `ADRS[10]` would merge the 64 equal-depth bottom leaf pairs and their parent, whereas R1/R4 includes both bytes [GRV-005828] [GRV-006656]. Distinct spec-compliant custom topologies sharing a `tree_shape` byte remain separated by `ADRS[11] = tree_depth` [GRV-010681]; restoring a seed backup with a mismatched `sf_structure` derives independent `WotsCPrf` secrets and an incompatible `sf_root'`, leaking zero original keys [GRV-010891]; unknown `tree_shape >= 2` values are rejected in `shrincs_keygen`/`shrincs_sign` before any WOTS+C leaf hash [GRV-011709]; and byte-reversing `word1` vs substituting current leaf height are distinct failure modes (the latter erasing configured depth across unbalanced trees) [GRV-009782].
- **Redundant `word1` disjointness between stateful and stateless PRFs**: Even if the type byte (`21` vs `5` or `6`) were stripped, `WotsCPrf`'s `word1` is at least `65,536` (`tree_shape` in `{0, 1}` may be `0`, while `tree_depth >= 1` for all 319 valid structures — `255` unbalanced depths `1..255` plus `64` balanced depths `1..64` — with `ADRS[11]` in `251..255` for deep UXMSS), whereas stateless `WotsTwPrf` and `ForsPrf` have `keypair_index < 512` (`ADRS[10:12] = 0x0000`) [GRV-010724] [GRV-010616] [GRV-019993]. At either bottom position, FORS vs WOTS+C PRF address Hamming distances span 11 to 41 bits across all 1,342,177,280 (`5 * 2^28`) field-assignment pairs [GRV-010222].

### Context isolation, seed reuse bounds, mutable-buffer ports, and vector coverage

- **Context separation and seed-reuse security boundaries**: The 22-byte ADRS never carries `ctx`; `ctx` enters only the bound message (lengths `> 255` rejected), and packing `ctx` into 12 ADRS payload bytes would alias contexts and break R1/R4 separation [GRV-007480]. Under a fixed `pk_seed = 0^16` (outside R1/R4's CSRNG keygen requirement), `F` and `PRF` targets pool only when all 22 ADRS bytes match (`~2^128 / U` work) [GRV-006548]. Omitting `(tree_shape, tree_depth)` from verifier addresses (`WotsCHash`, `WotsCPk`, `FxmssTree`) leaves single-key security unaffected; under non-compliant `(sk_seed, pk_seed)` reuse across `M <= 319` valid structures, tweak overlap bounds multi-key security loss to `<= 8.32` classical bits / `<= 4.16` bits in the quantum random oracle model (QROM), a bounded case of non-member R0 findings `FND-000004` (shared stateless key/budget across structures) and `FND-000018` (shared `pk_seed` multi-target margin) [GRV-010757].
- **Mutable-buffer port zeroing, `WotsCPrf` endianness traps, and official BIP vector coverage**: While `Address.pack` is immutable and zero-fills unused words, mutable-buffer C/C++/Rust ports that skip zeroing stale payload words on type transitions corrupt `WotsTwHash -> WotsTwPk` (`word2`/`word3`), `WotsTwPk -> XmssTree` (`word1`), `ForsTree -> ForsRoots`/`ForsPrf` (`word2`/`word3`), `WotsCPrf -> WotsCHash` (`word1`), and transitions into zero-payload stateful classes [GRV-018906]. Mis-encoding `WotsCPrf` `word1` (low 16 bits, little-endian, or zeroed) still passes self-contained sign/verify round trips (`15/15`) and verifies all official signatures (`6/6`), but changes every `keygen.csv` row (`sf_root`) and fails official vector generation at signature vector 1 [GRV-019796]. In the official BIP vector generator (`tools/gen_test_vectors.py`, blob `2dfbbec79496aa958a73889410961f10d1c263a5`), `KEYGEN_TEST_VEC_INPUTS` covers balanced depths `5` and `8` (and unbalanced depths `5, 6, 8, 255`), whereas `SIGNATURES_VALID_TEST_VEC_INPUTS` includes only one balanced signing fixture — balanced depth `5` at `state_ctr = 22` (leaf index `22`) — while `state_ctr = 254` belongs to an unbalanced depth-255 key (leaf index `1`); consequently no official BIP signature vector exercises a leaf index `>= 2^32`, though a linear-time synthetic verifier vector (e.g., depth 40, index `2^32 + 5`) is cheap to construct outside the current generator format [GRV-021617].

## Unverified boundaries

- **Rejected member [GRV-010731] (`keypair_index >= 512` in assertion-stripped ports)**: [GRV-010731] is `state: "rejected"` and is excluded from the verified claims of this digest. Subsequent cross-checking (`GRV-026646`, non-member) confirmed that while R1/R4 itself enforces `keypair_index < 512` via assertions and `digest mod 512`, a fully lax port that strips all assertions does NOT fail closed at `hypertree_verify`: at layer 0, `xmss_pubkey_from_sig` computes phantom node `(9, 1)`, which layer-1 leaf 0 signs and layers 1..4 verify to `sl_root`, causing matching lax indices to verify while reusing the layer-1 leaf-0 WOTS-TW key. Explicit bounds checks on `keypair_index < 512` in non-Python ports remain an active verification boundary.
- **Rejected member [GRV-021580] (pinned-vector detection of 32-bit index masking)**: [GRV-021580] is `state: "rejected"` and is excluded from the verified claims of this digest. Subsequent cross-checking (`GRV-029812` and `GRV-029771`, non-members) showed that while `impl/shrincs.py`'s `to_bytes` range check holds and official BIP signature vectors do not reach `2^32` ([GRV-021617]), the broader claim that no pinned vector catches silent 32-bit index masking is refuted: `PIN-R4-libshrincs` (at `e33b4a62a686330f68b043e1c75ff70deeb8db71`) commits a direct WOTS+C `PRF` known-answer test at index `2^64 - 1` (`test/spec/vectors/wots_c.kat` L190–198) whose output diverges under 32-bit masking, corroborated by `TVS-000013` (non-member).
- **Mutable 22-byte ADRS buffer zeroing in C99 / C++ / Rust ports**: As [GRV-018906] identifies, reference `impl/shrincs.py` avoids stale-word carryover solely through immutable per-call `Address.pack` construction; each stateful/stateless transition in mutable-buffer implementations (`libshrincs`, `bitcoin-dev`, `bdk-dev`) must be verified to clear unused payload words on type change.
- **High-index (`>= 2^32`) official BIP verifier vectors**: [GRV-021617] confirms that official BIP signature vectors (`tools/gen_test_vectors.py`) reach at most balanced depth `5` (`state_ctr = 22`, leaf index `22`), leaving 32-bit truncation bugs in verifier-side `ADRS[1..8]` untested by the official BIP signature CSV alone; adding a synthetic depth-40 verifier vector at index `>= 2^32` remains an open coverage task.
- **`WotsCPrf` `word1` conformance beyond verify-only suites**: [GRV-019796] shows that verify-only suites and self-round-trip tests cannot catch `WotsCPrf` `word1` endianness or bit-shift divergences; cross-implementation `keygen` and deterministic signing vectors remain required for every port.
- **Unallocated type bytes `19` and `20` and future custom shapes**: [GRV-018248] and [GRV-010681] confirm that types `19` and `20` are unallocated and custom shapes `>= 2` are rejected in `R1`/`R4`; any future BIP revision allocating new address types or custom shapes will need fresh pairwise-disjointness and `WotsCPrf` `word1` checks.
