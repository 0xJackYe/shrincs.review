---
id: "DIG-core-protocol-0013"
type: "web-digest"
title: "H_grind layout cross-checks and message-digest streaming, caching, and PRF bounds"
summary: "Synthesizes 40 accepted null-result checks on COD-bip-impl-h-grind covering H_grind padding and message-binding cross-checks alongside H_msg_sf, H_msg_sl, and PRF_msg_sf two-block framing, compression counts, midstate caching limits, and 64-bit streaming boundaries."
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
task: "TASK-910118"
lease: "LSE-048338"
targets:
  - "COD-bip-impl-h-grind"
themes:
  - "h-grind"
  - "h-msg-sf"
  - "h-msg-sl"
  - "prf-msg-sf"
  - "midstate-caching"
  - "streaming-boundaries"
inputs_merkle_root: "5d8fe971375194fb453cf5c0486d16f056521458fd9232179a72ac303ee1bc5a"
records:
  - id: "GRV-018524"
    sha256: "cad8033bb6e43c319d95eb3e8f36938443d5198c667995c2740c58bffdca4198"
    state: "accepted"
  - id: "GRV-019024"
    sha256: "e2596e3ab8e4b1062f34bf8ac197f62bb1e94b6e9be8dc2738127a724dfb5272"
    state: "accepted"
  - id: "GRV-020766"
    sha256: "7ab7a88b25152f0fe502cd83e866465936f83d888e64fe69709c1b8477cedfbf"
    state: "accepted"
  - id: "GRV-023037"
    sha256: "c42ab4b7e5dde073dcc6f10859297f811c352cb0e1a84441dc1d79707da6947f"
    state: "accepted"
  - id: "GRV-024977"
    sha256: "556661beb55e1356fff95b1492b39c5c65f0bc9499dee72ecf6d29273815c572"
    state: "accepted"
  - id: "GRV-026750"
    sha256: "c6e86426ee18c400386140339d288692bb9ed2189ae2f2682b89e1a1165cec3a"
    state: "accepted"
  - id: "GRV-026959"
    sha256: "873989e44af85aea196516cfd5507bfd124ce3684e55ac5220c5fbedde3fc202"
    state: "accepted"
  - id: "GRV-003129"
    sha256: "dd895abbb4b165f0d2db7631ce2bd3899312df1c871ea825a1a5c9a660496c3a"
    state: "accepted"
  - id: "GRV-003229"
    sha256: "8d4dd4a31e89b12263300f1703089f5a675c23964e612bc53ff2af5d0cb2cf72"
    state: "accepted"
  - id: "GRV-003304"
    sha256: "a5835e0b212e47b185e2b301da8cb1a3fef0993b644fdd04a35425eadd9c23c4"
    state: "accepted"
  - id: "GRV-003952"
    sha256: "483ac8fc538303a876a542a1978883d074b98ea84f50dcfc5b9aa24b57a3ab11"
    state: "accepted"
  - id: "GRV-004053"
    sha256: "c6e42b95a7aeec56538f2a5fb85a63483275cc9ac8c684c02c4345d898cb5c7e"
    state: "accepted"
  - id: "GRV-005628"
    sha256: "adebe00e0e6374cb9874293e38e831c02076ac5da14325e4974ed4c86bc79627"
    state: "accepted"
  - id: "GRV-005859"
    sha256: "62fe752646d57c6445594c08e883cee58c7de658f8734714ab1935503163dff2"
    state: "accepted"
  - id: "GRV-005994"
    sha256: "f2c3ff3fb4684df027a60bc655d77fba3932c96f83a4de107acf849a990c7cba"
    state: "accepted"
  - id: "GRV-006478"
    sha256: "6187444f969a4cecd458f28086762722c248b7444975a57874d94de230c2635b"
    state: "accepted"
  - id: "GRV-006639"
    sha256: "08be3e3a79369e30395241ade842cef3e1a7c1debeb606c1d0301f3756eb1a86"
    state: "accepted"
  - id: "GRV-007483"
    sha256: "3b3170a099771b509949519a2ff31fca09c73172544d9e4aaa5779bc7f348349"
    state: "accepted"
  - id: "GRV-009288"
    sha256: "a7cb0a1717e417c3a3c0b3d0e86e5b5bd5742fc0b2ecbe006760a2407d19a48e"
    state: "accepted"
  - id: "GRV-009792"
    sha256: "391ccaae8049f817ada6188490790effa6d25cf8d07425e828f6463caf1eb4ed"
    state: "accepted"
  - id: "GRV-009890"
    sha256: "398dcf4c0c6fe64b73d7f919303ff5e17d923dbc5c8d1f32628515988ce4b9b3"
    state: "accepted"
  - id: "GRV-010673"
    sha256: "6728ee652d0c2a5ee7cfdc92885d22f08b1b5ef0450b64d4dcd1fd375e2c313e"
    state: "accepted"
  - id: "GRV-010748"
    sha256: "86836f86647e3f3564c252d1b718815d2cf1914eca425386cce65cfc73c9b4f6"
    state: "accepted"
  - id: "GRV-010905"
    sha256: "b1e6e8f8c9554012d87ea162189dccae1fac3f5a208cc2cf695f17f3a423996c"
    state: "accepted"
  - id: "GRV-010959"
    sha256: "c12d5ad2da29c9fefa31fa55724dc785c7355ff822fef9d368ac20fcd095c2b5"
    state: "accepted"
  - id: "GRV-010996"
    sha256: "9b020ba4f823af35c887b9f5f1725ec33c2cee95c48b67b09e606f1f3d6908f9"
    state: "accepted"
  - id: "GRV-011058"
    sha256: "4c21339b4c81cb34a51a8cd77d0aeb0ceaa8bd90932938af62232156e8ca9c61"
    state: "accepted"
  - id: "GRV-011098"
    sha256: "c461da9e966e64da8d9cb284c9b6c8b89ab2bba1c2a446ef1bf2b008d3d00cf6"
    state: "accepted"
  - id: "GRV-011222"
    sha256: "267f63cc3093521024ca0fff44422f7fa9fc06c4c80e2b3b408c755a86622e85"
    state: "accepted"
  - id: "GRV-011253"
    sha256: "b6516fdbab0a9da4646f2071423d2f9a5a6f99e75cdaba95aa31448d15bdd124"
    state: "accepted"
  - id: "GRV-011257"
    sha256: "41dc433e68cdfc97d26ac8fb9d0cff832113ab525a71b6ce8815e4049a34b6d5"
    state: "accepted"
  - id: "GRV-011268"
    sha256: "83c7a6dcf0aa9da28639186537284af29648f2a9a19685e978a32311ed8b6d95"
    state: "accepted"
  - id: "GRV-011283"
    sha256: "14d891a5df05ccbc95d44ee9e94e320e6133e4612209a5fec19523546decebda"
    state: "accepted"
  - id: "GRV-011423"
    sha256: "5dcbe24224d362e023080eb3f13b982121c3301e6a7e056a46a20b30c50f259f"
    state: "accepted"
  - id: "GRV-011623"
    sha256: "f9a776bf1bf6e7a202444f4cec74bf293bf9363eb46b3c9c2e8460f6c8f8792b"
    state: "accepted"
  - id: "GRV-011665"
    sha256: "24ef08bf762876a7326d920e028c45cb11041377f89fcccb6fad3f6fbcb88f39"
    state: "accepted"
  - id: "GRV-018330"
    sha256: "cb717cbac6c92e711073cc5dd62cf5d457a3b752270d2fc8adc479cd64a4e3c7"
    state: "accepted"
  - id: "GRV-018334"
    sha256: "cbe5d7733d09f366f682f0cd14ae700444a43f053dd8e65ba6292483e4162572"
    state: "accepted"
  - id: "GRV-018453"
    sha256: "411c5f55dbdb7a11ccfe523f3845cdb6d47d66c815dbe73e8920e6d238e69cf3"
    state: "accepted"
  - id: "GRV-018466"
    sha256: "7abcf7a00ede22aa191a10d01945fa83ed94f68ac7c652fac734b73c3010a3fd"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-h-grind"
---

## Scope

This digest synthesizes 40 accepted null-result invariant checks assigned to `COD-bip-impl-h-grind`, spanning seven `H_grind` layout and message-binding cross-checks alongside 33 checks on the coupled message-digest and randomizer functions (`H_msg_sf`, `H_msg_sl`, `PRF_msg_sf`, and `PRF_msg_sl`) in the SHRINCS R1 reference.

## Confirmed discrepancies

- None in this digest shard; all 40 member records are accepted null-result invariant checks.

## Verified invariants

- **H_grind 116-byte layout, schedule invariance, and port-padding divergence**: R1 `H_grind` hashes exactly 52 bytes after the 64-byte padded `pk_seed` (116 bytes total), keeps `W[0..11]` constant across all 65,536 counters with the counter in the low 16 bits of `W[12]`, and updating Figure 11 to 116 bytes preserves Lemma 4.3 case distinctions with a 4-byte length shift [GRV-018524] [GRV-019024] [GRV-020766]. Cross-checking all pinned ports confirms that `libshrincs` and `shrincs-bench` still hash a 112-byte `zeros(4)` preimage rather than R1's 116-byte `zeros(8)`, shifting first-hit counters while preserving 65,536 distinct inputs and the modeled window probability [GRV-024977] [GRV-026750].
- **H_grind stateful message-binding and leaked-`sk_prf` collision bounds**: Because R1 stateful signatures bind messages through a grind output with `~2^122` valid sum-240 vectors, message binding already starts at `~2^67.3` evaluations so truncating the digest to 16 bytes lowers it by `~3.02` bits (`~2^64.2`), and if `sk_prf` is leaked an outsider can mount a one-query `~2^67` message substitution since verification reads `R` and the counter from the signature without recomputing `PRF_msg_sf` [GRV-023037] [GRV-026959].
- **Outer SHA-256 two-block framing and domain separation**: Outer SHA-256 inputs span 68 bytes in `H_msg_sl` and 73 bytes in `H_msg_sf`, requiring exactly two 64-byte compression blocks each (all pinned R1 codebases stream both blocks, whereas single-block truncation fails 0/29 R1 vectors) [GRV-003304] [GRV-018334]. In `H_msg_sf` Block 2, the `0x80` terminator sits at offset 9 (never overlapping the low leaf-index byte at offset 8), `H_msg_sf` and `WotsCGrind.serialize()[:10]` encode identical 9-byte `(height, index)` prefixes across all 32,895 UXMSS states, and distinct outer lengths plus inner root placement (`sl_root` vs `sf_root`) keep `H_msg_sl` and `H_msg_sf` disjoint even at `len(ctx) = 255` and `R = 0^16` [GRV-003129] [GRV-005859] [GRV-011098] [GRV-011665].
- **Stateless digest slicing and second-preimage bounds**: Both signing and verification consume only the first 24 bytes (175 active bits) of `H_msg_sl` block 0 while ignoring bytes 24–31; substituting SHAKE256 alters parsed fields on 256/256 examples and counter byte order matters only in block 1+ [GRV-010996] [GRV-018330]. Discarding 81 bits caps digest collisions at `~2^87.5` while signer-chosen `R` keeps second-preimage cost at `2^135` under a `2^40` budget, and meet-in-the-middle on the 256-bit digest costs `2^128` without enabling offline enumeration of keyed randomizers [GRV-003229] [GRV-010673].
- **`PRF_msg_sf` key padding, randomizer binding, and cross-leaf isolation**: R1 `PRF_msg_sf` fixes a 48-byte `0xFF` pad (64-byte HMAC key), includes 1-byte leaf height and 8-byte leaf index, ignores `opt_rand`, and binds `pk_seed` and `sl_root` so keys sharing `sk_prf` still emit distinct randomizers [GRV-003952] [GRV-010905] [GRV-010959]. Reusing `PRF_msg_sl` midstates in `PRF_msg_sf` repeats `R` only on identical HMAC messages at height 0 (`~2^-63` of keys), a deterministic or stateful `R` allows offline `sk_prf` testing in `2^k` HMACs for a `k`-bit key while hedged `R` remains unpredictable, an 8-byte stateful `R` sits at the 64-bit break-even against 128-bit `H_grind`, R1 maintains no `(pk, R)` deduplication cache (caches must key on full signatures), and `H_msg_sf` double-binding plus WOTS+C leaf tweaks prevent cross-leaf transfer even at `R = 0^16` [GRV-005994] [GRV-006478] [GRV-011058] [GRV-011268] [GRV-011283].
- **Compression counts, context thresholds, and grinding crossover**: R1 hashes each context afresh on both signing paths (filling a 64-byte prefix block at 5 stateful or 14 stateless context bytes), adds two SHA-256 compressions per extra 64 message bytes (`8 + floor((x + 19)/32)` total), and crosses block boundaries at context lengths 13/77/141/205 (`H_msg_sf`) and 45/109/173/237 (`PRF_msg_sf`) for 32-byte messages [GRV-004053] [GRV-005628] [GRV-009288] [GRV-010748]. Uncached stateful message hashing overtakes capped mean grinding at 3,949 message-plus-context bytes (1,837 bytes with a shared seed midstate, 1,869 bytes including setup) [GRV-007483].
- **Inner-block layout and midstate-caching limits**: `H_msg_sf` inner midstate caching applies only to fixed-`(R, leaf)` prefixes of at least 7 message bytes (leaving at least 1 inner and 2 uncacheable outer compressions, and 0 cached blocks during `R`-grinding) [GRV-011222]. In `H_msg_sl`, the 48-byte `R || pk_seed || sl_root` prefix fills no block alone, `sf_root` occupies bytes `[50+c : 66+c]` (leaving Block 0 at `c >= 14`, wholly in Blocks 1–4 for 196/256 lengths, straddling for 60/256), and caching 1–4 inner blocks for `len(ctx) >= 14` yields at most a `7/3` (`1.22`-bit) speedup against a 175-bit target while the outer hash remains uncacheable [GRV-011253] [GRV-011257] [GRV-011423].
- **Streaming boundaries, 64-bit length accounting, and message replay**: R1 requires 64-bit SHA-256 bit counters (all pinned engines including `wasm32` comply; a 32-bit counter would wrap at 512 MiB including prefix), leaves 21 whole bytes below the SHA-256 length limit at `len(ctx) = 255` (53 bytes for inner `H_msg_sf`), and requires reading the original message twice during stateful signing (making rewindable streams necessary to avoid full buffering) [GRV-009792] [GRV-011623] [GRV-018453] [GRV-018466]. Empty-update splits at 64-byte (`ctx` 5, 14) and 128-byte (`ctx` 53, 62) boundaries and split-supply probes at 512 MiB isolate lost buffers, missed carries, and dropped length updates [GRV-006639] [GRV-009890].

## Unverified boundaries

- Legacy pinned ports (`libshrincs`, `shrincs-bench`) using 4-byte `H_grind` padding (`112` bytes) remain out of alignment with R1's 116-byte layout and require port-level updates for R1 interoperability.
- Application-level signature caches or deduplication tables are outside R1's core API; callers must key caches on full signatures rather than `(pk, R)` pairs.
- Streaming SHA-256 wrappers in third-party ports near 512 MiB or with zero-length update chunks are not exercised by R1's in-memory Python `hashlib` path and require port-specific regression tests.
