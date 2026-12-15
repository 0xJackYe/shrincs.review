---
id: "DIG-core-protocol-0009"
type: "web-digest"
title: "Core protocol digest: reference FXMSS stateful signing (fxmss_sign) invariants"
summary: "Synthesizes 40 accepted null-result records on reference FXMSS stateful signing (fxmss_sign and shrincs_sign): entry assertions, sibling path construction, wire leaf-index widths, WOTS+C grinding and H_grind separation, randomizer isolation, caching, and retry bounds."
authors: [39974921]
agent:
  tool: "opencode"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R4"
license: "MIT"
stratum: "core-protocol"
task: "TASK-910105"
lease: "LSE-048300"
targets:
  - "COD-bip-impl-fxmss-sign"
  - "SPC-fxmss"
  - "COD-bip-impl-r1-fxmss-node"
  - "SPC-fxmss-shapes"
  - "COD-bip-impl-fxmss-pubkey-from-sig"
  - "CON-fxmss"
  - "SPC-signing-fallibility"
  - "CON-bxmss"
  - "SPC-leaf-select"
  - "COD-bip-impl-h-grind"
  - "COD-bip-impl-wots-c"
themes:
  - "fxmss-signing"
  - "entry-assertions"
  - "auth-path-siblings"
  - "wots-c-grinding"
  - "leaf-index-encoding"
  - "stateful-framing"
inputs_merkle_root: "644e0471925caf1889e04a1e312a81aebc859f8d1afb4f8cc146d7a63ec89139"
records:
  - id: "GRV-009815"
    sha256: "3a8a9c988c1ce11986e238a9dcae217277dc7cf4f54bdcf6a05f6cea784c211f"
    state: "accepted"
  - id: "GRV-009921"
    sha256: "42f5e45fb9cda4e3d5403e7fde0c667e1bbb797f2cf3fee72f21767ee1d1593a"
    state: "accepted"
  - id: "GRV-010121"
    sha256: "38b174fc8e4b4a4af2a4fcecfb4f0077fa8f5fb08518e0f0a353714b64e150ce"
    state: "accepted"
  - id: "GRV-010156"
    sha256: "412c96e01aef47239f4f516dd2f2497003a5c7a30f660cf49ecf047f90c8e073"
    state: "accepted"
  - id: "GRV-010186"
    sha256: "001464c42773a09be6821b8ec735009f0092e91e5d0fb063c908ee1b2409c497"
    state: "accepted"
  - id: "GRV-010230"
    sha256: "e808a0124118b4804aae5a804c41d572dd96b7fba588f684c3040ed19c5945dc"
    state: "accepted"
  - id: "GRV-010315"
    sha256: "46b7bf5779e9596cc15ae7f68bfe16d3acf33bf7d0d63841ba995423e992fa26"
    state: "accepted"
  - id: "GRV-010547"
    sha256: "348396d720852efc2460f76afd18700161f24ddfb2520debde4aa132b4d70cf1"
    state: "accepted"
  - id: "GRV-010654"
    sha256: "063fbe3aead8e756dc9cd4714e58ac1bfa7b64848a03c079588d109fa3dd7589"
    state: "accepted"
  - id: "GRV-010881"
    sha256: "288e602b6986ee98701f49c577a43b18c632e1af20252847f30c85efcd04ebe6"
    state: "accepted"
  - id: "GRV-010897"
    sha256: "f83c9a67cdafd476170cb5e85995b1669b7827409b3c31ceb495c1a44b554925"
    state: "accepted"
  - id: "GRV-011051"
    sha256: "7a1f21093e7b20152a3e79934a03d0f713b87d929b5d6eb9a80c15abd1c03d0c"
    state: "accepted"
  - id: "GRV-011122"
    sha256: "736d6134d5c29c7f1cfbc9d1c3b3b6a32765a636cf28d80bf00475b55819d1e5"
    state: "accepted"
  - id: "GRV-011150"
    sha256: "1b0d2c5974dd5d0843c2b5ab8adec98c353f0293494e4605b88eac839c2add16"
    state: "accepted"
  - id: "GRV-011319"
    sha256: "28792ce8fd53af5e3a706e73b45f207cd8fa7b4ff5b29f17d7c6763563aa7ede"
    state: "accepted"
  - id: "GRV-011350"
    sha256: "bd8dff3cd6023f59e7cf884c3e78c6c5dd83604ddd5df68cdcdd4e81357b7de3"
    state: "accepted"
  - id: "GRV-011415"
    sha256: "8bfb61bf64e4adfd65bfe842b8a9c02a28dd9e04ee35b11e30c43ee1ea06a1f6"
    state: "accepted"
  - id: "GRV-011465"
    sha256: "d2d35563d062da5e8734a95aa99ed3b42b67537f1db0159c39a679ae2ae7127e"
    state: "accepted"
  - id: "GRV-011525"
    sha256: "03885cfb4a5ce6d64f10690110cda55e0de6b400930d5447917f0fa74ce21fb7"
    state: "accepted"
  - id: "GRV-011542"
    sha256: "e993069258e2e56095680f5737a09ec299767b845368bbc1905861fe461a6737"
    state: "accepted"
  - id: "GRV-011610"
    sha256: "4e52f9ad7ee10816d20744df8b88eedf274bbbedd123cc160906d100754272a6"
    state: "accepted"
  - id: "GRV-011662"
    sha256: "24b620e03cebc4af56d31c6d2a49b670b2ecd7fdfd05fe0b809318975cb3dcdb"
    state: "accepted"
  - id: "GRV-011671"
    sha256: "65acbe70bbc914649a991d83dd53b1602a6be74c517fc55219b54e7fa261f310"
    state: "accepted"
  - id: "GRV-011696"
    sha256: "1185698b21c456af0bf138edea72256492c371be8b1b42ed2ae9e68f62f32480"
    state: "accepted"
  - id: "GRV-011766"
    sha256: "244780b8942d2f55a6ea6f833230b13fb84474d05cfd24908355262ff4ac60a2"
    state: "accepted"
  - id: "GRV-011814"
    sha256: "273188bcd37cbeef8b92a010bfcfc78382fb616fc000831d9565c03bb21b9aad"
    state: "accepted"
  - id: "GRV-011925"
    sha256: "52b541487b5a82c8c537b5149ea25d05a87ff726005dd9398c2d0c0b43c81fa3"
    state: "accepted"
  - id: "GRV-011935"
    sha256: "ccbf88bf7fb52d17ba253cd0289d4f4547df81e795d57751a0de02de2417f4b3"
    state: "accepted"
  - id: "GRV-011970"
    sha256: "c7da9bfd2fcdc371dc45b1d8b0a54a8edbd1ca566e03eab5965f49694d79c72b"
    state: "accepted"
  - id: "GRV-011977"
    sha256: "73387ae9f2e1141e3256c73b97591f9ef646cc9d6664c57813830652690abb4e"
    state: "accepted"
  - id: "GRV-012007"
    sha256: "fb3058bdaf504e291eba676c327bac17a9ba978a520f5ed7c94e3428a49092b4"
    state: "accepted"
  - id: "GRV-012023"
    sha256: "e6171b88202478bca95da7037a7f730fe2d6693c308bf456bd799c783ded9047"
    state: "accepted"
  - id: "GRV-012057"
    sha256: "4fcc08fdfdc5fb5273ecef2c692fd3c856b57c3c390331c7bd8cc0d2419093c3"
    state: "accepted"
  - id: "GRV-012119"
    sha256: "336e9124bdc5f8d1cf29808c202fcecdb4e2b9333e833d8587d57b506416d8f2"
    state: "accepted"
  - id: "GRV-012121"
    sha256: "6cce5b1af27bc7881bce6389c7e27777dd332a320e397fa80d7d391c1bd400b8"
    state: "accepted"
  - id: "GRV-012147"
    sha256: "ace1b6a871ec098e91cb8b2ecf14a944ab4f118e8cc79ddb4a528dd5e144c355"
    state: "accepted"
  - id: "GRV-012162"
    sha256: "a44a543698159c911b8614cba6195ad4ffb6b9c9232e9808863cc719dc9ac51d"
    state: "accepted"
  - id: "GRV-012215"
    sha256: "ccaf3f2a1213b753f6a1d94b25fa9decc64dcf7f86eb68fb625c3d82c2f37e39"
    state: "accepted"
  - id: "GRV-012231"
    sha256: "206e44cc7830994bb2fd8a3b44f5ad1c388f75463b887fcf611f593eb3fab63b"
    state: "accepted"
  - id: "GRV-012389"
    sha256: "b9945778685ff1a8493d5739873fcb092e75c12d4063e4e50bc7559aa4b1eb96"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-fxmss-sign"
  - type: "about"
    target: "SPC-fxmss"
  - type: "about"
    target: "COD-bip-impl-r1-fxmss-node"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "COD-bip-impl-fxmss-pubkey-from-sig"
  - type: "about"
    target: "CON-fxmss"
  - type: "about"
    target: "SPC-signing-fallibility"
  - type: "about"
    target: "CON-bxmss"
  - type: "about"
    target: "SPC-leaf-select"
  - type: "about"
    target: "COD-bip-impl-h-grind"
  - type: "about"
    target: "COD-bip-impl-wots-c"
---

## Scope

This digest synthesizes 40 merged `core-protocol` null-result records centered on the reference stateful FXMSS signing procedure (`fxmss_sign` in `impl/shrincs.py`, [COD-bip-impl-fxmss-sign]) and its caller `shrincs_sign`, together with node derivation in [COD-bip-impl-r1-fxmss-node], stateful verification in [COD-bip-impl-fxmss-pubkey-from-sig], WOTS+C grinding in [COD-bip-impl-h-grind] and [COD-bip-impl-wots-c], and specification rules in [SPC-fxmss], [SPC-fxmss-shapes], [CON-fxmss], [CON-bxmss], [SPC-leaf-select], and [SPC-signing-fallibility].

Baseline note: every member record evaluated baseline R1 (`SHRINCS/shrincs-bip` at `4a01ad55`, `SHRINCS.md` blob `1fb1f2a8` and `impl/shrincs.py` blob `414ed01c`). Under the active R4 baseline (`PIN-R4-bip-impl` at `aba7b302` and `PIN-R4-bip` at `SHRINCS/bips` `7bfbd444`), `impl/shrincs.py` remains byte-identical (`414ed01cf03ab909cc4c3e1e248b890a33d9b04b`), so all code line citations remain valid, whereas `bip-XXXX.md` is a distinct file whose prose line numbers do not carry over automatically. All 40 record fingerprints were recomputed from the merged repository files and reproduce `inputs_merkle_root` exactly.

## Confirmed discrepancies

- None within the 40 member records of this shard; all 40 entries are accepted null-result graveyard records confirming R1 conformance on the stateful signing path.
- Nothing else in this shard reports a specification discrepancy. Separate external findings noted as background context by member records—without being inputs to this digest—are tracked outside this shard: `FND-000851` (32-bit vs 64-bit index cap prose/docstring mismatch noted by [GRV-010897], [GRV-011150], [GRV-011415], [GRV-011465], and [GRV-011525]), `FND-001349` (2- to 7-byte wire index vector coverage noted by [GRV-011415]), `FND-003329` (custom-shape leaf selection and unallocated shape bytes noted by [GRV-011610]), `FND-017177` (66-leaf custom-shape index-width boundary noted by [GRV-011925]), `FND-000018` (absent `pk_seed` uniqueness rule across multi-key derivation noted by [GRV-011935]), and `FND-004272` (`shrincs-bench` `base_2b` zero-padding omission noted by [GRV-011977]).

## Verified invariants

Unless noted otherwise, each invariant holds for the unmodified R1 reference implementation (`impl/shrincs.py` blob `414ed01c`, unchanged at R4) with Python assertions enabled and callers entering through `shrincs_sign` and `shrincs_verify`.

### Entry assertions, shape/height/index bounds, and coordinate validation

- **Unconditional index cap and `to_bytes` backstop**: `fxmss_sign`'s entry index assertion is unconditional (not conditional on depth); UXMSS admits only `leaf_index` in `{0, 1}`, BXMSS caps `tree_depth <= 64` (so `leaf_index < 2^64`), `shrincs_sign` is the sole internal caller obtaining coordinates from `shrincs_sf_leaf_select`, and even with assertions disabled (`python -O`), `Address.pack` -> `to_bytes` raises `OverflowError` for `>= 2^64` and rejects negative indices [GRV-009815] [GRV-010881].
- **Strict height upper bound and legal selector suite**: `leaf_height < FXMSS_HEIGHT` (255) excludes the root, and the balanced shape check forces balanced leaves to the bottom depth before WOTS+C signing; across all 319 prescribed structures and 255 leaf heights under the typed rules, minimum covering selector suites number exactly `2^2271 * 65!` [GRV-009921].
- **Depth-0 (`leaf_height == 255`) rejection and wire-index separation**: Calling `fxmss_sign` directly at `leaf_height == 255` raises `AssertionError` at L1290 (not a returned `Err`), while `shrincs_sign` rejects depth 0 earlier at L1847; neither `fxmss_sign` nor `fxmss_pubkey_from_sig` applies `ceildiv` wire-index encoding (both take `UInt64`), and even under `-O` the resulting bare 514-byte output is rejected by verifiers because indicator byte `255` selects the stateless path [GRV-010186] [GRV-011122].
- **Exact `2^leaf_depth` index predicate vs byte-width bounds**: `fxmss_sign` enforces `leaf_index < 2^leaf_depth` rather than the looser `k`-byte bound `2^(8k)` (requiring depth `>= 9` for index `256` and admitting `2^64 - 1` at BXMSS depth 64); across the 56 partial-byte depths, testing the arithmetic predicate requires 16 reusable integers for full-width pass/fail coverage, 64 to isolate every spare bit, or 112 for exact boundary neighbors [GRV-010897] [GRV-011150].
- **BXMSS depth-63 vs depth-64 boundary**: At BXMSS depth 63 (`leaf_height = 192`), `fxmss_sign` L1291 and `fxmss_node` L1233 reject `leaf_index >= 2^63` via assertion (under `-O`, `shrincs_verify` L1950 still rejects out-of-range indices), whereas at depth 64 (`leaf_height = 191`) all `UInt64` values up to `2^64 - 1` are valid leaves and `shrincs_sf_leaf_select` emits only in-range counters [GRV-011525].
- **Pre-hash ordering of entry assertions**: `fxmss_sign` validates shape, `1 <= leaf_depth <= tree_depth` (`FXMSS_HEIGHT - tree_depth <= leaf_height < FXMSS_HEIGHT`, L1290), index range, and leaf placement across L1289–L1297 strictly before calling `wots_c_sign` (L1301) or the sibling loop (L1309–L1314), and `fxmss_node` re-asserts `node_depth <= tree_depth` at L1232, so invalid coordinates incur zero hashing when assertions are active [GRV-011542] [GRV-012121].
- **Bounded cost and key isolation if membership checks are deferred**: Because R1 asserts all six shape and membership bounds before `wots_c_sign` and propagates `Err(WotsCGrindExhausted())` immediately, no invalid coordinate grinds in R1; in a non-conforming custom signer that defers membership checks, an invalid coordinate wastes ~65.68 `H_grind` calls in expectation (exhausting 65,536 trials with probability `2^-1450.7`) plus 32 `PRF` and 240 `F` calls without exposing committed leaf keys due to `WotsCPrf` separation [GRV-011610].
- **Resistance to swapped `(leaf_index, leaf_height)` arguments**: Although `leaf_index` in `0..254` passes `u8` `to_bytes` checks when swapped with `leaf_height`, `fxmss_sign` entry assertions (L1289–L1297) and `fxmss_pubkey_from_sig` length assertions reject every non-identical swap (`index != height`, all but 60 no-op cases out of 47,684 leaves), and under `-O` final root verification (`shrincs_verify` L1970) rejects all emitted swapped signatures [GRV-011662].
- **Exact parity of leaf predicates and internal-node domain separation**: `fxmss_sign` L1297 enforces the exact same leaf predicate as `fxmss_node` L1242 (rejecting internal spine nodes such as `(254, 0)` for depth `>= 2`); even if a port omits this check and signs at an internal node, verification hashes `T_sf`/`WotsCPk` (type `17`, 598 bytes) against a root committing `H`/`FxmssTree` (type `18`, 118 bytes), blocking acceptance below `2^128` (`sm-tcr-excl`) without exposing committed leaf keys [GRV-011766].

### Authentication-path construction, sibling indexing, and child ordering

- **UXMSS right-leaf sibling orientation**: On every UXMSS right-leaf path, the first sibling sits on the left and every subsequent sibling sits on the right; R1 signing and recovery agree across all 32,895 valid UXMSS `(depth, counter)` pairs, whereas holding the initial parity fixed fails 32,385 paths [GRV-010121].
- **High-level shift semantics (`level >= 64`) on deep UXMSS trees**: Both `SHRINCS.md` (L2439) and `impl/shrincs.py` (L1310) compute `sibling_index = (leaf_index >> level) ^ 1`; under R1's shift rule (`UInt64 >> level == 0` for `level >= 64`, `SHRINCS.md` L561–568), levels `64..254` yield `sibling_index = 1` (the UXMSS right leaf at `leaf_height + level`), matching `fxmss_node` [GRV-010547].
- **Equal-height siblings and strict bottom-up path ordering**: Every parent `H` combines two children at the same height `leaf_height + level`, and both `fxmss_sign` (L1307–L1316) and `fxmss_pubkey_from_sig` (L1359–L1367) index `auth_path` strictly bottom-up for `level = 0..leaf_depth - 1`; reversing the path top-to-bottom is a no-op only at `leaf_depth == 1` and fails root verification on every honest signature at depth `>= 2` [GRV-011671] [GRV-012007].
- **XOR vs `+1` sibling parity**: `fxmss_sign` L1308 uses XOR (`^ 1`) to select sibling indices; replacing XOR with `+ 1` leaves left children (`bit 0 == 0`) unaffected while mapping every right child (`bit 0 == 1`) to non-existent sibling index `2`, breaking right-child signatures rather than weakening verification [GRV-011696].
- **No overflow at BXMSS rightmost leaf `2^d - 1`**: At `leaf_index = 2^d - 1` for every balanced depth `1 <= d <= 64` (including `0xFFFF_FFFF_FFFF_FFFF` at `d = 64`), every shifted ancestor index `2^(d - level) - 1` is odd, so `(leaf_index >> level) ^ 1` strictly decreases by `1` without overflow and level `d - 1` folds cleanly into `FxmssTree(255, 0)` [GRV-012162].
- **Full path binding vs partial WOTS+C checks**: `wots_c_pubkey_from_sig` reads only `fxmss_signature[0:514]` (2-byte counter plus 512-byte chains) and is mathematically independent of trailing authentication-path bytes, whereas `shrincs_verify` invokes `fxmss_pubkey_from_sig` to fold every 16-byte sibling up to `sf_root`, catching all sibling mutations [GRV-010315].
- **Public-key nature of disclosed UXMSS spine siblings**: For UXMSS counter `c`, the level-0 sibling is the spine node committing all future leaves (exposing the final leaf's WOTS+C public key only at `c = d - 1`), while higher siblings are already-used leaves; every disclosed node is public-key material and yields no signing capability without WOTS+C chain preimages [GRV-010230].

### Wire leaf-index width, framing lengths, and context-length binding

- **Consistent 64-bit wire cap at depths `65..255`**: Across `shrincs_sign`, `shrincs_verify`, `PRF_msg_sf`, `H_msg_sf`, and all five stateful `Address` subclasses, `ceildiv(min(leaf_depth, 64), 8)` fixes the wire index to 8 bytes at depths `65..255`, and `to_bytes` rejects values `>= 2^64` (`AssertionError`, or `OverflowError` under `-O`), matching the documented 64-bit design constraint [GRV-011925].
- **Depth-driven 7-byte vs 8-byte boundary at `2^56`**: Because wire index width depends solely on `leaf_depth` and never on index magnitude, 7-byte fields occur only at depths `49..56` (indices `<= 2^56 - 1`), while index `2^56` first appears at depth `57` in an 8-byte field alongside `2^56 - 1`; both sign and verify cleanly in R1, and only a port truncating indices to 56 bits breaks there [GRV-011415].
- **Exact stateful length progression and 17-byte step depths**: Stateful signature byte length `531 + ceil(min(d, 64) / 8) + 16 * d` steps by 17 bytes only at `d` in `{9, 17, 25, 33, 41, 49, 57}` (e.g., 1,434 to 1,451 bytes at `d = 57`) and by 16 bytes at every depth from 58 through 255 (max 4,619 bytes); only an estimator that drops the `min(d, 64)` cap miscomputes depths `65..249` (step 8) by 1 byte [GRV-012057].
- **No stale index width across grind retries**: `shrincs_sign` holds no pre-sized output buffer and returns `WotsCGrindExhausted` before assembling any bytes, recomputing leaf height, index width, and path length fresh on the next counter; balanced trees keep constant width across all counters, UXMSS changes width only at counter `7 -> 8`, and `shrincs_verify` rejects stale-layout mutants [GRV-011465].
- **No `len(ctx) mod 256` aliasing in `H_msg_sf`**: Both `shrincs_sign` (L1834) and `shrincs_verify` (L1917) reject `len(ctx) > 255`, and `to_bytes(256, 1)` raises even under `-O`; only a non-conforming port that truncates the length byte modulo 256 would allow a 256-byte context prefixed with `sl_root` to alias an empty-context digest [GRV-012119].

### WOTS+C constant-sum grinding, `H_grind` layout, and domain separation

- **Self-describing carried counter and canonicalization**: Because the 2-byte counter travels inside the signature frame and `wots_c_pubkey_from_sig` reconstructs the 32-digit vector from that carried counter and the message digest, a different counter produces mismatched chain endpoints unless two counters collide on `H_grind`'s 16-byte output (`2^128` target / `2^64` birthday); the lowest-valid-counter rule enforces deterministic signer canonicalization rather than a verifier security check [GRV-010156].
- **Zero digits (`d_i = 0`) enable no counter or `R` re-grinding**: Although zero digits appear in ~89% of WOTS+C signatures (up to 16 per signature), each `d_i = 0` reveals only chain `i`'s start node; `R` is fixed prior to grinding, the counter depends solely on the digest, and constant sum `240` forces any distinct valid digit vector to decrease some `d'_j < d_j`, requiring a hash preimage [GRV-012023].
- **Double structural separation of `H_grind` from all other tweakable hashes**: `H_grind` hashes exactly 116 bytes (928 bits: `pk_seed || 0^48 || ADRS[:10] || digest[32] || 0^8 || counter[2]`, fitting in two SHA-256 blocks) with unique type byte `SF_WOTS_C_GRIND = 22` at byte offset 73; both total byte length (`116` disjoint from `{102, 118, 246, 598, 646}`) and type byte (`22` disjoint from `{0..6, 16..18, 21}`) separate `H_grind` from `F`, `H`, `PRF`, `T_k`, `T_sf`, and `T_sl`, and relocating the 2-byte counter inside the 8 zero bytes breaks wire compatibility rather than domain separation [GRV-011970] [GRV-012231].
- **Uniform stateful impact of `H_grind` zero-padding mismatches**: Because `H_grind`'s 8 zero bytes are constant across all stateful leaves and `H_grind` is never called on the stateless branch, a padding mismatch rejects every stateful leaf identically (not selectively at leaf `N - 1`) while leaving stateless verification unaffected [GRV-012147].
- **Unreachable `base_2b` zero-padding on WOTS+C inputs**: `H_grind` always returns 16 bytes (128 bits), matching `base_2b(hashed, 4, 32)`'s exact 128-bit read (`j` in `0..15`), so `base_2b`'s trailing zero-fill branch at L88 is unreachable dead code for WOTS+C (and counterfactually, reaching constant sum 240 requires at least 8 input bytes) [GRV-011977].
- **Per-key digest isolation under shared `pk_seed`**: Sharing `pk_seed` across two keys shares the raw `H_grind` mapping (since verifiers never receive tree shape or depth), yet `H_msg_sf` binds each key's own `sf_root`, so barring a hash collision no signing digest candidate serves two distinct keys simultaneously [GRV-011935].

### Randomizer separation, structure binding, caching, and fallback behavior

- **Shape-independent `PRF_msg_sf` vs `PRF_msg_sl` separation**: Although both signing paths read `sk_prf` (secret-key bytes 16–31), `PRF_msg_sf` keys HMAC with `sk_prf || 0xFF^48` while `PRF_msg_sl` pads `sk_prf || 0x00^48`; the fixed `0xFF` key tail ignores tree shape, depth, and leaf, preventing any custom FXMSS shape from colliding the two randomizers (only removing the tail allows collisions at `~N * 2^-64` for `N` height-0 leaves) [GRV-011350].
- **Cross-structure leaf isolation under corrupted `sf_structure`**: `WotsCPrf` packs `(tree_shape << 24) + (tree_depth << 16)` into secret derivation while `H_msg_sf` binds the stored `sf_root`; if a caller supplies a swapped `sf_structure` under a shared seed, the signer derives the sibling structure's leaf keys but the resulting signature fails verification against the stored `sf_root`, matching R1's warning (L1821–L1822) that `sf_structure` must be trusted or validated [GRV-012389].
- **Safe sibling precomputation and fail-closed stale caches**: Every `fxmss_node` output is a deterministic public Merkle hash of `(sk_seed, pk_seed, tree_shape, tree_depth, height, index)` containing no WOTS+C secret preimages and independent of the message digest; precomputing or caching siblings before `wots_c_sign` exposes no secrets on `WotsCGrindExhausted`, and a corrupted or stale cached node leaves the WOTS+C part valid while causing `shrincs_verify` to reject on root mismatch (no forgery, though the stateful leaf counter is still consumed) [GRV-010654] [GRV-011814].
- **Uncached sibling subtree regeneration cost**: Without caching, computing a depth-1 leaf's single authentication-path node requires regenerating the entire sibling subtree (for example, `2^20` leaves ≈ `5.47e8` SHA-256 compressions), matching standard uncached Merkle signer complexity (equal to a depth-20 BXMSS tree) and directly mitigated by R1's recommendation to cache nodes computed at keygen [GRV-011319].
- **UXMSS depth hiding across depth-1 stub grind retries**: If a depth-1 stub (`ctr = 0`, 548 bytes) hits `WotsCGrindExhausted` (probability `< 2^-1450.7`), Store-then-Sign retry at `ctr = 1` emits 548 bytes on `UXMSS-1` and 564 bytes identically across all `UXMSS-d` for `d` in `[2..255]`, exposing only the already-public `signature[0]` indicator byte and concealing total depth `d` across `[2..255]` [GRV-011051].
- **Caller-controlled stateless fallback and FORS budgets**: A stateful signing timeout never enters FORS automatically; only the caller invokes the stateless path, where deterministic retries repeat one identical signature and hedged retries draw pseudorandom FORS instances from `2^45` subject to the unpruned `2^40` stateless budget (less for pruned wallets) [GRV-012215].

## Unverified boundaries

- **Assertion-stripped execution (`python -O`) and exposed internal helpers**: Several signer bounds rely on Python `assert` statements inside `fxmss_sign` and `fxmss_node` and on `shrincs_sign` / `shrincs_sf_leaf_select` remaining the sole caller ([GRV-009815], [GRV-010186], [GRV-010881], [GRV-011525], [GRV-011542], [GRV-011662], [GRV-012121]). Compiled-language ports or wrappers exposing `fxmss_sign` directly must enforce explicit runtime checks for negative indices, `leaf_height == 255`, `leaf_index >= 2^leaf_depth`, `leaf_depth > tree_depth`, and internal-node coordinates rather than relying on debug assertions.
- **Port-specific arithmetic, framing, and padding divergences**: Multiple members proved R1 conformance while characterizing concrete failure modes in non-reference or hypothetical ports—56-bit index truncation ([GRV-011415]), uncapped `ceil(d/8)` size estimators ([GRV-012057]), `len(ctx) mod 256` context aliasing ([GRV-012119]), `+1` sibling indexing ([GRV-011696]), top-down path reversal ([GRV-011671], [GRV-012007]), 4-byte vs 8-byte `H_grind` padding ([GRV-012147]), and deferred leaf-membership checks ([GRV-011610]). Each pinned Family A/B/C and as-deployed implementation requires direct verification against these failure modes.
- **Caller-trusted `sf_structure` validation, cache consistency, and pruned fallback budgets**: `shrincs_sign` validates only intrinsic structure syntax rather than checking `sf_structure` against `sf_root` ([GRV-012389]), corrupted node caches still burn stateful counters on rejected signatures ([GRV-010654], [GRV-011814]), and pruned-wallet stateless retry budgets under repeated fallbacks remain outside the reference model ([GRV-012215]).
- **R4 BIP prose parity and custom-shape tooling**: All 40 member records evaluated baseline R1 (`SHRINCS.md` at `4a01ad55`); while `impl/shrincs.py` is byte-identical at R4, line-by-line parity of `bip-XXXX.md` (`PIN-R4-bip`)—including custom-shape index width prose, test-vector coverage for multi-byte indices, and signer-side `sf_structure` warnings ([GRV-010897], [GRV-011150], [GRV-011525], [GRV-011925], [GRV-011977])—remains to be audited directly against R4.
