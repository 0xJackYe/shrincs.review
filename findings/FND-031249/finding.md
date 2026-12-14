---
id: "FND-031249"
type: "finding"
title: "flock_core::merkle verify_merkle_proof omits depth and index bounds while SHA-256 omits leaf-node separation"
summary: "In starius/flockroot's locked flock-core dependency, pub fn verify_merkle_proof takes no tree size or depth and ignores upper index bits, accepting empty proofs with leaf_hash == root and out-of-range indices, while SHA-256 hash_leaf and hash_pair share raw SHA256(64B) without domain separation."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R2"
task: "unsolicited-finding"
lease: "LSE-037021"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a concrete cryptographic verification defect in starius/flockroot's locked flock-core crate (starius/flock-secp at a8b35564c407cd6149b29b81df273b01f0e96110) with no direct remote forgery against Flockroot's own Ligerito batch verifier because Ligerito's verify_level_opens calls verify_merkle_multi_proof (which binds num_leaves = block_len). However, flock_core::merkle is a public module exporting verify_merkle_proof, hash_leaf, and hash_pair, and Flockroot's embedded Ligerito configs (e.g. m29_fast.toml) commit under HashKind::Sha256 without leaf/internal domain separation. Any caller using verify_merkle_proof accepts empty proofs for leaf_hash == root, arbitrary truncated internal-node openings (including valid 64-byte leaf second-preimages under SHA-256), and out-of-range aliased leaf indices."
claim: "In starius/flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d), Cargo.toml (L13) and Cargo.lock (L365-376) lock direct dependency flock-core to starius/flock-secp at commit a8b35564c407cd6149b29b81df273b01f0e96110. In flock-core, pub mod merkle (crates/flock-core/src/lib.rs L27) exposes pub fn hash_leaf (crates/flock-core/src/merkle.rs L205-216), pub fn hash_pair (L220-232), and pub fn verify_merkle_proof (L627-647). Unlike sibling verify_merkle_multi_proof (L715-788), verify_merkle_proof takes no num_leaves or expected depth parameter and loops solely over proof (L636-645), shifting idx >>= 1 without verifying idx == 0 after the loop. Consequently, (1) verify_merkle_proof(root, root, any_index, &[], kind) returns true for every root and index without any preimage; (2) any internal node hash at height h verifies with a truncated proof of length depth - h; and (3) any out-of-range index' = index + m * (1 << proof.len()) verifies with the same proof because upper bits of idx are ignored. Simultaneously, under HashKind::Sha256 (used by Flockroot's embedded Ligerito configs such as crates/flock-core/configs/ligerito/m29_fast.toml L7), hash_leaf computes raw Sha256::digest(data) (L213) and hash_pair computes raw Sha256(left || right) (L224-229) with no leaf/internal prefix tag, so any 64-byte internal pair (left || right) hashes identically to a 64-byte leaf and yields a direct second-preimage opening under verify_merkle_proof."
targets:
  - "COD-flockroot-proof"
  - "IMP-impl-flockroot"
assumptions:
  - "A caller verifies Merkle openings via public flock_core::merkle::verify_merkle_proof or relies on SHA-256 Merkle commitments produced by flock_core::merkle::{hash_leaf, hash_pair, merkle_tree}."
  - "Static read-only inspection of starius/flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d) and locked starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110); no upstream code compiled or executed (protocol F2)."
evidence: "Static inspection of starius/flockroot Cargo.toml (blob 3540f81a9d8f4f70e9bd19349c0d8a0e955fa37b, L13-14) and Cargo.lock (blob 1cf7746e73e954d0911ae634404aefaa88b25cd4, L365-376), together with locked starius/flock-secp crates/flock-core/src/lib.rs (blob acbac261a8ce617704d350ef3fe24eda3a9bc0e8, L27), crates/flock-core/src/merkle.rs (blob fc4354394236bcc542ed28bb96f12d9fbe7cd591, L43-47, L205-232, L627-647, L715-788), and crates/flock-core/configs/ligerito/m29_fast.toml (blob 1c24ad57faf84a45502d46facb4191ac8c00d3c6, L7)."
finder_confidence: 0.99
prior_art: "Checked all 1,628 merged findings, 992 open PRs, 17,294 graveyard entries, and upstream main via preflight_035.py pre-claim (max_score 0.0) and open PR search. No prior finding, open PR, or graveyard entry covers flock_core::merkle::verify_merkle_proof depth/index omission or SHA-256 leaf-vs-node domain separation."
pins:
  - pin: "PIN-R2-impl-flockroot"
    path: "Cargo.toml"
    lines: "13-14"
    symbol: "flock-core git dependency locked to a8b35564c407cd6149b29b81df273b01f0e96110"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.toml#L13-L14"
  - pin: "PIN-R2-impl-flockroot"
    path: "Cargo.lock"
    lines: "365-376"
    symbol: "flock-core locked package entry"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.lock#L365-L376"
links:
  - type: "about"
    target: "COD-flockroot-proof"
---

## What the text says

Flockroot's locked `flock-core` dependency exposes `flock_core::merkle` to commit and open Merkle trees under SHA-256 or BLAKE3. Its single-path verifier `verify_merkle_proof` checks whether a claimed leaf hash at `index` belongs to `root`, while `hash_leaf` and `hash_pair` hash leaf payloads and internal child pairs.

## The issue

`verify_merkle_proof` omits both tree depth (`num_leaves`) and an index range check. Passing an empty proof `&[]` with `leaf_hash == root` returns `true` for any index, truncated proofs verify internal nodes as leaves, and any out-of-range index sharing the same low `proof.len()` bits verifies with the same path. Meanwhile, under `HashKind::Sha256` (used by Flockroot's Ligerito configs), `hash_leaf` and `hash_pair` both compute raw `SHA256` with no domain-separation tag, so any 64-byte `(left || right)` internal pair hashes identically to a 64-byte leaf.

## Does it matter

Yes. Any caller using `verify_merkle_proof` can be fed trivial forged openings (empty paths, internal-node second preimages, or aliased indices), and SHA-256 commitments remain vulnerable to leaf-versus-internal interpretation collisions wherever tree depth is not fixed externally.

## What would fix it

Require `num_leaves` in `verify_merkle_proof` (matching `verify_merkle_multi_proof`), reject `index >= num_leaves` or `proof.len() != log2(num_leaves)`, and prepend distinct `0x00`/`0x01` domain tags in SHA-256 `hash_leaf` and `hash_pair`.

## Words I introduce

- **Domain separation tag**: a distinct prefix byte (such as `0x00` for leaves and `0x01` for internal nodes) ensuring leaf hashes and internal-node hashes cannot collide on 64-byte inputs.
- **Second-preimage opening**: an opening proving a forged 64-byte leaf equal to an internal node's `(left || right)` concatenation against the same Merkle root.
- **Aliased index**: an out-of-range `index >= 2^depth` whose low `depth` bits match a valid leaf index and therefore pass an unguarded shift loop.

## Technical details

### Dependency Pin Chain
- `starius/flockroot@246f2559e7447f2471f5b0cddfb625232b7ce00d`:
  - `Cargo.toml` L13 and `Cargo.lock` L365–376 pin `flock-core` to `starius/flock-secp@a8b35564c407cd6149b29b81df273b01f0e96110`.
- `starius/flock-secp@a8b35564c407cd6149b29b81df273b01f0e96110`:
  - `crates/flock-core/src/lib.rs` L27: `pub mod merkle;`
  - `crates/flock-core/configs/ligerito/m29_fast.toml` L7: `hash = "sha256"`.

### Defect 1: `verify_merkle_proof` Omits Depth and Index Bounds (`merkle.rs` L627–647)
```rust
pub fn verify_merkle_proof(
    root: &Hash,
    leaf_hash: &Hash,
    index: usize,
    proof: &[Hash],
    kind: HashKind,
) -> bool {
    let mut acc = *leaf_hash;
    let mut idx = index;
    for sibling in proof {
        let (left, right) = if idx & 1 == 0 {
            (acc, *sibling)
        } else {
            (*sibling, acc)
        };
        acc = hash_pair(&left, &right, kind);
        idx >>= 1;
    }
    &acc == root
}
```
Three direct failure modes follow immediately:
1. **Empty-proof root forgery:** For any `root` and any `index: usize`, `verify_merkle_proof(&root, &root, index, &[], kind)` executes zero iterations and returns `&root == &root` (`true`).
2. **Truncated internal-node opening:** For any tree of depth `d >= 1` and any internal node `N` at height `h >= 1` with path `siblings[h..d]` to `root`, `verify_merkle_proof(&root, &N, sub_idx, &siblings[h..d], kind)` returns `true`.
3. **Out-of-range index aliasing:** After `proof.len() = d` right-shifts (`idx >>= 1`), the function never checks `idx == 0`. Thus for any valid `(leaf_hash, index, proof)` and any `m >= 1`, `index' = index + (m << d)` produces the identical sequence of `idx & 1` branch directions and returns `true`.

By contrast, sibling `pub fn verify_merkle_multi_proof` (`merkle.rs` L715–788) explicitly takes `num_leaves: usize`, checks `num_leaves.is_power_of_two() && num_leaves > 0` (L723), rejects any `p >= num_leaves` (L735), and verifies `proof_iter.next().is_none()` after exactly `log2(num_leaves)` levels (L784).

### Defect 2: Unseparated SHA-256 `hash_leaf` / `hash_pair` (`merkle.rs` L205–232)
```rust
pub fn hash_leaf(data: &[u8], kind: HashKind) -> Hash {
    ...
    match kind {
        HashKind::Sha256 => Sha256::digest(data).into(),
        HashKind::Blake3 => blake3_leaf_cv(data),
    }
}

pub fn hash_pair(left: &Hash, right: &Hash, kind: HashKind) -> Hash {
    ...
    match kind {
        HashKind::Sha256 => {
            let mut h = Sha256::new();
            h.update(left);
            h.update(right);
            h.finalize().into()
        }
        HashKind::Blake3 => blake3_parent_cv(left, right),
    }
}
```
As the module header itself notes (`merkle.rs` L43–47), BLAKE3 separates leaves from parents via its `PARENT` flag, whereas `HashKind::Sha256` applies raw `SHA-256` with no prefix byte. Consequently, for any two sibling hashes `(left, right)` in a SHA-256 tree, defining a 64-byte leaf `forged_leaf = left || right` yields:
```
hash_leaf(&forged_leaf, HashKind::Sha256) == hash_pair(&left, &right, HashKind::Sha256)
```
Pairing this identity with Defect 1 lets an attacker present a real 64-byte leaf preimage (`forged_leaf`) whose `hash_leaf` verifies against `root` via `verify_merkle_proof` using the truncated sibling path above `(left, right)`.

### Scope Note
Flockroot's own Ligerito batch verifier calls `verify_merkle_multi_proof` (`pcs/ligerito.rs` L5210) with `num_leaves = block_len` derived from the verifier config, which prevents truncated-depth attacks inside `verify_batch` itself. The defect affects the public `flock_core::merkle::verify_merkle_proof` verifier API and the domain-separation guarantee of `flock_core::merkle` SHA-256 commitments, matching `low` severity.
