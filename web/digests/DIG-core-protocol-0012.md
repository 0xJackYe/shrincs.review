---
id: "DIG-core-protocol-0012"
type: "web-digest"
title: "H_grind framing, SHA-256 schedule invariance, SIMD safety, and sum-240 bounds"
summary: "Synthesizes 40 null-result checks on COD-bip-impl-h-grind (39 accepted; GRV-011516 superseded via FND-065052, a duplicate of accepted FND-003993): 116-byte H_grind framing, counter serialization, domain separation, Block-2 schedule invariance, SIMD safety, sum-240 and collision bounds."
authors: [95519094]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-17"
license: "MIT"
stratum: "core-protocol"
task: "TASK-910708"
lease: "LSE-055557"
targets:
  - "COD-bip-impl-h-grind"
cross_stratum_refs: ["FND-065052", "FND-003993"]
themes:
  - "h-grind"
  - "sha256-schedule"
  - "domain-separation"
  - "simd-kernels"
  - "sum-240-bounds"
  - "counter-serialization"
inputs_merkle_root: "0060f7824e69597921bbb8846cce533abe88c43c06446603dd6bd155df9659a2"
records:
  - id: "GRV-004611"
    sha256: "c7c65b8b5bc1bbb7de2b422e447e9c88efdff5afed0af4f5816f30b104f39e50"
    state: "accepted"
  - id: "GRV-004768"
    sha256: "a6e5ff80fcd166d072e0d33a51e7ab492ba8655f5c3d623a72f665d7e5dfdd8f"
    state: "accepted"
  - id: "GRV-005315"
    sha256: "01016acfcf04c0346345ed6fabc6d5d865c6ee0ce53f66298808599c94544071"
    state: "accepted"
  - id: "GRV-005728"
    sha256: "f4855bcc1f23420300762b6cfb0363e34ae2eb93e4184cf210e6a24486adf43a"
    state: "accepted"
  - id: "GRV-005889"
    sha256: "437c72e157eca863c0e9f7d5200897e2a255f5d1f01f86adffba877210dd1abf"
    state: "accepted"
  - id: "GRV-005890"
    sha256: "11cab8882c553e5e4fb9f56ef5661e9e3a84077c86af8fb3673934ca34716605"
    state: "accepted"
  - id: "GRV-005906"
    sha256: "ea16a8a272409b971c73b14e83bb8b5db7921a366d1f1de17b8d1d3d9986828c"
    state: "accepted"
  - id: "GRV-005953"
    sha256: "dbd5a3db9bafd6b4f913f8975e12843a510fc6a154a90e957f6815c2d4f0925b"
    state: "accepted"
  - id: "GRV-006851"
    sha256: "0f661798306198c5af66dd86d445b92b888ce64344f16121a8fbaadd8f2d9999"
    state: "accepted"
  - id: "GRV-006899"
    sha256: "8b5e76826d8adf377f6a006f36a75f5c336764766c45b0c3a5e33bf4354e2d15"
    state: "accepted"
  - id: "GRV-007901"
    sha256: "d4693433ab2866c19ef9d24e69044a14daaf93a79744b305035ab29920ad465c"
    state: "accepted"
  - id: "GRV-008165"
    sha256: "bebad32b91a25d497cea617c18b1ab82dc1c4564469606694bbb5a0046ec954b"
    state: "accepted"
  - id: "GRV-009627"
    sha256: "4be26eacaa33ead680b05640d8509febc260a7227f9a3a17d5501980fb4f5335"
    state: "accepted"
  - id: "GRV-009862"
    sha256: "f2bb08fa9cf46278b5ccd95675a39216fb30b43566571ec1c691974b50eb630b"
    state: "accepted"
  - id: "GRV-010530"
    sha256: "c7ed9ec473361959bb48ecec151941d90dd81ad077672a210e6f8d8104698f86"
    state: "accepted"
  - id: "GRV-010556"
    sha256: "05b995cb634870d673828ed3aeae93f36c001167ba55fc5c117124a504ab18de"
    state: "accepted"
  - id: "GRV-010611"
    sha256: "85e369dc51e507406671a6334281d1e03e857f038d8f0f8d78a8e2661034b420"
    state: "accepted"
  - id: "GRV-010613"
    sha256: "4f279e69527570a4d4652c079998423cbdb24f62210330c70a276e30fb3a7edf"
    state: "accepted"
  - id: "GRV-010674"
    sha256: "b5dcb00081370523178d5832289dbe71db3a2d7d503f0e25a1512b086881fbfd"
    state: "accepted"
  - id: "GRV-010688"
    sha256: "ba107675f684f2de0315017b64aa55b3c9d7353fe37d8f2adf4d4adc853b92c5"
    state: "accepted"
  - id: "GRV-010750"
    sha256: "1532f42b82b979afd684eb866a314a55a9a02d2af89e720bb3e89b64a7563689"
    state: "accepted"
  - id: "GRV-010890"
    sha256: "c2988b9a33d38672b30df04711eb74e648dc374e6b992eb9defdad41e1b6a917"
    state: "accepted"
  - id: "GRV-010906"
    sha256: "cd9124fbc08bfb7ec274f04262c8dac39b6ffab0428a71ae81fd59c0198a1fe5"
    state: "accepted"
  - id: "GRV-010924"
    sha256: "5d31f20a8eefd9f9f22eeff46948d75324a3539c7225711ef506dc8c759ed143"
    state: "accepted"
  - id: "GRV-011050"
    sha256: "d335b5aa75545320148f20017a7059d541ee7fe8e955f8d4cb95065db1b30843"
    state: "accepted"
  - id: "GRV-011123"
    sha256: "6195fc8a7443bbdb3b7b7bbaf60e06ef64ad4e2166f79766d3dada6485437ef0"
    state: "accepted"
  - id: "GRV-011161"
    sha256: "ccb18edbd80ba4d4f855d8ab60db735400bc8f933313fbb6a57f2ca437ed3d6a"
    state: "accepted"
  - id: "GRV-011174"
    sha256: "2e6632500261c201b37a245e81da51caccefe173b99291388ab6c4c7d5430447"
    state: "accepted"
  - id: "GRV-011181"
    sha256: "131a4b9247f0be810c0e316e4a2425800c417d1e8a4b288679d75707831e530f"
    state: "accepted"
  - id: "GRV-011185"
    sha256: "031c7512b3dcd28cbc29d2f1c6943f60dae87b97edc45807e668cdee191ddc69"
    state: "accepted"
  - id: "GRV-011272"
    sha256: "22f16674c864955891b0a0941f8f34e029027034e3080e4ff2032935f3142058"
    state: "accepted"
  - id: "GRV-011293"
    sha256: "7f42b58fecbd307fea5876a827158e32f20ce26b3ba0672cf09e5775bad61101"
    state: "accepted"
  - id: "GRV-011313"
    sha256: "52a6c391195de81189ec9ddb90bb802e39b17f91bad258394d5a1cc678967ba7"
    state: "accepted"
  - id: "GRV-011476"
    sha256: "932d8381fb2b3e47c24594315cc57aa5de4214d9907040ebe0f72c7f24c96ed9"
    state: "accepted"
  - id: "GRV-011516"
    sha256: "ef8edab26e6d8d82297682e7a6311408616b10445231e9432e83669068493bad"
    state: "superseded-by-finding"
  - id: "GRV-011519"
    sha256: "b88ed808064e47520fabc62467db2d43fee8500825136c4e6c7461449f494574"
    state: "accepted"
  - id: "GRV-011555"
    sha256: "fff8dc51af09535cf528573c3f8e2b62142f90624b348f77f2562c502bf18605"
    state: "accepted"
  - id: "GRV-011609"
    sha256: "0e8266a4c87a06056b635ea8758afd1c6b8f2f7eb3d26ac4f47cba8b4ecd42ce"
    state: "accepted"
  - id: "GRV-011706"
    sha256: "23ae6d998eb5fdc017f1b26d92ac3409cd8b11634eb3e7db95b75f35874b8d4f"
    state: "accepted"
  - id: "GRV-011733"
    sha256: "5785feea29125660ee62c1018210bf891480f9c640ed13dc29b3fd54225aa2e1"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-h-grind"
  - type: "cites"
    target: "GRV-011516"
  - type: "cites"
    target: "FND-065052"
  - type: "cites"
    target: "FND-003993"
---

## Scope

This digest synthesizes 40 null-result invariant checks (`39` accepted and `1` superseded by a finding, [GRV-011516], kept only as context for the discrepancy below) targeting `COD-bip-impl-h-grind` in the SHRINCS R1 reference implementation and specification. The shard spans `H_grind` 116-byte SHA-256 framing, counter serialization, address domain separation, Block-2 schedule invariance, SIMD/SHA-NI kernel safety, sum-240 distribution statistics, and collision or precomputation bounds.

## Confirmed discrepancies

- [GRV-011516] is superseded by [FND-065052], which was closed as a duplicate (designation confidence 0.92) of [FND-003993], accepted as valid at Low severity. Assumptions: `sk_prf` is known while `sk_seed` stays secret, or a signer computes `R` other than by `PRF_msg_sf`. Under those assumptions `R` is predictable, the R1 verifier reads `R` and the counter from the signature without recomputing `PRF_msg_sf`, and the stateful path has no fresh randomness, so a party who finds two messages with the same sum-240 `H_grind` digit vector at the next leaf (about `2^67` to `2^68` work) can reuse one honest signature for the other message. The accepted record places the defect in the specification wording: `SHRINCS.md` names only `sk_seed` exposure as a key-pair compromise and footnote `why128` states without condition that forgery resistance does not rely on preventing collisions, which holds only while `R` is unpredictable. The cost figures of [GRV-011516] (`~2^64` raw, `~2^67` sum-240, `2^128` second preimage) are not disputed; its conclusion that only the key holder can use a known-`R` pair does not hold.

## Verified invariants

- **Fixed 116-byte two-block framing and counter bounds**: With `N = 16`, `H_grind` hashes a 64-byte padded `pk_seed` followed by 52 bytes (`adrs[:10] || digest || zeros(8) || counter`), leaving 3 bytes of headroom (up to a 35-byte digest) before a third SHA-256 block is required and spilling only if `zeros(48)` is left unadjusted at `N >= 20` or the digest scales past 35 bytes [GRV-009627] [GRV-011476]. The 8-byte zero padding sits in Block 1 (bytes 106–113) and does not interact with `pk_seed = 0^16` in Block 0, while `wots_c_grind_to_constant_sum` iterates `range(2**16)` and enforces `0 <= x < 65536` so counters cannot overwrite the zero run and every accepted counter produces a fixed 2-byte field with 240 `F` verification calls [GRV-011555] [GRV-011181] [GRV-011733].
- **Counter serialization and length-word strictness**: R1 encodes the 10-byte counter suffix as `zeros(8) || counter` without NUL-trimming; trimming leading zeros, serializing the counter as an 8-byte integer (114 bytes), or writing a wrong SHA-256 length word (116 or 416 instead of 928) diverges from R1 on all counters (including counter 0 for wrong length words) and is rejected by conformant verifiers, while two forced counter probes separate seven serialization variants [GRV-004611] [GRV-005953] [GRV-006851] [GRV-011050].
- **Domain separation and leaf/structure isolation**: Dropping the trailing 12 zero address bytes is sound only for `H_grind` and cannot be applied to `F`, `H`, or `T_sl` without merging calls and breaking compatibility [GRV-005315]. Distinct input lengths (`H_grind` 116 B, `F` 102 B, `T_sf` 598 B) prevent input collisions even under reassigned type bytes 16 or 17, and moving height past byte 9 or truncating the 8-byte index to 4 bytes breaks interoperability without aliasing counters or reusing one-time keys because `H_msg_sf` binds the full leaf coordinate [GRV-005728] [GRV-005889] [GRV-005906]. Cross-leaf `H_grind` collisions leak no WOTS+C key even under identical `R`, and although `H_grind` alone does not separate UXMSS from BXMSS at shared `(height, index)` leaves, `sf_root` in `H_msg_sf` and `(shape, depth)` in `WotsCPrf` maintain full separation [GRV-011272] [GRV-011519].
- **SHA-256 schedule invariance and caching boundaries**: Across all 65,536 counters per digest, `H_grind` caches the Block-0 midstate and places the counter in the low half of `W[12]`, keeping rounds 0–11, input words `W[0..11]` and `W[13..15]`, and exactly six derived words (`W[16,17,18,20,22,24]`) invariant while dependency first reaches `W[19]` and 51 rounds follow counter injection with no statistical independence threshold [GRV-007901] [GRV-010611] [GRV-010674] [GRV-011174]. Placing `adrs[:10]` in `W[0..2]` before the digest forces early round divergence across leaves (limiting multi-leaf fixed-digest caching to 0–2 rounds), and under a single 32-byte cache budget two internal tree nodes outperform a shared midstate for BXMSS-8 and UXMSS-255 prefixes up to 172 signatures [GRV-011609] [GRV-006899].
- **Hardware, SIMD, and buffer-hygiene invariants**: R1 constructs its 116-byte `H_grind` input fresh on every call and specifies no shared FPGA/ASIC pipeline between `T_sf` and `H_grind` [GRV-010688] [GRV-011706]. In optimized ports, omitting `vzeroupper` between AVX2 and SHA-NI causes only a 36–51% (measured across two runs on one benchmark CPU, while R1 `impl/shrincs.py` recomputes SHA-256 without midstate caching) slowdown without digest corruption, whereas undeclared `xmm0` clobbers in inline SHA-NI assembly, unclamped SIMD counters reaching `2^16`, mis-mapped lane permutations, stale verifier Block-1 buffers, or unaligned 64-bit stores clobbering `0x80` or the length word cause non-conforming digests or false exhaustion [GRV-009862] [GRV-010530] [GRV-010556] [GRV-010613] [GRV-010890].
- **Sum-240 distribution, seed neutrality, and exhaustion rarity**: Degenerate and random `pk_seed` midstates remain within sampling error of the nominal `1/65.676` pass rate, two-direction grinding comparisons exhibit predictable correlation without conferring validity, and the sum-240 constraint saves no fixed-width encoding bits in independently decoded chunks up to 14 bytes (122 bits for all 16 bytes) [GRV-004768] [GRV-005890] [GRV-010924]. Finding a `counter >= 2048` message via early reject costs `2^51.52` compressions and requires `sk_prf`, while even with fully known `sk_prf` the union-bounded probability of any 256-bit `H_msg_sf` digest triggering `WotsCGrindExhausted` is at most `2^-1194.70` [GRV-008165] [GRV-011313].
- **Collision, second-preimage, and precomputation bounds**: Raw `H_grind` tables do not bypass `H_msg_sf` root binding, precomputed valid-counter tables save at most `2^16` hashes per digest while matching a signed digit vector (one of `2^121.96`) still requires `~2^128` grind hashes, and zero-memory `(R_sf, counter)` search beats rainbow tables in total work (`>= 2^128`) since tweaks block table reuse [GRV-010750] [GRV-010906] [GRV-011185]. Assuming a signer who controls the key, leaf, `R` and counter, colliding a raw 16-byte `H_grind` output costs `~2^64` and a usable sum-240 leaf collision costs `~2^67` (about `2^69.5` compressions once `H_msg_sf` is counted), while a party without the signing secrets still faces about `2^128` [GRV-011123].
- **Side-information and fault-resistance bounds**: A leaked WOTS+C counter from an aborted signing reveals roughly 6 bits of the digest and exposes neither `R_sf` nor `sk_prf`, and neither state-counter nor grinding-counter faults steer `H_grind` to equal digit vectors on one leaf (collision probability `<= 2^-112` across all 65,536 counters) [GRV-011161] [GRV-011293].

## Unverified boundaries

- Custom non-R1 optimized kernels (inline SHA-NI assembly, AVX2/SIMD batching, cached Block-1 verifier buffers, or wide unaligned stores) are outside the R1 Python reference and require dedicated conformance testing against all counter boundaries.
- Multi-parameter extensions beyond R1's fixed `N = 16` and 32-byte digest layout require verifying padding adjustments to avoid unintended three-block SHA-256 spills.
- Hardware scheduling, register-flushing, and side-channel protections on FPGA or ASIC pipelines combining `T_sf` and `H_grind` are unspecified in the pinned texts and remain unverified.
- The member records do not settle the cost of the [FND-003993] route on the stateless path, where `R` also depends on `opt_rand` (set to `pk_seed` in the R1 deterministic mode), nor how the corrected wording should rank `sk_prf` against `sk_seed` exposure; the earlier non-member null result `GRV-026959` describes a one-signature case at a predictable leaf in the same model.

## Refresh verification note

Refreshed under `TASK-911092` (`2026-12-16`): the 40-record membership is unchanged and every member `sha256` was recomputed from the merged record files and matches the value already recorded. The only input change is [GRV-011516] moving from accepted to rejected; its collision claim moved from the verified invariants to the unverified boundaries, and `inputs_merkle_root` was recomputed over the 40 `(id, sha256, state, severity)` tuples to the value the task names.

Refreshed again under `TASK-920126` (`2026-12-17`): the 40-record membership is unchanged. Every member `sha256` was recomputed with the checker's record fingerprint (path, canonical front matter, body) on `upstream/main` and matches the task tuples; the only change is [GRV-011516] moving from rejected to superseded-by-finding (its file now carries `promoted_to_finding: FND-065052`). [FND-065052] and [FND-003993] are cited through `cross_stratum_refs` and are not digest inputs. `inputs_merkle_root` was recomputed over the 40 `(id, sha256, state, severity)` tuples and equals the value the task names.
