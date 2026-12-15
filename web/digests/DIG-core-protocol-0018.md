---
id: "DIG-core-protocol-0018"
type: "web-digest"
title: "Core protocol digest: reference FXMSS node recursion, bounds, cache isolation, and fault boundaries"
summary: "Synthesizes 40 verified R1 null-result records on reference FXMSS node evaluation (COD-bip-impl-r1-fxmss-node): entry assertions, 64-bit bounds, iterative/buffer equivalence, node-cache isolation, address domain separation, signature geometry, multi-target bounds, and fault resistance."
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
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-fxmss-node"
  - "SPC-fxmss-shapes"
  - "CON-fxmss"
  - "COD-bip-impl-fxmss-sign"
  - "CON-bxmss"
  - "COD-bip-impl-fxmss-pubkey-from-sig"
  - "SPC-fxmss"
  - "CON-merkle-tree"
  - "COD-bip-impl-r1-addresses"
  - "COD-bip-impl-r1-hypertree"
  - "SPC-computation-faults"
  - "SPC-signing-fallibility"
  - "SPC-budget"
  - "CON-uxmss"
  - "COD-bip-impl-sf-leaf-select"
themes:
  - "fxmss-node-recursion"
  - "entry-assertions"
  - "integer-width-bounds"
  - "iterative-and-cache-models"
  - "address-domain-separation"
  - "signature-layout-geometry"
  - "fault-and-collision-resistance"
inputs_merkle_root: "e3799d49afdd5d8e10be7618bfeb82b45595dcfdcb105526972cf877d2de31c9"
records:
  - id: "GRV-006690"
    sha256: "6c5ea5f1ead3750bc16987969144fa8198c2f2da245fa42f2c12876502194f41"
    state: "accepted"
  - id: "GRV-006884"
    sha256: "d8505d306c095a37db6c973036d546a2f6b253421b9dc0ee7e60fabaf3d83cbf"
    state: "accepted"
  - id: "GRV-007040"
    sha256: "d7bb5b021faa2b5ed64d1083144254e9eb8ee9c58ac2de8e77146b57ed3d6f90"
    state: "accepted"
  - id: "GRV-007696"
    sha256: "f477c839ecaef30af439dd96105eac38765f51b2c29f45e1ad8ecbcb8400d974"
    state: "accepted"
  - id: "GRV-007715"
    sha256: "570a9d9e8e81a3e2bb61fa7e7eaa7c24bd11e73f99bf1f77388a7153d8276204"
    state: "accepted"
  - id: "GRV-007741"
    sha256: "efd318b26f000f909ed71326105718e9a3b62d70808aa4244ab25e4e69f5998e"
    state: "accepted"
  - id: "GRV-007947"
    sha256: "0f98057f3562663c39ce1f24843666b4e00540eadb766375c7a3df1d7f5713e4"
    state: "accepted"
  - id: "GRV-007975"
    sha256: "c90985bb79e7826452cf8b80f531b06cba1d6cc380692730d628fa0bae0f7f8b"
    state: "accepted"
  - id: "GRV-008152"
    sha256: "52b2204f0890afa4d8ea5fc2645dbc5f196e06247410acab06d8a4c16446ea06"
    state: "accepted"
  - id: "GRV-008366"
    sha256: "c66a379537b150f4358b77fc0a995c3fba8bd0330802d7a643b96c8b6d79d851"
    state: "accepted"
  - id: "GRV-008556"
    sha256: "814ff0a0e0b7297cd83f26b0248c2bfba8c04f25f42980e5fb382a66b4164ea7"
    state: "accepted"
  - id: "GRV-008562"
    sha256: "f2ca96e320783d50bb34cd71e1664d2302874b5cc4cc4347839cea067bcd4ea4"
    state: "accepted"
  - id: "GRV-008809"
    sha256: "746c0744a6dc063db8995774869293eef6c8c458871629fbf7a2e1af52cedd4f"
    state: "accepted"
  - id: "GRV-008840"
    sha256: "b70839af88f410c79907f0619e09bc0e2178fa534e8e812098c631175138099f"
    state: "accepted"
  - id: "GRV-008849"
    sha256: "461aefd492a5180375b54fafa9ee4ca22d5e73a5d72c57932bf734b626797c4d"
    state: "accepted"
  - id: "GRV-008875"
    sha256: "257ceac3143f9dea80ffc1057e051c6e6e7378000407521a85d256e6e8c113a1"
    state: "accepted"
  - id: "GRV-008925"
    sha256: "3a741c5fc484012393466413ab6516d88b6591fb8e15810f3707eda921bc63af"
    state: "accepted"
  - id: "GRV-008949"
    sha256: "648313ebad6029aa413c431d354caf7663d1043bd5ebdb83be40fff09e05c216"
    state: "accepted"
  - id: "GRV-009158"
    sha256: "66547c2a0c534e319a532f2a3c410a34f4958b68d1305724c2ecea4ef7f19e7d"
    state: "accepted"
  - id: "GRV-009160"
    sha256: "41e74c344e8aaa69a15d7f42ed9ff19951dbc81790884267cb19169e240057e5"
    state: "accepted"
  - id: "GRV-009242"
    sha256: "dde199046c7935034dcd66b111222eea07f06c23f53db097fdc2e03ea478aec0"
    state: "accepted"
  - id: "GRV-009313"
    sha256: "e3f7da0d2d3767df913ae0b0fc6d340a100bdf1f3a34c9090e88812220dab375"
    state: "accepted"
  - id: "GRV-009349"
    sha256: "d4bfe7f1cfdf8abf95cfbd448a82f0b23ba2131453bf4a2136df8ab44d7ff996"
    state: "accepted"
  - id: "GRV-009562"
    sha256: "c90a194a87d50e0031ebfe3c322a973566bca507efb8850ac09c57d1387de29d"
    state: "accepted"
  - id: "GRV-009616"
    sha256: "6c9e1bb0abdd692f0a6c16921f617541b421c6c10a7f3eb6ec781afa3c4f8668"
    state: "accepted"
  - id: "GRV-009708"
    sha256: "94e06cf16d052b0bb341e99309ef1ad9a1ab4c68bf3ae9f99580e044b552b9d4"
    state: "accepted"
  - id: "GRV-009840"
    sha256: "576c620717a912fb5be945e2dd188e41167067c5ddb8ed23d87271cf1b674687"
    state: "accepted"
  - id: "GRV-009911"
    sha256: "74ccc30e15a7dfcb067d35b9a32b34973222a68d6a62c65d6e7e013134b58f3b"
    state: "accepted"
  - id: "GRV-010144"
    sha256: "130b1bd2dfedb2c7a4285c6bccecfc901206344cd195d8dbb01fc19f804677cc"
    state: "accepted"
  - id: "GRV-010181"
    sha256: "322a46b3a4773d325d30d1858b95491dd7520ee297a44a06e03895c38ed29e55"
    state: "accepted"
  - id: "GRV-010261"
    sha256: "ed2b1a8fdba66a8cdbaca557c784edaf35fb963075f8e3564f189bc0da1a1f52"
    state: "accepted"
  - id: "GRV-010784"
    sha256: "4174e9362665fd860b7efaa4ad6ce8802aad0d564aa3c05c68c6c613e2ff935a"
    state: "accepted"
  - id: "GRV-010962"
    sha256: "1b0417d66cf0c5d9b3be5915c7e1afe89ea55c7e043d90e59b58883e3df47da2"
    state: "accepted"
  - id: "GRV-011088"
    sha256: "1c4bbfb00dd26556678b7d10e58c756017a44ec38fb911a3e2397ab93fd24988"
    state: "accepted"
  - id: "GRV-011245"
    sha256: "5a5c643fc073b7f6977dc40456d7f9c28144ca48057a306fcb53cda2df736406"
    state: "accepted"
  - id: "GRV-011252"
    sha256: "b7cec09ebf50614c6108090454b4bcbfb6eabf98e79d670f05a6c354e9acdaa4"
    state: "accepted"
  - id: "GRV-011254"
    sha256: "1b537c48ae52137e9fec94726b6f77416560dbcfef55a09a25d089cf85b51494"
    state: "accepted"
  - id: "GRV-011337"
    sha256: "b4a969260be9559fd79d99f130f25da15b0f891bf8eba0c890c2050b21404fcb"
    state: "accepted"
  - id: "GRV-011346"
    sha256: "a0a51fcbb71824bd9bd9a2b2939c25277d8191c6073bf24823e77ac5a3c073ac"
    state: "accepted"
  - id: "GRV-011375"
    sha256: "23d6b9b67efbecd2f7fb195f4a41180dc03d0682e8e50e1c56b87bce7bfa070b"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-r1-fxmss-node"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "CON-fxmss"
  - type: "about"
    target: "COD-bip-impl-fxmss-sign"
  - type: "about"
    target: "CON-bxmss"
  - type: "about"
    target: "COD-bip-impl-fxmss-pubkey-from-sig"
  - type: "about"
    target: "SPC-fxmss"
  - type: "about"
    target: "CON-merkle-tree"
  - type: "about"
    target: "COD-bip-impl-r1-addresses"
  - type: "about"
    target: "COD-bip-impl-r1-hypertree"
  - type: "about"
    target: "SPC-computation-faults"
  - type: "about"
    target: "SPC-signing-fallibility"
  - type: "about"
    target: "SPC-budget"
  - type: "about"
    target: "CON-uxmss"
  - type: "about"
    target: "COD-bip-impl-sf-leaf-select"
lease: "LSE-049043"
task: "TASK-910223"
---
# Digest DIG-core-protocol-0018: reference FXMSS node recursion, bounds, cache isolation, and fault boundaries

## Scope

This digest synthesizes 40 merged `core-protocol` null-result graveyard records (`kind: null-result`, baseline R1, created 2026-12-13 through 2026-12-14) anchored on the R1 reference stateful Merkle-node evaluator `fxmss_node` in `impl/shrincs.py` ([COD-bip-impl-r1-fxmss-node]) and the corresponding FXMSS shape, signing, and verification rules in [SPC-fxmss-shapes], [CON-fxmss], [COD-bip-impl-fxmss-sign], [CON-bxmss], [COD-bip-impl-fxmss-pubkey-from-sig], and [SPC-fxmss]. Across the shard, member records also reference [CON-merkle-tree], [COD-bip-impl-r1-addresses], [COD-bip-impl-r1-hypertree], [SPC-computation-faults], [SPC-signing-fallibility], [SPC-budget], [CON-uxmss], and [COD-bip-impl-sf-leaf-select]. Reason codes across the 40 members are 19 `other`, 11 `claim-survived`, 5 `wrong-assumption`, 4 `already-known`, and 1 `outside-model`; all 40 per-record SHA-256 fingerprints and the shard `inputs_merkle_root` were independently recomputed against the repository records and match the task specification.

## Confirmed discrepancies

- None within the 40 member records of this shard; all 40 entries are accepted null-result graveyard records confirming that the R1 reference `fxmss_node` entry assertions, integer-width bounds, recursion invariants, address separation, and fault-containment properties hold under their documented assumptions. Adjacent concerns noted in prose by member records are tracked outside this shard: recursive stack pressure in small-stack literal ports (`FND-001739`, `FND-005987`), missing `pk_seed`-uniqueness enforcement across distinct keys (`FND-000018`), `sl_root` shape independence under shared seeds (`FND-000004`), `FXMSS` index-width / custom-shape specification nuances (`FND-000851`, `FND-001349`), and seed/state handling items (`FND-000245`, `FND-000347`, `FND-000853`, `FND-004776`).

## Verified invariants

### Entry assertions, integer bounds, height-decrement safety, and custom-shape gating

- **No `u8` height underflow at any UXMSS depth `1..255`**: In `fxmss_node`, an internal call reaches `node_height - 1` only after failing the leaf test (`node_depth != tree_depth`) while satisfying the depth assertion at `impl/shrincs.py` L1232 (`node_depth <= tree_depth <= 255`), which guarantees `node_height >= 1` and `child_height >= 0` across all UXMSS depths `1..255` (keygen and every counter) and BXMSS depths; a checked-`u8`/`u64` sweep confirms zero height underflows and zero index overflows, with 256 nested frames being a small-stack port property (`FND-001739`) rather than an underflow [GRV-006690].
- **Minimum recursing height is `1` under L1232 and L1242**: Direct static verification confirms that height `0` (depth `255`) is reachable only when `tree_depth == 255`, where the L1242 leaf branch returns before any subtraction, so a `u8` port cannot wrap `0 - 1` to `255` on any accepted input (holds when callers preserve the L1232 precondition) [GRV-008840].
- **Full 64-bit node-index support (`FXMSS_INDEX_BITS = 64`) with no `2^32` cap**: R1 `SHRINCS.md` and `fxmss_node` impose no `2^32` node-index limit; `fxmss_node` asserts `node_index < 2**node_depth` (L1233) and `tree_depth <= 64` for balanced trees (L1235), accepting indices up to `2^64 - 1` in 8-byte big-endian `Address.index` (narrowing to 32-bit indices breaks ports starting at BXMSS depth 33) [GRV-008849].
- **Balanced depth `> 64` rejection and non-wrapping index arithmetic**: Public `shrincs_keygen` and `shrincs_sign` reject balanced depth `> 64` via runtime conditionals before `fxmss_node`; even on a direct root call with the L1235 assertion removed (`D` in `65..255`), Python's exact integers evaluate `2^64` leaves and `2^64 - 1` parents and then fail closed in `to_bytes` at index `2^64`, whereas only a non-conformant wrapping 64-bit left shift aliases `2^64` onto leaf `0` and walks all `2^D` leaves [GRV-008562].
- **Shape-gated UXMSS `{0, 1}` index assertions never affect BXMSS or stateless XMSS**: Both `node_index in {0, 1}` checks (`fxmss_node` L1237 and `fxmss_sign` L1295) are gated by `tree_shape == FXMSS_SHAPE_BALANCED`, so BXMSS skips them; stateless `xmss_node` takes no shape parameter and bounds only `index < 2^(9 - height)`; valid UXMSS keygen and signing touch only indices `0` and `1`, and shape-agnostic `fxmss_pubkey_from_sig` checks only `index < 2^depth` [GRV-009840].
- **Complete exclusion of off-spine unbalanced subtrees**: Exhaustive coordinate admission across depths `0..255` confirms that `fxmss_node` L1231–L1237 blocks every off-spine unbalanced subtree: L1237 rejects all `node_index >= 2` for UXMSS, L1233 restricts root height `255` to `node_index == 0`, and L1242 terminates every `node_index == 1` call as a leaf without recursing (even at `tree_depth == 0`, only `(255, 0)` is admitted) [GRV-010144].
- **No `node_index >= 2^64` can pass entry assertions to reach `Address.pack`**: Combining normative `node_index: UInt64` with L1231–L1237 rejects custom shapes (`shape not in {0, 1}`), bounds BXMSS by `node_depth <= tree_depth <= 64` and `node_index < 2^node_depth <= 2^64`, and restricts UXMSS to `{0, 1}`, guaranteeing `0 <= node_index < 2^64` before `wots_c_pubkey_gen`, recursion, or `to_bytes(self.index, 8)` [GRV-011088].
- **Custom FXMSS shapes are a signer-side extension specification only**: R1 `SHRINCS.md` (L2277–L2306) states structural criteria for future custom shapes without assigning a third shape byte or generic tree descriptor; `shrincs_keygen` and `shrincs_sign` dispatch only UXMSS (`0`) and BXMSS (`1`), while `fxmss_pubkey_from_sig` reconstructs roots without a shape code [GRV-009708].
- **Parity leaf test `(node_index & 1) == 1` is a no-op in R1 and fails closed in custom-shape ports**: Because R1 L1237 restricts UXMSS calls to `node_index in {0, 1}` (and BXMSS bypasses the unbalanced branch), replacing `node_index == 1` with `(node_index & 1) == 1` changes nothing at any R1 depth `1..255`; only in a hypothetical custom-shape port does it truncate every right child into a leaf, collapsing arbitrary trees into `UXMSS(depth)` so non-UXMSS leaves fail verification without causing key reuse or forgery [GRV-011346].

### Recursion depth, iterative equivalence, path-buffer scheduling, and node-cache boundaries

- **Bounded recursion (`<= 256` frames) and exact loop equivalence**: `fxmss_node` nests at most `tree_depth + 1` frames (`256` for UXMSS depth `255`, `65` for BXMSS depth `64`), well below CPython's default limit of `1,000`; a structural model confirms bit-identical roots between recursive and iterative evaluation across all UXMSS depths `1..255`, BXMSS depths `1..12`, and `884` leaf paths (already recorded in `GRV-003002`, `GRV-003437`) [GRV-009616].
- **Constant-stack bottom-up UXMSS evaluation**: Because UXMSS is a left spine carrying right-hand leaves, an iterative bottom-up accumulator produces the exact same hash inputs and bit-identical root as recursive `fxmss_node` in `O(1)` stack space, eliminating the 256-frame stack risk for small-stack ports (already recorded in `GRV-003437`, `GRV-001431`, `GRV-003002`) [GRV-011245].
- **Exact leaf-order criterion for single-stack iterative evaluation**: A single stack combining adjacent equal-height siblings (with even index placed left regardless of arrival order) reproduces recursive `fxmss_node` if and only if every subtree's leaves arrive in a contiguous block (`2` child orders per internal node, verified exhaustively through 7-leaf full ordered trees); UXMSS counter order satisfies this condition when physical left/right operand order is preserved [GRV-006884].
- **In-place authentication-path buffer scheduling**: Computing siblings in an iterative order (largest sibling first for BXMSS) fits a depth-`d` path inside its `d` 16-byte output slots for every BXMSS tree and every UXMSS spine except depth `1` inside a deeper spine (which needs one extra 16-byte scratch node), verified across `1,906` synthetic paths; embedded stack verdicts still require target-specific compiled call-chain budgets [GRV-010962].
- **Spine storage depends on array indexing layout, not node count**: A depth-254 spine with 255 leaves contains `509` nodes, whereas zero-based per-row arrays with 32-bit coordinates require up to `8,589,935,035` slots versus `2` slots per non-root row with a local offset; R1 allocates no full tree cache, slices stored roots during extraction, and computes siblings on demand [GRV-008556].
- **1-based heap indexing matches R1 BXMSS sibling parity exactly**: In a flat BXMSS array indexed by `k = 2^depth + index` (requiring 65-bit indices at depth 64), `k ^ 1`, `k >> 1`, and `k`'s parity match R1's `(index >> level) ^ 1`, parent index, and left/right operand rule at every node across depths `1..8`; R1 keeps no cache, and a 0-based `k ^ 1`, swapped-parity, or wrong-level-base cache gets every sibling wrong (`0/510` signatures verify) [GRV-009562].
- **Cross-tree `(height, index)` overlap with layer-4 XMSS is narrow and absent from R1**: Because FXMSS heights descend from `255`, an `(height, index)`-only cache overlaps the layer-4 stateless XMSS tree (`heights 0..9`) only for UXMSS depths `246..255` (`9` internal / `19` total coordinates at depth `255`; zero for BXMSS since heights stay `>= 191`); R1 and inspected ports keep no node cache, hash addresses separate both trees via byte `9`, and a cache mix-up yields rejected paths rather than one-time key reuse [GRV-008875].
- **Height-only `fxmss_node` cache collisions produce invalid public paths, never secret disclosure**: Because every non-root UXMSS height holds two nodes (`index 0` spine and `index 1` leaf), a hypothetical height-only cache collapses right children onto left children (wrong root and failing paths for depth `>= 3` in a model, whereas `(height, index)` is exact); R1 keeps no cache, and `fxmss_node` returns only public digests [GRV-008925].
- **`(height, index)` identifies a node only within one immutable tree**: Across distinct trees, identical `(height, index)` coordinates can name a leaf in one tree and an internal node in another (e.g., `(253, 1)` in BXMSS-2 vs BXMSS-3, with `(254, 1)` depending on different descendants); R1 passes `(sk_seed, pk_seed, tree_shape, tree_depth)` explicitly into every recursive call without a shared cache [GRV-008366].
- **Cross-shape `(height, index)` cache poisoning fails closed with zero key reuse**: Across four structures derived from one seed (`38` shared coordinates, all holding distinct digests because `WotsCPrf` binds `(shape, depth)`), warming an `(height, index)`-only cache under one structure and signing under another caused `63/63` poisoned signatures to fail verification (`0` cross-shape acceptances vs `63/63` valid under a fully keyed control) while `fxmss_sign` derived every WOTS+C signature directly from `PRF` without reading the node cache [GRV-011337].

### Address encoding, domain separation, height/index conventions, and shape-agnostic verification

- **Swapping 32-bit halves of `Address.index` is a bijective involution, not a within-encoder collision**: R1 serializes `Address.index` as 8 big-endian bytes; a hypothetical `lo32 || hi32` swap fixes all `2^32` indices with `hi32 == lo32` (including `2^32 + 1`) and exchanges `1` and `2^32` without losing injectivity (`swapped(2^32) == canonical(1)` is a cross-convention alias only), and no swapped encoder exists at R1 [GRV-007040].
- **Structure-bearing `FxmssTree` breaks current R1 compatibility, not necessarily shape agnosticism**: Putting `(tree_shape, tree_depth)` into `FxmssTree` causes the unmodified zero-payload R1 verifier to reject signatures, but a coordinated replacement verifier could recover the leaf once and test candidate `(shape, depth)` pairs (`319` prescribed or `65,536` general plus legacy `(0, 0)`) against `sf_root` without changing public formats, at substantially higher `H` hashing cost; no R1 defect [GRV-007696].
- **No uniform height shift aliases right-subtree root `(254, 1)` with left-spine child `(253, 1)`**: In a 9-node custom tree containing both `(254, 1)` and `(253, 1)`, all `5` tested uniform height conventions map the `9` nodes to `9` distinct 22-byte ADRS values (`0` collisions); aliasing both onto `FxmssTree(254, 1)` requires mixing two different height rules in one climb, which single-formula `fxmss_node` (L1258) and `fxmss_pubkey_from_sig` (L1361) cannot express, and `WotsCPk` vs `FxmssTree` remain type-separated [GRV-008152].
- **Bounded multi-structure SM-TCR cost when verifier-side ADRS omit `(shape, depth)`**: Omitting `(shape, depth)` from `WotsCHash`, `WotsCPk`, `FxmssTree`, and `WotsCGrind` enables shape-agnostic verification, while `WotsCPrf` binds `(shape, depth)` to keep leaf secrets disjoint and `H_msg_sf` binds `sf_root` before grinding; reusing one seed across `K` structures loses at most `log2(K)` SM-TCR bits (`1` bit for `K = 2`, `8.32` bits across all `319` prescribed shapes) [GRV-008809].
- **Shared `FxmssTree` tweaks across `U(d)` and `B(d')` disclose no secrets**: Although `U(d)` and `B(d')` share `FxmssTree` tweaks at common `(height, index)` coordinates under one seed, `H` hashes only public child nodes while `WotsCPrf` separates every chain secret by `(shape, depth)`, so producing equal nodes or roots across `U(d)` and `B(d')` requires a 128-bit hash collision [GRV-009160].
- **Degenerate seeds (`0^16` or `sk_seed == pk_seed`) preserve tweakable-hash domain separation**: Every padded tweakable hash writes the 1-byte address type at fixed offset `73` (`pk_seed(16) || 0^48 || ADRS[0:9] || type`) and equal-length functions (`F`/`PRF` `102` B, `H` `118` B, `H_grind` `116` B, `T_k` `246` B, `T_sf` `598` B, `T_sl` `646` B) use disjoint type sets, so no seed value collapses cross-function separation (`sk_seed == pk_seed` breaks key secrecy directly via public `PRF`, not hash separation) [GRV-010784].
- **`WotsCPrf` height-vs-depth mutant is internally injective and aliases R1 only across complementary depths**: R1 passes `node_height = 255 - leaf_depth` into `WotsCPrf`; a hypothetical `WotsCPrf`-only mutant passing `leaf_depth` instead has `0` within-mutant collisions across all `32,895` UXMSS leaf instances (encoding depth `255` as `0xff` with no depth-`0` leaf), diverges from R1 at every leaf, and creates `8,255` cross-rule complementary aliases (`mutant(d) == R1(255 - d)`, `127` pairs in UXMSS-255) that share `PRF` chain starts but not complete WOTS+C public keys because `WotsCHash` and `WotsCPk` retain true height [GRV-011252].
- **Cross-type and length separation blocks leaf/internal aliasing at UXMSS `(254, 0)`**: For `UXMSS(depth >= 2)`, `fxmss_node` (L1242), `fxmss_sign` (L1297), and `shrincs_sf_leaf_select` (L1774–L1778) forbid leaves at `(254, 0)`; even if a non-conformant custom signer creates a WOTS+C leaf at `(254, 0)`, `T_sf` hashes `598` bytes (`10` blocks) with `WotsCPk` type `0x11` (`17`) at offset `73` versus `H`'s `118` bytes (`2` blocks) with `FxmssTree` type `0x12` (`18`), forcing a `2^128` cross-type collision (`sm-tcr-excl` bound `(2q + 1)/2^128`) to match the internal node or pass `shrincs_verify` [GRV-011254].

### Signature layout, height schedules, sibling suffix geometry, and key-extraction boundaries

- **All 255 stateful depths have strictly distinct signature byte lengths**: Evaluating `17 + ceil(min(d, 64)/8) + 514 + 16*d` across `d = 1..255` yields `255` distinct lengths; in UXMSS-255, depth `127` (`height 0x80`, `2,571` B) and depth `128` (`height 0x7f`, `2,587` B) differ by `16` path bytes, so one signature cannot satisfy both length checks [GRV-007715].
- **Depth-1 UXMSS vs BXMSS signature header and leaf-order symmetry**: Both depth-1 shapes emit `548`-byte stateful signatures with one `16`-byte sibling but visit the two leaves in opposite counter orders, so byte `17` differs at equal counters; fixing leaf position, seed, context, and message yields identical `18`-byte headers while `WotsCPrf` keeps WOTS+C bodies and siblings tree-specific [GRV-007975].
- **Reachable `WotsCGrind` height bytes and minimal nonadaptive schedule probes**: Selectable leaf heights reaching byte `0` of `WotsCGrind` span `0x00..0xfe` for UXMSS (`1,016` single-bit pairs at index `1`, with `0x00` occurring only at UXMSS-255 counters `254..255`) and `0xbf..0xfe` for BXMSS (`186` single-bit pairs, with `0xbf` isolated at BXMSS-64); a `9`-height fixture spans every single-bit direction, and `128` even-counter probes minimally separate all `318` observable height schedules [GRV-010181].
- **Exact UXMSS-255 shared authentication-path suffix rule**: Counters `254` and `255` exchange their first height-`0` sibling and share the remaining `254` siblings (`4,064` bytes); across any subset of `r >= 2` counters, the exact number of shared sibling coordinates equals the subset's minimum counter `m` (summing to `C(256, r + 1)` over all `r`-subsets, verified across all `32,640` pairs), which is required shared tree ancestry rather than a defect [GRV-010261].
- **`shrincs_pubkey_from_seckey` performs constant-work byte slicing independent of BXMSS depth**: `shrincs_pubkey_from_seckey` copies `48` stored public-key bytes without inspecting `sf_structure` or invoking `fxmss_node`, so BXMSS-64 cannot make extraction hang (and R1 defines no descriptor rescan); the `2^64`-leaf cost belongs to the separate `shrincs_keygen` import check warned about at `SHRINCS.md` L3039–L3044 and already covered as a local work-budget constraint (`GRV-000135`, `GRV-003052`, `GRV-003401`) [GRV-007741].

### Security assumptions, multi-target bounds, same-height collisions, and fault/checkpoint resistance

- **Per-node `(height, index)` addressing eliminates intra-tree multi-target speed-up**: Because every FXMSS parent `H` and leaf `T_sf` call binds its unique `(height, index)` address, one hash query matches at most one position (`q / 2^128` per query) across both `2^64`-leaf BXMSS and `256`-leaf UXMSS trees, whereas removing per-node tweaks would drop BXMSS work to `~2^63.4` [GRV-009158].
- **Stated R1 security assumptions rely on hash uniqueness and target collision resistance, not full collision resistance**: While R1 `SHRINCS.md` provides no ROM/QROM proof, it explicitly requires unique per-invocation verification hashes (L658–L661) and disclaims reliance on preventing `2^64` 16-byte collisions for category-1 unforgeability (L3437–L3440); binding leaf coordinates in addresses and digests with single-use leaves introduces no stated depth-dependent assumption weakening for deep UXMSS keys [GRV-009313].
- **Shape-colliding `sf_root` search is blocked by `sk_seed` and yields no signing capability**: Evaluating candidate shapes in `fxmss_node` requires `sk_seed`, and even a hypothetical second structure with an equal `sf_root` grants no third-party signing power because its leaves require seed-derived `WotsCPrf(..., shape, depth)` secrets; keeping shape out of `FxmssTree` preserves verifier forward compatibility without weakening unforgeability [GRV-009349].
- **Multi-UTXO single-key usage preserves `H` bounds; cross-key `pk_seed` reuse pools targets**: Locking multiple UTXOs to one SHRINCS public key preserves `H` security within the per-key budget, whereas reusing one `pk_seed` across `U` distinct keys pools up to `U` targets per `(pk_seed, ADRS)` across `FxmssTree`, `XmssTree`, and `ForsTree`, losing `log2(U)` classical and `log2(U)/2` quantum bits (already covered by `FND-000018`, `GRV-003757`, and `GRV-002665`) [GRV-009911].
- **Same-height internal-node collisions inside BXMSS do not enable signature path-swapping**: Even if two same-height nodes `(h, i)` and `(h, j)` in a BXMSS tree collide (probability `~2^-90.6` across `2^37.4` pairs in a depth-20 tree), `shrincs_verify` derives `H_msg_sf`, all WOTS+C tweaks, and every parent `FxmssTree` address from the single wire leaf index, so mixing two signatures still requires a same-address second preimage (confirmed over `350,260` colliding pairs in a 2-byte-node model matching the 16-bit chance rate) [GRV-011375].
- **Single keygen spine faults preserve the stateless path and follow a closed-form failure window**: Because `shrincs_keygen` stores one `sf_root` in both `sk` and `pk`, a single fault on the depth-254 UXMSS spine never disables stateless signing; the recomputing R1 signer fails all `255` stateful counters on any fault, whereas a caching signer fails counters `j..254` for an `H` fault at spine depth `j` (and only the faulted leaf's counter for a leaf fault) with zero secret leakage—meaning a counter-`0` smoke test cannot detect faults at `j >= 1` under a caching signer [GRV-007947].
- **Faulted `(height, index)` arguments to `fxmss_node` never leak WOTS+C secret chain values**: Across `960` single-call faulted signing runs (`480` with assertions enabled, `480` with assertions stripped), faulting `(node_index, node_height)` in `fxmss_node` produced only assertion aborts or wrong public digests (`H` outputs or `T_sf` over completed chain ends), with `0` authentication-path blocks containing raw secret chain values [GRV-009242].
- **No keygen subtree checkpoint exists in R1 and shape assertions are not hash-integrity checks**: Line-by-line audit confirms R1 `impl/shrincs.py` has no disk I/O, cache, or intermediate subtree checkpoint during `shrincs_keygen`, and `fxmss_node`/`shrincs_keygen` assertions check tree geometry rather than opaque 16-byte hash integrity by design; an actor with write access to keygen memory already controls `sk_seed` (settled in `GRV-000057`, `GRV-000094`) [GRV-008949].

## Unverified boundaries

- **Non-reference C, Rust, and hardware-wallet ports (`R2`–`R4`)**: All 40 member records pin baseline R1 (`SHRINCS/shrincs-bip@4a01ad55`); verifying 64-bit `node_index` preservation at BXMSS depths `>= 33` (`GRV-008849`, `GRV-008562`), iterative stack budgets on constrained devices (`GRV-006690`, `GRV-009616`, `GRV-010962`, `GRV-011245`), explicit runtime validation of `tree_shape`/`tree_depth` without `assert`-stripping exposure, and `u8` height/index boundary parity across `PIN-R4-bip-impl`, `PIN-R4-libshrincs`, `PIN-R4-net-node`, and `PIN-R4-net-wallet` remains open.
- **Caching, checkpointing, and keygen self-verification in production signers**: R1 implements neither node caching nor keygen checkpoints (`GRV-008875`, `GRV-008925`, `GRV-008949`, `GRV-009562`, `GRV-011337`); wallets that add node caches must key entries by full tree identity `(pk_seed, tree_shape, tree_depth, 22-byte ADRS)` (or maintain isolated per-tree tables), protect persisted checkpoints with integrity checks, and verify keygen roots rather than relying solely on a counter-`0` signature test (`GRV-007947`).
- **Future custom FXMSS shape extensions**: Several invariants hold specifically because R1 admits only UXMSS (`0`) and BXMSS (`1`) (`GRV-009708`, `GRV-010144`, `GRV-011088`, `GRV-011346`); any future extension introducing custom shapes (`shape in 2..255`) must specify a concrete leaf predicate (avoiding parity-based right-child truncation), enforce `0 <= node_index < 2^64` for every reachable node, and establish verifier/signer height-convention consistency (`GRV-008152`, `GRV-011254`).
- **Formal ROM/QROM security reductions for adaptive deep-UXMSS and shared-`pk_seed` deployments**: `GRV-009313` notes that R1 `SHRINCS.md` states hash-uniqueness and target-collision-resistance requirements without a formal proof deciding adaptive eTCR vs multi-target second-preimage assumptions, and `GRV-008809`/`GRV-009911` leave formal multi-key reductions for shared-`pk_seed` or shared-seed multi-structure deployments outside this shard.
