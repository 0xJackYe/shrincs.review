---
id: "DIG-core-protocol-0032"
type: "web-digest"
title: "Core protocol digest: reference tweaked hashes, pk_seed midstate caching, and domain separation"
summary: "Synthesizes 40 R1 null-result records (39 accepted, GRV-011630 superseded by FND-065146) on reference SHA-256, HMAC and tweaked hashes: Block-1/padding separation, streaming and width geometry, HMAC key bounds, pk_seed binding, midstate ABI/endianness and SIMD/hardware port invariants."
authors: [39974921]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-910313"
lease: "LSE-049676"
stratum: "core-protocol"
cross_stratum_refs: ["FND-065146"]
targets:
  - "COD-bip-impl-r1-tweaked-hashes"
  - "SPC-implementation-notes"
  - "SPC-padding"
  - "CON-hash-function"
  - "SPC-tweakable-hash"
  - "COD-bip-impl-r1-prfs-and-message-hashes"
  - "SPC-performance"
  - "SPC-hash-and-prf-functions"
  - "COD-bip-impl-r1-addresses"
  - "SPC-derived-constants"
  - "COD-bip-impl-shrincs-verify"
  - "COD-bip-impl-r1-xmss"
  - "COD-bip-impl-r1-value-types"
  - "COD-bip-impl-h-grind"
  - "SPC-h-grind"
  - "COD-bip-impl-slh-dsa"
  - "COD-bip-impl-r1-wots-tw"
  - "CON-adrs"
  - "COD-bip-impl-message-digests"
  - "COD-bip-impl-shrincs-keygen"
themes:
  - "tweaked-hashes"
  - "midstate-caching"
  - "domain-separation"
  - "sha256-padding"
  - "hmac-key-bounds"
  - "pk-seed-binding"
  - "endianness-and-abi"
  - "simd-and-hw-ports"
links:
  - type: "about"
    target: "COD-bip-impl-r1-tweaked-hashes"
  - type: "cites"
    target: "GRV-000549"
  - type: "cites"
    target: "DIG-core-protocol-0011"
  - type: "cites"
    target: "DIG-core-protocol-0015"
  - type: "cites"
    target: "DIG-core-protocol-0016"
  - type: "cites"
    target: "FND-065146"
inputs_merkle_root: "cc31e7ea4b714afacc3d86b278350d7443ade02e2b82396e2fa7e07967472cb8"
records:
  - id: "GRV-003768"
    sha256: "dee78862f29503806355706dbd091ea5b617c2553787f4c4acd83b0cd20d425a"
    state: "accepted"
  - id: "GRV-003923"
    sha256: "ec4aa63ce38207fac74dc86ec74fdd8bbed8bac847870cc05de65b4c24c6c7b1"
    state: "accepted"
  - id: "GRV-004239"
    sha256: "6f965774827a46d3d06136eb1920dc5e6c5731248c2846e33e921b589c7bba0b"
    state: "accepted"
  - id: "GRV-004457"
    sha256: "78970ebc4908345d0eeb49dc61b2c50f96c166e3fb0564a7cdf1adbb0b66ed44"
    state: "accepted"
  - id: "GRV-004582"
    sha256: "4e6fb34d557a41800c06ebf8d8b386e47528a1daf287afbf9124f168e3410b9a"
    state: "accepted"
  - id: "GRV-005687"
    sha256: "52a2b7970d2aa958840ab5cfbbfaf8303eb17142098e8cbdeb3cb2a74d1df0f4"
    state: "accepted"
  - id: "GRV-005748"
    sha256: "7337c374a19ee76dabce8eea3a02802fa609f72f1b6c103e18e2dfc058553016"
    state: "accepted"
  - id: "GRV-005817"
    sha256: "895e346a78864bccfbef4e885fec1f00def4e27dc66fdc5a60fec7117142fe63"
    state: "accepted"
  - id: "GRV-006140"
    sha256: "41f0e3e68a01ca0e6ae18389fd6856c9993015328e3e1e19f7ce4cee4530c19e"
    state: "accepted"
  - id: "GRV-008298"
    sha256: "910bc6afea31ee181310ce6054e5c61647916b782af89c005b8f7a0f31e4c3f2"
    state: "accepted"
  - id: "GRV-009051"
    sha256: "5e08a6354abe5792d8291f8d485fac3cc6bf024aacbe2706061595a109685b74"
    state: "accepted"
  - id: "GRV-009331"
    sha256: "dccbfc5114f01d8828fbde69acdee2419f9b65c29a586ec972a2047852f3cc0c"
    state: "accepted"
  - id: "GRV-010552"
    sha256: "ce5db2492e5ce9138426c59c2d5122512393e5781ab45a04478fc9613227d89d"
    state: "accepted"
  - id: "GRV-010555"
    sha256: "d54ae18064a956daa2f23cd4e0e2b8aa67a16c56a55851dd4448112fba9c1f48"
    state: "accepted"
  - id: "GRV-010665"
    sha256: "f309446edba51fbf088d0e941d3afb6e094ab9f9f000e9e546a60473c9959d06"
    state: "accepted"
  - id: "GRV-010672"
    sha256: "beb5c6db372703cc12a2692821f0b81e5e0c9af805c6bdf9a027c678c6e7b49a"
    state: "accepted"
  - id: "GRV-010677"
    sha256: "bf65aeeb08731a287cc2f8e565b51308be50d45cd48d8dd229fc6b181fb4b209"
    state: "accepted"
  - id: "GRV-010710"
    sha256: "43eee706d58f810f561fe889033f91cd002a437b8e311cd90ac2a16656558d47"
    state: "accepted"
  - id: "GRV-010730"
    sha256: "c40b8949f3f1b09ca96d95fa047762f0042be6ac311e0b5cac8e11f57715d3ab"
    state: "accepted"
  - id: "GRV-010814"
    sha256: "239ef8ae70ccf2eed9af1eb3e388d33c5f4d37187af691a55f38c8e9858c4d66"
    state: "accepted"
  - id: "GRV-010819"
    sha256: "c1895b28250bbc0ee98276ace4a3067270a06dcbc7e528c0aed287ef7d8a6be1"
    state: "accepted"
  - id: "GRV-010976"
    sha256: "86d59e3771d0df4eb1e524135b96183ecfe5453df555ef0a1d19dfca8f49e967"
    state: "accepted"
  - id: "GRV-010979"
    sha256: "6af55a32207c317db61550a82911620d6f1cfce66ed5d42b70f0ce6b20dd6ecb"
    state: "accepted"
  - id: "GRV-010989"
    sha256: "c53e9efc1ca75449fab0b4c9945312cdb38018c2922330e556167b3214af207d"
    state: "accepted"
  - id: "GRV-011086"
    sha256: "ef2aee31e91b04da15ed3d005a5b03102aac2d1ccbce3d9b6774aeec793de6b5"
    state: "accepted"
  - id: "GRV-011152"
    sha256: "caa1f1f46b7e0ce475c9f75536a54f888c50e7c06d5ca89f809daa00d1749803"
    state: "accepted"
  - id: "GRV-011178"
    sha256: "2b8c4d08de1e5f605fdd5e57a3fcea833767b58c339801c5a126cc73a4539c73"
    state: "accepted"
  - id: "GRV-011179"
    sha256: "1c6e11f5415556f38a7042e4e1edecb9f845fe11a56dcdc6e44a450146895f52"
    state: "accepted"
  - id: "GRV-011379"
    sha256: "564f1d44164bb913f9ca62c95b12568ee26b9201db1a81ba6177612919366569"
    state: "accepted"
  - id: "GRV-011457"
    sha256: "271345cdf9794d9c58c46746242350901c8bee086db06578e7ba8ebc05bdd8fa"
    state: "accepted"
  - id: "GRV-011489"
    sha256: "0b42661c8c0556920a8b6bb6557c9f24aeb75546b10f2fbca59ee6e2bdc1f1ff"
    state: "accepted"
  - id: "GRV-011630"
    sha256: "23dbc11fa0417480ae577afea563dceeb84706a6ebf8788cbda4e4a1d7dceb52"
    state: "superseded-by-finding"
  - id: "GRV-011636"
    sha256: "f2ec8320ac565fdb25abae3fea8d8a81cca9a94fee783091da118292037c9895"
    state: "accepted"
  - id: "GRV-011640"
    sha256: "1ef281e0d2cca78affa5f1fa3b218a5a51bf486c5ad999473fd15a1930a60d5b"
    state: "accepted"
  - id: "GRV-011679"
    sha256: "5ec856a95c1f8f857c8151052130f8b9046e4a38f342ceeaf905e917e9f7a9d0"
    state: "accepted"
  - id: "GRV-011680"
    sha256: "d29914f737ec2ddec993dca3ac775865dd8757a2d47c5cf540baa0cabe990816"
    state: "accepted"
  - id: "GRV-011687"
    sha256: "ef9d927c689274f5d2607181cb77ef161f4fdb10139b67a38e016939242084bf"
    state: "accepted"
  - id: "GRV-011721"
    sha256: "f7d64cebf401879f7aec04b6ca9a734288f66c68897b8c43825dcfa18bc0627d"
    state: "accepted"
  - id: "GRV-011755"
    sha256: "1144a6fd57d5edfee9e3362abd50ccc9392e18b0f423930166c957eccb996c52"
    state: "accepted"
  - id: "GRV-012168"
    sha256: "d29d04c486457f8cf342a79a3fb40b69fc2428320e27043d34d5db7713a88515"
    state: "accepted"
---

# Knowledge Web Digest: DIG-core-protocol-0032

## Scope

This digest synthesizes 40 merged `core-protocol` null-result records (39 with `state: accepted` and `GRV-011630` now `superseded-by-finding`, promoted to the accepted finding [FND-065146]; created `2026-12-13` through `2026-12-14`) centered on R1 reference SHA-256, HMAC, and the `pk_seed || zeros(48)`-prefixed tweakable hashes in `impl/shrincs.py` ([COD-bip-impl-r1-tweaked-hashes]) together with their specification rules and adjacent callers ([SPC-implementation-notes], [SPC-padding], [CON-hash-function], [SPC-tweakable-hash], [COD-bip-impl-r1-prfs-and-message-hashes], [SPC-performance], [SPC-hash-and-prf-functions], [COD-bip-impl-r1-addresses], [SPC-derived-constants], [COD-bip-impl-shrincs-verify], [COD-bip-impl-r1-xmss], [COD-bip-impl-r1-value-types], [COD-bip-impl-h-grind], [SPC-h-grind], [COD-bip-impl-slh-dsa], [COD-bip-impl-r1-wots-tw], [CON-adrs], [COD-bip-impl-message-digests], [COD-bip-impl-shrincs-keygen]). Reason codes across the 40 members are 14 `other`, 9 `wrong-assumption`, 8 `outside-model`, 5 `claim-survived`, 3 `already-known`, and 1 `blocked-knowledge`.

Prior-work context: this shard extends `GRV-000549` (which verified cached-seed-block SHA-256 compression counts for `T_sl`, `T_sf`, and `T_k`) and complements sibling digests `DIG-core-protocol-0011` (`H_grind` framing and grinding bounds) and `DIG-core-protocol-0015` / `DIG-core-protocol-0016` (22-byte `ADRS` packing and `WotsCPrf` binding) by consolidating cross-function Block-1/Block-2 separation, streaming and width geometry, HMAC key-length semantics, `pk_seed` reuse bounds, midstate caching/ABI invariants, and compiled/hardware port failure models across all seven padded-seed functions (`T_sl`, `T_sf`, `T_k`, `F`, `H`, `H_grind`, and `PRF`).

Baseline note: all 40 member records evaluated baseline `R1` (`SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`, `impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b` and `SHRINCS.md` blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`; two members (`GRV-010976`, `GRV-011086`) also inspected `PIN-R1-impl-bench` `jonasnick/shrincs-bench` at `13dd66d11acad092b0bf2dae64c511eb5570bd67`). Under active baseline `R4`, `impl/shrincs.py` remains byte-identical (`414ed01cf03ab909cc4c3e1e248b890a33d9b04b`) in both `PIN-R4-bip-impl` (`SHRINCS/shrincs-bip` at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`) and `PIN-R4-bip` (`SHRINCS/bips` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX/impl/shrincs.py`), and `PIN-R4-impl-bench` remains at commit `13dd66d1`, so code-level line citations carry over unchanged while R1 `SHRINCS.md` prose lines require re-mapping against `R4` `bip-XXXX.md`. All 40 record SHA-256 fingerprints were recomputed from the merged repository files with the checker's fingerprint rule and match the tuples of `TASK-921822`. Against the previous version, membership is unchanged and the only input change is `GRV-011630`, which moved from `rejected` to `superseded-by-finding` with a new fingerprint; the declared tuples reproduce `inputs_merkle_root` (`cc31e7ea…2cb8`) exactly. The previous refresh applied the three round-1 object reviews of this digest (`REV-007886`, `REV-007887`, `REV-007889`, all valid-narrower); their narrowings are kept.

## Confirmed discrepancies

- **`GRV-011630` misstates the stateful randomizer under a `pk_seed`-padding tag** [FND-065146] (accepted, verified severity Medium by `DEC-000146`; a contested-adjudication decision promoted from `MIS-000521`). The record claimed that `PRF_msg_sf` absorbs only `pk_seed`, the leaf and `M`, and therefore gives the same stateful `R` for the same seed, leaf and message under any tag written into the 48 zero bytes after `pk_seed`. Assumptions: R1 `impl/shrincs.py` at blob `414ed01c`, one seed keyed twice (zero padding and a 48-byte tag at all seven padded sites), the same stateful leaf, context and message. Under those assumptions the stateful signer builds `bound_message = 0x00 || len(ctx) || ctx || sl_root || message` (L1864) and passes it as `M` to `PRF_msg_sf` (L1866), whose HMAC message is `pk_seed || leaf || M` (L605-606); `sl_root` is computed by `xmss_node` over the padded tweakable hashes at keygen (L1725), so the tag changes `sl_root` and hence the HMAC input, and the record's script compared `R` only between stateless signatures. This refresh re-read those lines at blob `414ed01c` and confirms the input dependence; it did not re-run the finding's numeric recomputation. The defect lies in the member record's reasoning, not in `SHRINCS.md` or `impl/shrincs.py`, which pad with zeros.

No other member reports a divergence between `SHRINCS.md` and `impl/shrincs.py`. Out-of-shard accepted findings referenced by member records as adjacent context—absence of a per-key `pk_seed` uniqueness and HD-derivation rule (`FND-000018`, accepted `medium`, `R0`), `sf_root = zeros(16)` interaction with Assumption 4.1 (`FND-000853`, accepted `low`, `R1`), malicious-signer 128-bit layer-3 root collision for stateless message binding (`FND-002215`, accepted `medium`, `R1`), and Family B host-endian grinding counter encoding in C/C++ ports (`FND-003808`, accepted `low`, `R1`)—are tracked outside these 40 records.

## Verified invariants

### Domain separation, SHA-256 block geometry, and padding boundaries

- **Midstate length-counter errors fail closed without creating cross-function collisions**: Across all seven `pk_seed || zeros(48)`-prefixed functions (`PRF`, `F`, `H_grind`, `H`, `T_k`, `T_sf`, `T_sl`; `impl/shrincs.py` L400–513), omitting the 64-byte cached prefix from the bit-length counter, failing to reset the byte counter across calls, or omitting the SHA-256 length field alters outputs and causes keygen, signing, and verification to fail closed without aliasing distinct functions; `ADRS[9]` at absolute byte `73` separates callers even when input lengths match (`PRF` and `F` are both `102 B`) or are corrupted, on shared `SL_FORS_TREE = 3` callers separate `F` (`tree_height = 0`) from `H` (`tree_height >= 1`), and equating a 2-block call with a multi-block `T_sf`/`T_sl` final compression requires a SHA-256 compression collision. Notes that `SHRINCS.md` L1226–1227 describes function definitions as differing only in input length, while actual call sites additionally pass distinct address types [GRV-003923].
- **FORS height plays no role in separating `T_k` from `T_sf` and `T_sl`**: `SPHX_FORS_HEIGHT = 13` is not passed to `T_k`, `T_sf`, or `T_sl` (`impl/shrincs.py` L400–446); `T_k` always hashes 10 16-byte FORS roots (`246 B`). Separation among `T_k` (`246 B`, type `4`), `T_sf` (`598 B`, type `17`), and `T_sl` (`646 B`, type `1`) holds via both `ADRS[9]` (byte `73`) and SHA-256 input-length padding, and `T_k`'s sole reference call site `fors_pubkey_from_sig` (L1553) constructs `ForsRoots` internally. Scope caveat: `fors_pubkey_from_sig` does not itself assert signature length, and outer verifier length validation was not audited in this check [GRV-010672].
- **Block-2 SHA-256 padding unconditionally separates `H` from `F` and `PRF`**: All three primitives share Block 0 (`pk_seed || 0^48`) and finish in one final block (`B2[0..63]`), where `H` (`118 B` = `944` bits, `0x03B0`) always differs from `F` and `PRF` (`102 B` = `816` bits, `0x0330`) at two fixed padding positions regardless of `ADRS` or payload: `B2[54]` (`0x80` vs `0x00`, `W[13]` bit 15) and `B2[63]` (`0xB0` vs `0x30`, `W[15]` bit 7). `F` and `PRF` share 816-bit padding and are separated by disjoint `ADRS` type bytes at `B2[9]` (`(0, 3, 16)` vs `(5, 6, 21)`), while `F` and `H` on shared `SL_FORS_TREE = 3` are doubly separated by `tree_height = 0` vs `>= 1` and Block-2 padding [GRV-011178].
- **`T_sf` and `T_sl` diverge in Block 2 and length, with `2^64` truncated collision cost as specified**: `T_sl` (`646 B`, 11 blocks / 10 post-prefix, `WotsTwPk` type `1`, `keypair_index` in `word1`) and `T_sf` (`598 B`, 10 blocks / 9 post-prefix, `WotsCPk` type `17`, `word1 = 0`) diverge at absolute byte `73` and in SHA-256 length padding (`5168` vs `4784` bits). Because both truncate to 16 bytes, generic cross-function collisions cost `~2^64` (confirmed empirically across width-reduced `W = 16, 24, 32` checks) rather than `2^128`; as `SHRINCS.md` L3438–3440 (`why128`) states, SHRINCS relies on `~2^128` keyed addressed second-preimage resistance rather than 128-bit collision resistance, while 256-bit internal-state collisions stay `~2^128` and fixed lengths plus truncation prevent length extension [GRV-011179].
- **`pk_seed = 0^16` introduces no within-key cross-function collision**: Because all seven tweaked hashes already share Block 0 (`pk_seed || 0^48`) for every key, setting `pk_seed = 0^16` only fixes Block 0 to `0^64`; `T_k` (`246 B`, type `4`, 4 blocks), `T_sf` (`598 B`, type `17`, 10 blocks), `T_sl` (`646 B`, type `1`, 11 blocks), `F`, `H`, `PRF`, and `H_grind` remain separated at byte `73` and by block counts/bit-length padding, and unpadded `PRF_msg_*` (HMAC `0x36`/`0x5C` masks) and `H_msg_*` (`R`, root, or 32-byte inner digest in Block 0) remain separate. Per-key random `pk_seed` remains necessary for cross-key multi-target isolation (`FND-000018`; the `sf_root = 0^16` proof-assumption case is tracked separately in `FND-000853`) [GRV-011640].
- **Unpadded `H_msg_sl` Block 0 overlaps `F`/`PRF` only under 368 fixed zero key bits**: Following FIPS 205 SHA-2 message hashing, `H_msg_sl` omits 48-byte `pk_seed` padding; its inner Block 0 (`R || pk_seed || sl_root || 0x00 || len(ctx) || ctx || sf_root...`) matches `pk_seed' || 0^48` only when `R = pk_seed'`, `pk_seed = 0^16`, `sl_root = 0^16`, `ctx` is empty, and the first 14 bytes of `sf_root` are zero (`368` zero bits in the public key, probability `2^-368` for random keys), while its outer Block 0 requires `pk_seed = 0^16` and an all-zero 32-byte inner digest. Even with a crafted 102-byte inner match, the signing digest comes from the separate outer hash and reveals no `sk_seed`, and `PRF_msg_sl` never has 48 trailing zero bytes because of HMAC pads. Assumes equal-input analysis only. `H_msg_sf` has the same field widths in its first 48 inner bytes (`R || pk_seed || sf_root` against `R || pk_seed || sl_root`, `impl/shrincs.py` L533 and L561), but only the first 32 are necessarily equal for the same `R` and seed (`REV-007889`) [GRV-011379].
- **Pinned SHRINCS texts establish no equality between a Taproot tagged-hash midstate and `pk_seed || 0^48`**: Neither `PIN-R1-bip` (`SHRINCS.md`) nor `PIN-R1-bip-impl` (`impl/shrincs.py`) defines `CSHA256`, a Taproot tag string, or a Taproot tagged-hash midstate (`taproot` appears only in an unstructured-tree footnote at L3441 and BIP-340 only in a verification-cost comparison at L122–123), so equality of those 64-byte blocks is not shown in the SHRINCS texts. Scope caveat: Bitcoin Core source was not opened (`blocked-knowledge`) [GRV-011679].
- **Streaming conformance across all 16-byte item-list block crossings for `T_k`, `T_sf`, and `T_sl`**: Reference `T_k` (10 items, `246 B`, tail `54 B` — one byte below the 55-byte single-block padding limit), `T_sf` (32 items, `598 B`, tail `22 B`), and `T_sl` (35 items, `646 B`, tail `6 B`) hash complete byte concatenations. In any streaming implementation preserving byte order and total byte count (including the 64-byte cached prefix), post-prefix item `j` starts at offset `22 + 16j`, so items `j = 2 + 4r` cross 64-byte block boundaries as `10 + 6` bytes (including `T_sl`'s final item `j = 34`); verified across all `1,301` two-part suffix cuts, item-by-item and 1-byte updates, 38 crossing one-bit sensitivity controls, and all `4 * 32,768` single-item phase cut masks (does not exhaust all arbitrary multi-cut schedules or audit a native buffer) [GRV-004582].
- **SHA-256 block counts under hypothetical hash-width changes depend on element-count assumptions**: R1 fixes output width at `16` bytes with no width switch and truncates after `hashlib.sha256`. Holding payload counts fixed (`35`/`32`/`10` for `T_sl`/`T_sf`/`T_k`), widths `n = 20` and `n = 24` bytes raise total blocks from `(11, 10, 4)` to `(13, 12, 5)` and `(15, 14, 6)` (subtract 1 after a cached Block 0) without placing any final remainder in `56..63` (`T_sf` remainders can only be `22` or `54`), whereas `n = 23` puts `T_k` at remainder `60` (`316 B`), forcing a padding-only 6th block. Assumption caveat: if message chain counts also scale with `8n` (e.g., `n = 20` giving 40 message + 3 checksum = 43 chains), `T_sl` grows to `946 B` (`15` blocks instead of `13`) [GRV-004239].
- **Sending a full 22-byte `WotsCGrind` address forces a third SHA-256 block on every trial**: R1 `H_grind` hashes only the leading 10 address bytes (`impl/shrincs.py` L480–495), totaling `116 B` (2 blocks; 1 compression per trial after cached Block 0). Appending the 12 trailing zero address bytes raises input length to `128 B` (spilling past the 55-byte post-prefix single-block limit at 14 address bytes), forcing a 3rd padding-only block (`+50%` uncached or `+100%` cached compressions per trial for equal workloads) and producing incompatible digests verified across all `65,536` counters on a fixed test tuple; because signing halts on the first valid counter, actual trial counts across encodings need not match [GRV-009331].

### HMAC-SHA256 key-padding and `PRF_msg` domain separation

- **HMAC zero padding preserves every distinct 16-byte `sk_prf` without entropy loss**: Although raw RFC 2104 HMAC maps an empty key and `0^16` to the same 64-byte all-zero key block, an empty key is outside R1's 16-byte `sk_prf` domain (`seed[16:32]`). Both `PRF_msg_sl` (`sk_prf || 0x00^48`, masked with `0x36`/`0x5C`) and `PRF_msg_sf` (`sk_prf || 0xFF^48`, yielding suffix bytes `0xC9`/`0xA3`) injectively preserve all 16 key bytes, stay disjoint at byte 17 across paths, and neither add nor remove generator entropy (checked with `.NET` `HMACSHA256.HashData` controls; proves key-block injectivity rather than output collision freeness) [GRV-008298].
- **R1 `hmac_sha256` never hashes `PRF_msg_sf`'s 64-byte key, and an off-by-one `>= 64` port bug stays verifiable**: R1 `hmac_sha256` (`impl/shrincs.py` L383–395) has no key-hashing branch and matches standard RFC 2104 / FIPS 198-1 for both reference call sites (`PRF_msg_sl` 16 B, `PRF_msg_sf` 64 B). A custom port that hashes keys at `len(key) >= 64` alters only `PRF_msg_sf`, changing deterministic stateful randomizer `R` (diverging from stateful signing vectors) while keeping signatures valid under every conforming verifier (verifiers read `R` from the signature) and retaining separation from the stateless key block; checks covered R1 spec/reference only, not compiled ports [GRV-011457].
- **Over-long `sk_prf` values cannot reach `PRF_msg_sf` in R1, with three distinct failure modes if forced**: R1 slices `sk_prf` to 16 bytes at keygen and signing (`impl/shrincs.py` L1722, L1838), so `PRF_msg_sf` always passes an exact 64-byte key. For a hypothetical `>= 17`-byte `sk_prf` (`>= 65`-byte key): unmodified reference code raises `AssertionError` in `zeros(64 - len(key))` (L32); under `python -O` (asserts stripped), `xor` via `zip` (L61) silently truncates past 64 bytes (dropping trailing `0xFF` bytes, reasoned statically); and a standard library HMAC hashes the key to 32 bytes plus 32 zero bytes, losing the explicit 48-byte `0xFF` block tail while remaining signer-local and invisible to verifiers [GRV-011636].

### `pk_seed` binding, zero-seed behavior, and multi-target bounds

- **No universal zero-node precomputation table exists for WOTS-TW chain step 14**: Because `F` (`102 B`) binds each key's 16-byte `pk_seed` and full 22-byte `WotsTwHash` address (`layer`, `tree_address`, `type = 0`, `keypair_index`, `chain_index`, `hash_index`), no pre-key or cross-key zero-node table applies across keys with distinct `pk_seed` values. At digit `14` (one verification `F` call at `hash_index = 14`; digit `15` performs zero calls), substituting `0^16` preserves a single chain tip with exact probability `2/N - 1/N^2 = 2^-127 - 2^-256` (`N = 2^128`) in the independent random-function model (accounting for both honest `X = 0^16` and distinct-input collision, verified exhaustively on `N = 2, 3, 4`). Caveats: a known public `pk_seed` still permits per-key/per-address pre-signature work without exposing tips, and shared `pk_seed` keys lose cross-key separation (`FND-000018`) [GRV-003768].
- **Cached Block-0 midstate halves per-guess `PRF` work identically for every public `pk_seed`**: Absorbing `pk_seed || 0^48` once reduces each `PRF` (`102 B`, 2 blocks) evaluation against a revealed FORS preimage (present in every stateless signature) or digit-0 WOTS chain value from 2 compressions to 1 compression — the exact `2x` (`1`-bit) speedup already stated in `SHRINCS.md` L1231–1232. An all-zero `pk_seed` (probability `2^-128` under CSRNG keygen) provides no extra speedup beyond any other public `pk_seed` (only letting the constant Block-0 midstate be written before reading a key) and leaves the `2^128` `sk_seed` search space unchanged [GRV-006140].
- **Two keys sharing one `pk_seed` pool matching-address targets for at most 1 bit with zero cross-key transfer**: Because `Address` carries no key identifier, two keys with identical `pk_seed` (`2^-128` by chance; wallet-derivation gap tracked in `FND-000018`) evaluate identical `F`, `H`, `T_sl`, `T_sf`, `T_k`, and `PRF` functions at every shared address — all stateless addresses (`525` `F` + `1` `T_sl` per WOTS-TW keypair, plus FORS) and overlapping stateful leaves under `shrincs_sf_leaf_select` (all `2^d` for equal balanced depth `d`, `0` for unequal balanced depths, `D + 1` for equal unbalanced depth `D`, `min(D1, D2)` for unequal unbalanced depths, and `1`/`2`/`0` for balanced `d` vs unbalanced `D` when `d < D`/`d = D`/`d > D`). Pooling 2 keys yields at most a `2x` (`1`-bit) generic search speedup (`2^127` classical / `2^63.5` quantum; `log2(U)` bits for `U` keys) while independent `sk_seed` values and root-bound `H_msg_*` prevent preimage or signature transfer between keys [GRV-011152].
- **`pk_seed = 0^16` does not reduce honest-victim cross-key grafting to `2^64` and cross-root binding blocks naive replay**: Matching a fixed honest victim's 16-byte `sf_root`, `sl_root`, or internal node at `ADRS` requires `2^128` fixed-target second-preimage work regardless of whether `pk_seed = 0^16` or any other constant (dropping to `2^128 / U` only if `U` honest victims violate random `pk_seed` generation, requiring `U = 2^64` for `2^64` work), whereas a `2^64` birthday search yields only same-party self-collisions. Live checks on `impl/shrincs.py` confirm that cross-root binding (`sl_root` in stateful `bound_message`, `sf_root` in stateless message prefix) rejects direct signature replay across keys sharing `(pk_seed = 0^16, sf_root)` or `(pk_seed = 0^16, sl_root)`, whereas an adversary who actually finds a colliding secret subtree (at `2^128` single-victim cost) can compute a fresh signature using the victim's public opposite root; malicious-signer stateless root-collision message binding is tracked separately in `FND-002215` [GRV-011721].
- **A `2^64`-population `pk_seed` birthday collision transfers no WOTS+C preimages and saves at most 1 bit on `F` inversion**: Across `U = 2^64` keys (`0.5` expected colliding `pk_seed` pairs, `Pr >= 1 pair = 0.3935`; `1.0` expected pair at `U = 2^64.5`), independent 128-bit `sk_seed` values keep WOTS+C chains independent (collision probability `<= (s + 1)/2^128 <= 2^-124` at step `s <= 15`), so revealed chain values do not transfer. Sharing `F` inversion or a generic TMTO table across the colliding pair at identical `(h, i, c, s)` yields at most a `2x` (`1`-bit) speedup (`2^127` classical / `2^63.5` quantum, `T * S >= 2^127`), forward chain advancement cannot bypass the constant-sum-240 backward-step requirement, and `sf_root` binding in `H_msg_sf` blocks cross-key replay [GRV-011755].

### Midstate caching, reset/ABI/memory-safety semantics, and endianness

- **Reference `impl/shrincs.py` never deserializes a SHA-256 midstate and has no `buflen` copy path**: `sha256` (L372–381) passes each complete byte string to `hashlib.sha256`, the seven padded-seed functions (L400–513) build full concatenations with no cached context or FFI struct, and value-type annotations (L171–222) describe SHRINCS types rather than hash buffers, ruling out unvalidated `buflen >= 64` unsigned-underflow copies at the pinned targets. After absorbing the exact 64-byte `pk_seed || 0^48` block in any compliant streaming port, the partial buffer is empty (`buflen = 0`, `bytes = 64`), and `hmac_sha256`'s `64 - len(key)` is guarded by `zeros`'s `assert n >= 0` with only 16- and 64-byte callers [GRV-005748].
- **Base `Reset()` discards cached `(H_mid, 64)` in hypothetical wrappers, whereas R1 has no persistent hash wrapper**: In a resettable wrapper that caches `(H_mid, 64)` after `pk_seed || 0^48`, delegating reinitialization to a base SHA-256 `Reset()` restores `(H_0, 0)` (distinct from the counter-only `(H_mid, 0)` bug); subsequent suffix-only calls compute ordinary `SHA-256(suffix)` and diverge on all seven layouts (`F`, `PRF`, `H_grind`, `H`, `T_k`, `T_sf`, `T_sl`, confirmed by independent model: post-call reset leaves call 0 matching and calls `>= 1` diverging, while re-feeding `P || X` after reset stays exact). R1 `impl/shrincs.py` creates a fresh one-shot `hashlib` digest on every call and contains no `CSHA256` or `Reset()` [GRV-005817].
- **No pinned R1 code truncates `pk_seed` or keys a midstate cache by 64 bits**: Every tweakable hash in `impl/shrincs.py` hashes the full 16-byte `pk_seed` without caching. In a hypothetical port, a 64-bit cache key collides around `2^32` distinct seeds and returns a mismatched midstate that fails closed at root comparison (`sl_root`/`sf_root`), while two keys sharing a truncated `pk_seed` still derive unrelated roots from independent secret `sk_seed` values [GRV-010710].
- **No C code or padded cache-key struct exists at the R1 BIP pins**: `PIN-R1-bip` and `PIN-R1-bip-impl` contain no `.c`/`.h`/`.cpp`/`.hpp` files, `impl/shrincs.py` caches nothing, and the spec's recommended cache input (`pk_seed || 0^48`) consists solely of 64 fully defined bytes; spurious cache misses from uninitialized C struct padding could occur only in external C ports keying caches by padded structs [GRV-010814].
- **CPython `hashlib.sha256` midstate snapshots resist post-update buffer mutation and short-input tearing**: Tested on CPython 3.9.6 and 3.11.2, `update()` and `copy()` snapshot internal state so mutating a caller's `bytearray` or `memoryview` afterward leaves cached midstates unchanged, `impl/shrincs.py` converts inputs via `bytes(message)` (L381), and no pinned Python checkout calls `hashlib` with `.copy()`. Concurrent-writer tearing occurs only at or above `HASHLIB_GIL_MINSIZE = 2,048` bytes (`0/20,000` torn at `64 B` vs `~1,450/20,000` at `2,048 B` and `60/60` at `8 MiB`), which exceeds every `pk_seed` block (`64 B`) and tweaked-hash input (`102..646 B`) and affects only long mutable caller messages passed directly to `H_msg_*` (failing closed unless the same torn message is re-presented). Caveats: free-threaded CPython `3.13t+` without a GIL was not tested, and deferred-hashing bindings behave differently [GRV-010989].
- **Local round trips can hide boundary word-order reversals that fixed external vectors detect**: Reversing bytes inside each 4-byte word (`W`) of `pk_seed` on export and inverting `W` on import preserves every local sign-and-verify round trip while changing all 6 public-key fingerprints against fixed `TVS-000024` rows. Inside `H`, a little-endian load followed by a little-endian store preserves R1 bytes (`18/18` `TVS-000022` stateful roots match), whereas applying `W` to `pk_seed` or `ADRS` alone breaks `18/18` roots (matching neither expected roots nor `W(expected)`), demonstrating that cross-checking fixed vectors detects the mismatch. Scope caveat: checks cover public fixtures and 18 stateful rows, not stateless row 19 or signing [GRV-004457].
- **Distinguishing swapped SHA-256 bit-length trailers from wrong byte counts requires multi-block lengths such as `T_sl`**: `impl/shrincs.py` delegates length trailers to `hashlib` with no custom length writer. For diagnosing custom length writers across 6 counting rules and 4 byte orders (`24` cases), `F` (`102 B`, required trailer `00000000 00000330`) yields only 16 distinct trailers because omitting the 64-byte prefix coincides with `L mod 64` and `L mod 256` coincides with `L`, whereas `T_sl` (`646 B`, `00000000 00001430`) separates all 24 cases (`321 B` is the smallest standalone multi-block length separating all 24, and 4 adaptive byte reads identify the case while 3 cannot). Caveats: assumes one consistent count rule and order across calls, and testing a nonzero upper 32-bit length word requires a separate synthetic control such as `102 + 2^29` bytes [GRV-009051].
- **Raw `memcpy` midstate export across FFI silently diverges on byte-order mismatch**: Because SHA-256 working state is stored in eight host-endian 32-bit words while the specification defines big-endian digests, exporting `ctx->state` via raw `memcpy` on little-endian hosts (`x86_64`/`ARM64`) and decoding as big-endian `u32` words across FFI silently computes every derived hash from a byte-swapped state, causing cross-implementation verification splits; ports must serialize midstate explicitly in canonical big-endian order (or keep state private) and run cross-language KATs [GRV-010552].
- **Portable C SHA-256 requires one consistent endianness across state, message words, and length**: Guarding `bswap32` with host-endian `#if` conditionals such that big-endian state words are combined with swapped message/ADRS words or length fields causes silent architecture-dependent digest divergence (e.g., `s390x`/`ppc64be` vs `x86_64`) in consensus-critical verification; implementations must enforce one canonical conversion at the compression boundary and test cross-architecture KATs [GRV-010555].
- **Host-order `std::bit_cast` loads of `pk_seed || 0^48` diverge on little-endian hosts and fail KATs**: R1's Python reference forms no 32-bit SHA-256 word array, while `PIN-R1-impl-bench` (`verifier/shrincs_verify.cpp` L415) loads words with `GetBE32`. In a hypothetical C++20 port using host-order `std::bit_cast` on Block 0, big-endian hosts match whereas little-endian hosts diverge whenever any of the four `pk_seed` words is not a byte palindrome (probability `1 - 2^-64`; `200/200` random `F` digests differed by `~63.9/128` bits), failing KATs immediately; same-host `bit_cast` export/import of the 8 state words round-trips unless one side converts explicitly to big-endian (related Family B host-endian grinding counter divergence is tracked in `FND-003808`) [GRV-010976].
- **Reference WOTS and XMSS hash calls avoid shared buffers and C strict-aliasing casts**: `impl/shrincs.py` passes fresh complete byte strings to `hashlib.sha256` and returns fresh 16-byte slices (`F`, `T_sl`, `T_sf`, `H`, and XMSS parent chaining consume child bytes before returning parents). In a hypothetical C port, inspecting `uint32_t` words through `unsigned char` (or `uint8_t` when typedef'd to `unsigned char`) is defined under C11 §6.5, whereas reading a declared `uint8_t` digest array through a `uint32_t*` lvalue is strict-aliasing undefined behavior even if aligned (and misaligned pointer casts are separately UB, e.g., offsets `86`/`102` are `2 mod 4` in a 4-byte-aligned packed input); corrupting an unread XMSS child additionally requires overlapping result/child storage, and `-O3` alone does not guarantee a specific reordering [GRV-005687].

### Hardware-acceleration, SIMD, compiler, and non-Python port hazards

- **SHA-NI register permutation errors fail closed and do not exist in pinned R1 code**: `impl/shrincs.py` delegates SHA-256 to `hashlib` with no SHA-NI intrinsics. In a hypothetical SHA-NI port, permuting `ABEF`/`CDGH` state register views corrupts the cached `pk_seed` midstate and all derived `F`/`H`/`H_grind` outputs, failing closed (signatures reject under conforming verifiers, immediate KAT failure, no forgery) [GRV-010665].
- **Four emulated two-round x86 SHA-256 Block-0 operand-order faults break all seven padded-seed hashes deterministically**: Emulating an x86 two-round SHA-256 kernel on Block 0 across `3,000` random 118-byte `H`-shaped inputs shows that never alternating operands, swapping one round pair, adding saved state to transposed registers, or reading final registers transposed each changes `3,000/3,000` 16-byte outputs (zero surviving 32-bit words) across all seven `pk_seed || 0^48` hashes while leaving `H_msg_*` and `PRF_msg_*` unchanged. A port using the faulty kernel on both signing and verification remains deterministically self-consistent while failing R1 interoperability and any KAT, whereas mixed hardware/portable sign-verify deployments fail immediately. Caveats: Python emulation on one length, no hardware execution or cryptographic-strength analysis of the faulty hash [GRV-010819].
- **No SHA-256 `K[0..63]` constant table or SHA-NI schedule exists in the R1 BIP pins**: `SHRINCS.md` cites FIPS 180-4 without reproducing `K[0..63]` and mentions hardware SHA-2 and `H_grind`'s 8-zero message-schedule alignment only at the specification level, while `impl/shrincs.py` calls `hashlib.sha256`; round-constant endianness corruption of SHA-NI Block-1 schedules is outside the pinned R1 model [GRV-011687].
- **ARMv8-CE `ABCD` overwrite before `vsha256h2q_u32` fails closed and is absent from pinned R1 code**: No pinned R1 file uses `vsha256hq_u32` or `vsha256h2q_u32`. In a hypothetical ARMv8-CE port, overwriting `ABCD` between the two instructions drops the pre-round state half required by `vsha256h2q_u32`, corrupting the cached `pk_seed` midstate and all derived hashes so signatures reject under conforming verifiers and KATs fail on the first hash [GRV-010677].
- **Missing `vrev32q_u8` after a cached midstate diverges across all seven calls except zero-address `F` with vector 0 only**: Neither pinned R1 file contains ARMv8-CE code or a midstate cache. In a Python model of little-endian AArch64 omitting `vrev32q_u8` on 16-byte loads in Block 1 (after a correct cached midstate), `200/200` random samples diverged for all seven padded-seed calls when leaving vector 0, vectors 0–1, vectors 1–2, full Block 1, or all later blocks unswapped—except when all `WotsTwHash` address fields are zero (`type = 0`, words `0..3 = 0`) and only vector 0 omits `vrev32q_u8` (`0/200` diverge for `F`), so a dedicated Block-1 kernel requires KATs with nonzero addresses. Caveat: hash-level model only, not executed on ARM hardware or full signatures [GRV-012168].
- **No pinned R1 repository implements RISC-V `Zvknha`/`Zvknhb`, and `EGW=128` byte-order errors fail KATs immediately**: Auditing all pinned R1 repositories finds zero RISC-V `Zvknha`/`Zvknhb` (`vsha2ms.vv`, `vsha2ch.vv`, `vsha2cl.vv`) code. In a hypothetical `SEW=32, EGW=128` RISC-V driver, omitting `vrev8.v` on Block-1 `ADRS || M` words or assuming fixed 256-bit `VLEN` lane layouts produces a non-SHA-256 compression on Block 1 that deterministically fails standard SHA-256 KATs and every R1 vector [GRV-011489].
- **8-way SIMD tail lanes cannot overwrite adjacent `ADRS` words because `T_sl` and `T_k` remain scalar and lane `ADRS` columns are SoA-isolated**: Neither R1 `impl/shrincs.py`/`SHRINCS.md` nor the audited multi-lane verifier `PIN-R1-impl-bench` (`jonasnick/shrincs-bench` `verifier/shrincs_verify.cpp` at `13dd66d1`, blob `9f49cb29`) lane-batches `T_sl` (`35` tips, `646 B`) or `T_k` (`10` roots, `246 B`); both invoke scalar `th()` (L393, L461), and `LaneHash<N, Words>` (L226–244) handles only 16-byte `F` and 32-byte `H`. In the upstream lane-batched `Chains` (`35 = 4*8 + 3` active / `5` idle) and `Fors` (`10 = 1*8 + 2` active / `6` idle) loops, `LaneAdrs<N>` stores per-lane `word2`/`word3` in isolated Structure-of-Arrays columns (`w3[N]`, `w4[N]`, `a5[N]`), and idle tail lanes write only column `l` and are guarded out of step updates and write-back (`left[l] == idle` / `g + l < K`) [GRV-011086].
- **A signed `>>` for `>>>` in a JS/TS/Wasm SHA-256 port breaks every tweaked-hash digest, not only high-bit inputs**: R1 `impl/shrincs.py` uses Python arbitrary-precision integers and `hashlib` with no 32-bit shifts, and no JS/Wasm verifier is pinned in scope (the mempool explorer is inventory-only). In a modeled JS/Wasm SHA-256 port, replacing `>>>` with signed `>>` in round rotations (`Sigma0`/`Sigma1`), schedule rotations (`sigma0`/`sigma1`), or schedule shifts (`>> 3`, `>> 10`) fails `abc` and empty-string KATs and corrupts `2,000/2,000` `F` digests and `5,000/5,000` Block-0/Block-1 states regardless of whether `pk_seed` or `ADRS` words have bit 31 set (because 3/8 IV words and 31/64 `K` constants have bit 31 set; only schedule-only faults preserve an all-zero Block 0, while `(w >> k) & 0xff` output masking and `<<`/`|` packing are harmless) [GRV-010730].
- **R1 Python reference has no compiled code, unaligned loads, or auto-vectorized XOR/`ADRS` loops**: `impl/shrincs.py` builds `xor` (L54–61) over zipped byte pairs, builds `Address.pack` (L256–282) via explicit big-endian `to_bytes`, and passes concatenated byte strings to `hmac_sha256` and `T_sl`, leaving no raw memory load or loop for compiler auto-vectorization to miscompile; unaligned-access and compiler-flag behavior applies only to separate compiled pins not audited in this check [GRV-010979].
- **C/C++ `-fstrict-overflow` signed length-shift hazards lie outside the R1 Python model**: `SHRINCS.md` (L545–568) defines non-wrapping mathematical integers and `impl/shrincs.py` delegates 64-bit SHA-256 bit-length encoding to `hashlib` (`T_sl` fixed at `646 B`, `H_msg_sl` bounded at `<= 2^61 - 1 - 48`, `H_msg_sf` bounded at `<= 2^61 - 1 - 57`), containing no C/C++ signed shift or `-fstrict-overflow` flag; compiled C/C++ ports were not read in this check [GRV-011680].

## Unverified boundaries

- **Compiled C, C++, Rust, and hardware-accelerated R4 implementations**: At most 36 of the 40 records are confined to R1 `impl/shrincs.py` and `SHRINCS.md`: `GRV-010976` and `GRV-011086` also audit `PIN-R1-impl-bench` (unchanged at `PIN-R4-impl-bench` `13dd66d1`), `GRV-004457` also cites the vector generator and `vectors/signatures_valid.csv.fp` (a whole-file fingerprint, which cannot show coverage of individual address patterns), and `GRV-011687` also cites `tools/pydoc_insert.py`. Several members additionally searched other pinned repositories, but none establishes full coverage of the R4 compiled ports. Verifying midstate cache initialization/reset (`GRV-005817`, `GRV-003923`), canonical big-endian serialization across FFI and big-endian architectures (`GRV-010552`, `GRV-010555`, `GRV-010976`), C strict-aliasing and compiler flags (`GRV-005687`, `GRV-010979`, `GRV-011680`), HMAC 64-byte boundary handling (`GRV-011457`, `GRV-011636`), and any SHA-NI, ARMv8-CE, AVX2, or RISC-V vector kernels (`GRV-010665`, `GRV-010677`, `GRV-010819`, `GRV-011489`, `GRV-012168`) across `PIN-R4-libshrincs`, `PIN-R4-libshrincs-hgrind`, `PIN-R4-libshrincs-full`, `PIN-R4-net-node`, `PIN-R4-net-wallet`, and Family B (`PIN-R4-famB-c`, `PIN-R4-famB-cpp`, `PIN-R4-famB-rs`) remains open for pin-specific audits.
- **Network tags in `pk_seed` padding (input `GRV-011630`, now superseded by [FND-065146])**: The record's other statements (a tag in the 48 zero bytes keeps `pk_seed` but changes `sl_root` and `sf_root`, so the result is a different key that unmodified R1 verifiers reject; `PRF_msg_*` and `H_msg_*` take no `pk_seed` padding) are not carried as invariants, since the record is superseded and no other member re-derives them. The stateful-`R` question this bullet left open is settled by [FND-065146]: `sl_root` enters `PRF_msg_sf` through `bound_message`, so equal stateful `R` across tagged keys would require equal `sl_root` or an HMAC output collision. A fresh check of the record's key-fork and cross-verification results by a record that is not superseded remains open.
- **Cross-system Taproot tagged-hash midstate comparison**: `GRV-011679` verified only the pinned SHRINCS texts (`blocked-knowledge`) and did not inspect Bitcoin Core's `CSHA256` Taproot tagged-hash midstate constants; confirming non-equality against actual `PIN-R4-net-node` `TaggedHash` midstate code requires auditing the node pin directly.
- **Outer verifier length checks and free-threaded Python runtimes**: `GRV-010672` explicitly left outer `shrincs_verify` / `slh_dsa_verify` malformed-length checks before `fors_pubkey_from_sig` -> `T_k` unaudited, and `GRV-010989` did not test free-threaded CPython (`3.13t+` without a GIL) or deferred-hashing bindings where short mutable buffers could race during `update()`.
- **R1-to-R4 prose line-number re-mapping and comprehensive per-algorithm KATs**: While `impl/shrincs.py` (`414ed01cf03ab909cc4c3e1e248b890a33d9b04b`) is byte-identical between R1 and R4 (`PIN-R4-bip-impl` and `PIN-R4-bip`), all specification prose line citations in this shard reference R1 `SHRINCS.md` (`1fb1f2a8`) rather than R4 `bip-XXXX.md` (Version 0.2.0); re-verifying prose guidance on midstate caching, `T_sf`/`T_sl` separation wording (`GRV-011179`), and nonzero-address per-primitive KAT coverage (`GRV-004457`, `GRV-004582`, `GRV-012168`) against R4 `bip-XXXX.md` and `PIN-R4-bip-vectors` remains open.
