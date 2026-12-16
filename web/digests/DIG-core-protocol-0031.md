---
id: "DIG-core-protocol-0031"
type: "web-digest"
title: "Core protocol digest: tweaked hashes, PRFs, message hashes, and block bounds"
summary: "Synthesizes 40 verified null-result records on reference tweaked hashes (F, H, T_sl, T_sf, T_k, H_grind), PRF, HMAC-SHA-256 message PRFs, and H_msg_sl/H_msg_sf: ADRS separation, caller-enforced length bounds, SHA-256 block geometry, multi-target QROM/shared-pk_seed bounds, and variant refinements."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.8"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "TASK-910312"
lease: "LSE-049694"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-prfs-and-message-hashes"
  - "COD-bip-impl-r1-tweaked-hashes"
  - "SPC-tweakable-hash"
  - "SPC-hash-and-prf-functions"
  - "SPC-message-digests"
  - "SPC-padding"
  - "SPC-implementation-notes"
  - "SPC-h-grind"
  - "SPC-adrs"
  - "COD-bip-impl-r1-addresses"
  - "COD-bip-impl-r1-value-types"
  - "COD-bip-impl-slh-dsa"
  - "COD-bip-impl-wots-c"
  - "COD-bip-impl-r1-wots-tw"
  - "COD-bip-impl-h-grind"
  - "CON-hash-function"
  - "CON-adrs"
themes:
  - "tweakable-hashes"
  - "prf-domain-separation"
  - "message-hashes"
  - "hmac-sha256"
  - "sha256-block-geometry"
  - "shared-pk-seed"
links:
  - type: "about"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "about"
    target: "COD-bip-impl-r1-tweaked-hashes"
  - type: "about"
    target: "SPC-tweakable-hash"
  - type: "about"
    target: "SPC-hash-and-prf-functions"
  - type: "about"
    target: "SPC-message-digests"
  - type: "about"
    target: "SPC-padding"
  - type: "about"
    target: "SPC-implementation-notes"
  - type: "about"
    target: "SPC-h-grind"
  - type: "about"
    target: "SPC-adrs"
  - type: "about"
    target: "COD-bip-impl-r1-addresses"
  - type: "about"
    target: "COD-bip-impl-r1-value-types"
  - type: "about"
    target: "COD-bip-impl-slh-dsa"
  - type: "about"
    target: "COD-bip-impl-wots-c"
  - type: "about"
    target: "COD-bip-impl-r1-wots-tw"
  - type: "about"
    target: "COD-bip-impl-h-grind"
  - type: "about"
    target: "CON-hash-function"
  - type: "about"
    target: "CON-adrs"
  - type: "cites"
    target: "GRV-001123"
  - type: "cites"
    target: "DIG-core-protocol-0011"
  - type: "cites"
    target: "DIG-core-protocol-0015"
inputs_merkle_root: "a897cbe2b13ddd296ee133be8506615718535ff6430dab46d7b58d7b611a5c46"
records:
  - id: "GRV-002555"
    sha256: "9a35dad1ec4e188505cbab7c62773db6e034eac4b042af9d0b89ec4d1d3a159d"
    state: "accepted"
  - id: "GRV-002653"
    sha256: "85dd46716bf7e886865643a70f20cb7a0290ef89e05fea1ac7c540c1fee78e96"
    state: "accepted"
  - id: "GRV-002812"
    sha256: "6308be8f616b1bc737ec9015ef95884152807d6337fbce89b2bc560e07f18b0c"
    state: "accepted"
  - id: "GRV-002908"
    sha256: "67cb88571af227ba19fb634ce5f63a14774fa34e6d98dbbd2142fa2f349add84"
    state: "accepted"
  - id: "GRV-002936"
    sha256: "e97da525852025f8444426297158efad4e6baae54804071cd50c69f3c1854d43"
    state: "accepted"
  - id: "GRV-003017"
    sha256: "b4b6a0a8aa668073edc8ed7cb5042217decb226140b9c41d3178a364f3c71cf7"
    state: "accepted"
  - id: "GRV-003036"
    sha256: "eaaa8e765badeed8360dc5f43c6761a45fa3101361bbb9eb5cc3e644f19de12e"
    state: "accepted"
  - id: "GRV-003078"
    sha256: "564072143b8d4c29e3cba477db5e7b330c2586a5b4e112b35cb0437b4010ef13"
    state: "accepted"
  - id: "GRV-003090"
    sha256: "0f6f557ad9e532b0784fb5c1386c13179ad4bcc4df2cc58d7abadb13d9a08d88"
    state: "accepted"
  - id: "GRV-003122"
    sha256: "6b96983411842de2be66ece1de9ae79faea8984ac7456da7a9acaa28c06edadb"
    state: "accepted"
  - id: "GRV-003143"
    sha256: "0a66531c5394d592c1a50445cc97afe76edd536295b0fc70c607f5048ee1e799"
    state: "accepted"
  - id: "GRV-003146"
    sha256: "70b5ac376c7107efae47018ea261b2cee1a620e92efc71b560cd3ff8806ae65d"
    state: "accepted"
  - id: "GRV-003222"
    sha256: "f3575717566fec17d3ea00dd0efe2d2efb0c94adf48f138be70e5e133b04ed80"
    state: "accepted"
  - id: "GRV-003251"
    sha256: "a17778f2c91eafcbb527db6a18f5b042fba583cfa2ed4e0623146c224590341c"
    state: "accepted"
  - id: "GRV-003264"
    sha256: "90cc0be9e1810324e8f250cda47153528036b1ffe6307750940565a9a12e04b2"
    state: "accepted"
  - id: "GRV-003278"
    sha256: "770246e62313ff1b6293e1c92a7d6b5a2dc2ad0f4590309b4736ba216bc1e338"
    state: "accepted"
  - id: "GRV-003286"
    sha256: "1fa93cf676881547a4c22ffdf5cd778328e3f646578282d9c61ad79510df95f3"
    state: "accepted"
  - id: "GRV-003353"
    sha256: "1b3ae63e2ebe5db6580ea92102c81e8dacaf4f27742c170a361a4252a9d0e37d"
    state: "accepted"
  - id: "GRV-003358"
    sha256: "09fcfaef8a870d944695cecd28b53c4d3e0184404ef553bd040377990ef7ff88"
    state: "accepted"
  - id: "GRV-003394"
    sha256: "e3cbbbb5789f6cdbefddc8c37ca1e165c5317acb25a0d46fae135fb2f874c0b6"
    state: "accepted"
  - id: "GRV-003469"
    sha256: "3881920bae1b4cace9a06e45280aaf8f80cd68c1c418f2b7c5b2a1ebd6022efa"
    state: "accepted"
  - id: "GRV-003472"
    sha256: "8ff967c08bf6633153c5626bb4b88e27035f7ebedfece05171ddfb68816ff40f"
    state: "accepted"
  - id: "GRV-003492"
    sha256: "a2fea94b32a7cdc174c7b3a5e509a3e379b960d93c77267f15af437745c89086"
    state: "accepted"
  - id: "GRV-003514"
    sha256: "b00cf0515d23f9a62e724cec960459197df59d361c940bf2696dfea482ed009f"
    state: "accepted"
  - id: "GRV-003541"
    sha256: "fb5c8273927326fab5076d7afedeec6569026169bbcc6a3122f08ebb048e6814"
    state: "accepted"
  - id: "GRV-003550"
    sha256: "927e2c0407147ba394798185690da66e7d1dda987a94bf51b9d395988d85e1b0"
    state: "accepted"
  - id: "GRV-003558"
    sha256: "2e524ec3235c86a72bf77a5882610dfedd1bed51b07f65ce3a64035ab71d044f"
    state: "accepted"
  - id: "GRV-003563"
    sha256: "f9424986340743228168d7d1a44351da4a6b3a1ea3f5df23c5c0f24a52082be0"
    state: "accepted"
  - id: "GRV-003599"
    sha256: "d0847ffbadd0012129120995a9b94200dfae7afaddd4e536dc17c804e44d4a37"
    state: "accepted"
  - id: "GRV-003602"
    sha256: "077f1ccebfc7d2cbc14e42286643166228ef716c919ce5258887043f9a120278"
    state: "accepted"
  - id: "GRV-003634"
    sha256: "fb8eacf7580a2bab270eba6ac9f19d9e8e58703d0fac21fab5a9ccda529cdc99"
    state: "accepted"
  - id: "GRV-003657"
    sha256: "a2122dbb191886d3115700d189ffa8e4e15de60e9033f856525c81c2b26d8ec6"
    state: "accepted"
  - id: "GRV-020177"
    sha256: "d3c6bd42c42f4b8386494d27435f4265ba870d967a8c23e7a5a462e9c6eac922"
    state: "accepted"
  - id: "GRV-020443"
    sha256: "aaefd5791b90800b9d00046126a9184e0cb9b58b492a01a8d956f3bc1bdefe6e"
    state: "accepted"
  - id: "GRV-022945"
    sha256: "e79a89684808d560599edb30bae332aec184bdd80b8143970f01d8edc85f88e1"
    state: "accepted"
  - id: "GRV-023390"
    sha256: "c45b60f3af3f14a2f1efb320990a737dbc8f8839fdd140cc37e67914e934cb47"
    state: "accepted"
  - id: "GRV-024395"
    sha256: "411586f02350dd01d23087347eea8e45f0bb689b8660ac9bec448679d0f903bd"
    state: "accepted"
  - id: "GRV-024512"
    sha256: "f903ea1f88be4d2b736306c94fea401ba0e2aadb146f13266f531d14b41b4439"
    state: "accepted"
  - id: "GRV-026853"
    sha256: "7be46428f8c5dc86691dccee3a940edfe4516883b3b48e20aae55b8c1ad03377"
    state: "accepted"
  - id: "GRV-027023"
    sha256: "ec2e83c319c7e2a938c1ce1b82fed39079283cb03e0be62ac6c97401fbb33694"
    state: "accepted"
---
# Digest DIG-core-protocol-0031: tweaked hashes, PRFs, message hashes, and block bounds

## Scope

This digest synthesizes 40 merged `core-protocol` null-result graveyard records anchored on the reference PRFs and message hashes ([COD-bip-impl-r1-prfs-and-message-hashes]) and tweaked hash primitives ([COD-bip-impl-r1-tweaked-hashes]) in `SHRINCS/shrincs-bip` `impl/shrincs.py` and `SHRINCS.md`, together with [SPC-tweakable-hash], [SPC-hash-and-prf-functions], [SPC-message-digests], [SPC-padding], [SPC-implementation-notes], [COD-bip-impl-r1-addresses], [COD-bip-impl-r1-value-types], [COD-bip-impl-slh-dsa], [COD-bip-impl-wots-c], [COD-bip-impl-r1-wots-tw], [COD-bip-impl-h-grind], [SPC-h-grind], [SPC-adrs], [CON-hash-function], and [CON-adrs]. Thirty-eight member records were filed at baseline R1 (`PIN-R1-bip-impl`), one at R3 (`GRV-022945`, `PIN-R3-bip-impl`), and one at R4 (`GRV-024512`, `PIN-R4-bip-impl`); all three pins share the unchanged `impl/shrincs.py` git blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`.

This digest extends sibling digests `DIG-core-protocol-0011` (which focused on `H_grind` layout and grinding entropy) and `DIG-core-protocol-0015` (which focused on 22-byte `Address` packing and cross-structure `WotsCPrf` isolation) by consolidating the full family of reference tweakable hashes (`F`, `H`, `T_sl`, `T_sf`, `T_k`, `H_grind`), `PRF`, `hmac_sha256`, `PRF_msg_sl`/`PRF_msg_sf`, and `H_msg_sl`/`H_msg_sf`, and by incorporating execution confirmation of `GRV-001123`'s inner message-hash block boundaries (`GRV-022945`) alongside four cross-check refinements on prior null results. All 40 member SHA-256 fingerprints and the shard `inputs_merkle_root` match the task specification exactly.

## Confirmed discrepancies

This 40-record batch contains no `FND-*` finding records; every member is an accepted null-result graveyard record confirming that the pinned reference primitives satisfy their documented specification contracts under conforming inputs. Four member records (`GRV-023390`, `GRV-024395`, `GRV-026853`, and `GRV-027023`) refine or narrow earlier graveyard records on out-of-model shared-`pk_seed`, weak-PRNG, or non-conformant port assumptions without establishing a new defect in conforming R1/R4 signing or verification. Adjacent discrepancies referenced by member records are tracked outside this shard in `FND-000018` (lack of a multi-key derivation / per-key `pk_seed` uniqueness rule), `FND-000020` and `FND-002215` (malicious-signer message binding for stateful and stateless paths), `FND-000252` (4-byte vs 8-byte zero run before the `H_grind` counter in `chialisp-shrincs`), `FND-001426` (target-independent ideal-model `SM-DSPR` proof closing Table 6's conjecture), and `FND-001619` (stateless computation-fault grafting paths).

## Verified invariants

### Shared tweakable-hash/`PRF` body, `ADRS` separation, and call-site contracts

- **Disjoint byte-9 `ADRS` types and width-checked serialization for 102-byte `F` and `PRF`**: Both `F` and `PRF` hash `pk_seed[16] || 0^48 || ADRS[22] || data[16]` (102 bytes), but frozen `Address` subclasses hardcode strictly disjoint byte-9 constants (`F`: `{0, 3, 16}` for `WotsTwHash`, `ForsTree`, `WotsCHash`; `PRF`: `{5, 6, 21}` for `WotsTwPrf`, `ForsPrf`, `WotsCPrf`), `Address.pack` enforces fixed field widths (`1 + 8 + 1 + 4 + 4 + 4 = 22` bytes via `to_bytes`), all 4 `F` and 5 `PRF` call sites pass matching subclasses, and public `F` never receives `sk_seed` [GRV-002555].
- **Single-bit `ADRS` fault resilience between `F` and `PRF`**: The minimum Hamming distance between `F` types `{0, 3, 16}` and `PRF` types `{5, 6, 21}` is 2 bits, so no single-bit address fault turns an `F` call into a `PRF` type; moreover, any address fault leaves `F`'s 16-byte operand (chain node or FORS preimage, never `sk_seed`) unchanged because `sk_seed` enters SHA-256 only at the 5 `PRF` call sites (and for `WotsCHash -> WotsCPrf`, `word1 = 0` cannot match valid `depth >= 1`) [GRV-002908].
- **Detection boundary for `PRF`/`F` aliasing vs type-byte swaps in ports**: Aliasing the bodies of `PRF` and `F` (with argument order restored) leaves `keygen.csv` and `signatures_valid.csv` fingerprints byte-identical and achieves `6/6` mutual verification. By contrast, a non-conformant port whose `PRF` hashes with `F`'s type byte (`5 -> 0`, `6 -> 3`, `21 -> 16`) changes every derived public key (and maps FORS secrets onto their own `ForsTree` leaf addresses) yet passes all signature verification (`shrincs_verify` makes `0` `PRF` calls vs `240` stateful / `1,330` stateless `F` calls; reference and mutant accept each other's signatures and `6/6` official vectors), so fixed-seed keygen/signing known-answer vectors are required to detect it; an `F`-side type swap fails `0/6` official signing vectors, and an argument-order swap fails immediately on type/length mismatch [GRV-002936].
- **Injectivity of the shared tweakable-hash expression and helper-vs-public-verifier length boundaries**: `T_sl`, `T_sf`, `T_k`, `F`, `H`, and `PRF` evaluate the identical expression `sha256(pk_seed || 0^48 || ADRS.serialize() || M)[:16]` with inert Python type annotations and no runtime class or `M`-length assertions. For fixed `pk_seed`, `(ADRS, M) -> SHA-256 input` is injective at every `M` length (including `0`) because `Address.pack` is always 22 bytes (`int.to_bytes` raises `OverflowError` even under `python -O`), and all 18 tweakable-hash call sites pass their annotated `ADRS` class. Shortened `M` values are reachable only through direct sub-verifier calls bypassing `shrincs_verify`/`slh_dsa_verify` (`F`: `0..16` B, `H`: `16..32` B, `T_sl`: `48..560` B, `T_sf`: `256..512` B combinatorially, `T_k`: always `160` B; `fxmss_pubkey_from_sig`'s entry `assert` is stripped under `python -O`) [GRV-003278].
- **Inert `Union`/`ADRS` annotations and exhaustive 24-call-site conformance**: None of the 22-byte hashes check `isinstance(ADRS, ...)` at runtime, so passing `WotsCGrind` (type `22`, 12 zero payload bytes) to `F`, `H`, `T_k`, `T_sf`, or `T_sl` executes silently (even under `python -O`, whereas bare `Address` lacks `serialize()`), and passing a wrong subclass can produce an exact cross-function alias only between 102-byte `F` and `PRF` when all other length contracts hold (cross-helper aliases such as `T_sl` matching `T_k` require violating both `ADRS`-class and byte-length preconditions simultaneously) [GRV-003394] [GRV-003657]. Across all 24 pinned tweakable-hash and `PRF` call sites, every caller constructs its documented `ADRS` subclass (`WotsCGrind` is constructed only in `wots_c_map_digest` for `H_grind`), and any misrouted `WotsCGrind` call lands in an unused `(length, byte-73 = 22)` domain disjoint from all 13 conforming pairs, causing interoperability failure rather than an input collision [GRV-003394] [GRV-003657].
- **Caller-enforced `ForsTree` height-0 (`F`) vs height-1..13 (`H`) split**: `F` and `H` do not validate `ForsTree.tree_height` or `M` length locally, so direct misuse with swapped height and length reproduces the other role (`13/13` for `F` at height `1..13` with 32 bytes; `H` at height `0` with 16 bytes). On pinned paths, `fors_node` (asserting `height <= 13` and index bounds) and `slh_dsa_verify`'s exact-length `if` guard before `fors_pubkey_from_sig` keep every call strictly in `(F, 102 B, height 0)` or `(H, 118 B, height 1..13)` (`327,800` traced inputs, zero exceptions) [GRV-003550].
- **Verifier-enforced exact lengths and unambiguous concatenation boundaries for `T_sl`, `T_sf`, and `T_k`**: R1 has no generic `T_l` helper, and `T_sl` (`35 × 16 = 560` B), `T_sf` (`32 × 16 = 512` B), and `T_k` (`10 × 16 = 160` B) perform no internal length checks; however, public verification enforces exact sizes via `if`-guards retained under `python -O` (`slh_dsa_verify` exact `5,777` B; `shrincs_verify` `548..4,619` B range check — which alone keeps `T_sf` at 32 full tips — plus per-indicator exact FXMSS length check), and `T_k` always receives ten 16-byte `H` outputs [GRV-003222]. Because all five construction sites fix both element count and 16-byte element width (including zero-step chain pass-through under declared input contracts), plain `b"".join` yields a unique element partition (multi-split ambiguity such as `8,953` partitions for 10 elements of 15–17 bytes arises only in hypothetical variable-width formats) [GRV-003353].
- **Positional chain-tip binding in `T_sl`/`T_sf` and double-bound FORS root ordering in `T_k`**: `WotsTwPk` and `WotsCPk` omit chain indices, so `T_sl` and `T_sf` bind tip order solely by byte offset (`86 + 16*c`) while `F`/`PRF` bind chain index inside each chain; a non-conformant port that joins tips in reverse order (`34..0` or `31..0`, as opposed to a reverse loop that prepends into canonical order) stays self-consistent yet derives a different public key and fails closed against conforming verifiers (`400/400` cross-reject), with cross-acceptance requiring a 128-bit collision or second preimage [GRV-003146]. In `T_k`, FORS roots are bound both by fixed slot offset (`i * 16`) and by tree-specific `ForsTree` addresses from leaf (`i * 2^13 + digit` at height `0`) to root (`(13, i)`), so swapping two 224-byte FORS signature slices rehashes each slice under the other tree's addresses and digits and cannot leverage a hypothetical `root_i == root_j` collision [GRV-003251].

### Cross-function input separation, length extension, and SHA-256 block geometry

- **Dual-barrier separation and fixed downstream consumers across `T_sl`, `T_sf`, and `T_k`**: `T_sl` (type `1`, `646` B, 11 blocks), `T_sf` (type `17`, `598` B, 10 blocks), and `T_k` (type `4`, `246` B, 4 blocks) differ in both byte 73 (`ADRS[9]`) and input length before SHA-256 padding, so no input equals or prefixes another and cross-type output equality requires a generic 128-bit truncated-hash collision [GRV-003286] [GRV-003558]. Each 16-byte output also flows to one fixed verification consumer (`T_sl` to `XmssTree` `H`, `T_sf` to `FxmssTree` `H` at leaf depth `>= 1`, `T_k` to the layer-0 WOTS-TW message slot rather than a tree node); copying a `T_sf`/`T_k` output into a digit-15 raw WOTS-TW tip leaves it as an input to `T_sl` [GRV-003558].
- **Single-type collapse analysis for `T_k` vs `T_sl` and same-length groupings**: Even if a faulty port mapped `ForsRoots` (type `4`) and `WotsTwPk` (type `1`) to one byte value, their 86-byte headers coincide at `(layer 0, tree, keypair)` and a verifier-reachable prefix occurs when WOTS-TW digits `0..9` are `15`, yet full SHA-256 inputs still cannot coincide because lengths and SHA-256 bit-length trailers (`0x7b0` vs `0x1430`) differ and every hashed byte is public; across all R1 tweakable hashes and `PRF`, only the 102-byte (`F`/`PRF`) and 118-byte (`H`) classes share a length across multiple `ADRS` types [GRV-003514].
- **No length extension from `F` to `T_sl`**: Extending a 102-byte `F` input (2 blocks, `38` bytes post-midstate) into a 646-byte `T_sl` input (11 blocks, `582` bytes post-midstate) is blocked twice: any extension retains `F`'s byte 73 (`{0, 3, 16}`, never `1`), and `F` truncates SHA-256 to 16 bytes, hiding half of the 32-byte chaining state (`54` sampled extensions across `83,151` stored-input comparisons yielded zero matches and passed no tweakable-hash length/type check) [GRV-003634].
- **Dual-barrier and padded-bit separation of `H_grind` from `H` and other hashes**: `H_grind`'s `ADRS.serialize()[:10]` drops only 12 zero payload bytes of `WotsCGrind`, preserving unique type `22` at byte 73 alongside its unique `116`-byte length; an executed trace of `2,284,376` SHA-256 calls (`1,976,786` distinct inputs, `363` `H_grind` calls) recorded `0` cross-function input overlaps, with mutant controls confirming that matching `H` requires altering both type and length (a degenerate all-zero `pk_seed` and zero root can match a 116-byte inner `H_msg_*` input only on crafted non-CSRNG keys) [GRV-003492]. Even with identical type bytes, the padded two-block SHA-256 inputs of `H_grind` (116 B) and `H` (118 B) differ in at least two fixed bits — byte `118` (`0x00` vs `0x80`) and byte `127` (`0x03a0` vs `0x03b0`, XOR `0x10`) — verified across all `65,536` 2-byte suffix endings and `51` positive stateful rows (`1,882` parent hashes) from `TVS-000022`, `TVS-000007`, and `TVS-000008` [GRV-003599].
- **Block-2 SHA-256 register divergence and outgoing chaining-state reduction for `T_k`, `T_sf`, and `T_sl`**: Under a shared `pk_seed` block, at most the first two rounds of block 2 can agree across `T_k`, `T_sf`, and `T_sl` because `ADRS[9]` enters `W[2]`, forcing distinct 8-register states across the next 8 steps (and through step 17 when only byte 9 differs); an equal 256-bit outgoing chaining value after block 2 reduces directly, with zero search loss, to a full SHA-256 collision on distinct 128-byte prefixes (verified across `768` synthetic pairs / `1,536` digest checks) [GRV-003563].
- **Block-2 word splits in hand-packed `F`/`PRF` ports**: R1 hashes `F` and `PRF` as plain 102-byte byte strings via `hashlib.sha256` with no manual word packer. In hand-packed ports, block 2 splits `ADRS[20..21]` and `M[0..1]` across `W[5]`, places `M[14..15] || 0x8000` in `W[9]`, and encodes `0x330` (816 bits) in `W[15]`; dropping `M` bytes fails `200/200` random vectors, whereas dropping only `ADRS[20..21]` is hidden on `WotsTwPrf`/`WotsCPrf` (zero word 3) and exposed by `F` (hash indices `0..14`) [GRV-003017].
- **Two-block margin and compression scaling of 118-byte `H`**: `H` hashes `16 + 48 + 22 + 32 = 118` bytes (2 SHA-256 blocks, 1 compression post-midstate), sitting 1 byte under the 119-byte two-block limit, and every pinned caller caps `pk_seed` (16 B), `ADRS` (22 B), and both child inputs (16 B each) at their specified widths [GRV-003078]. Adding 1 byte (119 B) adds zero SHA-256 compressions; adding 2 bytes (120 B, holding all other parameters fixed) adds 1 compression per `H` call — `d` to depth-`d` stateful verification, `175` (`130` FORS + `45` XMSS) to stateless verification at fixed chain work, and `L + 510` to key generation (`511 + L - 1` internal nodes, verified across all `319` valid balanced and unbalanced FXMSS structures) [GRV-003036].
- **Shared Block-0 `pk_seed || 0^48` midstate validity and `total_bytes = 0` wrapper failure mode**: Reusing the Block-0 SHA-256 midstate after `pk_seed || 0^48` across all 7 tweaked hashes/PRFs leaves domain separation unchanged because separation resides in the post-midstate `ADRS` type byte and length (`impl/shrincs.py` hashes full inputs without caching) [GRV-003264]. Restoring that midstate with `total_bytes = 0` instead of `64` keeps block counts identical (`64 ≡ 0 mod 64`) but lowers the 64-bit bit-length trailer by `512` bits across all 7 tweaked hashes, breaking keygen roots and `0/29` valid R1 vectors (`22/22` stateful failing `H_grind` constant-sum `240`; `7/7` stateless failing root comparison) while remaining internally self-consistent and leaving all 4 non-midstate message/`PRF_msg` functions unchanged; pinned `impl/shrincs.py`, `bitcoin-dev`, and `bdk-dev` preserve `bytes = 64` [GRV-003122].

### WOTS chain index bounds, raw index-15 tips, and tweaked `F`/`T_k` security bounds

- **WOTS chain hash index range `0..14` and round-trip test blindness**: Both `wots_tw_chain_iter` and `wots_c_chain_iter` loop `for j in range(start, stop)` under `start <= stop < 16`, so all six callers evaluate `F` only at hash indices `0..14` and never at index `15` (the public chain end). A consistent `+1` index shift across keygen, signing, and verification still round-trips and passes R1's own unit tests (since `vectors/*.csv` are gitignored and CI does not check `.fp` fingerprints), and is caught only by fixed known-answer vectors [GRV-002653].
- **Raw index-15 chain tips do not weaken `T_sf` relative to `T_sl`**: At digit `15`, both `wots_c_chain_iter` and `wots_tw_chain_iter` perform zero `F` steps and pass the raw 16-byte signature slice directly into `T_sf`/`T_sl` (including under `python -O`, since digits are 4-bit values in `0..15`), yielding at most `16` raw tips in WOTS+C (mean `1.948`, fraction `2^-92.80` of constant-sum sets) vs up to `32` in WOTS-TW (mean `2.293`). Raw tips save only per-candidate `F` evaluations while the constant-sum/checksum rule still forces at least one decreased digit, preserving the `~2^128` classical generic second-preimage cost per key [GRV-003090].
- **Single-step `F` on FORS leaves vs multi-step `F` in WOTS chains**: Both `fors_pubkey_from_sig` and the WOTS verifiers pass an unchecked 16-byte signature slice into `F`; lowering a WOTS digit by `1` likewise requires a single `F` step (for `m` steps under an ideal random-function model, hit chance per try is `~(m+1)/2^128` at `m` hashes, making `m = 1` the cheapest case at `~2^127` `F` calls per hit), and opening one FORS sibling leaf yields a smaller forgery gain than lowering a WOTS digit [GRV-003472].
- **Target-count independence of quantum multi-target SPR across `2^61.32` virtual FORS `F` calls**: Under one `pk_seed`, all `2^45 × 10 × 2^13 ≈ 2^61.32` virtual FORS leaf `F` calls, `~2^54.04` hypertree WOTS-TW `F` calls, and `480 × L` stateful FXMSS WOTS+C `F` calls carry pairwise distinct 22-byte `ADRS` tweaks. In the ideal QROM (`SHRINCS-Security-Analysis.pdf` Lemma 4.1 and Table 6), `SM-TCR`, `SM-PRE`, `SM-UD`, and `SM-DSPR` (proved target-independent in the ideal model by `FND-001426`) have zero dependence on target count `p` — Grover gets no `sqrt(p)` speedup and BHT free-collision search does not apply to fixed-target second-preimage resistance (the `2^58.0`–`2^61.5` query thresholds reflect target-independent proof constants and pre-reveal `ZeroDist`, not `p`) [GRV-003143].
- **Generic equivalence and compression savings of single-call `T_k` vs a binary `H` tree**: Compressing the 10 FORS roots via one 246-byte `T_k` call (`3` compressions post-midstate) matches a hypothetical 9-call binary `H` tree (`9` compressions post-midstate) in classical generic second-preimage and per-key multi-target security (`~q / 2^128` per key, because each `ForsRoots` address binds `(layer, tree, keypair)` so one query targets at most one FORS key; cross-key separation assumes distinct per-key `pk_seed`, tracked outside this shard in `FND-000018`) [GRV-003541].

### Message PRFs (`hmac_sha256`, `PRF_msg_*`), message hashes (`H_msg_*`), and block boundaries

- **RFC 2104 conformance of `hmac_sha256` on `0..64`-byte keys and the 64-byte `PRF_msg_sf` boundary**: R1's pad-only `hmac_sha256` (`Bytes[:64]` contract) agrees identically with standard RFC 2104 HMAC-SHA-256 for every key length `0..64` bytes (verified against Python `hmac`, `.NET HMACSHA256`, and all 7 RFC 4231 cases), and only two key lengths are reachable on R1 paths: `16` bytes (`sk_prf` in `PRF_msg_sl`) and exactly `64` bytes (`sk_prf || 0xFF^48` in `PRF_msg_sf`, where RFC key pre-hashing begins strictly at `65` bytes) [GRV-002812] [GRV-003358]. A 65-byte key is unreachable from public entry points (`sk_prf` is a `[16:32]` slice) and fails `assert n >= 0` in `zeros()` when assertions are enabled (under `python -O`, inferred truncation to 64 bytes would diverge from RFC 2104 on out-of-contract direct calls). A port that erroneously hashes keys of length `>= 64` alters all stateful randomizers `R` (`18/18` controls) without failing signature verification (because verifiers read `R` from the signature), so fixed-seed signing known-answer vectors are needed to catch it [GRV-002812] [GRV-003358].
- **Exact pre-grinding SHA-256 compression count for `PRF_msg_sf` and `H_msg_sf`**: For combined message-plus-context length `m = len(msg) + len(ctx)`, `PRF_msg_sf` (64-byte key, inner `107 + m` B, outer `96` B) and `H_msg_sf` (inner `75 + m` B, outer `73` B) cross SHA-256 block boundaries 32 bytes apart (`m ≡ 13` and `m ≡ 45 mod 64`), giving exact total compression counts of `8 + floor((m + 19) / 32)` from scratch and `6 + floor((m + 19) / 32)` with both HMAC key-block prefix states cached (matching `impl/meta/stateful_params.py`'s empty-context 32-byte value of `7`, checked over all `65,536` `(msg, ctx)` pairs in `0..255`) [GRV-003469].
- **`H_msg_sl` conformance to `SHRINCS.md` / FIPS-205 MGF1-SHA-256 and 175-bit ITSR accounting**: `impl/shrincs.py` `H_msg_sl` matches `SHRINCS.md` identically and implements single-block FIPS-205 MGF1-SHA-256 (`68`-byte outer input with `0x00^4` counter, sufficient because `m = 24 <= 32`). Both the inner hash and full 32-byte outer output provide 256-bit core security (`128`-bit classical collision / `256`-bit classical second-preimage), while the `175` extracted active bits (`130` FORS + `36` tree + `9` leaf, with `17` discarded prefix padding bits and `8` unused tail bytes) rely on randomized per-signature `R` for eTCR/ITSR (`2^175` classical single-target cost) rather than bare fixed-`R` collision resistance (`2^87.5`) [GRV-020177].
- **Outer-input separation of `H_msg_sl` and `H_msg_sf` under equal roots and inner splices**: Even if `sl_root == sf_root`, `R` and `pk_seed` match, and `M_sl = leaf || M_sf` makes both inner SHA-256 inputs byte-identical, the outer inputs remain distinct in length and padding (`68` bytes ending in `0x00^4`, bit-length `0x0220`, vs `73` bytes ending in 9-byte `leaf`, bit-length `0x0248`), so equal digests require a SHA-256 collision, and `shrincs_verify` independently dispatches on the indicator byte (`255` stateless vs `0..254` stateful) [GRV-020443].
- **Minimum 8-row vector set for inner message-hash padding-spill residues 55 and 56**: Confirming `GRV-001123` by execution on unchanged `PIN-R3-bip-impl` (`impl/shrincs.py`), covering residues `55` and `56 mod 64` across all four inner message hashes (`PRF_msg_sf`: `107 + L`, `H_msg_sf`: `75 + L`, `PRF_msg_sl`: `98 + L`, `H_msg_sl`: `66 + L`, where `L = len(ctx) + len(msg)` and `opt_rand` leaves all lengths unchanged) requires a minimum of `8` additional valid rows — `4` stateful (`L mod 64 ∈ {12, 13, 44, 45}`) and `4` stateless (`{21, 22, 53, 54}`) — because each path's two inner fixed lengths differ by `32 mod 64` [GRV-022945].

### Shared `pk_seed` multi-target bounds and cross-check refinements on variant models

- **No special multi-target shortcut for `pk_seed = 0^16` beyond any shared `pk_seed`**: All-zero `pk_seed` executes identical R1 code paths and compression counts (`583,200` compressions for UXMSS depth-2 keygen) as any random seed; multi-target cost scales as `~2^128 / T` only across `T` keys that share a `pk_seed` (whether zero or non-zero), whereas conforming keygen draws `pk_seed` from a 48-byte CSRNG seed, and raw `H_grind` target sharing does not directly yield full-verifier forgery because `H_msg_sf` binds independent roots [GRV-003602].
- **Stateful and stateless `PRF` address alignment across `T` keys sharing `pk_seed`**: Refining `GRV-003124` (which covered only `T = 1`) and confirming `GRV-003128`, `T` stateful keys sharing `pk_seed`, `tree_shape`, and `tree_depth` share the same `WotsCPrf` address per chain at unbalanced counter `0` (leaf `(1, 254)`), yielding classical single-`sk_seed` recovery in `~16 × 2^128 / T` post-midstate compressions across all digits (`P(digit 0) ≈ 0.060886`, `P(any zero) ≈ 0.890405`; distinct depths do not align because `WotsCPrf` encodes `tree_depth`) [GRV-023390]. On the stateless path (`PIN-R4-bip-impl`), independent `sl_root` values do not prevent top-layer alignment: `hypertree_sign` shifts the 36-bit tree index right by 9 bits four times so layer `4` always uses tree index `0`, leaving `512` top keypair slots where checksum chain `32` has `P(digit 0) ≈ 0.723056`; across `T` shared-`pk_seed` keys with `>= 4,096` stateless signatures each, `~0.723 T` expose raw `PRF` outputs at each top-layer chain-32 address, reducing expected classical `sk_seed` recovery to `~2^128 / (0.723 T)` compressions without requiring matching FXMSS structure (still gated on violating CSRNG per-key `pk_seed` uniqueness, tracked in `FND-000018`) [GRV-024512].
- **Joint `sk_seed`/`opt_rand` recovery under a shared 32-bit boot PRNG**: Correcting a misaligned "No" summary in `GRV-003949`, if a non-conformant device seeds a PRNG once with 32 bits of entropy to draw the 48-byte keygen seed followed by 16-byte `opt_rand`, enumerating all `2^32` states and filtering against the public `pk_seed = seed[32:48]` (`2^-96` expected false matches) jointly recovers `sk_seed`, `sk_prf`, and `opt_rand`; this violates the CSRNG requirement (`SHRINCS.md` L3029) and is not a defect in conforming R1 signing [GRV-024395].
- **Non-verifying observer linkability in a hypothetical leaf-free `PRF_msg_sf` variant**: Refining `GRV-011200`, omitting the 9-byte leaf from `PRF_msg_sf` keeps `H_msg_sf` digests, counters, and one-time keys unrelated with zero forgery impact, but because `R` is serialized in clear at signature bytes `1..16`, repeated `R` across leaves reveals equality of `(ctx, sl_root, message)` to non-verifying observers who hold signatures without messages (relevant to private off-chain messages, not public Bitcoin sighashes); R1 includes the 9-byte leaf in `PRF_msg_sf` and prevents this leak [GRV-026853].
- **Exact 8-byte alignment predicate for a buggy HMAC wrapper dropping `PRF_msg` key pads**: Refining `GRV-010829`, under a hypothetical buggy HMAC wrapper that erases the `0x00` vs `0xFF` key-pad separation between `PRF_msg_sl` and `PRF_msg_sf`, matching deterministic-mode HMAC message inputs at UXMSS depth-255 height-0 leaves (`counters 254/255`, `index ∈ {0, 1}`) requires `sf_root[0:8] == 0x00^6 || b || 0x00` (`b ∈ {0, 1}`, because offset `25` aligns `sf_root[7]` against the stateful `0x00` bound-message prefix), giving `~2^-63` per key rather than a 7-zero prefix (`~2^-56`); R1's `0x00`/`0xFF` key padding keeps `R` separated under correct HMAC [GRV-027023].

## Unverified boundaries

- **Known-answer vector coverage for signer-only and port-sensitive bugs**: Self-consistent port errors in `PRF` type bytes (`GRV-002936`), WOTS chain hash-index offsets (`GRV-002653`), `total_bytes = 0` midstate restoration (`GRV-003122`), `>= 64`-byte HMAC key pre-hashing (`GRV-002812`, `GRV-003358`), reversed tip joins (`GRV-003146`), and the 8 inner message-hash padding-spill endpoints (`GRV-022945`) are invisible to round-trip or verification-only tests; comprehensive fixed-seed keygen and signing known-answer vectors remain marked TODO in `SHRINCS.md`.
- **Direct exposure of internal helpers and sub-verifiers in compiled ports**: Several R1 invariants rely on public entry-point `if`-guards (`shrincs_verify`, `slh_dsa_verify`) and caller preconditions (`Bytes[:64]`, `ADRS` subclass annotations, `ForsTree` height bounds, and `WotsCPrf` byte widths) rather than local helper checks (`GRV-002812`, `GRV-003222`, `GRV-003278`, `GRV-003394`, `GRV-003550`, `GRV-003657`); whether compiled C, Rust, or Script ports expose sub-verifiers or slice-based tweakable hashes without local bounds checks is outside this R1/R4 reference shard.
- **Concrete SHA-256 instantiation vs ideal-model reductions**: Multi-target QROM bounds (`GRV-003143`), `T_k` vs binary `H` bounds (`GRV-003541`), and shared-`pk_seed` recovery counts (`GRV-003602`, `GRV-023390`, `GRV-024512`) are derived in ideal random-function / QROM models (with memory costs and quantum shared-`pk_seed` speedups omitted in `GRV-024512`) and do not audit concrete SHA-256 cryptanalysis or wallet-level multi-key `pk_seed` derivation policies (tracked in `FND-000018`).
