---
id: "DIG-core-protocol-0030"
type: "web-digest"
title: "SHRINCS Reference PRFs, Message Hashes, Randomizers, and Framing Invariants (Shard 0030)"
summary: "Synthesizes 40 accepted null-result records on COD-bip-impl-r1-prfs-and-message-hashes covering PRF vs tweakable-hash ADRS separation, HMAC 0xFF key-schedule isolation, sk_seed/sk_prf/pk_seed boundaries, 16-byte randomizer collisions, ctx framing, stateful leaf encoding, and SHA-256 length bounds."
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
task: "TASK-910311"
lease: "LSE-049681"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-prfs-and-message-hashes"
themes:
  - "domain-separation"
  - "message-digests"
  - "randomizer-prf"
  - "context-framing"
  - "leaf-binding"
  - "length-bounds"
  - "key-isolation"
links:
  - type: "about"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "cites"
    target: "DIG-core-protocol-0011"
  - type: "cites"
    target: "DIG-core-protocol-0015"
  - type: "cites"
    target: "GRV-001093"
  - type: "cites"
    target: "FND-000018"
  - type: "cites"
    target: "FND-000020"
  - type: "cites"
    target: "FND-000853"
  - type: "cites"
    target: "FND-002184"
  - type: "cites"
    target: "FND-003993"
  - type: "cites"
    target: "FND-004383"
inputs_merkle_root: "1624d87c3f86c541721cde354791761da2b2e9c2db68d1d6669896b8cf3113a9"
records:
  - id: "GRV-011187"
    sha256: "5a96e6cf75d17aeea8b16bf80bf6d338b46be9c0e91fb2a2e393ba224985ce3c"
    state: "accepted"
  - id: "GRV-011188"
    sha256: "9a5107ea1268dcd05d06a1a7fe61ec54b33ddcd1beb06b232be9dcd840e2704c"
    state: "accepted"
  - id: "GRV-011191"
    sha256: "d9039dff8c34054bdd91bced00a22d5a344a087a8d9ff81c5125717e22548471"
    state: "accepted"
  - id: "GRV-011200"
    sha256: "deefbace57b9f5ba555819033edf40ff557d3e1f6c250faea01032c09a29b9cf"
    state: "accepted"
  - id: "GRV-011201"
    sha256: "54fc17b5efa0233908ef8a546c08ca5fb47f9972281c71b31ce5e7ba2c8366fc"
    state: "accepted"
  - id: "GRV-011202"
    sha256: "1705208a751cea820123da3c9ec0c7b345a43f1f57b54efdbf34bf27073820f3"
    state: "accepted"
  - id: "GRV-011227"
    sha256: "3ad849291dadc0eb05062651e231f4cc8f3f716f74c3fd85dea1eb676e02e9c9"
    state: "accepted"
  - id: "GRV-011339"
    sha256: "2510ed22190bed53e42d03eec1894454f642b4a23477f94ce0d02a0133cc992a"
    state: "accepted"
  - id: "GRV-011351"
    sha256: "0ece67648289901fe612a145a0c787d263e44fa5e5b09f7b2628fe806ef4add8"
    state: "accepted"
  - id: "GRV-011448"
    sha256: "adc1bdf00f350ce4feb838fa96857cfbc7e5c6517969d0e508dc7a807f9f6c5c"
    state: "accepted"
  - id: "GRV-011453"
    sha256: "c2ee5069b1495e49cc2301c37dd30fd1fd951e30fa7a429a28035eac1a41da59"
    state: "accepted"
  - id: "GRV-011475"
    sha256: "7af37f1c9bc2bd003999300b6ed0a1a9c7ef3d6147cd04e25fae314b8f7062cd"
    state: "accepted"
  - id: "GRV-011616"
    sha256: "57903a59e3e22d2c6a083e4a67b5a6792b5e22b1e45e3f69c5d4241d46cea3d5"
    state: "accepted"
  - id: "GRV-011625"
    sha256: "bdf3395b56f3240c3880d9c875e778bd3ac23236f38c52e820976caae86ab50e"
    state: "accepted"
  - id: "GRV-011626"
    sha256: "d1c9d9059eed06f92bb73df704ed954e3ac7c861028af8f54d56f0f901470bed"
    state: "accepted"
  - id: "GRV-011627"
    sha256: "ec9b1a3b26437f395b681bd3397f0919a8647349baee386e3f531c4376eaf786"
    state: "accepted"
  - id: "GRV-011629"
    sha256: "8e2d04e91d2a7e17b4bbac07c30f5ba78edce27074dfdd50101d138e75ba639d"
    state: "accepted"
  - id: "GRV-011634"
    sha256: "154d48ebd8997c01cfe549635712e57f22b79566484076b04dd55344f0c76597"
    state: "accepted"
  - id: "GRV-011637"
    sha256: "66691a0ea238176b4a86cddece4c1c951cbe4b4453653d79dbcc1c21cafea20c"
    state: "accepted"
  - id: "GRV-011682"
    sha256: "a604353038fcddc5bd797cab8fa3620c586e54bede7deb1b4d730c3ab1b51f89"
    state: "accepted"
  - id: "GRV-011703"
    sha256: "2ba506b7a252a7c00d288dd1ae8e5965191817f1864275155b3e1456b020b7fb"
    state: "accepted"
  - id: "GRV-011861"
    sha256: "2f6696d3dc76fd4f7b484ca5f2acc465e03b3f009cd21b8cb4ac9271d8ca57f1"
    state: "accepted"
  - id: "GRV-011899"
    sha256: "4ece0ef1c79b90e6cad94edccccca1b1b76e00e7c8bfbf8f15ff938cfcf96b90"
    state: "accepted"
  - id: "GRV-011905"
    sha256: "71297553f795aaec502f5e7c2a1fcbe742d17c16bd7c32720f7d05dfe54258ab"
    state: "accepted"
  - id: "GRV-011911"
    sha256: "af166c377b25ee6a69b25840bf312baebe864c01f6e5f16d1fcb9dc625b23aa6"
    state: "accepted"
  - id: "GRV-011945"
    sha256: "892564dc88a1aa04e6ca9265eeb2d1e8ea435006904a927665a1efa9dbfb7ffc"
    state: "accepted"
  - id: "GRV-012117"
    sha256: "e8ae26446f70a5308fc6cf583ea05ee86dceee4a043a247e92c6876f957627eb"
    state: "accepted"
  - id: "GRV-012133"
    sha256: "1aab613b784cffd2e0e8e0b266c3a99a479ecba20dc3544d2c6803ec840835b9"
    state: "accepted"
  - id: "GRV-019315"
    sha256: "aa17ecd7ef17aac3a6b823dd737b818caa1d0e6aefb852bfa3010a787a38ea27"
    state: "accepted"
  - id: "GRV-019890"
    sha256: "f51de90400a3be57cd7c5ed8471259f6641531744059fc67dce3140697f0d266"
    state: "accepted"
  - id: "GRV-020028"
    sha256: "6cb3c4480c3d2eb8515a038ff52884ccefa37a2594d04dd6c2fbda5d24d5d8e3"
    state: "accepted"
  - id: "GRV-020044"
    sha256: "cc0c30cb5ae0e2878d0f5f3a0406b8d66a33060a42acc73094b3c9153af5d605"
    state: "accepted"
  - id: "GRV-020055"
    sha256: "0dfa9b81d00f224ddf6e007a213c561b42a733fac5191a655f3e70bd815aead9"
    state: "accepted"
  - id: "GRV-020060"
    sha256: "e4b4befb8747edf39d21ccd8aa59e1d03ce9e33cf2c92ecac74691f546d242cc"
    state: "accepted"
  - id: "GRV-020061"
    sha256: "2aec839d8a82755c5eeb15c5302360ab40a69a2bbf155912eeaf2ce2c9146a2c"
    state: "accepted"
  - id: "GRV-020062"
    sha256: "85deb3dda98179387ee8dd91f42998bf787b9170585e4ac67768f5c9cf6fe30a"
    state: "accepted"
  - id: "GRV-020073"
    sha256: "d093c700fea594f019ad06c8da49d8b9a9417f5289daafae176f2549e4d85f99"
    state: "accepted"
  - id: "GRV-020087"
    sha256: "be7786d20bf3d130ebf6bffb14544726eaf1f7ea1291d32f041505163ea91c58"
    state: "accepted"
  - id: "GRV-020135"
    sha256: "f126a2f6765e1e5930fbf4323568a449fa9c2c3f3cf72b12fa0d77486b8f628a"
    state: "accepted"
  - id: "GRV-020165"
    sha256: "d3ec2535de1968670acfa5cb8cd2a02cc1bbdb1c9bd5bbbb9f52c6081fe18289"
    state: "accepted"
---

## Scope

This Knowledge Web digest synthesizes 40 accepted `core-protocol` null-result records targeting [COD-bip-impl-r1-prfs-and-message-hashes] (`PRF`, `H_msg_sl`, `H_msg_sf`, `PRF_msg_sl`, and `PRF_msg_sf` in `impl/shrincs.py`, lines 497–606, and their callers in `shrincs_keygen`, `slh_dsa_sign`, `slh_dsa_verify`, `shrincs_sign`, and `shrincs_verify`). It extends prior Knowledge Web coverage in `DIG-core-protocol-0011` (`H_grind` framing and WOTS+C bounds) and `DIG-core-protocol-0015` (ADRS packing and tweaked hashes), and complements the negative-vector coverage catalog in `GRV-001093`, by consolidating conformance invariants specifically for the five secret-PRF and message-hashing primitives.

Baseline alignment: all 40 member records audited baseline `R1` (`SHRINCS/shrincs-bip` commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`, `SHRINCS.md` blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`). Under baseline `R4`, `impl/shrincs.py` remains byte-identical (`414ed01c`) in both `PIN-R4-bip-impl` (`SHRINCS/shrincs-bip` at `aba7b302`) and `PIN-R4-bip` (`SHRINCS/bips` at `7bfbd444`), and `bip-XXXX.md` in `PIN-R4-bip` preserves 1-for-1 line numbering with `R1` `SHRINCS.md`. Every member record SHA-256 digest was recomputed from the merged repository files and reproduces `inputs_merkle_root` exactly.

## Confirmed discrepancies

- None in this digest shard: all 40 member records are accepted null-result graveyard records confirming specification conformance of `PRF`, `H_msg_sl`, `H_msg_sf`, `PRF_msg_sl`, and `PRF_msg_sf` at the pinned reference implementation. (Where individual member records contrast a counterfactual or non-reference port deviation against previously accepted findings outside this shard—`FND-000018`, `FND-000020`, `FND-000853`, `FND-002184`, `FND-003993`, and `FND-004383`—those boundaries are noted under Verified invariants and Unverified boundaries below.)

## Verified invariants

Unless qualified below, each invariant holds for the unmodified reference implementation (`impl/shrincs.py` blob `414ed01c`) under standard SHA-256 and HMAC-SHA-256, normative `Bytes[16]` / `Bytes[:2**61 - 384]` / 48-byte-seed caller contracts, and single-use stateful leaf discipline.

### `PRF` vs. public tweakable-hash domain separation and address space

- **Disjoint ADRS type partition at byte offset 73 (`PRF` vs. `F` and all tweakable hashes):** Every padded-seed primitive hashes `pk_seed (16 B) || 0x00^48 || ADRS || data`, placing `Address.pack`'s `address_type` byte at SHA-256 input offset 73 (byte 9 of Block 1, including `H_grind`'s 10-byte prefix). `PRF` accepts only `{5, 6, 21}` (`WotsTwPrf`, `ForsPrf`, `WotsCPrf`), strictly disjoint from all six public tweakable hashes `{0, 1, 2, 3, 4, 16, 17, 18, 22}` (`F`, `T_sl`, `H`, `T_k`, `T_sf`, `H_grind`), and all five `PRF` call sites construct typed PRF address classes [GRV-020061]. `PRF` and `F` are the only equal-length pair at 102 bytes (sharing Block 0 and the 26-byte bit-length-816 SHA-256 pad, whereas `H_grind` is 116 B, `H` 118 B, `T_k` 246 B, `T_sf` 598 B, `T_sl` 646 B), making byte 73 load-bearing even if `F` were hypothetically fed `sk_seed` (defined call sites pass chain nodes or `PRF` outputs, not `sk_seed`) [GRV-011703] [GRV-020165]. In `impl/shrincs.py`, every address subclass is a frozen typed object constructed fresh per call site with no mutable address buffer or type setter, eliminating stale-type reset paths inside the reference [GRV-020165].
- **WOTS-TW (`5`) vs. WOTS+C (`21`) `PRF` separation and helper-boundary caveat:** `WotsTwPrf` (`5`) and `WotsCPrf` (`21`) always differ at offset 73 under normative 16-byte `pk_seed` (and remain aligned at the same offset for any shared `pk_seed` length, without relying on `to_bytes`'s `assert` under `python -O`, because `int.to_bytes` raises `OverflowError` on out-of-range inputs); for keys accepted by `shrincs_keygen` and `shrincs_sign`, byte 75 also differs (`tree_depth >= 1` vs. `0x00` high byte of `keypair_index < 512`). Helper boundary: `WotsCPrf.serialize` computes `(tree_shape << 24) + (tree_depth << 16)` prior to `to_bytes`, which would wrap `tree_depth = 256` into `tree_shape` if called directly outside the 2-byte `sf_structure` field, though type byte `21` remains unaffected [GRV-019890].
- **Reachable `PRF` address-space bound under one `sk_seed`:** At maximum balanced depth 64, reachable disjoint `PRF` addresses sum to `32 * 2^64 = 2^69` (`WotsCPrf`) plus `10 * 2^58` (`~2^61.32`, layer-0 `ForsPrf`) plus `35 * (2^45 + 2^36 + 2^27 + 2^18 + 2^9)` (`~2^50.13`, five-layer `WotsTwPrf`), totaling `~2^69.007` addresses; `SHRINCS_SECURITY_BITS = 128` is annotated informational and no pinned file states a reduction degrading `sk_seed` from this count [GRV-011682].

### `PRF_msg_sl` vs. `PRF_msg_sf` HMAC key schedules, joint-PRF model, and hedging

- **Exact 64-byte HMAC key-block layout and tail complementation:** `hmac_sha256` zero-pads keys to 64 bytes (`sk_prf || 0x00^48` for `PRF_msg_sl`; already-64-byte `sk_prf || 0xFF^48` for `PRF_msg_sf`), yielding outer block tails `0x5C^48` vs. `0xA3^48` and inner tails `0x36^48` vs. `0xC9^48`. Bytes `0..15` equal `sk_prf ^ 0x5C` (outer) and `sk_prf ^ 0x36` (inner) in both functions, so bitwise complementation applies strictly to bytes `16..63`, not the full 64-byte block [GRV-019315].
- **Joint-PRF oracle model and cross-path separation:** In `PIN-R1-sa` (Section 2.2, Claim 4.12, Theorem 4.1), both randomizer paths are modeled jointly as one selector-indexed `PRF_msg` oracle charging a single combined PRF advantage over the sum of stateless and stateful queries, rather than drawing two independent keys or invoking a general arbitrary-related-key theorem; two separate marginal single-path PRF assumptions alone would not justify the joint hop [GRV-020060]. Under this joint pseudorandomness assumption (at cost `<= 2*epsilon` to idealize stateful `R` while keeping stateless replies real), using a counter in stateless `opt_rand` leaves all four HMAC Block-0 key pads fixed and gives no advantage in distinguishing stateful `R`; distinct keys separate the domains into independent pseudorandom outputs rather than guaranteeing strict tag inequality (a fixed cross-path pair still matches with generic probability `2^-128`, refining absolute phrasing in `GRV-011351`'s title) [GRV-011945]. In a non-conformant port omitting the `0xFF^48` tail, deterministic stateless (`opt_rand = pk_seed`) and stateful HMAC messages can coincide only at a height-0 leaf (unbalanced depth 255, counter 254 or 255) when `sf_root` starts with a fixed 8-byte pattern (`~2^-63` of keys), detectable only via byte-exact signing vectors because verifiers never recompute `R` [GRV-011351].
- **Intentional determinism of `PRF_msg_sf` and HMAC midstate caching bounds:** `PRF_msg_sf` omits `opt_rand` by design so fault-free identical stateful requests repeat identically; stateless `opt_rand` hedging targets side-channel resistance rather than computation faults and does not prevent stateless hypertree faults. Adding fresh `opt_rand` on a same-leaf stateful retry would change `R` and `H_msg_sf`, causing one WOTS+C leaf to sign two distinct digests; fault defense relies on redundant root checks, state discipline, and leaf-position checks (cf. accepted `FND-004383`), not stateful hedging [GRV-020135]. Separately, `impl/shrincs.py` performs no HMAC midstate caching; in a hypothetical port caching `h_ipad`/`h_opad` midstates under counter `opt_rand`, single-block inner processing after `ipad` holds only for `len(ctx) + len(M) <= 21` bytes (`34` fixed bytes + `9`-byte SHA-256 pad; `22..30` bytes already require 2 blocks), and transient or persistent bit-flips in `h_ipad`/`h_opad` perturb only `R`, producing valid signatures without disclosing `sk_prf` or causing WOTS-TW hypertree reuse [GRV-011911].

### Key-material isolation (`sk_seed`, `sk_prf`, `pk_seed`, `opt_rand`) and cross-key boundaries

- **Isolation of `sk_seed` from `sk_prf` and `opt_rand`:** Even under a keygen slicing fault setting `sk_prf = sk_seed`, `PRF` places public `pk_seed || 0^48` in Block 0 and `sk_seed` at bytes `86..101` (Block 1), while `PRF_msg_sl`/`PRF_msg_sf` place `sk_prf` in Block 0 under four distinct 48-byte suffixes (`0x36`, `0x5C`, `0xC9`, `0xA3`), so all five first blocks are pairwise distinct and no SHA-256 compression call is shared (caveat: the mutant key equals honest `shrincs_keygen` output for `sk_seed || sk_seed || pk_seed`, passes import checks, drops seed entropy by 16 bytes, and requires a joint PRF/ROM assumption on the shared key) [GRV-011227]. Because `sk_prf` enters only `PRF_msg_sl`/`PRF_msg_sf` and never derives WOTS+C, WOTS-TW, or FORS secrets, recovering a low-entropy `sk_prf` has zero retroactive effect on already-published stateful or stateless signatures (verifiers read `R` verbatim from `signature[1:17]`); any consequence is forward-only via predictable future `R` (cf. accepted `FND-003993`) [GRV-011339]. Likewise, `PRF_msg_sl` never reads `sk_seed`, so weak or fixed upper bytes in `opt_rand` cannot disclose `sk_seed` (absent an unrelated C caller's uninitialized stack buffer containing `sk_seed`) [GRV-012117].
- **Partial `sk_prf` leakage and key-dependent `opt_rand`:** Leaking 8 bytes of `sk_prf` leaves a generic `2^64` offline HMAC search (`~2^66` SHA-256 compressions for short inputs, `~2^-64` false-match rate) verifiable against a single published `R` on either path, unaffected by whether `opt_rand` is a known counter or random [GRV-012133]. Reusing `sk_prf` as `opt_rand` yields `R = HMAC(sk_prf, sk_prf || M)[:16]`, preserving secret-keyed HMAC structure with identical per-guess cost to deterministic mode (`opt_rand = pk_seed`) while forfeiting that signature's hedge; no pinned Rust/wallet signer derives `opt_rand` from keygen RNG state, though Claim 4.12's standard-model PRF step does not literally cover key-dependent queries containing the key (only its ideal-model step does) [GRV-011448].
- **Cross-key `pk_seed` separation and sibling-root binding at call sites:** A 16-bit `pk_seed` counter violates R1's CSRNG seed requirement (`SHRINCS.md` L3029), yet cannot collide `PRF_msg_sl` across keys (independent `sk_prf`) or `H_msg_sl` (which binds `sl_root` and `sf_root`); sequential counters up to 65,535 stay distinct (counter `0` hits the all-zero `pk_seed` case), while `g` keys sharing `pk_seed` reduce tweakable-hash multi-target margin by `log2(g)` classical bits (`log2(g)/2` quantum), consistent with accepted `FND-000018` [GRV-011453]. In `H_msg_sl` and `H_msg_sf`, `pk_seed` occupies bytes `16..31` of Block 0 in both inner and outer SHA-256 calls, so distinct `pk_seed` values always diverge in Block 0 without needing 48-byte zero padding; keys that *share* `pk_seed` (plus equal `R`, own root, and leaf on stateful) share the inner Block-0 compression only once the sibling root starts past byte 63 (`len(ctx) >= 14` stateless, offset `50 + c`; `len(ctx) >= 5` stateful, offset `59 + c`), while the full sibling root still enters later blocks [GRV-020044]. Although `PRF_msg_sl` and `PRF_msg_sf` take no root parameter in isolation, `shrincs_sign` embeds the sibling root inside each message argument (`sf_root` in `PRF_msg_sl`, `sl_root` in `PRF_msg_sf`) and both `H_msg_*` hashes bind both roots; among honestly generated keys sharing `sk_prf` and `pk_seed`, `R` repeats only for one 48-byte seed under two different `sf_structure`s on the stateful path (harmless because `WotsCPrf` binds `(shape, depth)` and `H_msg_sf` binds `sf_root`, though stateless budgets are shared), whereas a corrupted stored root in an 82-byte secret key repeats `R` on the path with the wrong own root (where the real hazard for wrong `sf_root` is one-time-key reuse across separate per-pubkey state stores, not the repeated `R`) [GRV-020073].

### 16-byte randomizer/PRF truncation, `R` collisions, and `H_msg_sl` 175-bit slicing

- **Benign 16-byte `R` and `PRF` output collisions, with raw-API multi-user caveat:** `PRF`, `PRF_msg_sl`, and `PRF_msg_sf` all truncate outputs to 16 bytes. Under one key, distinct messages collide on public `R` only by chance (`~2^-49` over the `2^40` stateless budget; `~0.39` at `2^64`; `~2^-19` across `2^30` keys each at budget; `~0.5` expected repeats across `2^64` depth-64 stateful leaves), and chosen-message callers cannot grind `R` offline because secret `sk_prf` occupies HMAC Block 0 [GRV-011201] [GRV-011634] [GRV-020087]. Even when two signatures share `R`, `H_msg_sl` and `H_msg_sf` hash `R` with `pk_seed`, both roots, the message (and leaf on stateful), so distinct messages yield independent digests, FORS indices, and tree/leaf indices (`0` FORS-digest collisions over `100,000` fixed-`R` messages and uniform 512-bucket leaf counts over `512,000` messages) [GRV-011202] [GRV-011634]. Equal 128-bit truncated outputs reveal nothing about HMAC's 256-bit internal state [GRV-011634], and equal 16-byte `PRF` outputs (`~1.2%` chance across `~2^61.32` derivable stateless secrets; `~2^-33.9` across `<= 2^47.53` secrets touched in `2^40` signatures) remain harmless because every downstream hash is address-tweaked [GRV-020087]. Public-API vs. helper boundary: through `shrincs_sign`, `pk_seed` and/or `sf_root` enter every `PRF`/`PRF_msg_*` call, blocking multi-user key-search batching, whereas calling raw `slh_dsa_sign` directly across `N` keys with one shared known `opt_rand` and message reduces `sk_prf` search to `2^128 / N` [GRV-020087].
- **Outer `R` in `H_msg_sl` and 175-bit digest slice under repeated `opt_rand`:** Keeping `R` in `H_msg_sl`'s outer hash `sha256(R || pk_seed || inner || 0x00000000)` is required for FIPS 205 MGF1-SHA-256 compatibility (omitting outer `R` diverged in `2,000/2,000` trials); because `R`, `pk_seed`, `sl_root`, and `M` are public, dropping outer `R` grants no new offline grinding (`2` SHA-256 calls/trial either way), and a cross-`R` inner collision (`~2^128`) remains more expensive than direct 175-bit index collision (`~2^87.5`; cf. accepted `FND-000020`) [GRV-011187]. Because `slh_dsa_sign` feeds `0x00 || len(ctx) || ctx || sf_root || message` into `PRF_msg_sl`, repeating `opt_rand` repeats `R` only for identical `(ctx, message)` (replaying the same signature), not across contexts (barring `~2^-49` chance); without `sk_prf`, `R` is unpredictable before signing, so the 175-bit `H_msg_sl` slice (`130` FORS + `36` tree + `9` leaf bits) admits no `2^87.5` cross-context collision under the signer's `R`, while adversary-chosen `R` reduces to FORS subset resilience [GRV-011475].

### Context (`ctx`), `0x00` domain separator, `opt_rand`, and `H_msg_sl` suffix framing

- **Prefix-free `0x00 || len(ctx) || ctx || other_root || message` ordering and BIP-340 / suffix comparisons:** R1 enforces `len(ctx) <= 255` at runtime in both `shrincs_sign` and `shrincs_verify` and prepends `0x00 || len(ctx) || ctx || other_root || message` unconditionally (`0` repeats across `4,840` small pairs) [GRV-011616] [GRV-011625]. A hypothetical port placing `message` before `0x00 || len(ctx) || ctx || sf_root` in `PRF_msg_sl` only would create up to `128` ambiguous `(message, ctx)` readings sharing deterministic `R` (at most a 7-bit candidate-choice bound), while verifiers ignore `PRF_msg_sl` and conforming `H_msg_sl` still separates digests [GRV-011616]. Substituting BIP-340 `SHA256(ctx)^2` breaks 100% of R1 vectors, permits deterministic zero-cost collisions against any coexisting raw/untagged API, and changes stateful/stateless prefix lengths from `107..362` / `98..353` B to fixed `169` / `160` B [GRV-011625]. Omitting `H_msg_sl`'s 4-byte `0x00000000` MGF1 suffix shrinks the outer input from 68 to 64 bytes (breaking interoperability while remaining length-disjoint from `H_msg_sf`'s 73-byte outer input), but cannot collide with empty `ctx = b""` because `ctx` enters solely inside the inner SHA-256 digest [GRV-011626].
- **Three-regime boundary for omitting the leading `0x00` byte:** R1 always prepends `0x00` before `len(ctx)`. In a counterfactual omitting `0x00`: (1) within an isolated omitted-`0x00` scheme alone, byte `0` (`len(ctx)`) keeps `ctx = b""` strictly injective even on all-NUL messages (`1,536` tested frames, `0` collisions) and preserves cross-path separation; (2) across an omitted-`0x00` caller and a conforming R1 caller at raw `slh_dsa_sign`/`slh_dsa_verify`, every NUL-prefixed message `b"\x00" || M'` under `ctx = b""` collides deterministically (`O(1)`) with R1 `(b"", M')`; (3) at full `shrincs_sign`/`shrincs_verify`, the 16-byte sibling root (`sf_root` or `sl_root`) limits same-context `ctx = b""` collisions to `root == 0x00^16` (`2^-128`), while cross-context collisions (`ctx_1 = b""` vs. `ctx_2 != b""`) hold in `O(1)` whenever `root[0] >= 15` (`241/256` keys) or `root` is `(root[0]+1)`-periodic for `0 <= root[0] <= 14` (total probability `~0.94142`) [GRV-011861].
- **No `pk_seed || 0^48` midstate reuse in `H_msg_*`, and normative `Bytes[16]` `opt_rand` contract:** Both `H_msg_sl` and `H_msg_sf` start from standard SHA-256 IV without padding `pk_seed`. A buggy port reusing the `pk_seed || 0^48` midstate in `H_msg` breaks 100% of verification and breaks Lemma 4.3 cross-primitive separation against the 7 tweaked hashes (placing `R[9]` at byte 73 / `ADRS[9]` and matching lengths `116, 118, 246, 598, 646` B—with deduplicated outer `H_msg_sl` always `116` B, matching `H_grind`; cf. accepted `FND-000853`), while `ctx` prefix injectivity within `H_msg` stays intact [GRV-011899]. Separately, because `PRF_msg_sl` hashes unframed `opt_rand || contextualized_msg`, accepting unvalidated empty (`0`-byte) or `32`-byte `opt_rand` shifts the `0x00 || len(ctx)` boundary, collides `R` across distinct contexts, and aliases `sf_root[0:2]` onto `0x00 || len(ctx_B)` at `opt_rand = b""` and `len(ctx_A) = 14`; in R1 `opt_rand: Optional[Bytes[16]]` is a normative caller precondition (`SHRINCS.md` L508–518) rather than a Python runtime check, while the unvalidated Rust slice in `AppliedPQC/shrincs-rs` is covered by accepted `FND-002184` [GRV-011905].

### Stateful leaf encoding, double leaf-binding in `H_msg_sf`, `PRF_msg_sf` inputs, and length bounds

- **Fixed 9-byte big-endian leaf encoding and non-malleability independent of depth bounds:** `H_msg_sf` and `PRF_msg_sf` encode `leaf = to_bytes(leaf_height, 1) + to_bytes(leaf_index, 8)` big-endian per `SHRINCS.md` L536, L558. In `shrincs_verify`, `leaf_height < 255` (`signature[0]`), minimum length `548` is checked before slicing at most 25 header bytes, wire index width is `ceildiv(min(255 - h, 64), 8) <= 8` bytes (`8` heights each for 1–7 bytes; `199` heights for 8 bytes), and `leaf_index < 2^depth` when `depth < 64`, so no verifier or honest signer input aliases or overflows `to_bytes` (out-of-range values fail `to_bytes` rather than wrapping) [GRV-020055]. Because `H_msg_sf` hashes the full 9-byte leaf in both SHA-256 layers, and `fxmss_pubkey_from_sig` plus `wots_c_pubkey_from_sig` independently bind the full unmasked `leaf_index` in every parent `FxmssTree` address and `WotsCPk` tweak, stateful leaf-index malleability fails cryptographically regardless of whether `shrincs_verify`'s `leaf_depth < 64` structural range check is active (that check is intentionally inactive for `leaf_depth >= 64` to support shape-agnostic trees up to depth 255) [GRV-011191]. Replacing the 9-byte leaf in `H_msg_sf` with a 22-byte address would add 13 leaf-constant bytes binding nothing further, break interoperability on every stateful signature, and push a 32-byte empty-`ctx` message's inner hash from 107 B (2 SHA-256 blocks; 2-block cap is 44 B caller message) to 120 B (3 blocks; cap drops to 31 B), while the outer hash stays at 2 blocks (73 vs. 86 B) [GRV-011188].
- **Positional offset separation and double-leaf defense-in-depth in `H_msg_sf`:** In `H_msg_sf`'s inner input, `leaf_height` (offset 48) and the `0x00` context separator (offset 57) are positional 1-byte fields; a buggy port omitting the 8-byte index shifts the separator to offset 49 without merging height `0x00` into `0x00 || len(ctx) || ctx`, instead collapsing `H_msg_sf`/`PRF_msg_sf` leaf-index binding across leaves at one height (while downstream `H_grind`, WOTS+C addresses, and FXMSS parent addresses still independently bind `leaf_index` per [GRV-011191] and [GRV-020028]) [GRV-011629]. Omitting either the inner or outer 9-byte leaf copy on one side alone breaks 100% of stateful signatures (`0/20,000` matches); if both sides omit the same copy, the remaining copy plus `H_grind`, WOTS+C, and FXMSS addresses still bind the leaf (`0/595` leaf-pair collisions), and the outer copy is not what separates `H_msg_sf` from `H_msg_sl` (64 vs. 68 B outer input, saving zero SHA-256 blocks). Defense-in-depth margins lost under symmetric omission: dropping the outer copy lets equal inner digests across two leaves yield equal final digests, while dropping the inner copy makes the inner digest leaf-independent, makes stateful and stateless inner inputs equal when `sl_root == sf_root`, and lowers minimum stateful inner length from 75 to 66 B (overlapping 68/73-byte outer lengths) [GRV-020028].
- **Signer-only `PRF_msg_sf` input-omission invariants:** Because verifiers read `R` from `signature[1:17]` without calling `PRF_msg_sf`, omitting fields from `PRF_msg_sf` only still verifies against conforming verifiers and must be caught by known-answer signing vectors. Omitting `leaf` repeats `R` only when one message is signed at two leaves, while `H_msg_sf` keeps the two digests independent [GRV-011200]. Omitting `sl_root` keeps per-key `(leaf, ctx, M)` injective via `len(ctx)` (and under R1, `ctx` cannot spoof `sl_root` across keys), repeating `R` only across keys already sharing `sk_prf` and `pk_seed` with distinct `sk_seed` (linkability only, no forgery since `H_msg_sf` binds both roots and WOTS+C uses distinct `sk_seed`s) [GRV-011627]. Omitting `ctx` framing from `PRF_msg_sf` only repeats `R` only if the same leaf signs the same message under two contexts—already a state-management failure, under which `H_msg_sf` produces two distinct digests on one WOTS+C leaf identically to R1 [GRV-011637].
- **Byte-exact SHA-256 message-length preconditions:** All four `Bytes[:N]` annotations in `impl/shrincs.py` (`H_msg_sl`: `2**61 - 1 - 48`; `H_msg_sf`: `2**61 - 1 - 57`; `PRF_msg_sl`: `2**61 - 1 - 64 - 16`; `PRF_msg_sf`: `2**61 - 1 - 64 - 25`) are byte-exact for SHA-256's `2**61 - 1` byte limit including HMAC's 64-byte `ipad`. Top-level `shrincs_sign` and `shrincs_verify` declare the identical unified normative precondition `2**61 - 384`, leaving 21 bytes of margin under the tightest path (`PRF_msg_sf`, 362 B max prefix) and 30 bytes under `PRF_msg_sl` (353 B max prefix); like other `Bytes[:N]` annotations, this is a normative precondition rather than a runtime check (only `len(ctx) <= 255` is enforced at runtime) [GRV-020062].

## Unverified boundaries

- **Non-reference R4 implementations and separate upstream branches:** All 40 member records evaluate `R1` `SHRINCS.md` and `impl/shrincs.py` (which remains byte-identical at `PIN-R4-bip-impl` and `PIN-R4-bip`), with only targeted spot checks of Rust signers in [GRV-011448], [GRV-011905], and [GRV-020165]. Cross-implementation parity of `0xFF^48` HMAC key padding, exact `0x00 || len(ctx) || ctx || other_root || message` framing, fixed 16-byte `opt_rand` validation, big-endian 9-byte leaf packing, and typed/non-aliasing ADRS construction across `PIN-R4-libshrincs`, `PIN-R4-libshrincs-hgrind`, `PIN-R4-net-node`, `PIN-R4-net-wallet`, `PIN-R4-impl-rue`, `PIN-R4-impl-yuvadm`, `PIN-R4-impl-mpc`, and Family B/C ports remains open for targeted audits.
- **Direct helper exposure and runtime vs. normative precondition enforcement:** Several verified invariants depend on callers invoking top-level `shrincs_keygen`/`shrincs_sign`/`shrincs_verify` and respecting normative type annotations that `impl/shrincs.py` does not runtime-check (`opt_rand: Bytes[16]` in [GRV-011905], 48-byte seed length in [GRV-019890], `message: Bytes[:2**61 - 384]` in [GRV-020062]). Direct exposure of internal helpers—such as raw `slh_dsa_sign` (allowing `2^128 / N` multi-user `sk_prf` search under a shared known `opt_rand`, [GRV-020087]) or `WotsCPrf.serialize` (wrapping `tree_depth >= 256` into `tree_shape`, [GRV-019890])—requires explicit runtime bounds checks in production libraries.
- **Formal security-proof assumptions left unproved in pinned drafts:** Claim 4.12 charges the joint `(sk_prf || 0x00^48, sk_prf || 0xFF^48)` PRF advantage as an assumption without a concrete SHA-256 reduction ([GRV-011945], [GRV-020060]), its standard-model PRF step does not literally cover key-dependent `opt_rand = sk_prf` queries ([GRV-011448]), no pinned proof formally covers `sk_prf = sk_seed` ([GRV-011227]) or connects the `~2^69.007` reachable `PRF` address count to `sk_seed` security ([GRV-011682]), and none of the records evaluate non-generic SHA-256 compression-function structure or constant-time/side-channel resistance (`constant_time_claim: false` on `PIN-R4-bip-impl`).
- **Known-answer signing vectors for signer-side `PRF_msg_*` conformance:** Because verifiers accept any 16-byte `R` from `signature[1:17]` without recomputing `PRF_msg_sl` or `PRF_msg_sf`, signer-side omissions of `0xFF^48` ([GRV-011351]), `leaf` ([GRV-011200]), `sl_root` ([GRV-011627]), `ctx` ([GRV-011637]), or reordered `PRF_msg_sl` inputs ([GRV-011616]) pass verification; conformance testing of ports therefore depends on byte-exact signing vectors exercising non-empty contexts, explicit `opt_rand`, and multiple leaves.
