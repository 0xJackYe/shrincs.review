---
id: "DIG-core-protocol-0011"
type: "web-digest"
title: "Core protocol digest: WOTS+C grinding hash (H_grind) framing, domain separation, and security bounds"
summary: "Synthesizes 40 accepted null-result records on reference WOTS+C grinding hash H_grind: 116-byte SHA-256 layout and counter placement, 10-byte WotsCGrind ADRS framing, leaf and root binding, constant-sum-240 entropy and preimage resistance, multi-target isolation, and caching/batching invariants."
authors: [18007747]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R4"
license: "MIT"
stratum: "core-protocol"
task: "TASK-910112"
lease: "LSE-048496"
targets:
  - "COD-bip-impl-h-grind"
  - "SPC-h-grind"
  - "COD-bip-impl-wots-c"
  - "SPC-wots-c"
  - "CON-hash-function"
  - "COD-bip-impl-r1-prfs-and-message-hashes"
  - "COD-bip-impl-r1-tweaked-hashes"
  - "COD-bip-impl-r1-addresses"
  - "SPC-adrs"
  - "CON-adrs"
  - "SPC-implementation-notes"
  - "SPC-performance"
themes:
  - "h-grind"
  - "wots-c-grinding"
  - "constant-sum-filter"
  - "domain-separation"
  - "sha256-block-layout"
  - "multi-target-isolation"
inputs_merkle_root: "a2168cbee2a91e28253f69c83cf47857cfa77f20a18fb7b3e831e3eab322fe68"
records:
  - id: "GRV-002836"
    sha256: "1fdb12f99f7119baaa063c2011f23aed5aede889cf7a92c729c4384eb4f9a94f"
    state: "accepted"
  - id: "GRV-002848"
    sha256: "6aec88bb0440103e0fac8a013a5f5c25e6416d8e0d7f3ac2f946ba0fae99f96f"
    state: "accepted"
  - id: "GRV-002912"
    sha256: "e9a328a18706b1bb97afe4bf882c775f64099c46a7649a28891bf917f693fb12"
    state: "accepted"
  - id: "GRV-002935"
    sha256: "0abae8282491c6cc041d315c5e44fa191f9f13a81a01f1701581dab1620b8f01"
    state: "accepted"
  - id: "GRV-003063"
    sha256: "6d4ab960752d96d45361a0b89897e52ee63a80c3a91a703afbe5721a38af2ae6"
    state: "accepted"
  - id: "GRV-003065"
    sha256: "cb54cba254b16037c80ac12b0ad51eed9a596ff26eb3c8a7182b6513d65733b7"
    state: "accepted"
  - id: "GRV-003096"
    sha256: "4c29dbe27e5137b3b1460a47b49fc2071527527ae005018f875ccfbfadd72577"
    state: "accepted"
  - id: "GRV-003114"
    sha256: "72a367fe480947ce2366e1f79663b3886836309a87ff50434489cb93820e3276"
    state: "accepted"
  - id: "GRV-003148"
    sha256: "3181992f01ba70d2c8e21ba2d00e5f882b7998d225677f51b69e4a42cecd29c0"
    state: "accepted"
  - id: "GRV-003174"
    sha256: "4ac56ae6d495e16683c71df037a5ee2bbc60ca5772bef8c10abca5e0cb6fef09"
    state: "accepted"
  - id: "GRV-003183"
    sha256: "23a8745da09b49aeaccd890a0d4ffecbf07d1ffc088f81e837eef61ac72d5f76"
    state: "accepted"
  - id: "GRV-003243"
    sha256: "9a078c7f6049728bab40f7fb05d6bdabcea5096254e1565cbbb3a7a169789de8"
    state: "accepted"
  - id: "GRV-003301"
    sha256: "bf53443b250c27fe3c59c531643a42fb1901ddc85625897670c280a5e2ca79cb"
    state: "accepted"
  - id: "GRV-003315"
    sha256: "2d95645a422ebbe3f9dd6aba5f1bfee01008e0266bbdc5a0001bf910ec1ac3e6"
    state: "accepted"
  - id: "GRV-003333"
    sha256: "ae21637280d62b3d9aa2937c910c7c7909e5a41c9260340147b5fc769f8e5d91"
    state: "accepted"
  - id: "GRV-003339"
    sha256: "7c8614a41e7e37f102eaf3e422588aae39ac22a9242ea1b2c251c15f7f187852"
    state: "accepted"
  - id: "GRV-003418"
    sha256: "8d4ffa7f0708eb280653f86b03f4aec9d4ec8def2cfcafe430de3733c317dcd1"
    state: "accepted"
  - id: "GRV-003452"
    sha256: "3a234273d1a60437fce2d20cee0f70c6bf852ea6b0676b80952ced1ec996f126"
    state: "accepted"
  - id: "GRV-003459"
    sha256: "dc85c0093874e0695e113f84faef2a573ade6cadeb17fcfbb3c3bf6f0647ba0a"
    state: "accepted"
  - id: "GRV-003486"
    sha256: "53b02f3579b877f7aea3ba5c3dc1f7b2f9e1befd822eb5ed43d4cb0f3214cc61"
    state: "accepted"
  - id: "GRV-003513"
    sha256: "0d12ed79104228c7c91cdbdeeec06269239b5c0b1d7f27dd1e46a7e4a749b5dc"
    state: "accepted"
  - id: "GRV-003527"
    sha256: "d7bde9d63390f86a44e946c5a21d77e0b539a3fbd0ac272614bfc03e6bc00e21"
    state: "accepted"
  - id: "GRV-003544"
    sha256: "c2c68bbd66704bf888ac627f574bb9373d300acf22a07d0da6a9e2ce4cc399f7"
    state: "accepted"
  - id: "GRV-003592"
    sha256: "c4c9883f7a3b4d3accf859f03dbb6ebd48b54125683b3f564acb8de1f120c83a"
    state: "accepted"
  - id: "GRV-003606"
    sha256: "b3c5635de9bd847286b4b368a16f7249de5a1321612eef0afc9db93b0d26af50"
    state: "accepted"
  - id: "GRV-003607"
    sha256: "86d1e85cb6b54d9b789d99943a0598e8c5a02e29a425a83daf4e25f57daf9963"
    state: "accepted"
  - id: "GRV-003626"
    sha256: "2b0ad697a0fa922244eb102441b70aec7ce50ea92a2c2fd48bd0fb559b23e650"
    state: "accepted"
  - id: "GRV-003640"
    sha256: "d76a27b665489dbd7bd91e9ef69822924011c7787c93897b4b202d34dfac6f5f"
    state: "accepted"
  - id: "GRV-003644"
    sha256: "0a69d63d865cd7802bea0b92e8e1398ec0344e8765a1ba3fcc43fd6b8c65e5e9"
    state: "accepted"
  - id: "GRV-003652"
    sha256: "2bfbad70ce36bdcf47a8e5138e5b8349dcca9c63fa7323588f61d83550065aeb"
    state: "accepted"
  - id: "GRV-003671"
    sha256: "e9d8c38ed076efc36096baa24f62df77118b17aa035c43e71c2735326efea0c2"
    state: "accepted"
  - id: "GRV-003679"
    sha256: "81d0b6ce51aa527c939699febde6c9ec2ebc4411ab18de73938c002041d5c3cd"
    state: "accepted"
  - id: "GRV-003690"
    sha256: "13c682c91809f99fce0b2412dec7ea6f0559d348d93c9a619ece1fe4e512be9b"
    state: "accepted"
  - id: "GRV-003694"
    sha256: "1a06df84ab33595814b569e18d5b51153e5524dac2bdef2132f592c72175304b"
    state: "accepted"
  - id: "GRV-003731"
    sha256: "1a33bd2326b31f27033c68427890f43fa10112a60074f0364f7b6eb4abb9996a"
    state: "accepted"
  - id: "GRV-003745"
    sha256: "65ab6ee2735629b293ce7f145b6e5f492cd612ff1b166a7bfe570fede0360962"
    state: "accepted"
  - id: "GRV-003910"
    sha256: "84eaf0ccdddbbd75cbb18a99d722ae71483bfd040d5cb29989ed248489b08167"
    state: "accepted"
  - id: "GRV-003984"
    sha256: "c45c94ece8e49ee6fcdeb35b03d4ead8b01fd24c19cd3ccca2b6ebfac6a56bdd"
    state: "accepted"
  - id: "GRV-004071"
    sha256: "ff8adfa19f6e03e899d8410fd1a00a68161b632cb2911dc4856d2f7cf9d3d82f"
    state: "accepted"
  - id: "GRV-004149"
    sha256: "8570b15eb61c224312242b1e7d5ed4969c18325ce5d0253a35e1421e55b67915"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-h-grind"
  - type: "about"
    target: "SPC-h-grind"
  - type: "about"
    target: "COD-bip-impl-wots-c"
  - type: "about"
    target: "SPC-wots-c"
  - type: "about"
    target: "CON-hash-function"
  - type: "about"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "about"
    target: "COD-bip-impl-r1-tweaked-hashes"
  - type: "about"
    target: "COD-bip-impl-r1-addresses"
  - type: "about"
    target: "SPC-adrs"
  - type: "about"
    target: "CON-adrs"
  - type: "about"
    target: "SPC-implementation-notes"
  - type: "about"
    target: "SPC-performance"
---

## Scope

This digest synthesizes 40 merged `core-protocol` null-result records focused on the reference WOTS+C grinding hash (`H_grind` in `impl/shrincs.py`, [COD-bip-impl-h-grind]) and its surrounding WOTS+C constant-sum loop ([COD-bip-impl-wots-c], [SPC-h-grind], [SPC-wots-c]), address and tweaked-hash interfaces ([COD-bip-impl-r1-addresses], [COD-bip-impl-r1-tweaked-hashes], [COD-bip-impl-r1-prfs-and-message-hashes], [SPC-adrs], [CON-adrs], [CON-hash-function]), and implementation/performance guidance ([SPC-implementation-notes], [SPC-performance]).

Baseline note: all 40 member records evaluated baseline `R1` (`impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`), which remains byte-identical under `R4` (`PIN-R4-bip-impl`), preserving all reference code line citations while `R1` `SHRINCS.md` line numbers map to the corresponding sections of `R4` `bip-XXXX.md`. All 40 record SHA-256 digests were recomputed from merged repository files and reproduce `inputs_merkle_root` exactly.

## Confirmed discrepancies

- None — all 40 member records in this digest are accepted null-result graveyard records confirming specification conformance across `H_grind` framing, domain separation, and constant-sum security properties.

## Verified invariants

Unless noted otherwise, each invariant holds for the unmodified reference implementation (`impl/shrincs.py` blob `414ed01c`) using standard SHA-256 over the 116-byte `H_grind` input `pk_seed || 0x00^48 || adrs[:10] || digest || 0x00^8 || to_bytes(counter, 2)` truncated to 16 bytes, under honest one-signature-per-leaf stateful key usage.

### Input framing, 10-byte `WotsCGrind` truncation, and SHA-256 block layout

- **10-byte `WotsCGrind` ADRS prefix drops only zero bytes**: Because `WotsCGrind` carries no payload fields, bytes `10..21` of the 22-byte `ADRSc` layout are always zero, so truncating to `adrs[:10]` discards no active state and keeps the `H_grind` preimage at 116 bytes (2 SHA-256 blocks); a wrapper hashing all 22 `ADRSc` bytes stretches the preimage to 128 bytes (3 blocks), shifts the digest by 12 zeros, and fails cross-verification on 20,000 of 20,000 inputs [GRV-003096] [GRV-003486]. Reference helpers construct a fresh address object per hash call, preventing any payload fault in `WotsCPrf` or `WotsCPk` from perturbing `H_grind` or desynchronizing the counter [GRV-003333]. Because bytes `10..21` are excluded, a future shape encoding parameters only inside those 12 payload bytes would leave `H_grind` unchanged (two extra bytes could still fit in two SHA-256 blocks, but any such extension would need explicit verifier structure recovery because a leaf coordinate is shared across up to 256 prescribed shape/depth pairs) [GRV-003544].
- **Length-based and type-byte domain separation**: As complete SHA-256 inputs, `H_grind`'s 116-byte (928-bit) length is unique among all padded-seed calls—disjoint from `T_sf` (598 bytes) even if a `WotsCPk` type-17 address is passed or if a port moves the type byte past offset 9 [GRV-003065] [GRV-003910]. At the single-compression-call level under the shared Block-1 midstate, `H_grind`'s second block is final while `T_k`, `T_sf`, and `T_sl` have non-final blocks lacking length padding, so ADRS byte 9 (`type = 22`) provides the fixed block-level barrier [GRV-003745]. No `H_grind` second-block compression overlaps with any stateless branch call (types `0..6` or unpadded states); only the constant Block-1 setup on `pk_seed || 0x00^48` is shared [GRV-003640].
- **Word-aligned counter placement, endianness, and width variants**: Placing the 2-byte big-endian counter at bytes `114..115` (the low half of `W[12]`, moved by one full 32-bit word from `W[11]` when 4 zero bytes became 8) puts the counter at the latest word-aligned data position in Block 2, sharing 12 of Block 2's 64 SHA-256 rounds across counter trials [GRV-003301] [GRV-003418]. Widening a big-endian counter inside the fixed 10-byte `zeros(8) || counter` tail preserves all 65,536 R1 input strings verbatim, whereas narrowing that field to 8 bytes changes the total input to 114 bytes [GRV-003644]. Mixed-endian or variable-width counter encodings fail closed against R1 verifiers (matching only on the 256 byte-palindrome counters, `~1.5%`, or counter 0), whereas a fully little-endian port verifies against R1 (`128/128`) yet violates the smallest-counter `MUST` rule on `~98.6%` of signatures [GRV-003063] [GRV-003339].
- **Buffer immutability, incremental-hash discipline, and exhaustion signaling**: Reference `impl/shrincs.py` performs no in-place writes into caller-supplied `bytes` or `bytearray` inputs (all 17 in-place operations target local variables) and allocates a fresh `bytes` digest per `H_grind` call [GRV-003114]. Copying and restoring a pre-hashed incremental SHA-256 context reproduces R1 bit-for-bit, whereas mutating one context in place accumulates prior counter tails and fails verification on `~98.477%` of signatures [GRV-003592]. Grind exhaustion returns typed `Err(WotsCGrindExhausted)` before any `to_bytes(counter, 2)` call—no `-1` sentinel reaches counter encoding in Python or pinned ports, and even emitting `0xFFFF` would fail verification because counter `65535` already failed the constant-sum check [GRV-003513].

### Caching, batching, prefix checks, and output truncation

- **Cross-leaf midstate reuse and batch savings**: For one key, the first 64 bytes (`pk_seed || 0x00^48`) remain constant across all leaves, while at least one of the next 10 ADRS bytes changes at every adjacent leaf step—including the final two UXMSS leaves, which share height and differ in index [GRV-002848]. Reusing a cached `pk_seed` midstate halves SHA-256 compressions in `H_grind`, `F`, and `H`, saving 48.83% of full from-scratch verification work across 256 depth-8 signatures (or 0.38% if per-signature seed reuse is already enabled) [GRV-004149]. A cached minimum counter is valid only for the exact `(adrs, digest)` tuple; probing a stale counter first on a fresh tuple adds `~0.496` expected evaluations and yields a non-minimal passing counter roughly half the time [GRV-003607].
- **Exact constant-sum prefix completeness and 16-byte prefix uniqueness**: Every one of the 241 possible 8-byte half-sums has valid sum-240 completions (most common half-sum `~3%`), so an exact one-pass sum checker cannot reject any prefix before digit 17 [GRV-004071]. On a single SHA-256 output, the first 16 bytes, last 16 bytes, and XOR of halves can simultaneously satisfy sum 240 at the same counter (e.g., counter `42,143` on a synthetic test input) while producing distinct digit arrays; both the specification and reference code fix the first 16 bytes [GRV-003243]. Truncating `H_grind` to 15 bytes while retaining `base_2b` zero-fill still passes sum 240 in `1/75.6` counters with chains 30 and 31 fixed at digit 0, is rejected by R1 verifiers (`2^-8`), and still requires `2^120` work to forge [GRV-003984].

### Constant-sum entropy, preimage resistance, leaf/root binding, and multi-target isolation

- **Constant-sum-240 alphabet size, second-preimage resistance, and counter batching**: Under uniform SHA-256 outputs, the sum-240 subset has exact size `N_240 = 2^121.962709` (`p = 2^-6.0373`), and the conditional distribution of an accepted 16-byte word is independent of the first qualifying counter index [GRV-002935] [GRV-003459]. Because conditioning shrinks the accepted alphabet by the exact factor `p` that it reduces draw acceptance, the expected hit rate for any fixed accepted label per raw `H_grind` draw remains `2^-128`—preserving 128-bit classical and `~2^63.65`-query QROM (NIST Category 1) third-party second-preimage resistance on par with WOTS-TW and FORS [GRV-002912] [GRV-003606]. Sweeping all `2^16` counters per message amortizes `H_msg_sf` for a constant-factor compression speedup of `3.9998x`–`4.9997x` (`~2` bits) without reducing the `~2^128` expected `H_grind` trials needed against a signed target [GRV-003315] [GRV-003694]. Finding two qualifying `(M, cnt)` pairs with identical WOTS+C chain digits at one leaf requires a signer controlling `R` to perform `~2^67.25`–`2^67.52` raw `H_grind` calls (higher than `2^64` due to the sum-240 filter; different counters still bind each signature solely to its own message, while equal counters correspond to the already-tracked BUFF MBS property in `FND-000020`) [GRV-002912] [GRV-003148].
- **Triple leaf binding, root commitment, and proof-level tweak distinctness**: Every `H_grind` call binds the signing leaf in three places—its 10-byte ADRS prefix, the 32-byte `H_msg_sf` digest, and `R`—so distinct leaves signing one message never share an `H_grind` input (verified across 129 leaves of two keys) [GRV-003452]. Hardcoding `(0, 0)` in `WotsCGrind` fails cross-verification (`0/9`) without allowing counter transfer between leaves because `H_msg_sf` already makes digests leaf-specific [GRV-002836]; nevertheless, retaining the leaf inside `H_grind`'s ADRS prefix is essential for the pinned FXMSS security proof, where Claim 4.3 (Theorem 4.2) queries the `S-TCR(Prop)` oracle once per signed leaf and requires pairwise distinct tweaks [GRV-003731]. Neither `sf_root` nor `sl_root` enters `H_grind` directly outside `H_msg_sf`'s 32-byte digest, which commits to both roots; a tampered cached `sf_root` therefore grinds with the usual geometric counter distribution (`1,024/1,024` runs) and fails under the true public key mostly at the constant-sum check (`1,007/1,024`) and otherwise at root verification (`17/1,024`) [GRV-003174] [GRV-003527]. Even if `sk_prf` is leaked, offline pre-grinding on fresh leaves achieves only a bounded grinding delay (`~1,800` counters per `2^40` candidates) or a steered digit vector, providing no forgery path without leaf reuse [GRV-003183].
- **Multi-target isolation across keys and `2^40` leaves**: `H_grind`'s 16-byte output is never a direct comparison target (only a constant-sum-gated chain-index derivation), so generic collisions across distinct tweaks yield no forgery advantage [GRV-003626]. A fresh 128-bit `pk_seed` blocks key-independent precomputed tables across all 319 prescribed structures (which share 65 first-leaf prefixes, none at `(0, 0)`) [GRV-003652]. Across `Q = 2^40` used leaves, each `H_grind` query targets strictly the single leaf encoded in its ADRS prefix (and computationally bound in `H_msg_sf`), maintaining `T / 2^128` success probability rather than `TQ / 2^128` and preventing cross-leaf counter-table transfer (probability `< 2^-112` for counter-only substitution); only removing both leaf bindings would drop exact-match cost to `2^(128 - log2 Q)` [GRV-003671] [GRV-003679] [GRV-003690].

## Unverified boundaries

- **Smallest-counter `MUST` verification across ports**: As [GRV-003339] highlights, a fully little-endian counter implementation passes R1 verification (`128/128`) while silently violating the specification's smallest-counter `MUST` rule on `~98.6%` of signatures; cross-implementation conformance tests must verify exact counter equality against reference vectors rather than relying solely on verify-only checks.
- **Leaf binding inside `PRF_msg_sf` (`R`) under verify-only vector suites**: [GRV-003452] notes that a port omitting the leaf coordinate only from `PRF_msg_sf` still produces distinct `H_grind` inputs and would not be caught by verify-only test vectors; deterministic signing-vector checks across `libshrincs` and `bitcoin-dev` remain necessary to confirm `R` derivation parity.
- **Incremental SHA-256 midstate caching in C99 / hardware ports**: While [GRV-003592] and [GRV-004149] establish correctness and speedup bounds for copying a pre-hashed `pk_seed` midstate, verifying that optimized C99/Rust implementations copy rather than mutate midstates across retries and handle `WotsCGrindExhausted` without leaking sentinel values ([GRV-003513]) remains an implementation-specific check for each port.
- **Formal-proof linkage to `R4` security analysis updates**: [GRV-003731] verified Claim 4.3's `S-TCR(Prop)` distinct-tweak requirement against the `R1` security analysis; confirming that `R4` proof revisions preserve the exact `H_grind` tweak domain remains open for formal-proof verification leases.