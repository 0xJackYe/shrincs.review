---
id: "DIG-core-protocol-0033"
type: "web-digest"
title: "Tweaked-hash separation, SHA-256 block layout, helper bounds and base_2b extraction at R1"
summary: "Refresh of 40 R1 null results on the reference utilities and tweaked hashes: 38 accepted, and GRV-002810 and GRV-002977 now superseded by the reported findings FND-065080 and FND-065082, whose central claims this refresh reproduces at the pin although neither finding is yet reviewed."
authors: [80006453]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-17"
license: "MIT"
task: "TASK-910347"
lease: "LSE-050180"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-utilities"
  - "COD-bip-impl-r1-tweaked-hashes"
themes:
  - "tweaked-hashes"
  - "domain-separation"
  - "address-serialization"
  - "sha256-padding"
  - "h-grind"
  - "helper-preconditions"
  - "base-2b"
  - "accumulator-width"
  - "bit-order"
  - "message-randomizer-binding"
cross_stratum_refs: ["FND-065080", "FND-065082"]
links:
  - type: "about"
    target: "COD-bip-impl-r1-utilities"
  - type: "about"
    target: "COD-bip-impl-r1-tweaked-hashes"
inputs_merkle_root: "c3c455720629fb8f1757803fdef659789abeeac51cece41eddad37f3e9384a46"
records:
  - id: "GRV-002720"
    sha256: "1befb961c62148dfd97a93a3aa2fe448d131280d82f0744661fbc4aebd6de451"
    state: "accepted"
  - id: "GRV-002749"
    sha256: "70653fe8b523b1870bd0aacfe4c15b27b22bda9993f7834132ad763723f26117"
    state: "accepted"
  - id: "GRV-002809"
    sha256: "ec19d9f3d3105ba8d2b901501a6e3e03e85a6f2ab25d9103c7ea1d21bb799965"
    state: "accepted"
  - id: "GRV-002810"
    sha256: "496da0ad219cf0749fd002891a92b9e05d770a4d4ec5e805048d4454509cde32"
    state: "superseded-by-finding"
  - id: "GRV-002871"
    sha256: "0f701f29de6d44c45eb819ab6eacd8f5cd844e47e2f31757234dad00f3c13cf8"
    state: "accepted"
  - id: "GRV-002976"
    sha256: "6ab594a27a22fd80331a459973a60fa3ec58f051ca9933f37814b8236fbf05ae"
    state: "accepted"
  - id: "GRV-002977"
    sha256: "31d9a22663928808debaef3a22e2d2722b9c79776cf99679e18a6b70b67ad80c"
    state: "superseded-by-finding"
  - id: "GRV-003004"
    sha256: "adf0e337066225c0cef1ae1390163e7bf6e9ad494975ce1ba10d88398c7d163c"
    state: "accepted"
  - id: "GRV-003134"
    sha256: "2dc53db1cb478af1948d6af16cd9e600dcc8776fe33530c443225b52d3e4322e"
    state: "accepted"
  - id: "GRV-003175"
    sha256: "1f52fb207db054a3f3f7368888d1539c8ec0c953e1e5ff85a92560d2db2c964b"
    state: "accepted"
  - id: "GRV-003177"
    sha256: "30f80726f4f58d13ad62ae089dfbcc520292fb42f0e3368a0ff64a81393d1658"
    state: "accepted"
  - id: "GRV-003363"
    sha256: "549fe2b2dacc526260e158dba3536fe77126c0df9eed46c6f121246964a6c3f4"
    state: "accepted"
  - id: "GRV-003404"
    sha256: "88a72fbd078dc5eb872a11f0e6e210d1af00eea4f682c9dbb6e91df0a8a8c608"
    state: "accepted"
  - id: "GRV-003439"
    sha256: "5c88930e36138e7931e72bf2b2521af1e42a2ff23cef731de4aae52c75c5f485"
    state: "accepted"
  - id: "GRV-003582"
    sha256: "86803dcadbe489f3533dfb0d1e2b1bedf5cbf0a83b321b8d5094288aaf10162d"
    state: "accepted"
  - id: "GRV-004306"
    sha256: "0d670dc4bc6df5632ccdef4781f1ebc46de46f827272cdd072050bde02b4a26a"
    state: "accepted"
  - id: "GRV-004520"
    sha256: "6716702ec6248846e005eb4712d3cdb54ac1fe4d10c60335254d24a3f9d715c9"
    state: "accepted"
  - id: "GRV-005349"
    sha256: "f7063e064a5fc4fef6adfeebb7b556a4b113eb61fc20c17ea40553561b1ee3bc"
    state: "accepted"
  - id: "GRV-005780"
    sha256: "20e553ae7408fd1818f9fb4792974e5a0ef639b4ec9ec44da51ed3b5e541d47f"
    state: "accepted"
  - id: "GRV-005903"
    sha256: "e43721f8c3a9dc2c0df6d4b100546b099f6794dbf642420bd485d88970b342b6"
    state: "accepted"
  - id: "GRV-006028"
    sha256: "7f682f872a3524ac806ef2de5cad0f0390a64ab9b0b403fe719543bf924e912a"
    state: "accepted"
  - id: "GRV-006984"
    sha256: "afcce99eda4e856232f5a55bc3bf4059c21c49d90d737d21499ece5eebd1dc0d"
    state: "accepted"
  - id: "GRV-007079"
    sha256: "6db723fab2e2e61864624a6ef8e3206ee25ea8639c1ec2a6b752e6795a90a906"
    state: "accepted"
  - id: "GRV-007602"
    sha256: "3d161621acf0554e2a4e3456c1e9838eb6a2c20f4fba57c7a096398dd1bd3bc9"
    state: "accepted"
  - id: "GRV-018483"
    sha256: "a86a261d3d0c9fb2049e0ef33131be1b0881413915d35df0d03dbc681369f1f4"
    state: "accepted"
  - id: "GRV-018709"
    sha256: "4eac10920fdbb95bf3104a35177ca384e647e20a79be35d978d450b1b7c4aeef"
    state: "accepted"
  - id: "GRV-018721"
    sha256: "3f7402b5a3322f61f30566352b9f22d97a2bf4b2de4b61685aa609edfff1a943"
    state: "accepted"
  - id: "GRV-018726"
    sha256: "5cac72ff08b5b7563ce9130f046257b28710587be5f3073668cea59a967e399a"
    state: "accepted"
  - id: "GRV-018790"
    sha256: "1f7afb2797421abaf7686b314fb71e69e3861a492c7aa80eb5689c5757408586"
    state: "accepted"
  - id: "GRV-018979"
    sha256: "e1a170d61e650a9a1dec4e5994262a6da8eced21b9fe5fc8e6fb9e1f74c424b0"
    state: "accepted"
  - id: "GRV-018985"
    sha256: "e4801b547f964cf4f6ca227219e446b4e99b53a9f6943614df253baaeee37e1c"
    state: "accepted"
  - id: "GRV-018994"
    sha256: "14da5ea6fbd18a3e7ba896770f7771e6fefcd0b4bd409825cff57683fd236692"
    state: "accepted"
  - id: "GRV-019029"
    sha256: "040c24b8fe9b603291580c13a95a0ba4d01c370e946a5eca63e878ead4ef298a"
    state: "accepted"
  - id: "GRV-019037"
    sha256: "358c07846710f0473902fd8f04f22f85f9770c26884d5820423e0f60349cfe66"
    state: "accepted"
  - id: "GRV-019049"
    sha256: "0731fd866a44cf53fbffa099bbfb66e340d8ec6f588f6c0ee70d036f4091061e"
    state: "accepted"
  - id: "GRV-019061"
    sha256: "da9fb4efecb79f3317bf8876e2053f4498a4c03b6304ea4708d9280f37a81de4"
    state: "accepted"
  - id: "GRV-019168"
    sha256: "1a7233fee01c976d2530f6761026246752efe00180093c2dc3c8eec93f96edbe"
    state: "accepted"
  - id: "GRV-019343"
    sha256: "223bbd2653104a2a831dd246127712202b551b5ace8faea37f92f69cc2487ca8"
    state: "accepted"
  - id: "GRV-019619"
    sha256: "ec21fd26695e77e3bc8e8c05e603db28273b22017179d33454794f2569c49740"
    state: "accepted"
  - id: "GRV-026995"
    sha256: "105cd6ff90331684a3bc789de5d1d18e3df48524eaa6a094cf0a027a18dbfa5f"
    state: "accepted"
---

## Scope

This digest synthesizes the 40 member records that TASK-911338 assigns to this shard. All are graveyard null results at baseline R1 (`SHRINCS/shrincs-bip` commit `4a01ad55578d83931ffa4b29f6a8931691725a12`; `impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`; `SHRINCS.md` blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`), refreshed at baseline R4. The R4 implementation pin (`aba7b302`) carries the same `impl/shrincs.py` blob, so the reference line numbers below hold at R4 as well; no member tests the R4 specification text or a pinned port directly. The membership is the same as in the previous version of this digest. The target is the task's target, [COD-bip-impl-r1-utilities]: 24 members link to it with `about`. Sixteen members link to [COD-bip-impl-r1-tweaked-hashes] (GRV-003004 links to both), so that node is listed as a second target; the previous version named only the tweaked-hash node. [GRV-026995] links only to its own task and to the record it refines.

**Member states.** 38 members are `accepted`. [GRV-002810] (fixed-width accumulator wrap thresholds for `base_2b`) and [GRV-002977] (Python `bool` and negative integers in `base_2b` and the chain helpers) are now `superseded-by-finding` in the live record graph. The previous version recorded both as `rejected` with the basis given as an automatic designation and the reason absent from the repository; the reason is now on record, as the two findings named under `## Confirmed discrepancies`. Both member files also changed since that version, so their fingerprints moved (`abf96eec…` to `496da0ad…`, and `2b724bd3…` to `31d9a226…`) while the other 38 carry over unchanged. They stay in `records` because the task's input root includes them, but nothing in `## Verified invariants` cites them, so no statement there depends on either claim. With those two states and fingerprints the 40 `(id, sha256, state, severity)` tuples reproduce this task's `inputs_merkle_root` (`c3c45572…`); the previous root (`80938e1d…`) corresponds to their earlier fingerprints and `rejected` states.

**Changes in this refresh.** This version was produced under TASK-921823; the `authors`, `task` and `lease` fields keep the values of the version that created this digest, which only an author of the record may change. The two inputs that moved are [GRV-002810] and [GRV-002977]: both changed state from `rejected` to `superseded-by-finding` and both changed content, which is what moved the input root from `80938e1d…` to `c3c45572…`. The membership is unchanged, and no statement under `## Verified invariants` cited either record, so nothing there needed withdrawing. What changed is the account of those two claims: the superseding findings are now named and summarized under `## Confirmed discrepancies`, the boundary bullet reports what each finding contests rather than only that the members were rejected for an unrecorded reason, and the open question the previous version posed is answered and replaced by the narrower question of whether those findings are upheld.

The narrower wording adopted in the previous version is kept and is not re-derived here: two reviews of that version (`REV-007914`, `REV-007915`, both valid-narrower) established that the width-five sum tests do not detect a stale count of 32 digits, that all ten FORS indices *can* change under a reversed bit order but need not, that the 24 pending bits at bit 104 apply only to a reader that prefetched 16 bytes, that the fixed `concat` lists span 5 to 35 elements, that the 482 temporary comes from the WOTS+C target derivation rather than the refill loop, and that a changed `sl_root` gives a different stateful `R` only up to an HMAC collision. That version also removed two statements resting only on those members, the unsigned wrap sets and the `bool`-handling claim; they stay out.

**Method.** The 40 fingerprints and the input root were recomputed with the checker's own definitions rather than a reimplementation of them: `recordContentSha256` over the path, the JSON of the sorted top-level front matter and the body, and the root as SHA-256 over the sorted `id|sha256|state|severity` lines. The computation returns `c3c45572…`, equal to this task's declared `inputs_merkle_root`, over 40 members with none missing and with 38 `accepted` and 2 `superseded-by-finding`; the recorded root of the previous version reproduces as `80938e1d…` from its own fingerprints and states. The two changed records and the two superseding findings were then read in full from `main`, and the review index was checked for both findings, neither of which has one. Each finding's central claim was then checked first-hand rather than taken on report: the chain-helper claim against the pinned `impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b` by reading the two helpers and their single assertion, and the accumulator claim by recomputing the peak live width `b + 8 - gcd(b, 8)` over `b` from 1 to 80 against both unsigned and signed word widths. No reference code was executed for either check. The statements carried over from the previous version rest on the member records as cited there and were not re-derived for this refresh, which changes no claim under `## Verified invariants`. Measurements, enumerations and script output are attributed to the record that reported them; no upstream or contributor code was run for this digest.

## Confirmed discrepancies

No member of this shard is a finding record, and every member is a null result whose author found no defect in the R1 reference for the property tested. This shard therefore confirms no discrepancy of its own in the R1 utilities or tweaked hashes.

Two members are now superseded by findings. Neither finding carries a review, so neither is verified by the project. This refresh checked each one's central claim directly against the pinned R1 reference, because a changed input calls for a fresh check of its conclusions, and reproduces both:

- [FND-065080] reports that the generic overflow analysis of [GRV-002810] is incomplete above word size and at the signed endpoints. Reproduced. With the peak live width `b + 8 - gcd(b, 8)`, an unsigned 32-bit accumulator wraps for `b` in {27, 29, 30, 31} and for every `b` at or above 33, so the recorded set stops at 31 and omits the whole tail from 33; the unsigned 64-bit case likewise omits every `b` at or above 65. `b` of exactly 32 and 64 do not wrap their own unsigned widths (peaks 32 and 64), which is why they are absent from the unsigned sets, but both do wrap the signed widths, whose thresholds begin at 25 and 57 as the record itself gives them. The finding's statement of no direct defect also holds: the reference calls `base_2b` only with `b` of 4 and 13, whose peaks are 8 and 20 bits.
- [FND-065082] reports that `wots_tw_chain_iter` and `wots_c_chain_iter` accept `start == stop`. Reproduced at the pinned `impl/shrincs.py` blob: each helper carries exactly `assert start <= stop < 2**WOTS_TW_CHAIN_BITS` (respectively `WOTS_C_CHAIN_BITS`), both constants being 4, and no assertion on the sign of `start`. A negative equal pair passes that assertion, since `-1 <= -1 < 16`, and `range(start, stop)` is then empty, so the loop body never runs and neither `F` nor the address constructor is reached; the helper returns `node` unchanged. This contradicts the statement of [GRV-002977] that negative values fail loudly in these helpers at `to_bytes`, which is never reached on that path. The finding's statement that no public entry point supplies such arguments is outside what this check covers.

Both are claimed `medium` by their finders. The reproductions above are this digest's own static reading at the pin and do not substitute for the project's review of either finding.

## Verified invariants

Unless a bullet says otherwise, each statement holds for the pinned R1 reference with inputs that meet the R1 Value Types annotations, rests on static reading in the cited record, and says nothing about ports.

### Tweaked-hash separation, address serialization and truncation

- Under R1, with in-range field values: the six tweaked hashes have pairwise distinct SHA-256 input lengths, namely `F` 102, `H_grind` 116, `H` 118, `T_k` 246, `T_sf` 598 and `T_sl` 646 bytes. Each begins with the 16-byte seed and 48 zero bytes. Their address type bytes are also distinct, except that `F` and `H` both accept `ForsTree` (type 3). [GRV-018985]
- `T_sl`, `T_sf` and `T_k` share one hash body. Byte 9 of the 22-byte address separates them (`WotsTwPk` 1, `WotsCPk` 17, `ForsRoots` 4), as do their 560-, 512- and 160-byte payloads. [GRV-018721]
- Within type 3, `F` is called only at tree height 0 on a 16-byte leaf value. `H` is called only at heights 1 to 13 on a 32-byte child pair. This holds in both the signer's `fors_node` and the verifier's `fors_pubkey_from_sig`, so no `ForsTree` address or payload length reaches both. [GRV-019343]
- `F` and `PRF` both hash 102 bytes, so their lengths do not separate them; their address types do. `F` accepts types {0, 16, 3}, while `PRF` accepts {5, 21, 6}; both the annotated classes and the serialized type bytes are disjoint. [GRV-019061] [GRV-018979]
- `Address.pack` always produces 22 bytes: height (1), index (8), type (1), then three 4-byte words. It is injective for all 12 address classes whenever each field meets its `UInt` bound, and the 12 type constants are distinct. `WotsCPrf` packs shape and depth into `word1` with a maximum of `0xFFFF0000`. Python does not enforce the annotations when an address is built; an out-of-range value meets the `to_bytes` assertion instead. [GRV-018994]
- `H_grind` hashes only the first 10 address bytes: height, index and type `SF_WOTS_C_GRIND` (22). The 12 dropped bytes are the three payload words, which `WotsCGrind` always leaves at zero, so the slice loses no field. After the cached seed block its input is 52 bytes, so each attempt fits one compression. [GRV-018979] [GRV-018994]
- All six tweaked hashes return digest bytes 0 to 15. Bytes 16 to 31 have no consumer, and the 32-byte message hashes compute fresh digests rather than reusing a tweaked-hash output. [GRV-018790]
- `F` and `H` carry no runtime length assertion. Their `Bytes[16]` and `Bytes[32]` inputs are caller preconditions under the R1 Value Types rule. The record notes that a direct call with a wrong length goes straight into SHA-256, while the public entry points fix the wire lengths first. [GRV-018483]

### SHA-256 block layout and the H_grind counter

- From the SHA-256 initial state, `T_sf` (598 bytes) takes 10 compressions and `T_sl` (646 bytes) takes 11. With the 64-byte seed block cached, they take 9 and 10, and the encoded bit lengths stay 4,784 and 5,168. [GRV-019049]
- `T_k` hashes 246 bytes in four blocks, three after the cached seed block. The last block holds 54 data bytes, `0x80` at offset 54, one zero byte at 55 and the length 1,968 bits (`0x7b0`) at 56 to 63. The record's own compression check and the R1 cost model agree on three online compressions. [GRV-019168]
- `H` (118 bytes) puts 54 data bytes in its second block, `0x80` at 54, a single zero at 55 and the length 944 (`0x3B0`) at 56 to 63. `F` (102 bytes) puts the address at offsets 0 to 21 of its second block and its input at 22 to 37, then `0x80` at 38, 17 zero bytes and the length 816 (`0x330`). In every case a cached seed midstate still counts its 512 bits in the length field. [GRV-019029] [GRV-019037] [GRV-019168]
- The `H_grind` input is 116 bytes. In its second block the address takes offsets 0 to 9, the digest 10 to 41 and the eight zeros 42 to 49. The two-byte big-endian counter takes 50 and 51 (absolute bytes 114 and 115), which is the low half of word 12 with a zero upper half, and padding starts at 52. The verifier decodes the counter with the same big-endian reader. [GRV-018726] [GRV-019619]
- For a fixed seed, leaf and digest the signer tries counters 0 to 65,535 in ascending order and keeps the lowest one whose digits sum to 240. If none works it returns `WotsCGrindExhausted` before deriving any chain value, and `fxmss_sign` and `shrincs_sign` pass that error up. The specification puts the chance below `2^-1450`, assuming independent uniform outputs. Retrying the same inputs fails again, and a committed state slot stays spent. [GRV-018709]
- R1 refuses a counter of `2^16` or more and a leaf index of `2^64` or more at `to_bytes`. The record's runs saw `AssertionError`, and `OverflowError` under `-O`. In a hypothetical port whose `to_bytes` wraps, no hash input changes length or type byte, so aliasing stays inside one function and one field. Counter `c + 2^16` rebuilds counter `c`'s input. Index `i + 2^64` rebuilds leaf `i`'s randomizer and digest, which reuses that leaf's one-time key for a new message. [GRV-003363]

### Helper preconditions and reachable argument bounds

- Eleven of the twelve `concat` call sites receive constant-length lists of 35, 32, 9, 5, 13 or 10 elements. The twelfth, the authentication path in `fxmss_sign`, has 1 to 255 entries. Three guards keep it non-empty: the entry assertion in `fxmss_sign`, the depth-zero `Err` in key generation and signing, and the assertion in leaf selection. `sum` sees only 32-element digit lists. All of this holds on every reachable R1 signing and verification path. [GRV-002720]
- The only depth-dependent `to_bytes`/`from_bytes` width is the stateful leaf index. Signing and verification reach it only for leaf depths 1 to 255, so its width is 1 to 8 bytes. Depth 0 is refused by plain `if` checks that survive `python -O`. On the verifier, indicator 255 selects the stateless branch before any width is computed. `H_msg_sf` and `PRF_msg_sf` always hash an 8-byte index. [GRV-003439]
- A forced depth-0 signature (all guards removed) would be 531 bytes with indicator `0xff`. Every R1 verifier sends it to the stateless branch, which rejects its 530-byte remainder because it is not 5,776 bytes. [GRV-002720] [GRV-003439]
- `hmac_sha256` receives exactly two key lengths: 16 bytes from `PRF_msg_sl` and 64 bytes (`sk_prf` plus 48 bytes of `0xFF`) from `PRF_msg_sf`. Both are built from a fixed 16-byte slice of the secret key, and both calls are signer-only. `replicate` and `zeros` assert a non-negative count, so a key over 64 bytes would stop in `zeros` before `xor`. [GRV-003004]
- `base_2b` is typed `x: bytes` and all six R1 callers pass bytes, so each refill adds a value from 0 to 255. An integer element of 256 or more would corrupt a digit (with `b = 4`, `x[0] = 256` yields 16), but no R1 caller can supply one. [GRV-003404]
- The cost of `base_2b` depends on `out_len` alone: it allocates the output list and loops `out_len` times, reading zero bits past the end of `x`. All six R1 call sites pass constants (32, 32, 3, 32, 10 and 10). The record also reports a linear timing and memory series from its own local run. [GRV-003177]

### base_2b input lengths, refill schedule and accumulator width

- At R1 the zero-fill branch is never taken, because every call site passes exactly enough bytes. The WOTS-TW message and the WOTS+C `H_grind` output are 16 bytes, the alternate checksum is 2 bytes and the FORS digest prefix is 17 bytes. The `Bytes[n]` annotations are inert, so this rests on exact-length construction by the callers. [GRV-003134] [GRV-005349]
- Both WOTS message calls consume all 128 bits. FORS consumes bits 0 to 129 of its 17 bytes and leaves the low six bits of the last byte unused. The primary WOTS-TW mapper computes its checksum digits with shifts. Only the alternate mapper, which R1 never calls, passes the checksum through `base_2b`. [GRV-005349] [GRV-002749] [GRV-003582] [GRV-003134]
- `b = 0` and `out_len = 0` fail the entry assertions before the output list exists. On the FORS shape (`b = 13`, `out_len = 10`) the per-digit refill counts are 2, 2, 1, 2, 2, 1, 2, 1, 2, 2, which sum to 17 bytes. The refill requests are 13, 10, 7, 12, 9, 6, 11, 8, 13, 10 bits, and at `b = 4` they alternate 4 and 0. [GRV-003582] [GRV-006028] [GRV-005780]
- The byte-read pattern repeats every `8 / gcd(8, b)` digits, so it repeats every eight digits (thirteen bytes) at `b = 13`. Before each extraction the buffer holds between `b` and `b + 7` bits. [GRV-005780]
- The largest ceiling-division temporary in R1 is `480 + 2 = 482`, from deriving the WOTS+C target `ceildiv(480, 2) = 240`. The refill addition peaks at `13 + 8 = 21`. [GRV-006028]
- Before extracting digit `i` the loop holds `b + ((-i*b) mod 8)` live bits, peaking at `b + 8 - gcd(b, 8)`. The four-bit calls refill only an empty accumulator, so they peak at 8 bits. The FORS widths run 16, 19, 14, 17, 20, 15, 18, 13, 16, 19, so they peak at 20: a 32-bit accumulator suffices and a 16-bit one does not. [GRV-007602] [GRV-002749]
- An eager-refill port that refills whenever fewer than 8 bits are buffered behaves differently. With an 8-bit accumulator it zeroes odd digits 1 to 29 at the `H_grind` site. Under the record's uniform model a counter then reaches 240 with probability about `1.0e-12`, or at most about `6.7e-8` over all `2^16` counters. Such a signer almost always fails to sign; it does not produce bad signatures. [GRV-002749]
- If any start `0 <= r < b` is allowed, every width can end a refill with seven extra bits. A run from zero reaches at most `8 - gcd(b, 8)` extra bits, so only odd widths reach seven. [GRV-002976]
- No buffered bits carry between R1 calls. For a one-pass decoder paused after `k` of the ten FORS digits (a model; R1 has no resume operation), the data bits still needed are 3, 6, 1, 4, 7, 2, 5, 0, 3, 0, at most seven after the fifth digit. [GRV-002871]
- After eight FORS digits the next logical bit is 104. R1's demand-refill loop has then loaded 13 bytes and holds no pending bits; it holds 3 after nine digits and 6 after ten. A reader that prefetched 16 bytes would instead have to keep 24 bits at the same logical position. [GRV-006984] [GRV-002871]
- For byte-aligned widths of 8, 16 and 24 bits, which no R1 call site uses, a partial final word keeps its available bytes at the high end and fills the low end with zeros. R1 has no separate aligned branch. [GRV-003175]

### base_2b bit order and diagnostic inputs

- Read each byte low bit first and place the first bit at the low end of a four-bit digit: adjacent digits are exchanged, which preserves every WOTS+C sum. Placing it at the high end also reverses the bits of each digit. Then only about 4.95% of the strings that give 240 under R1 still give 240. [GRV-004520]
- For FORS, both alternatives can change all ten indices on a single input, but need not. All ten agree with R1 on `2^70` strings (first bit placed high) or `2^12` strings (placed low). All ten differ on about 97.14% or 99.88% of 17-byte strings. The R1 specification and reference agree on the bit order. [GRV-004520]
- The tenth FORS index takes the low three bits of byte 14, all of byte 15 and the top two bits of byte 16. Over all `2^19` endings, swapping bytes 15 and 16 changes it in 255/256 of cases. Dropping or mis-shifting the three carried bits changes it in 7/8, and reading the window one bit later changes it in 8191/8192. [GRV-004306]
- With any repeated-byte input, indices 0 and 8 agree, and so do 1 and 9. The 17 consecutive bytes `81` to `91` (hex) give distinct values at all 124 in-bounds 13-bit starts. Single set bits at positions 39 and 64 isolate the one-bit edge contributions of indices 3 and 4. [GRV-002809]
- Consider a mask that keeps six of the seven residual bits after five FORS digits while the width counter stays at seven. It clears the top bit of index 5 (zero-based) on exactly half of the 32,768 local cases and leaves indices 6 to 9 unchanged. [GRV-005903]
- Synthetic widths only (R1 uses width four): at width five, 128 bits fill 26 digits. Four inputs separate nine sum predicates, including truncation to 25 digits. Keeping a stale count of 32 appends six zero digits that no sum check can see, so the digit count has to be checked directly. [GRV-007079]
- One synthetic `H_msg_sl` digest gives a distinct 13-bit value for each of 268 candidate read positions and carry states at the FORS tail. It also tells clearing the three carried bits apart from dropping their count. [GRV-006984]

### Stateful randomizer binding

- In `shrincs_sign` the stateful bound message is `0x00 || len(ctx) || ctx || sl_root || message`. `PRF_msg_sf` keys HMAC with `sk_prf` and 48 bytes of `0xFF` over `pk_seed || leaf || bound message`. Any change to `sl_root` therefore changes the HMAC input, so the stateful `R` differs unless HMAC-SHA-256 collides on those inputs. This rests on static reading and contradicts a claim of a tag-invariant stateful `R` in a non-member record. [GRV-026995]

## Unverified boundaries

- **Claims carried only by superseded members.** [GRV-002810] gives exact unsigned wrap sets for a fixed-width `base_2b` accumulator: `b` in {27, 29, 30, 31} for 32 bits, {59, 61, 62, 63} for 64 bits, and signed thresholds from 25 and 57. No accepted member in this shard checks these sets, and [FND-065080] reports the enumeration incomplete above word size and at the signed endpoints, so the sets should not be read as exhaustive. The peak formula and the R1 peaks of 8 and 20 bits rest on [GRV-007602] and [GRV-002749] instead, and neither depends on those sets. [GRV-002977] says that a Python `bool` acts as 0 or 1 in `base_2b` and the chain helpers, that negative values fail loudly (in the chain helpers only at `to_bytes`, because `start >= 0` is not asserted there), and that no public input can deliver either. It gives its argument only in front-matter fields. Only the `base_2b` entry assertions are confirmed elsewhere ([GRV-003582], [GRV-005780]); [FND-065082] reports a counterexample to the chain-helper half, namely `start == stop`, which returns before `Address.pack` and so does not fail at `to_bytes` at all. Both claims now rest on reported findings rather than on an accepted check.
- **Records disagree on the depth-0 caveat.** Both [GRV-002720] and [GRV-003439] find a forced depth-0 signature rejected through the stateless indicator. [GRV-002720] reads the `SHRINCS.md` caveat as giving a different reason (falling below the minimum size) and asks in a follow-up whether it should name the indicator collision. [GRV-003439] treats the same caveat as agreeing. This digest does not settle which reading is right.
- **Records differ on the purpose of the `H_grind` zero bytes.** Both place the counter at offsets 50 and 51. [GRV-018726] observes that the eight zeros keep the counter's offset modulo four and change only which data share its word, and that the input would fit one block without them. [GRV-019619] describes them as fixing the counter at the end of the block. Both sides are kept.
- **Ports and R4.** Every member checks the Python reference at R1. A C or Rust port can differ in several ways the records discuss: a caller-chosen `base_2b` `out_len` ([GRV-003177]), silent zero-fill on short input ([GRV-002720], [GRV-003134]), an over-long HMAC key outside the contract ([GRV-003004]), a wrapping `to_bytes` ([GRV-003363]) or an eager-refill accumulator ([GRV-002749]). These are modelled or hypothetical here. No member tests a pinned port or the R4 specification text directly.
- **Record-reported executions.** These are attributed and not reproduced here: the timing series in [GRV-003177], the reference runs and wrapped copy in [GRV-003363], the compression check in [GRV-019168], the accumulator script in [GRV-002749], the 33,086-case enumeration in [GRV-003439], the overlap counts in [GRV-007079] and [GRV-004520], the 268-label lookup in [GRV-006984] and the sweeps in [GRV-002976] and [GRV-005780].
- **Open question.** The previous version asked whether the unsigned wrap sets and the `bool` and negative-start behaviour of the chain helpers hold, and whether a fresh check of exactly those claims would close it. Two such checks now exist and both answer no as stated: [FND-065080] against the wrap sets and [FND-065082] against the negative-start claim. Neither is reviewed, and this refresh reproduces both central claims at the pin (see `## Confirmed discrepancies`), so what remains open is narrower still: not whether the claims hold, but whether the project upholds the two findings that carry them. If they are, the `start >= 0` precondition of the chain helpers is unasserted in the reference and the wrap enumeration needs the omitted `b` ranges; if either is refuted, the corresponding member claim returns to standing. A related open point is unchanged: whether `SHRINCS.md` should name the indicator collision in its depth-0 caveat and state that `hmac_sha256` omits the long-key branch on purpose ([GRV-002720], [GRV-003004]).
