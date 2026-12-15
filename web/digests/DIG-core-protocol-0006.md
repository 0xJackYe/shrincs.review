---
id: "DIG-core-protocol-0006"
type: "web-digest"
title: "Core protocol digest: FXMSS verification walk and stateful verifier invariants"
summary: "Synthesizes 40 verified null-result records covering the R1 stateful FXMSS verification walk (fxmss_pubkey_from_sig) and shrincs_verify: caller-enforced length/range guards, leaf-index width and shift semantics, ADRS domain separation, WOTS+C grinding, and message-binding bounds."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-fxmss-pubkey-from-sig"
  - "SPC-fxmss"
  - "SPC-fxmss-shapes"
  - "CON-fxmss"
  - "COD-bip-impl-r1-hypertree"
  - "COD-bip-impl-fxmss-sign"
  - "COD-bip-impl-wots-c"
  - "SPC-fors"
  - "CON-buff-security"
themes:
  - "fxmss-verification"
  - "leaf-index-bounds"
  - "adrs-domain-separation"
  - "wots-c-grinding"
  - "message-binding"
inputs_merkle_root: "e22d9ca0b7250aa8d25a3b5e64d397c89b666dfb7ec8d36b6371c6684cf89e8d"
records:
  - id: "GRV-013020"
    sha256: "fed0b58cb37c9e687d9332726fe1f8024702cb258bcb5f79abdd5797eddcee49"
    state: "accepted"
  - id: "GRV-013111"
    sha256: "eb7f6780f23ae720cda018fbcd6451fd3e0163a3d5d084b78044a8325567020f"
    state: "accepted"
  - id: "GRV-013135"
    sha256: "299fe4c262cba6cf55b5f5eb79390f4f2cc1c789230162b5b5ee063b30bf8466"
    state: "accepted"
  - id: "GRV-013226"
    sha256: "9bec9ad69ab2ef9b8de9ec61984c835be586c4cb5554a6b39770ddaf09aec640"
    state: "accepted"
  - id: "GRV-013349"
    sha256: "daf9620a0255458fde0e841b7b7230d6c87c108baf4e20a280a0148e5e24d225"
    state: "accepted"
  - id: "GRV-013350"
    sha256: "e9bfb49b3381baad6d456f24ef5981fb5dbe24f89069f5f9ec923f385480f7b9"
    state: "accepted"
  - id: "GRV-013465"
    sha256: "940db90bde363bdeab9fb4a00d101b5b0a57d8a47833f049f19aef5c1233bcfc"
    state: "accepted"
  - id: "GRV-013580"
    sha256: "2078661fa909636b264e92079e5ee006debe867e49268372033c6744075f21a9"
    state: "accepted"
  - id: "GRV-013581"
    sha256: "3a930c5363d6d2f4d8c85f2c584e26c820df5167d3121d943ed92481e27421f2"
    state: "accepted"
  - id: "GRV-013627"
    sha256: "3690975606ac1a645de6dad8fa8ca6d107e236bd5041a76f1b56eee75c7a760c"
    state: "accepted"
  - id: "GRV-013661"
    sha256: "d88defd680b0bb44d30210df42448c357e663fa831e92650427318b12d3a388b"
    state: "accepted"
  - id: "GRV-013834"
    sha256: "88942ebbc6c6a36280fbce54cae64b861ce075321505c5d7d0c60761fc9bcdec"
    state: "accepted"
  - id: "GRV-013919"
    sha256: "37a5afa5667ef7b90d51cdf319c2bcee6849c71799526cb85090467a39c5a662"
    state: "accepted"
  - id: "GRV-014054"
    sha256: "60cf1335eddcc471569711af3244ff3a82debfbd2e9b5d8d3b7db7ddc6ab3663"
    state: "accepted"
  - id: "GRV-014062"
    sha256: "594dab46639fb6bcd7fb3e795b8e2c2e29ef0326417896ab45cd92a5803cc177"
    state: "accepted"
  - id: "GRV-014067"
    sha256: "88b962b1f0705be7ce46703dd0860d74821418e92583e6c756144535ba61dc7c"
    state: "accepted"
  - id: "GRV-014079"
    sha256: "8d940d61c19d25672b83dc4dff5987edf7c5e0ac8685f19fe3f796b732da3d3d"
    state: "accepted"
  - id: "GRV-014110"
    sha256: "a336691db4233f421d3f8647a9cc9f90c9c1702c10f47498f4c1e7ee4310fc1a"
    state: "accepted"
  - id: "GRV-014308"
    sha256: "d4f93c0b9b54fc06c955c9be42726601cab40afa6c200b38a5ab7550c6865a6a"
    state: "accepted"
  - id: "GRV-014311"
    sha256: "614df66e994fbb563d771813df5a07171fa904acfff547dfb8d14564f04c21c2"
    state: "accepted"
  - id: "GRV-014319"
    sha256: "d000708dea4d7f6730a7aafc27862419fd0b11dc94d3658f7649c2f97f946f79"
    state: "accepted"
  - id: "GRV-014324"
    sha256: "d04a5dbe3eab807573cea8b176b102dec2b4966d0d258b9beaf08170b13aaa26"
    state: "accepted"
  - id: "GRV-014334"
    sha256: "85cff79fc02d4dfa0a532fe34db85d6c8307e3cb12f3d28d18becfad4d6a78c9"
    state: "accepted"
  - id: "GRV-014485"
    sha256: "e7488760f60bb3bdb59e64f12d2ab03be76116f680d1d91116d40dd8484f7ed7"
    state: "accepted"
  - id: "GRV-014557"
    sha256: "5d6f907c09494fff4fb01f7206466f8f029c729505b69b655162b1c3c1ceddb5"
    state: "accepted"
  - id: "GRV-014564"
    sha256: "7b55a96b46dd66976e96ab6b7e9695552efc61d2132f96e848774532c9a2e0f1"
    state: "accepted"
  - id: "GRV-014572"
    sha256: "52a1710d6d1b185b3ff416eed1bc1527919d5371ad2b65a2906a8b87860028d8"
    state: "accepted"
  - id: "GRV-016855"
    sha256: "758ad827fbda219751cd39f44ca58330d5fbdd4130db9b3d96e535b34dbef094"
    state: "accepted"
  - id: "GRV-018817"
    sha256: "8ae454d9211dd5b980233000a7eb9aa1d2f3aa80a2b347d26b1688eeaec165db"
    state: "accepted"
  - id: "GRV-018831"
    sha256: "f5b5b9d71bc7cb9df329613c4798104e26d5101df612e3856023039dce9d5d3d"
    state: "accepted"
  - id: "GRV-018867"
    sha256: "cd0fad608cd15d52495075f5170f97485fac15a3b080149aa32c428b016f4e7b"
    state: "accepted"
  - id: "GRV-018886"
    sha256: "78c2d3e66f98a23fa026281d5ad2918d9fff4b1d68061ece057cc19fb830aff1"
    state: "accepted"
  - id: "GRV-018887"
    sha256: "ed83b7ebe1979c7a67afb123877c4c628d56b9823a64fcbf0abb1ba9d3e2fc77"
    state: "accepted"
  - id: "GRV-018888"
    sha256: "c55d6f1301940051629cc172876010dd1eb5c555c7678e9967ebc2d15aeaec1b"
    state: "accepted"
  - id: "GRV-018889"
    sha256: "68f189093e8173c5a378990bc1d883e6fd5228f51f9f6d7feae9f27ab1fe6bda"
    state: "accepted"
  - id: "GRV-018890"
    sha256: "eebb5fbcb8782612767c9658b0bf7c854207f0c718b32a1390a8a80adf36b29f"
    state: "accepted"
  - id: "GRV-018892"
    sha256: "4b9a7229d527f8153088e7f003b3e1d55cda868e5d6fe547ffe3c079c1634035"
    state: "accepted"
  - id: "GRV-018893"
    sha256: "1bce96e3ad689f9b31558ed0ce4c25801744649fcf2e0c018baf70766469d246"
    state: "accepted"
  - id: "GRV-018894"
    sha256: "bb45da0fc6c504ac75552f7e1f7f971e89c8bad8d51eab39735f461c33b4acec"
    state: "accepted"
  - id: "GRV-018930"
    sha256: "16b73c11ea722ce5458c7c6a68cf96c58df765bf107e1e381e613efa1f308a1f"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-fxmss-pubkey-from-sig"
  - type: "about"
    target: "SPC-fxmss"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "CON-fxmss"
  - type: "about"
    target: "COD-bip-impl-r1-hypertree"
  - type: "about"
    target: "COD-bip-impl-fxmss-sign"
  - type: "about"
    target: "COD-bip-impl-wots-c"
  - type: "about"
    target: "SPC-fors"
  - type: "about"
    target: "CON-buff-security"
---
## Scope

This digest synthesizes 40 merged `core-protocol` null-result records centered on the R1 reference FXMSS stateful verification walk (`fxmss_pubkey_from_sig` in `impl/shrincs.py`, [COD-bip-impl-fxmss-pubkey-from-sig]) and its sole caller `shrincs_verify`, together with adjacent specification rules in [SPC-fxmss], [SPC-fxmss-shapes], [CON-fxmss], [COD-bip-impl-fxmss-sign], [COD-bip-impl-wots-c], [COD-bip-impl-r1-hypertree], [SPC-fors], and [CON-buff-security]. Every member record evaluates baseline R1 (`SHRINCS.md` and `impl/shrincs.py`) and confirms that the tested conformance hypothesis or security-bound reduction holds under the documented assumptions.

## Confirmed discrepancies

- None within the 40 member records of this shard; all 40 entries are accepted null-result graveyard records confirming R1 conformance. Separate cross-implementation discrepancies noted in passing by member records (such as 4-byte versus 8-byte `H_grind` counter padding in third-party ports and in `SHRINCS-Security-Analysis.pdf`) are tracked in dedicated finding records outside this shard (`FND-000252`, `FND-003985`, `FND-004665`, `FND-004916`, `FND-008719`, `FND-009505`, `FND-017745`) and fail closed on stateful signatures without weakening R1 bounds.

## Verified invariants

### Call-site encapsulation and runtime input validation

- **Single verified call site**: `fxmss_pubkey_from_sig` appears only once as a call site in R1—the stateful branch of `shrincs_verify`—while key generation, signing, and public-key recovery use distinct tree helpers; this invariant holds for the unmodified R1 repository where internal helpers are not exposed as standalone entry points [GRV-018890].
- **Exact signature length under `python -O`**: Stripping Python assertions removes the entry `assert` inside `fxmss_pubkey_from_sig`, yet `shrincs_verify` enforces the exact same `2 + 512 + 16 * leaf_depth` length with an `if` branch returning `False` before invoking the walk; invariant holds for calls routed through `shrincs_verify` (direct callers under `-O` bypass the length check) [GRV-018817].
- **Helper-level trailing-byte checks vs public verifiers**: Among the recovery helpers, only `fxmss_pubkey_from_sig` asserts its exact length (`2 + 512 + 16 * depth`), whereas `fors_pubkey_from_sig` and `hypertree_verify` ignore trailing bytes when invoked directly; public entry points `slh_dsa_verify` and `shrincs_verify` reject any trailing bytes first [GRV-014564].
- **Unchecked seed/digest sizes in the bare walk**: `fxmss_pubkey_from_sig` validates only signature length at runtime because `pk_seed` and `digest` sizes are static typing annotations; passing wrong-length inputs directly produces silently concatenated or zero-padded hashes yielding a mismatched root, assuming callers rely on `shrincs_verify` for fixed-width inputs [GRV-018892].
- **Digest-to-leaf binding delegated to `shrincs_verify`**: `fxmss_pubkey_from_sig` consumes a precomputed 32-byte digest without recomputing `H_msg_sf` or checking leaf position consistency; invariant holds because `shrincs_verify` binds `(leaf_height, leaf_index, sf_root)` into `H_msg_sf` before invoking the walk, and any direct mismatch fails final root equality [GRV-018888].
- **Shape- and depth-agnostic derivation from `leaf_height`**: The walk takes no `tree_shape` or `tree_depth` argument and derives `leaf_depth = FXMSS_HEIGHT - leaf_height` directly; passing a height deeper than the signer's tree causes extra parent hashes above the actual root and fails only at final `sf_root` comparison [GRV-018889].
- **Zero-step boundary at `leaf_height == 255`**: Directly calling `fxmss_pubkey_from_sig` with `leaf_height == FXMSS_HEIGHT` (255) and a 514-byte signature executes zero Merkle steps and returns `wots_c_pubkey_from_sig(...)` (or `None`), below the annotated 530-byte minimum; `shrincs_verify` rejects depth-0 leaves before calling the walk [GRV-018867].

### Leaf-index width, bit-range guards, shift semantics, and non-malleability

- **Depth-64 bound guard and shift safety**: With `BXMSS_MAX_DEPTH = FXMSS_INDEX_BITS = 64`, `shrincs_verify` skips the `leaf_index >= 2**leaf_depth` check when `leaf_depth >= 64` (since every unsigned 8-byte integer fits in `[0, 2^64)`), avoiding 64-bit shift overflow; the C++ `bitcoin-dev` `ShiftRight` helper similarly returns `0` for shifts `>= 64` without undefined behavior [GRV-013135].
- **Upper-bit rejection and phantom-root domain separation**: `shrincs_verify` rejects `leaf_index >= 2**leaf_depth` for all `leaf_depth < 64`, and 8-byte decoding ensures `leaf_index >> leaf_depth == 0` for `leaf_depth >= 64`; even on a direct call with nonzero upper bits `k = leaf_index >> leaf_depth`, the final parent hashes under domain-separated `FxmssTree(255, k != 0)`, which does not alias `FxmssTree(255, 0)` short of a 128-bit collision [GRV-013226].
- **Byte-aligned index width and spare-bit rejection**: `ceildiv(min(leaf_depth, 64), 8)` leaves zero spare bits at depths 8, 16, 24, 32, 40, 48, 56, and 64, and `shrincs_verify` rejects any nonzero high bit (`leaf_index >= 2**leaf_depth`) for every non-aligned depth `< 64` before hashing [GRV-014319].
- **Unambiguous counter slicing across depths**: Because `leaf_depth` is explicit (`FXMSS_HEIGHT - indicator`), index width matches between signer and verifier, high bits are rejected for `d < 64`, and total stateful signature length `19 + ceil(min(d, 64)/8) + WOTS + 16*d` strictly increases across `d = 1..254`, no byte string can parse at two depths or shift the 2-byte WOTS+C counter [GRV-014079].
- **Non-malleability of spare index bits**: Spare high bits cannot malleate a stateful signature because `shrincs_verify` rejects out-of-range indices for `d < 64`, and even without that check the identical 64-bit integer enters both `H_msg_sf` and all leaf/parent tree addresses, so altering any bit changes the recovered root [GRV-016855].
- **No index-range guard inside bare walk**: `fxmss_pubkey_from_sig` itself performs no width or range check on `leaf_index`, passing it directly into WOTS+C address packing and level shifts; range enforcement holds through `shrincs_verify` (for `d < 64`) and final root comparison [GRV-018893].
- **LSB-first child-order parity**: R1 `fxmss_pubkey_from_sig` branches on `(leaf_index >> level) % 2 == 0` (LSB-first), matching `fxmss_sign`; an implementation that reverses this test to MSB-first causes fail-closed compatibility rejections on non-palindromic BXMSS indices and UXMSS `d >= 2` (index 1) without accepting forged signatures [GRV-013349].
- **Unsigned big-endian decode vs arithmetic right shift**: R1 decodes `leaf_index` as an unsigned big-endian integer and shifts non-negative values only; a non-conformant port decoding as signed `int64` with arithmetic shift sets high bits to `1` in every `FxmssTree` parent address across all 64 levels whenever bit 63 is set, failing closed on valid BXMSS-64 signatures with no acceptance gain [GRV-014308].

### Merkle-walk addressing, ADRS domain separation, and tree-shape invariants

- **Unique root parent address**: For every admissible leaf index, right-shifting by `level` and halving at the final step (`level = leaf_depth - 1`) yields `parent_index = 0` at `height = FXMSS_HEIGHT` (255), so every accepted stateful walk ends at `FxmssTree(255, 0)` [GRV-018887].
- **No extra targets from 255-level paths on shallow keys**: Against a UXMSS-5 key, even 255-level paths terminate at `H` under `FxmssTree(255, 0)`, and tracing down from `sf_root` isolates a single `H` second-preimage at the first divergence from the honest tree (verified across 1,200 12-bit toy extractions); deeper paths add no forgery target beyond honest tree nodes [GRV-013111].
- **Off-spine 64-bit indices on deep UXMSS trees**: At UXMSS depth `>= 65`, any off-spine `leaf_index >= 2` (MSB position `b >= 1`) evaluates `H` at `FxmssTree(h + b, 1)` (type 18, 118 bytes) and merges it as the right child of `(h + b + 1, 0)`, where honest UXMSS commits a WOTS+C leaf `T_sf` (type 17, 598 bytes), requiring a `2^128` second-preimage of `H` to match `sf_root` [GRV-013661].
- **Uniform sibling hashing along the UXMSS spine**: In UXMSS, every right child of the left spine (index 1) is a WOTS+C leaf hash; `fxmss_pubkey_from_sig` hashes all siblings uniformly as 16-byte child values via `H`, matching the tree generator [GRV-018894].
- **Digest-independent authentication path**: For a fixed key, tree structure, and leaf position, the FXMSS authentication path depends solely on key, tree shape, and leaf coordinates and is independent of the message digest (which enters only the WOTS+C signature portion) [GRV-018831].
- **Verifier agnosticism to sparse/truncated UXMSS trees**: Because the 48-byte public key commits no shape or depth, a sparse `sf_root` populated with dummy spine children still yields valid 548-byte and 4,619-byte signatures; budget completeness is enforced only by the signer-side import check, by design [GRV-013581].
- **Dual leaf/subtree node collision yields no audit bypass**: Under a generic `~2^67`-compression (`~2^69.5` from `sk_seed`) `T_sf`/`H` collision, a key holder can make one FXMSS node open as both a WOTS+C leaf and a hidden subtree root, but R1 does not claim public-key shape commitment or collision resistance for self-constructed keys, and two signatures traversing that node expose the collision [GRV-013627].
- **Cross-shape separation between BXMSS and UXMSS**: Even though `fxmss_pubkey_from_sig` omits `tree_shape`, balanced signatures cannot verify under unbalanced keys because `WotsCPrf` packs `(tree_shape << 24) + (tree_depth << 16)` into secret key derivation during keygen and signing and `H_msg_sf` binds `sf_root` [GRV-018930].
- **No shared XMSS/FXMSS Merkle-climb helper**: R1 implements separate climb logic for stateless XMSS and stateful FXMSS; `XmssTree` (type 2, height/index in words 2–3) and `FxmssTree` (type 18, height/index in prefix, zero payload) serialize distinct full addresses hashed whole by `H` [GRV-013580].
- **Nine-byte prefix overlap without full address collision**: Across 22,230 paired XMSS and FXMSS parent steps, matching local leaf numbers produce the same child order and 20 pairs share the 9-byte prefix, but zero pairs share the complete typed address [GRV-014572].
- **Immutable ADRS construction and fresh SHA-256 contexts**: Every R1 `Address` subclass is a frozen dataclass with immutable `0` defaults instantiated at point of use (`WotsCPk`, `WotsCGrind`, and `FxmssTree` declare no payload fields), eliminating stale ADRS word carryover [GRV-014054]. Likewise, R1 creates fresh SHA-256 objects per call and documents unpadded `pk_seed` in `H_msg_sl`/`H_msg_sf`; in custom verifiers, mutating a shared `pk_seed || 0^48` midstate corrupts all subsequent tweaked hashes and passing it into `H_msg_sl` breaks all stateless signatures (`c >= N`), both failing closed [GRV-013020].

### WOTS+C constant-sum grinding, counter encoding, and cross-scheme separation

- **Rejection of non-qualifying grind counters**: `wots_c_pubkey_from_sig` parses any 2-byte counter, so a presented signature can carry one that fails the constant-sum check, causing `wots_c_map_digest` to return `None` and verification to fail; an honest signer tries at most 65,536 counters and aborts before deriving chain secrets if none qualifies [GRV-018886].
- **Exact `2^-128` trial probability across the sum-240 gate**: Although the sum-240 WOTS+C index set has cardinality `2^121.9627`, the probability of passing the sum-240 gate (`2^-6.0373`) multiplied by the conditional probability of matching a fixed sum-240 vector (`2^-121.9627`) cancels identically to `2^-128` per trial, preserving `2^128` `sl_root`-substitution work [GRV-013465].
- **No WOTS-TW to WOTS+C cross-path verification**: A sum-240 subset of WOTS-TW chains cannot verify as WOTS+C in `shrincs_verify` even under a crafted `sf_root'`, blocked by ADRS type separation (0/1/5 vs 16/17/21/22), chain count mismatch (35 vs 32), `H_msg_sf` committing `sf_root'` (`2^128` fixed-point barrier), and `slh_dsa_verify` prepending `sf_root` [GRV-014062].
- **Consistent R1 8-byte `H_grind` padding**: R1 `SHRINCS.md` and `impl/shrincs.py` both hash `zeros(8)` before the 2-byte counter (116 bytes total) on the stateful path; the 4-byte padding variant in the security analysis and six ports causes fail-closed stateful rejection only, leaving output width, counter space, and security bounds unchanged [GRV-014067].
- **Unsigned 16-bit big-endian counter encoding**: R1 specifies the WOTS+C counter as unsigned 16-bit big-endian; a hypothetical sign-extending `int16` port diverges only for counters `>= 32768` (probability `2^-725.3` honestly, selectable by a key holder to split verifiers without forgery), and no pinned Family A port parses it signed [GRV-014485].

### Message binding, BUFF non-resignability, multi-target SUF-CMA, and S-CEO bounds

- **BUFF non-resignability via full public-key prefixing**: Both `H_msg_sl` and `H_msg_sf` hash the full 48-byte public key (`pk_seed`, `sl_root`, `sf_root`) and context before the message `M` inside the inner SHA-256 call, and neither digest is exposed in the signature, preventing key substitution when `M` is unknown [GRV-013350].
- **Multi-SHRINCS key independence**: SHRINCS has no key aggregation or algebraic cancellation; multi-key policies invoke `shrincs_verify` independently per 48-byte key with injective binding of `(pk_seed, sl_root, sf_root)` and length-prefixed `ctx`, ruling out rogue-key cancellation and cross-key replay (`~2^128` classical / `~2^64` quantum) [GRV-013919].
- **Adaptive `pk'` queries and reprogrammed `H_msg` points**: Every reprogrammed `H_msg` oracle point commits the honest 48-byte public key, so adaptive queries under any `pk' != pk` hit fresh inputs counted in `q`; R1 claims single-key NIST Category 1 security rather than multi-key security [GRV-014324].
- **Repeated UXMSS index-1 leaf hashes add no multi-target slack**: Higher index-1 sibling values repeated across UXMSS authentication paths are already-public WOTS+C public-key compressions, so repetition introduces no extra target; forging any leaf stays `~2^128`, at most 256 leaves fit Theorem 4.2 (`q_s <= L`), and repositioning requires a `2^128` ADRS-bound second preimage [GRV-014311].
- **Symmetric level-0 sibling hashing in UXMSS**: Observing signature `c = d - 1` reveals both bottom-pair leaves and their level-0 parent before `c = d` signs, yet `leaf_index = 0` vs `1` creates no asymmetric sibling-mutation shortcut: both 16-byte children reside in SHA-256 block 1 of 118-byte `H` (1 compression from cached `pk_seed`), preserving `2^128` classical (`2^63.65` quantum) SM-TCR work [GRV-014334].
- **Stateful vs stateless S-CEO oracle depth**: S-CEO requires `~2^63.65` Grover iterations on both verification paths; on a depth-1 key, stateful verification evaluates 243 tweakable hashes versus ~1,527 stateless, a constant `6.37x` reduction in serial SHA-256 compression depth [GRV-014110].
- **SHA-256 prefix-caching speedups on root grinding**: At `len(ctx) = 255` with empty `M`, caching four prefix blocks lowers a digest evaluation from 8 to 4 (stateless) or 9 to 5 (stateful) compressions (at most ~1 bit saved per trial) [GRV-013834]. At `len(ctx) = 5` and a 32-byte message, direct prefix caching lowers stateful trials from 5 to 4 compressions (direct-cache maximum `2x`, with further amortization possible via bucketed root-byte search), without changing the `2^128` target count [GRV-014557].

## Unverified boundaries

- **Direct-caller safety if internal helpers are exposed**: Several R1 invariants rely on `shrincs_verify` being the sole caller (`GRV-018817`, `GRV-014564`, `GRV-018892`, `GRV-018888`, `GRV-018893`, `GRV-018867`); third-party wrappers or ports exposing `fxmss_pubkey_from_sig`, `fors_pubkey_from_sig`, or `hypertree_verify` directly must independently enforce exact lengths, `leaf_height < 255`, `leaf_index < 2**leaf_depth`, and `H_msg_sf` position binding.
- **Quantum gate-depth models and bucketed S-CEO search**: Serial SHA-256 compression counts in `GRV-014110` do not measure full quantum gate depth or `MAXDEPTH` circuit trade-offs, and `GRV-014557` flags bucketed multi-byte root-prefix search as a regime where amortized compression cost falls below the `2x` direct-cache ratio while keeping `2^128` target evaluations.
- **Cross-baseline evolution beyond R1 and custom FXMSS shapes**: All 40 member records audit R1 pins (`PIN-R1-bip`, `PIN-R1-bip-impl`); parity with later baseline revisions (R2–R4), custom non-standard tree shapes, and signer-side key-import budget validators (`GRV-013581`, `GRV-013627`) remain to be re-verified on newer pins.
- **Port-specific arithmetic and hashing pitfalls**: Although R1 `impl/shrincs.py` avoids midstate mutation (`GRV-013020`), MSB-first child ordering (`GRV-013349`), signed 64-bit arithmetic shifts (`GRV-014308`), signed 16-bit counter extension (`GRV-014485`), and 4-byte `H_grind` padding (`GRV-014067`), every non-reference implementation (Family A/B/C and auxiliary applications) requires targeted conformance checks against these failure modes.
