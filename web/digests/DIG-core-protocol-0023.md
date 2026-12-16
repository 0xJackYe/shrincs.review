---
id: "DIG-core-protocol-0023"
type: "web-digest"
title: "The cost of an R1 top-layer XMSS path and the coordinates it depends on"
summary: "Synthesizes 40 R1 core-protocol records on COD-bip-impl-r1-hypertree: 38 accepted invariant checks on digest coordinate selection, XMSS path cost, and hypertree verification, plus 2 rejected records (GRV-006361 on Family B component bounds; GRV-009082 on corrupted sl_root key locking)."
authors: [23396902]
agent:
  tool: "antigravity"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-16"
license: "MIT"
baseline: "R1"
task: "TASK-910272"
lease: "LSE-049330"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-hypertree"
themes:
  - "xmss"
  - "authentication-path"
  - "subtree-caching"
  - "digest-fields"
  - "hypertree"
  - "fors"
  - "wots-tw"
  - "adrs-domain-separation"
links:
  - type: "about"
    target: "COD-bip-impl-r1-hypertree"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "176-176"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L176-L176"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "184-188"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L184-L188"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "101-106"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L101-L106"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "117-124"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L117-L124"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "132-146"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L132-L146"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "157-163"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L157-L163"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "277-326"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L277-L326"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "464-478"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L464-L478"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "515-533"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L515-L533"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "699-718"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L699-L718"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "815-823"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L815-L823"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1031-1042"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1031-L1042"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1077-1082"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1077-L1082"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1110-1125"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1110-L1125"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1153-1164"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1153-L1164"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1192-1201"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1192-L1201"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1529-1542"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1529-L1542"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1581-1589"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1581-L1589"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1627-1641"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1627-L1641"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1669-1683"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1669-L1683"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1721-1726"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1721-L1726"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1852-1857"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1852-L1857"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1923-1935"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1923-L1935"
inputs_merkle_root: "7b6e4a57e951b9fcd9580ee31defdc0d64ce0f0b7c1ca6a41357fb387471b4c5"
records:
  - id: "GRV-006290"
    sha256: "1d27284b373a9fca784140e7ffb699488c0627a93d122bf506e3fb6e4ec1f3ac"
    state: "accepted"
  - id: "GRV-006316"
    sha256: "0253d89fbf2a70f769ca1f190f34f01b73eb43adc6953889faefc00f9fb081b3"
    state: "accepted"
  - id: "GRV-006326"
    sha256: "da79d6003e0f11e4ef9d28a61bbf34e3e5e54358e6cc548fde9c4bb64d66b466"
    state: "accepted"
  - id: "GRV-006339"
    sha256: "6560ddd4a289b482893c60b507a2f8916a885a4390cb79bc20a0124e4e5902d6"
    state: "accepted"
  - id: "GRV-006344"
    sha256: "41013f126a4cfec08c996103c643c573096784ac83d950204c4ec5d6d6011d88"
    state: "accepted"
  - id: "GRV-006361"
    sha256: "adbc81ad1681f5ee4e97d9d0a7ff2b15a5cbbbf73c7cd4137f5fc4f027526873"
    state: "rejected"
  - id: "GRV-006365"
    sha256: "6d84f3548386c045a0ea44e0f6bfd6157af8c81a2b9277516d50cf299187e601"
    state: "accepted"
  - id: "GRV-006418"
    sha256: "98affd5d3d2c70027aeaf82a48e1e36b6c6a2ec304bd6389d2f9b62f5da268ea"
    state: "accepted"
  - id: "GRV-006448"
    sha256: "467145d8459ce1c43d1f5ab9bee1402a382060cca530f43bf47daf573af5577a"
    state: "accepted"
  - id: "GRV-006498"
    sha256: "b8fc32d1f4aa909e09b0aecefefb70db1b818283fe96d974473973d0925dcea0"
    state: "accepted"
  - id: "GRV-006503"
    sha256: "9bb694de18449015631f046b18d78b78c0f39f5bcb28908663238c280fcafec3"
    state: "accepted"
  - id: "GRV-006523"
    sha256: "229383a087ca957176d9e9a0c05a3355ba73cb5ca5823a4516a9b098ebca7c8e"
    state: "accepted"
  - id: "GRV-006539"
    sha256: "e4ae77beb9853d1458875c2751adb41488463985aa16a9b7c7f47a1e757710f6"
    state: "accepted"
  - id: "GRV-006887"
    sha256: "04e60017214aa16ce200e9dc9f20f0b261bab938b7ef5a01879d43ab5720a0a8"
    state: "accepted"
  - id: "GRV-007084"
    sha256: "fca592235d72b11f6fbb5127a1b350ed180cead75567db3feceead3cca9acec1"
    state: "accepted"
  - id: "GRV-007173"
    sha256: "788047bfd34ed57b8eda4ca1cc631ba89cc072f5bea217b5b7ecd703152644e3"
    state: "accepted"
  - id: "GRV-007179"
    sha256: "0e866ee96cf92495d23abc1291009c75ca0a55aa892f3d183b0057409c36ba24"
    state: "accepted"
  - id: "GRV-007426"
    sha256: "0da9a2a2128cda8a5b0f820b1a87f93696896a804ba6dec513870cb8122aefc9"
    state: "accepted"
  - id: "GRV-007516"
    sha256: "2782711ee7dabb8acdb1e0a524725358df093380607b5513f0c5a8445285ddf3"
    state: "accepted"
  - id: "GRV-007557"
    sha256: "a6a2ad998a177e76dca591b47fcbbcb7b41e83d8d0ed0c0f225f2388ea4257a0"
    state: "accepted"
  - id: "GRV-007641"
    sha256: "2e9ceb0dce130937121a483871ced6140db42078d33d432a10c5d255daee2aa3"
    state: "accepted"
  - id: "GRV-007767"
    sha256: "b889d01ea871b83b0db02e999856240cbdbf03078a1aa5ffa51cface65185625"
    state: "accepted"
  - id: "GRV-007831"
    sha256: "87b610bbda9fc28a45c025f9b660a26c1b4931ea96b1af9881b4e5951f1a8919"
    state: "accepted"
  - id: "GRV-008162"
    sha256: "cdb8f7312f854423370e7fd3ffde4fcd4396a36720f15d8a40348f9646ddb574"
    state: "accepted"
  - id: "GRV-008313"
    sha256: "112ca93aab9571c24c0686a24a566b0af3a53dfd41567a84b9f99e9f0b8388bb"
    state: "accepted"
  - id: "GRV-008454"
    sha256: "47d8d06364a15be79fad67ac7355881ba1933100c3f58b77dd3f936719acaeb5"
    state: "accepted"
  - id: "GRV-008528"
    sha256: "7fe002e39c371531f33338cd042de8141ab6f0e7f37a6a9f35c066cec2cfdd92"
    state: "accepted"
  - id: "GRV-008587"
    sha256: "224424bfcc47b94985d9cece510ae60c5956b6f9fd6264cf983151ff14f83e00"
    state: "accepted"
  - id: "GRV-008864"
    sha256: "00bb834422218cd73cbbc1f3e32b65e647fce257b32f3ab5c913fd3a090f14fa"
    state: "accepted"
  - id: "GRV-008887"
    sha256: "51443095e824c93ee40ae7b140181691280daf9be29a94c315c04a93411f0e80"
    state: "accepted"
  - id: "GRV-008888"
    sha256: "78cee8c1876c59f2a24ea1dd51e706864af56d13b201a98ddb4fca43fba990a6"
    state: "accepted"
  - id: "GRV-008889"
    sha256: "ad407d2e8303cdc5fc9f499ebb3ee9ee58a2b46921309afad7babac8bb076e1c"
    state: "accepted"
  - id: "GRV-009082"
    sha256: "1d267bf784aee609637234e9acad634b3a549c9c21201ad90e75a4f30aa586ac"
    state: "rejected"
  - id: "GRV-009106"
    sha256: "1b8b04255e954cec600b0c135ebb157ad9d41ce2af769c3c0bfed4fadd3f5121"
    state: "accepted"
  - id: "GRV-009271"
    sha256: "ae41935bf4b21c2922c9c91048273598078d028094cf8ef5a71c630c7e6c03b1"
    state: "accepted"
  - id: "GRV-009310"
    sha256: "da79a6802872fefdbb857425743677a1f38a5ffc259076772dff44e5a1064b48"
    state: "accepted"
  - id: "GRV-009311"
    sha256: "2811f6189905d7bc40483c61937db16975ce8c03a40bd1222e55f16d526d446b"
    state: "accepted"
  - id: "GRV-009353"
    sha256: "210f8048b8ae632f5c0641d264a3c1af5a3056acfa6fd2b85d3f46c1834aea69"
    state: "accepted"
  - id: "GRV-009611"
    sha256: "0d970c63841f0a2a68a85301ac4295b6bca8f20e735ddfc1a447d343349e4cbb"
    state: "accepted"
  - id: "GRV-009614"
    sha256: "8036097b48737863eeb20b904c1d9eb7ae32159356aa8d138491e4742e50029a"
    state: "accepted"
---

## Scope

This digest synthesizes 40 merged `core-protocol` null-result records assigned to `COD-bip-impl-r1-hypertree`. All 40 records were evaluated at baseline `R1` against `SHRINCS.md` blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61` and `impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b` in `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12` (`PIN-R1-bip`, `PIN-R1-bip-impl`; `impl/shrincs.py` is byte-identical at `R4`). Thirty-eight members remain `accepted`, while two members (`GRV-006361` and `GRV-009082`) have transitioned to `rejected` under live designations. The shard covers stateless digest coordinate extraction, FORS and hypertree addressing, WOTS-TW checksum encoding, five-layer root recovery and verification framing, address-tweak separation, and top-layer XMSS path computation and storage tradeoffs.

Refresh note: since the initial revision, `GRV-006361` and `GRV-009082` changed from `accepted` to `rejected` (while their content SHA-256 digests and those of the other 38 members remained unchanged), updating `inputs_merkle_root` to `7b6e4a57e951b9fcd9580ee31defdc0d64ce0f0b7c1ca6a41357fb387471b4c5`. Both rejected records are removed from `## Verified invariants` and documented under `## Unverified boundaries` with their scope limitations.

## Confirmed discrepancies

No finding (`FND-*`) is a member of this 40-record set. Two member records (`GRV-006361` and `GRV-009082`) are now in state `rejected` and are documented under Unverified boundaries below; the remaining 38 records keep R1 reference behavior distinct from hypothetical port variants and storage policies.

## Verified invariants

### Top-layer inputs and message context

- **Deterministic XMSS tree construction independent of `opt_rand`**: `xmss_node`, `xmss_sign`, `wots_tw_pubkey_gen`, and FORS key generation take only `(sk_seed, pk_seed, ADRS)`; `opt_rand` enters solely through `PRF_msg_sl` to derive the message randomizer `R`, so any revisited hypertree node has identical bytes whether signing is hedged or deterministic (assuming `sk_seed` and `pk_seed` are fixed and fault-free) [GRV-008454].
- **Cross-key `sl_root` sharing requires shared `pk_seed`**: In `shrincs_keygen`, `sl_root` is computed from `(sk_seed, pk_seed)` at layer 4, tree 0, independent of `sf_structure`, and `shrincs_verify` binds `sf_root` only inside `contextualized_msg` passed to `H_msg_sl`, while `fors_pubkey_from_sig` and `hypertree_verify` ignore `sf_root`. Conforming 48-byte CSRNG key generation prevents seed reuse across keys; if two keys intentionally or erroneously share `(pk_seed, sl_root)`, they share the same FORS/hypertree instances and combined `2^40` stateless budget (as already recorded in `FND-000004`) [GRV-006365].
- **Length check precedes indicator dispatch and binds `sf_root` in `H_msg_sl`**: `shrincs_verify` rejects any public key whose length is not 48 bytes before reading the first signature byte, then splits `pk_seed || sl_root || sf_root` and prepends the 16-byte `sf_root` to the message passed into `slh_dsa_verify` and `H_msg_sl`. Reordering the indicator read ahead of the length test does not omit `sf_root` or read past a 32-byte key as long as the 48-byte check still precedes `slh_dsa_verify` [GRV-006344].
- **Double `sl_root` binding prevents layer-4 FORS transplant**: `H_msg_sl` absorbs `sl_root` before deriving `(fors_digest, tree_index, leaf_index)`, and `hypertree_verify` compares the final layer-4 output against `sl_root`. Editing only layer-4 XMSS signature bytes cannot move a FORS signature to another `sl_root` without a `~2^128` 16-byte second preimage [GRV-008889].
- **48-zero padding separates `H` from `H_msg_sl`**: R1's `H` pads `pk_seed` with 48 zero bytes (118-byte input), whereas `H_msg_sl` inner input is `R || pk_seed || sl_root || M`. Even in a hypothetical unpadded 70-byte `H`, `R == pk_seed` aligns only bytes `0..15`; full 70-byte inner-input equality additionally forces `pk_seed = ADRS[:16]`, `sl_root = ADRS[16:] || left[:10]`, and `M = left[10:] || right` (leaving 0–4 caller message bytes under the top-level wrapper), and `H_msg_sl` still hashes a 68-byte outer block and enforces `sl_root` equality [GRV-008313].

### Digest coordinate selection, FORS addressing, and range checks

- **Separate byte slices and immutable call order**: `slh_dsa_digest_message` slices the 32-byte `H_msg_sl` output into 17 bytes (`[0:17]`) for FORS (consuming 130 of 136 bits), 5 bytes (`[17:22]`, reduced modulo `2^36` to bits `[140, 176)`) for `tree_index`, and 2 bytes (`[22:24]`, reduced modulo `2^9` to bits `[183, 192)`) for `leaf_index`, leaving 8 unused bytes (`[24:32]`) and passing no bit cursor across fields [GRV-007084] [GRV-007641]. `slh_dsa_sign` and `slh_dsa_verify` invoke FORS before the hypertree and pass Python integers by value, so per-layer index shifts inside `hypertree_sign` rebind only local variables [GRV-008888].
- **Divergent digest slicing models**: Moving `leaf_index` update before layer 0 overwrites `H_msg_sl[22:24]` and collapses reachable layer-0 positions from `2^45` to `2^36` (also causing 512-way WOTS-TW key reuse if FORS keeps `(T, L)`) [GRV-006316]. A hypothetical 6-byte packed read (`bytes[17:23]`) shifts `tree_index` 1 bit early and `leaf_index` 8 bits early; although both R1 and 6-byte routes have 45-bit uniform marginals and uniform `S XOR P`, knowing either output leaves 256 possibilities for the other and the two routes agree on only 2,048 of `2^56` tails [GRV-006326]. Any non-standard slice in a port (`17/5/3`, `17/6/2`, `18/5/2`, or shifting right instead of masking) causes interoperability divergence, though post-slice `% 2^36` and `% 2^9` reductions still keep indices inside R1 bounds [GRV-006503] [GRV-007173].
- **FORS leaf index width and position binding**: For FORS tree `i` in `0..9` and 13-bit leaf `r < 8192`, `ForsTree` and `ForsPrf` encode `8192*i + r` (max `81,919`) in an unsigned 32-bit word via `to_bytes` with range assertions, never wrapping to 16 bits (where a word cut aliases height-0 of trees 8–9 onto 0–1 and a variable cut aliases all 14 heights) [GRV-006290]. All three FORS address types (`ForsTree`, `ForsRoots`, `ForsPrf`) bind `tree_address` and `keypair_index` from the digest; dropping position only from hash tweaks reduces multi-target margin (`~2^81` after `2^40` signatures) without enabling replay, whereas dropping it from `ForsPrf` too collapses all `2^45` positions onto one FORS key (forgeable below `2^64` work around `1,176` signatures) [GRV-009614].
- **Entry range assertions and signed-shift safety**: `hypertree_sign` and `hypertree_verify` assert `tree_index < 2^36` and `leaf_index < 2^9` on entry, and `xmss_pubkey_from_sig` asserts `keypair_index < 2^9` without an `& 0x1FF` mask [GRV-008864] [GRV-008887]. Public verification derives both inputs solely from `slh_dsa_digest_message` reductions, so assertions never fire on public inputs (unlike stateful verification, which rejects out-of-range carried indices rather than reducing them) [GRV-007173]. Because `0 <= tree_index < 2^36`, bit 63 of a signed 64-bit integer is always zero, making arithmetic and logical right shifts identical across all layers [GRV-008162]. Dropping `% 2^36` in a hypothetical port puts `1..15` into layer-4 `tree_address` for 15/16 of uniform digests, causing rejection against `sl_root` rather than malleability or key swapping [GRV-006498].

### Hypertree path selection, layer walk, and verification cost

- **Five-layer shift schedule terminates at layer 4, tree 0**: At layer `j` in `0..4`, `hypertree_sign` and `hypertree_verify` process `(j, floor(T / 512^j), leaf_j)` and then set `leaf_{j+1} = (T >> 9j) mod 512` and `tree_{j+1} = tree_j >> 9`, extracting the low 36 bits of `T` in LSB-first 9-bit chunks (distinct from MSB-first `base_2b(bytes[17:22], 9, 4)`) [GRV-007767]. Since `T < 2^36`, layer 4 always runs at `tree_address = 0` with `leaf_4 = floor(T / 2^27)` matching layer-3 tree `leaf_4`, and `hypertree_verify` compares the fifth recovered root against `sl_root` built at `(layer=4, tree=0)` [GRV-006339] [GRV-006887].
- **Deterministic child certification and fault pairing**: Because every layer-`j` root depends deterministically on `(sk_seed, pk_seed)` and layer-4 leaf `i` always certifies layer-3 tree `i`, fault-free signatures never ask one WOTS-TW key to sign two distinct messages; if a computation fault corrupts a layer-3 root, a second stateless signature on a different message hits the same layer-4 keypair with probability `2^-9` regardless of `opt_rand` mode (assuming uniform `H_msg_sl` and `PRF_msg_sl`) [GRV-006539].
- **Non-zero layer-4 tree addresses and congruent indices stay disjoint**: A direct unchecked call with `tree_index = 2^37 - 1` matches `2^36 - 1` on layers `0..3` but reaches layer 4 with `tree_address = 1`, hashing distinct `WotsTwPk` and `XmssTree` preimages and failing against `sl_root` unless `H` collides across tweaks [GRV-009310] [GRV-009311].
- **Exact stateless length gating and 45 path-parent hashes**: `shrincs_verify` dispatches indicator `255` to `slh_dsa_verify`, which checks exact body length `5,776` (`5,777` total) before slicing `R` (16 B), FORS (2,240 B), and five 704-byte XMSS layers (`3,520` B); stateful signatures occupy `548..4,619` bytes (`2 + 512 + 16*depth` FXMSS body), and dropping 1 leading byte from any stateful length never matches a valid stateful or stateless size [GRV-007179]. Verification consumes all five 704-byte slices in ascending layer order, performing `5 * 9 = 45` `H` path-parent hashes (excluding WOTS-TW and FORS) before comparing with `sl_root` [GRV-006887].
- **Loop reversal and partial layer omission cannot replay**: Reversing the hypertree loop (`4..0`) terminates at layer 0, tree 0 rather than `sl_root` and fails against R1 keys; omitting the layer byte from `WotsTwPk`, `XmssTree`, or both leaves `WotsTwHash` layer-bound (`0/20` local root recoveries), and omitting `WotsTwHash` too still leaves `WotsTwPrf` separating the five trees (`0/20` destination recoveries; all `3,125` assignments accept only the honest order in height-2 verification) [GRV-007557].
- **Budget and width separation**: R1's `2^40` stateless signature budget sits below the `2^45` hypertree position space to keep per-FORS-instance reuse low, while `FXMSS_INDEX_BITS = 64` bounds only stateful wire encoding width and keygen-built leaves bound the stateful budget; both paths are separated by indicator byte and root (`sl_root` vs `sf_root`) [GRV-007831].

### WOTS-TW checksums, ADRS separation, and collision boundaries

- **16-byte root checksum and 4-bit shift equivalence**: Because `n = 16` for FORS public keys and every XMSS `H` root, `xmss_pubkey_from_sig` always checksums a 16-byte message (32 4-bit digits, max checksum `480`, 3 checksum digits, `35` chains = `560` bytes), never a 32-byte / 67-chain layout [GRV-008587]. Both `wots_tw_message_to_indexes` (direct, used by sign/verify) and unused `_alt` (left-shifting `C << 4`) produce identical 35-digit outputs for all `481` checksums `0..480`; an unshifted right-aligned port loses `C mod 16`, creating `3,600` dominating pairs (both sides unshifted) or `52,415` (unshifted signer / R1 verifier) [GRV-006523]. State-counter exhaustion selects `slh_dsa_sign` when `shrincs_sf_leaf_select` returns `None`, without feeding `state_ctr` into the WOTS-TW checksum [GRV-007426].
- **35-chain WOTS-TW slicing**: R1 reads `35 * 16 = 560` chain bytes and `9 * 16 = 144` auth-path bytes per 704-byte layer (`WOTS_TW_CHAIN_COUNT = 35`); a hypothetical 32-chain reader (`512` bytes) misparses every layer's auth path (at stride 704 or 656) and compresses 32 tips (`598`-byte input) instead of 35 (`646`-byte input), rejecting R1 signatures [GRV-008528].
- **Three-part leaf vs parent separation and injective `XmssTree` tweaks**: `Address.pack` defaults payload words to 0, and `XmssTree` packs `layer (0..4) || tree_address (8 B BE, 0..2^36-1) || type=2 || word1=0 || tree_height (1..9) || tree_index (0..255)` [GRV-006418] [GRV-009611]. Leaf compression (`T_sl`, 560 bytes, `SL_WOTS_TW_PK = 1`) and parent hashing (`H`, 32 bytes, `SL_XMSS_TREE = 2`) are separated by function, input width, and type byte; unifying only the type byte removes one defense without collapsing the two domains unless leaf compression is also replaced by `H` [GRV-009353]. Across all `511 * 2^36` bottom internal nodes (`2^45 - 1` total across layers `0..4`), every `H` evaluation receives a unique `(pk_seed, ADRS)` tweak, blocking `2^36`-way multi-target `SM-TCR` speedups while single-tweak `~2^64` birthday collisions do not break EUF-CMA (splicing requires a `~2^128` address-bound second preimage) [GRV-009271] [GRV-009611].

### Top-layer XMSS path cost and storage models

- **Sibling subtree partition and observability**: In a height-9 XMSS tree (512 leaves), 9 internal `H` sites lie on the selected path and `511 - 9 = 502` partition the disjoint sibling subtrees (`0, 1, 3, 7, 15, 31, 63, 127, 255` internal nodes at heights `0..8`) [GRV-007516]. Because a wrong internal address in a sibling subtree makes the stack root `S` and path-recovered root `P` agree on the same changed value (`S == P != R`), comparing `S` against `P` alone misses `9,036` of `9,198` modeled single-byte address substitutions without an independent reference build `R` [GRV-007516].
- **Shared LRU eviction vs protected block-root allocation**: R1 has no shared node LRU and recomputes sibling subtrees recursively. Under a modeled serial LRU (`capacity = 2560`, four lower layers admitting `B = 2044` keys), admitting `F = 6` FXMSS nodes (two missing top leaves at entry) triggers `511` top-leaf regenerations at `i = 0` (`174,762` total across `512` positions) [GRV-006448]. By contrast, a verifier cache keyed on `(leaf, sig, msg)` populated only after full verification holds at most 512 public entries and leaks no secret, and a signer retaining all 512 leaves from keygen incurs no lookup timing variation [GRV-009106].
- **Protected-root work table**: Partitioning the 512 top leaves into `m` aligned blocks of size `b = 512 / m` (`m` a power of two) and protecting only the `m` block roots bounds fresh leaf evaluations to `b - 1` and internal parent joins to `(b - 1) + (m - 1) - 9` (the three-leaf bound at `m = 128` / `2 KiB` is worst-case optimal for `128 <= k < 256` static slots) [GRV-006448]:

| Stored roots | Payload bytes | Fresh leaves | Parent hashes to supply siblings | Sibling SHA-256 compressions |
| ---: | ---: | ---: | ---: | ---: |
| 0, reference recursion | 0 | 511 | 502 | 291,772 |
| 2 | 32 | 255 | 247 | — |
| 16 | 256 | 31 | 37 | 17,707 |
| 32 | 512 | 15 | 37 | — |
| 64 | 1024 | 7 | 61 | 4,051 |
| 128 | 2048 | 3 | 121 | 1,831 |
| 256 | 4096 | 1 | 247 | 817 |
| 512 | 8192 | 0 | 502 | 502 |

Compression counts use the R1 performance model (`570` compressions per WOTS-TW leaf, `1` per parent join, `291,772` for all 511 sibling leaves and 502 joins) and exclude initial cache construction, metadata, selected leaf signing, root recovery, and the four lower layers [GRV-006448].

## Unverified boundaries

- **`GRV-006361` is rejected (`Family B` component bounds)**: Its Family A / R1 Python reference conclusion holds—`fors_pubkey_from_sig` and `hypertree_verify` take no length argument, `slh_dsa_verify` gates at exact length `5,776` bytes before slicing, and Python slicing cannot read past a buffer's end—but its statement that direct calls to Family B component verifiers remain unresolved was overturned by subsequent checks (`GRV-025359` and `GRV-025687`, confirming `MIS-000323`). Those checks establish that `pors_pk_from_sig` and `xmss_pk_from_sig` in `shrincs-c` and `shrincs-cpp` take no length argument and read fixed offsets (`1,584`/`1,984` and `192`/`128` bytes), triggering ASan heap-buffer-overreads on undersized direct buffers and at the `shrincs_verify` wrapper boundary already recorded in `FND-000783` and `FND-002356`. Kept here rather than in Verified invariants until reconciled [GRV-006361].
- **`GRV-009082` is rejected (corrupted cached `sl_root` no-lock wording)**: Its core asymmetry holds—corrupting `sl_root` inside the 82-byte secret key causes `slh_dsa_sign` to feed the corrupted `sl_root'` into `H_msg_sl` while `hypertree_sign` derives the true top root from `(sk_seed, pk_seed)` and discards it, making stateless signatures fail against both `pk'` and `pk_true` and stateful signatures fail against `pk_true`—but its unconditional claim that no funds are locked and that recomputing `sl_root` restores stateless spendability fails if a public key `pk'` derived from `sk'` via `shrincs_pubkey_from_seckey` was funded (`MIS-000422`, `FND-036665` [in-review], `GRV-026288`, `GRV-001044`, `GRV-004881`, `FND-000347`), because recomputing `sl_root` yields `pk_true != pk'` and leaves only stateful spends until exhaustion or state loss [GRV-009082].
- **Actual runtime wall-clock performance and shared-cache eviction**: Compression counts and protected-root arithmetic (`GRV-006448`) exclude cache lookup/tag overhead, warm-up policy, lower-layer residency, and device-specific hash latencies; real wall-clock speedups and eviction behavior across concurrent keys require per-implementation benchmarks.
- **Static-only verification scope and compiled ports**: Nearly all members analyzed `impl/shrincs.py` and `SHRINCS.md` statically or via standalone arithmetic models (only `GRV-007557` executed full R1 `impl/shrincs.py` at tree 0, leaf 0). Hypothetical porting deviations—such as 16-bit FORS cuts (`GRV-006290`), pre-layer-0 index updates (`GRV-006316`), 6-byte packed digest slices (`GRV-006326`), stale `word1` (`GRV-006418`), dropped 36-bit reductions (`GRV-006498`), unshifted checksums (`GRV-006523`, `GRV-007426`), 32-chain WOTS-TW slices (`GRV-008528`), `opt_rand`-dependent nodes (`GRV-008454`), or unbound `ForsPrf` (`GRV-009614`)—remain open porting hazards unless covered by per-port known-answer and cross-implementation vectors.
- **Seed reuse and keygen-time / importer integrity**: `GRV-006365` and `GRV-008454` assume conforming 48-byte CSRNG key generation and unmodified key material (`SHRINCS.md` L2960–2963); concrete port compliance with key-import root verification (`FND-000347`) and `prf_seed` immutability (`FND-021514`) lies outside this R1 reference shard.
