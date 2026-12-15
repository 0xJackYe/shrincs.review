---
id: "FND-032011"
type: "finding"
title: "SPHX_DIGEST_LEAF_INDEX_SIZE is never used; digest_message always reads the leaf index as two bytes"
summary: "In the wallet's shrincs crate, SPHX_DIGEST_LEAF_INDEX_SIZE (2) is defined and never referenced. digest_message reads the leaf index with a fixed two-byte u16, and no check ties the hard-coded digest sizes to the heights. The values are correct for the one defined parameter set."
authors: [279466224]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R3"
task: "TASK-908430"
lease: "LSE-038260"
finding_type: "impl-bug"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, crates/shrincs/src/stateless.rs L21 defines SPHX_DIGEST_LEAF_INDEX_SIZE = 2, and no Rust file in the repository references it (65 .rs files checked). digest_message (L201-218) reads the leaf index as u16::from_be_bytes of the two bytes after the tree-index field (L214-216), so the constant does not govern the read. FORS_DIGEST_SIZE (L17, 17) and SPHX_DIGEST_TREE_INDEX_SIZE (L20, 5) are also literals, and no compile-time assertion ties any of the three to SPHX_XMSS_HEIGHT, SPHX_LAYER_COUNT, SPHX_FORS_COUNT or SPHX_FORS_HEIGHT. The reference impl/shrincs.py derives all three with ceildiv and slices the leaf field with SPHX_DIGEST_LEAF_INDEX_SIZE. For the one defined parameter set (XMSS height 9) the values agree, so current behaviour matches the reference."
targets: ["COD-net-wallet-hypertree"]
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml: 'Clarity, documentation, test coverage or style. No known effect on any property.' With the defined parameters the wallet takes the same digest bits as the reference (as GRV-001098 and GRV-001609 also record). The defect is a dead constant and a missing consistency check, which matter only if the parameters are changed."
assumptions:
  - "SHRINCS defines one stateless parameter set (XMSS height 9, 5 layers, 10 FORS trees of height 13), which the wallet uses."
  - "An implementer who changes SPHX_XMSS_HEIGHT would reasonably expect the named size constants to follow, or to be checked."
evidence: "Static reading of the pinned source; nothing was built or run. stateless.rs L10-22 defines the parameters and sizes. L21 is the only occurrence of SPHX_DIGEST_LEAF_INDEX_SIZE in all 65 .rs files at the pinned commit (fetched read-only via the GitHub API and searched with grep). L214-216 compute off = FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE and read digest[off] and digest[off + 1]. lib.rs L46-53 re-export the stateless module only through the doc-hidden internals module. The reference shrincs.py L138-145 derives FORS_DIGEST_SIZE, SPHX_DIGEST_TREE_INDEX_SIZE and SPHX_DIGEST_LEAF_INDEX_SIZE with ceildiv, and slh_dsa_digest_message (L1558-1589) slices the leaf field up to SPHX_DIGEST_PREFIX_SIZE."
finder_confidence: 0.95
prior_art: "GRV-001098 and GRV-001609 confirm that the wallet's digest_message selects the same bits as the specification. GRV-020852 (open PR, TASK-906155) confirms that the literals 17, 5 and 2 equal the spec's ceiling divisions. FND-030610 covers the top hypertree layer. None records that the leaf-size constant is unused or that nothing keeps the sizes consistent."
links:
  - type: "about"
    target: "COD-net-wallet-hypertree"
pins:
  - pin: "PIN-R3-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    blob: "54200a8982b0dfc4144072e2091a06c1ded0d79d"
    lines: "10-22"
    symbol: "parameter and digest-size constants"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L10-L22"
  - pin: "PIN-R3-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    blob: "54200a8982b0dfc4144072e2091a06c1ded0d79d"
    lines: "201-218"
    symbol: "digest_message"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L201-L218"
  - pin: "PIN-R3-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "46-53"
    symbol: "doc-hidden internals module"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L46-L53"
  - pin: "PIN-R3-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "138-145"
    symbol: "derived digest sizes"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L138-L145"
  - pin: "PIN-R3-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1558-1589"
    symbol: "slh_dsa_digest_message"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1558-L1589"
follow_ups: []
---

# SPHX_DIGEST_LEAF_INDEX_SIZE is never used; digest_message always reads the leaf index as two bytes

## What the text says

`crates/shrincs/src/stateless.rs` defines the stateless parameters and the sizes of the three fields taken from the message digest: `FORS_DIGEST_SIZE` (17), `SPHX_DIGEST_TREE_INDEX_SIZE` (5) and `SPHX_DIGEST_LEAF_INDEX_SIZE` (2). `digest_message` splits the digest into the FORS digest, the tree index and the leaf index.

## The issue

`SPHX_DIGEST_LEAF_INDEX_SIZE` is not used anywhere. `digest_message` reads the leaf index as exactly two bytes with `u16::from_be_bytes`. All three sizes are written as numbers, not computed from the heights, and nothing checks that they agree with the heights.

## Does it matter

Not with the parameters SHRINCS defines: for an XMSS height of 9 the sizes are correct, and the wallet takes the same digest bits as the reference. If the height were changed, the leaf read would not follow. With a height of 8 or less the wallet would pick a different leaf than the reference. With a height above 16 some leaves could never be chosen. A constant named for the purpose suggests the read would follow, which makes that mistake easier to miss.

## What would fix it

Compute the three sizes from the heights as the reference does, read the leaf field through `SPHX_DIGEST_LEAF_INDEX_SIZE` (or remove the constant), and add compile-time assertions that the sizes match the heights and that their sum fits in the digest.

## Words I introduce

None.

## Technical details

At the pinned commit, `stateless.rs` L10-22 hold the parameters (`SPHX_LAYER_COUNT` 5, `SPHX_XMSS_HEIGHT` 9, `SPHX_FORS_HEIGHT` 13, `SPHX_FORS_COUNT` 10) and the sizes. L19 derives `SPHX_TREE_INDEX_BITS` from the heights, but L17, L20 and L21 are literals.

`digest_message` (L201-218) takes the 32-byte `h_msg_sl` output, copies the first `FORS_DIGEST_SIZE` bytes, reads `SPHX_DIGEST_TREE_INDEX_SIZE` bytes as the tree index reduced mod 2^36, then sets `off = FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE` and reads `digest[off]` and `digest[off + 1]` as a big-endian `u16`, reduced mod `XMSS_LEAVES` (L214-216). Of the three size constants, only `SPHX_DIGEST_LEAF_INDEX_SIZE` is unused.

The reference `impl/shrincs.py` (`PIN-R3-bip-impl`, L138-145) computes each size as a ceiling division of the bit count by 8 and defines the digest prefix as their sum. Its `slh_dsa_digest_message` (L1558-1589) slices the leaf field up to that prefix, so the number of bytes read follows `SPHX_XMSS_HEIGHT`.

What a changed height would do, with the wallet's fixed two-byte read and the reference's ceil(h/8)-byte read, both reduced mod 2^h:

| XMSS height h | Reference reads | Wallet reads | Result |
|---|---|---|---|
| 1 to 8 | 1 byte (`digest[off]`) | 2 bytes; mod 2^h keeps the low bits of `digest[off + 1]` | different leaf index, so signatures do not cross-verify |
| 9 to 16 | 2 bytes | 2 bytes | same |
| 17 to 24 | 3 bytes | 2 bytes | leaves at index 2^16 and above are never selected, and indices differ from the reference |

A height change also changes `SPHX_TREE_INDEX_BITS` and so the tree-index field size, which `SPHX_DIGEST_TREE_INDEX_SIZE` (a literal) would not follow either. The fixed upstream vectors in `tests/upstream_vectors.rs` would catch a mismatch only for the parameter set they were generated with.

The constants are reachable from outside the crate only through `pub mod internals` in `lib.rs` (L46-53), which is `#[doc(hidden)]` and documented as "for conformance testing only". So this concerns maintainers and anyone adapting the crate, not the stable API.

## Reproduction

Static reading only. At commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, list the `.rs` files with the GitHub trees API (65 files), fetch each, and search them for `SPHX_DIGEST_LEAF_INDEX_SIZE`. The only match is `crates/shrincs/src/stateless.rs:21`. The `stateless.rs` blob is `54200a8982b0dfc4144072e2091a06c1ded0d79d`. No code from the repository was built or run.
