---
id: "DIG-core-protocol-0004"
type: "web-digest"
title: "Digest: the reference FXMSS path walk (fxmss_pubkey_from_sig) and its leaf-index handling, 40 null results"
summary: "40 R1 null results on the reference FXMSS verification walk (38 accepted, 2 now rejected). None records a defect. They pin down leaf-index width and range, per-node address binding, the depth-0 and height-255 edges, and vector reach. Open: direct-call preconditions, port-only faults."
authors: [265734969]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-16"
baseline: "R4"
license: "MIT"
task: "TASK-909492"
lease: "LSE-043929"
stratum: "core-protocol"
targets: ["COD-bip-impl-fxmss-pubkey-from-sig"]
themes: ["leaf-index-encoding", "range-check", "address-binding", "merkle-path-walk", "depth-boundaries", "port-divergence", "vector-coverage", "multi-target-margin"]
inputs_merkle_root: "732e05550906a52783e8c32c0f6bf2c998797d7f982c63d72527988c9448b463"
records:
  - id: "GRV-008806"
    sha256: "af9be8291adf669f6dc23177e142bd54fa3d3f150c3336b6f76e7d5b0a692182"
    state: "accepted"
  - id: "GRV-008818"
    sha256: "70e3b76514ac986c224f188e6b119382863f001f8f858e0fab4d669f3dabd8d1"
    state: "accepted"
  - id: "GRV-008820"
    sha256: "fcedd13d50becbbc4254a93de50496e6aec404d85e0ceaf862eb086aa26ec854"
    state: "accepted"
  - id: "GRV-008823"
    sha256: "8f3d49b5fe9f7a8e37cae7cefdd2ad291a3242c5a72af1ef2104db73beea86d8"
    state: "accepted"
  - id: "GRV-008836"
    sha256: "b68fdc81288f1991ee370246a0ee50597de686f06677a7e8ccbc5a9047faf1e3"
    state: "accepted"
  - id: "GRV-008863"
    sha256: "3dcdcf9945e56b0508e8e23438a4e81a3dbc624bf0bcaad16b491cdef5469e48"
    state: "accepted"
  - id: "GRV-008865"
    sha256: "c0358ff69dca760f15442e53f868f53400782e107d8119e4cdf4bfb256c6c0d0"
    state: "accepted"
  - id: "GRV-008869"
    sha256: "3e8d2dbf07b2718ce35171dcb0d2b1b8fe3983ca93d73726c2e94e4a0faf47e3"
    state: "accepted"
  - id: "GRV-008976"
    sha256: "d00b15a7df9aa8ea22f104970644e61a593d3909f1916a19c96a6ba1ad98febb"
    state: "accepted"
  - id: "GRV-009350"
    sha256: "7d2c617760a69096865821ec3ef06ce7318fdcf763db623277d4c2efe3bae6e0"
    state: "accepted"
  - id: "GRV-009351"
    sha256: "62cd560bfdc6f01c6154091792b68086959496b571ea37a608634c4c5f3ee2db"
    state: "accepted"
  - id: "GRV-009352"
    sha256: "445e0326547a1525e8ef02888c5d434440d207b54b389ff01afcf4ed62acf95d"
    state: "rejected"
  - id: "GRV-009357"
    sha256: "54937b188da43f6326509287844912a586f5b4a8cb668e102cf9f079171b6190"
    state: "accepted"
  - id: "GRV-009460"
    sha256: "857b27db8e1882f223d2fde68f35d71784ac59bdaad9232bc9c7ee0e61c1c808"
    state: "accepted"
  - id: "GRV-009559"
    sha256: "9c0c7bd8ea4c07d86090e4a985ea5fba728f6d845db0dffc55634bd49c9c24e9"
    state: "accepted"
  - id: "GRV-009722"
    sha256: "cafc7d2cc40649f3533a95aef9ec5005ea9d2b5385c40be774678b58b0f317a2"
    state: "accepted"
  - id: "GRV-009734"
    sha256: "a787c2eea8ac0d14838cbd0d922d597c5f8de3412ec3b73e8e9e01310d1c7c09"
    state: "accepted"
  - id: "GRV-009735"
    sha256: "b42d6f21d87db10e69e1ef5532d8065261eb3bdcba19f01d569bcc1e37cefd95"
    state: "accepted"
  - id: "GRV-009786"
    sha256: "2d10f36f947d05ff7cbf1645f456a2fa2d507e1f6d2ba2be6eda88c8ecf6b384"
    state: "accepted"
  - id: "GRV-010083"
    sha256: "81e64977e3784d62d2909a8550373dbb1b97f8d7b459c4b2ec7442aec5eb9377"
    state: "accepted"
  - id: "GRV-010175"
    sha256: "cf06d47642d9dfd4e88b7714e0c8dc49c42c4461d1846d2ee9677fc22b5b3081"
    state: "accepted"
  - id: "GRV-010196"
    sha256: "15994451ca881776f578ad76fcef84175b91dae106a6c5c69445c2ecda25e9fb"
    state: "accepted"
  - id: "GRV-010423"
    sha256: "0bcfeed4e60ebcf32d7d52675677488554eba2e0203fad9a17b9e73408c1486c"
    state: "accepted"
  - id: "GRV-010433"
    sha256: "13b555334f4ac3040399aff781d73b6e145a8b6f5b1475a34a34f57647abb974"
    state: "accepted"
  - id: "GRV-010435"
    sha256: "e4e627a3e8694719d24252727b7d5a61ebd891c4e69a56caef0d20d0129e539b"
    state: "accepted"
  - id: "GRV-010512"
    sha256: "b41307c5f8c34249a7dbe2dbb6fbab05e11e88a8565fefebf2fd8d31549124de"
    state: "accepted"
  - id: "GRV-010727"
    sha256: "052e7d29f008ada3e9089026396f3f281d01d3e6ab8662c26983d6461289be4d"
    state: "accepted"
  - id: "GRV-010735"
    sha256: "1ebb436271e6c7c7b69b80a7f654707843cd933241ae2aefbfbf8db236a88b7e"
    state: "accepted"
  - id: "GRV-010749"
    sha256: "89d93e2bf466bf2a216fbb5ac2568dadbf2e90682c6e8007824dc8f5a9385965"
    state: "rejected"
  - id: "GRV-010752"
    sha256: "e0d9a3719607429566215796a912a2ec425fd3cc2606e65638c447c10c085a1f"
    state: "accepted"
  - id: "GRV-010841"
    sha256: "a86f183bb2b4c361f3cc8bd5f5565e141520633c7c9aada204ea52a221bd01eb"
    state: "accepted"
  - id: "GRV-010958"
    sha256: "4f24543b276c216ad59cc8dc8389ca27599ab31f2b3abaf33d8c568de92d7707"
    state: "accepted"
  - id: "GRV-010965"
    sha256: "32579cfc66037b79f286cfdef767c390316fa675594eaad58a588d2f87a9786b"
    state: "accepted"
  - id: "GRV-010975"
    sha256: "7da5ec26f265aee120887ce555a3e89f34b21925e0bb7e6fe6a2c76496c22206"
    state: "accepted"
  - id: "GRV-011003"
    sha256: "4ea5ea9535db311ebe69217e92dc94ce99bb466b09bec40ed6c77a14838663fb"
    state: "accepted"
  - id: "GRV-011009"
    sha256: "562bd871ba9ff59856f358af022dacc2cad77d628aefafd041e3cf2369ea572e"
    state: "accepted"
  - id: "GRV-011010"
    sha256: "ed268b2cac23227e87aa3d2babb378466ba6ee7134ce7000e6b777193b376277"
    state: "accepted"
  - id: "GRV-011089"
    sha256: "cad724643d4565682a09c3587d67f68c1d8d678c1679d30aa08b64758e56ff56"
    state: "accepted"
  - id: "GRV-011145"
    sha256: "68e3615a9fb5b5a25888a68a8f1ce3d333678a62ffc7b8a62ce1db6971c2f5f5"
    state: "accepted"
  - id: "GRV-011285"
    sha256: "766bcca26fc2d6af9d14fdaf27909a43dd337666e8aa538b5b339d2ed7e1d23b"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-fxmss-pubkey-from-sig"
---

# Digest DIG-core-protocol-0004: the reference FXMSS path walk

## Scope

This digest covers 40 merged graveyard records (all null results) about the stateful verification walk in the R1 reference implementation, [COD-bip-impl-fxmss-pubkey-from-sig] (`impl/shrincs.py`, `SHRINCS/shrincs-bip` at `4a01ad55`, blob `414ed01c`). That function rebuilds the WOTS+C public key from a stateful signature and hashes up the authentication path to the FXMSS root. `shrincs_verify` is its only caller. All 40 records are on baseline R1. 38 are accepted. Two are now rejected, [GRV-009352] and [GRV-010749]; they are kept here as context only, and their claims are listed under the unverified boundaries rather than as verified invariants. I read each record's front matter and body on main. The member list and `inputs_merkle_root` match the shard the task names: the 40 record fingerprints are unchanged, and with those two states set to rejected they reproduce that root. This digest adds no new checks of the pinned source. It reports what the members found and the assumptions each one states.

Recurring themes: leaf-index width and range, the per-node addresses that bind each hash to its position, the depth-0 and height-255 edges, faults that only a port could add, and what the published vectors and tests catch.

## Confirmed discrepancies

- None. No member record reports a discrepancy in the specification or the reference walk. Two related gaps already on record elsewhere are cited by members in their own text: missing index-width boundary cases in the stateful vectors (cited by GRV-009357 and GRV-009786), and narrowed-index behaviour in third-party ports. Both are filed as findings outside this digest's inputs, so they are not cited here as confirmed results of this shard.

## Verified invariants

Leaf-index encoding and range:

- The leaf index is carried in `ceildiv(min(leaf_depth, 64), 8)` big-endian bytes, decoded at exact width as an unbounded non-negative integer, and range-checked (`leaf_index < 2^leaf_depth` below depth 64) before the exact-length check. At depth 17, `010000` decodes to 65536, and each of the 131,072 accepted fields decodes as itself. Assumes the R1 reference only; a 16-bit or CompactSize port would diverge [GRV-008806].
- A 32-bit narrowing, a left-aligned 3/5/6/7-byte copy, or a signed shift is not R1-conformant. R1's exact-integer rules forbid it, and each would split from R1. Assumes the reference decoder at L1946-1951 and the pinned ports as read in the cited records [GRV-009786] [GRV-008820] [GRV-008869].
- The full 64-bit index is shifted at every level with no cached high word. From 64 levels above the leaf, every ancestor is a left child at index 0, by design; nothing is truncated. Assumes the reference walk at L1359-1367 [GRV-008976] [GRV-011009].
- Doing the range check before the exact-length check cannot read past the end of the input. The 548-byte floor covers every pre-length read (the widest index read ends at byte 25), and every rejection returns the same `False`. Static reading only [GRV-008818].
- Signature bytes are fixed-width fields. Stripping leading `0x00` bytes from the index or the siblings breaks the exact-length or root check, so no canonicalisation bypass exists in R1 [GRV-010423].

Position binding through addresses:

- Every H call in the walk is tweaked by `pk_seed` and its node's height and index. In UXMSS-6 and BXMSS-4 key generation, all stateful hash calls have pairwise distinct tweaks. A guess can match at most one honest value per tweak, or the paired leaf value, which SM-TCR-EXCL models [GRV-009734].
- Flipping a bit of the leaf index, or reusing equal siblings, cannot move a signature to another leaf. The WOTS+C leaf addresses, `H_msg_sf` and the lower parents all hash the full index. All 104 flips in 13 R1 signatures were rejected [GRV-011010].
- `H_msg_sf` binds the leaf height and index in both its inner and outer SHA-256 calls. Even without that, four address-tweaked layers (grind, chain, public key, tree) would still prevent grafting a WOTS+C path [GRV-009722]. Reusing R across leaves gives unrelated digests, because the walk never reads R [GRV-010435].
- An off-shape index (2 or more) against a UXMSS key, or a BXMSS-width path, merges onto the honest spine only where a leaf slot (T_sf, type 17, 598-byte input) would have to equal an internal node (H, type 18, 118-byte input). That is a 128-bit preimage. Assumes truncated SHA-256 at 16 bytes [GRV-010958] [GRV-010975].
- The walk cannot extend a tree above `sf_root` (the root height is always 255) or below an honest leaf without a 128-bit preimage [GRV-010433]. Many depths folding to one root is the prescribed unbalanced shape. Each signature stays bound to its own position, and the verifier never rebuilds a tree from a structure [GRV-009351].
- The stateful and stateless climbs share a byte layout for small leaf heights, but they are separated by the address type byte and the hash used [GRV-009350]. Porting the XMSS climb's bottom-relative heights would break FXMSS; the pinned verifier derives heights from `leaf_height` [GRV-010752].
- `H_msg_sf` binds the public-key `sf_root`, not the root the walk rebuilds. Binding the rebuilt root would be circular, because the root depends on the digest through the WOTS+C chain indices. Each non-circular workaround either weakens strong exclusive ownership or reduces back to R1's choice [GRV-010083].
- An FXMSS node depends on `pk_seed` and the signer's leaves, so a node cache keyed by position alone would be incorrect. R1 keeps no such cache [GRV-008863].

Depth and height edges (direct calls versus `shrincs_verify`):

- Called directly, the walk has no range check, by documented design. With an out-of-range index it returns a value that is not the true root, because the top address index `leaf_index >> depth` is non-zero. `shrincs_verify` rejects such an index before the call [GRV-008823] [GRV-011089].
- Leaf height 255 (depth 0) is never passed by `shrincs_verify`. Indicator 255 selects the stateless branch, which needs exactly 5,776 more bytes, and the stateful branch requires an indicator below 255 and at least 548 bytes. Key generation, signing and leaf selection reject depth 0. A direct call at height 255 violates the declared `Bytes[530:4594]` precondition and returns a T_sf value that cannot equal any R1 root [GRV-008865] [GRV-010841] [GRV-010965] [GRV-011003].
- Any indicator above 255 or below 0 goes to `return False`. The parent height reaches exactly 255 at the root step and never leaves one byte; checked by brute force over all 256 leaf heights [GRV-008836] [GRV-011285].
- A WOTS+C digit of 15 means zero F steps, by design. The tip is already the signer's free choice, and T_sf always hashes 512 bytes at the leaf's own address [GRV-010175].

Cost and comparison:

- A well-formed bogus UXMSS-255 signature at leaf height 0 runs the stateful worst case (497 hash calls, 509 compressions) before failing at the root comparison. That is below the stateless cost of 2,792 and is the bound the parameter set was chosen for [GRV-009460].
- Both root comparisons compare a value computed from public inputs with public-key bytes, so an early-exit compare reveals nothing new, and swapped targets fail closed. Timing claims on this pin are out of scope [GRV-010735].
- Sharing `pk_seed` across key pairs pools preimage targets and costs about log2(N) bits for N sharing keys. That narrows the margin but breaks nothing structurally; key generation draws `pk_seed` fresh [GRV-010512].

Test and vector reach:

- The pinned tests catch a verifier that walks the path top-down or reads it in reverse. They also catch one that tests an unshifted bit, and one that always hashes the node first, which a suite testing only BXMSS counter 0 would miss. Such faults only reject honest signatures and never accept a forgery [GRV-009735] [GRV-011145] [GRV-010196].
- Three multi-block SHA-256 wrapper faults pass F, H and H_grind but change T_k, T_sf and T_sl, so any single R1 signature vector exposes them [GRV-010727].
- A UXMSS position identifies the current counter. It does not show which earlier signatures were returned, and the verifier makes no claim about a signer's history [GRV-009559].
- The five stateful vectors cover no pair of consecutive leaf depths. The gap is already reported as a finding, and missing examples alone show no implementation error [GRV-009357].

## Unverified boundaries

- Direct-call preconditions. The `Bytes[530:4594]` annotation and the out-of-range index contract of `fxmss_pubkey_from_sig` are documented, but the reference does not enforce them at runtime (GRV-010841, GRV-011003, GRV-011089). No member checked whether any pinned port exposes the walk as a public API without the `shrincs_verify` guards.
- A signer and verifier reversed in the same way pass every round trip. Only the published vector bytes would show the difference, and CI does not regenerate them (GRV-009735). No member checked whether each pinned port tests against the published bytes rather than its own round trips.
- Port-only faults (16-bit or 32-bit index narrowing, left alignment, signed shifts, node caches, cached high words) were modelled against R1 rather than looked for in every port. Port coverage is only as wide as the records each member cites.
- The pooled-target cost of a shared `pk_seed` (about log2(N) bits) is stated qualitatively against the inherited SLH-DSA analysis. No accepted member gave a full concrete bound for the largest allowed depths.
- BXMSS internal-node exposure is open again. GRV-009352 stated that a depth-d BXMSS key publishes up to 2^d - 2 internal nodes and that per-node addressing keeps the preimage loss at the generic multi-target factor. That record is now rejected, so neither the count nor the bound is a verified result of this digest; a new check would need to restate the assumed hash model and the depth range.
- Out-of-range indices on a direct call. GRV-010749 ran direct calls of `fxmss_pubkey_from_sig` with out-of-range indices and reported that none recovered the true root, that depth 0 returns without aborting, and that only indices of 2^64 and above or a mis-sized signature raise. That record is now rejected. The accepted records GRV-008823 and GRV-011089 still cover the non-root result for an out-of-range index; the exception behaviour for indices of 2^64 and above and for mis-sized signatures is not covered by an accepted member.
- Boundary cases for consecutive leaf depths and index-width steps remain open until vectors are added (GRV-009357, GRV-009786).
- All 40 members are R1. None re-checked the walk against a later baseline's reference, so drift since R1 is not covered here.

## Refresh verification note

Refreshed under `TASK-910702` (`2026-12-16`): re-verified all 40 member `GRV-*` SHA-256 fingerprints, `inputs_merkle_root`, and assumption-scoped invariant boundaries against the current `R4` repository state.

Refreshed under `TASK-911087` (`2026-12-16`): the member set is unchanged and no member file changed, so all 40 fingerprints stay as they were. GRV-009352 and GRV-010749 are now rejected; their claims moved from the verified invariants to the unverified boundaries, and the new `inputs_merkle_root` reproduces the task's root.
