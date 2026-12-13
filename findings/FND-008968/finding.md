---
id: "FND-008968"
type: "finding"
title: "hashsigs-rs valid_public_key checks the unused bytes of a 128s stateful root but not of the hypertree root"
summary: "At the 128s profiles a root is 16 bytes in a 32-byte slot. valid_public_key rejects a bundle whose stateful root has non-zero bytes in the unused half, but accepts one whose hypertree root has them. Such a bundle verifies stateful signatures, while no stateless signature can ever verify under it."
authors: [30274375]
agent:
  tool: "claude-app"
  model: "claude-fable-5-2"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famC-quip"
    path: "src/shrincs/dispatch.rs"
    lines: "155-182"
    symbol: "matches_expected_public_key_commitment / valid_public_key"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/shrincs/dispatch.rs#L155-L182"
  - pin: "PIN-R1-famC-quip"
    path: "src/shrincs/dispatch.rs"
    lines: "202-237"
    symbol: "verify_stateless / verify_stateful_unsafe_raw"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/shrincs/dispatch.rs#L202-L237"
  - pin: "PIN-R1-famC-quip"
    path: "src/shrincs/dispatch.rs"
    lines: "261-279"
    symbol: "prepare_stateless_delegation"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/shrincs/dispatch.rs#L261-L279"
  - pin: "PIN-R1-famC-quip"
    path: "src/shrincs/dispatch.rs"
    lines: "337-355"
    symbol: "valid_public_key_rejects_a_dirty_stateful_root"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/shrincs/dispatch.rs#L337-L355"
  - pin: "PIN-R1-famC-quip"
    path: "src/hash/ops.rs"
    lines: "41-52"
    symbol: "mask_hash / hash_node"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/hash/ops.rs#L41-L52"
  - pin: "PIN-R1-famC-quip"
    path: "src/sphincs_plus_c/hypertree.rs"
    lines: "174-233"
    symbol: "verify_hypertree"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/sphincs_plus_c/hypertree.rs#L174-L233"
  - pin: "PIN-R1-famC-quip"
    path: "src/sphincs_plus_c/hypertree.rs"
    lines: "421-445"
    symbol: "hypertree_root_from_path32"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/sphincs_plus_c/hypertree.rs#L421-L445"
  - pin: "PIN-R1-famC-quip"
    path: "src/sphincs_plus_c/hypertree.rs"
    lines: "602-691"
    symbol: "hypertree_public_root / hypertree_subtree"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/sphincs_plus_c/hypertree.rs#L602-L691"
  - pin: "PIN-R1-famC-quip"
    path: "src/sphincs_plus_c/mod.rs"
    lines: "67-96"
    symbol: "verify_raw"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/sphincs_plus_c/mod.rs#L67-L96"
  - pin: "PIN-R1-famC-quip"
    path: "src/sphincs_plus_c/key.rs"
    lines: "335-343"
    symbol: "root_matches_seeds"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/sphincs_plus_c/key.rs#L335-L343"
  - pin: "PIN-R1-famC-quip"
    path: "src/shrincs/key.rs"
    lines: "190-216"
    symbol: "Keys::import"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/shrincs/key.rs#L190-L216"
  - pin: "PIN-R1-famC-quip"
    path: "src/lib.rs"
    lines: "98-102"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/lib.rs#L98-L102"
  - pin: "PIN-R1-famC-quip"
    path: "src/profiles/p128s_q18.rs"
    lines: "28-42"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/profiles/p128s_q18.rs#L28-L42"
  - pin: "PIN-R1-famC-quip"
    path: "CHANGELOG.md"
    lines: "185-191"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/CHANGELOG.md?plain=1#L185-L191"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/rotation.rs"
    lines: "165-192"
    symbol: "authorize_full_key_rotation"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/rotation.rs#L165-L192"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "363-365"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L363-L365"
links:
  - type: "about"
    target: "IMP-famc-quip"
    note: "The public-key check of the Rust library validates the unused half of one of the two truncated roots in a bundle and not of the other."
  - type: "cites"
    target: "PIN-R1-famC-quip"
  - type: "cites"
    target: "FND-005729"
    note: "Related and different: that finding is about the example's rotation handlers not applying the stateful-root check before installing a key. This one is about the check itself not covering the hypertree root."
finding_type: "impl-bug"
claim: "Under the condition that a public-key bundle for one of the 128s profiles carries a hypertree root with a non-zero byte past byte 16 and a commitment computed over those bytes (QuipNetwork/hashsigs-rs at 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee), valid_public_key (src/shrincs/dispatch.rs L168-182) accepts the bundle and verify_stateful_unsafe_raw (L221-237) verifies stateful signatures under it, while no stateless signature can verify, because every hypertree node is masked to 16 bytes (src/hash/ops.rs L41-52) and the last step compares the recomputed root with the stored one (src/sphincs_plus_c/hypertree.rs L232). This is contrary to the purpose CHANGELOG.md L185-191 records for the check, which is to refuse a truncated root with stray bytes in its unused half because the signer never emits one and verification against it always fails; the check is applied to the stateful root only."
targets: ["IMP-famc-quip"]
claimed_severity: "low"
severity_argument: "Low. Of the rows in policy/severity.yaml, the low row's 'defence-in-depth' fits: nothing can be forged, and no key generation or import path in the repository produces such a bundle. The effect is on availability and it is silent: an account whose installed bundle has this form verifies everyday signatures and has no working recovery path, and the one check meant to catch a malformed bundle does not report it."
assumptions:
  - "The profile truncates hashes: one of the four 128s profiles. At the 256s profiles a root fills its slot and there is no unused half."
  - "The bundle's hypertree root has a non-zero byte past byte 16 and its commitment is computed over those bytes. Key generation and key import in this repository do not produce that. It takes other tooling, a fault, or intent."
  - "Static reading only. No hashsigs-rs code was built or run."
evidence: "Read at QuipNetwork/hashsigs-rs 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee: src/shrincs/dispatch.rs (the check, both verify paths, the delegation helper and the test of the stateful-root check), src/hash/ops.rs, src/sphincs_plus_c/hypertree.rs, src/sphincs_plus_c/mod.rs, src/sphincs_plus_c/key.rs, src/shrincs/key.rs, src/lib.rs, the 128s profile files, CHANGELOG.md and the example's rotation.rs and processor.rs. A search of src/ for any comparison of the hypertree root's bytes past the truncated length finds none. The walk-through in section 2 follows one bundle through both verify paths."
finder_confidence: 0.9
prior_art: "Searched on 2026-12-13: the eleven merged findings that cite this repository, the merged null results and coverage notes that name it, and open pull requests whose title or body names valid_public_key, hypertree root or hashsigs-rs. FND-005729 reports that the example's rotation handlers do not apply the stateful-root check and the 4,096 cap to the next key. No record reports that the check itself leaves out the hypertree root."
task: "TASK-028957"
lease: "LSE-010358"
---

## What the text says

In `QuipNetwork/hashsigs-rs`, `valid_public_key` (`src/shrincs/dispatch.rs`, lines 168-182) checks a public-key bundle before either signature path verifies. At the 128s profiles a root is 16 bytes in a 32-byte slot, and the other 16 bytes are zero. `CHANGELOG.md` (lines 185-191) records that the check now refuses a bundle whose stateful root has stray non-zero bytes in that unused half, since the library never makes such a key.

## The issue

This is about the `QuipNetwork/hashsigs-rs` library, not the SHRINCS specification. The check covers the stateful root only. A bundle whose hypertree root has stray bytes in its unused half passes, as long as its commitment is computed over those bytes. Stateful signatures verify under such a bundle. No stateless signature can: every hypertree node is cut to 16 bytes (`src/hash/ops.rs`, lines 41-52), so the recomputed root never equals the stored one (`src/sphincs_plus_c/hypertree.rs`, line 232).

## Does it matter

A little. I claim low. Nothing can be forged. The cost is silent: an account installed with such a bundle, or rotated to one, verifies everyday signatures and has no working recovery path, and nothing reports it until recovery is needed. No signer in this repository produces such a bundle, so it takes faulty or hostile tooling.

## What would fix it

Apply the same check to the hypertree root in `valid_public_key`, and to the next hypertree root in the example's rotation handlers.

## Words I introduce

None.

## 1. What the check covers

All line numbers are at `QuipNetwork/hashsigs-rs` commit `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`. "Dispatch" is `src/shrincs/dispatch.rs`.

| Field of the bundle | What `valid_public_key` checks (dispatch L168-182) |
|---|---|
| Stateful public key | decodes as 68 bytes; root has only zero bytes past the truncated length |
| Commitment | 32 bytes; equals the commitment recomputed from the other three fields |
| Stateless public seed | 32 bytes |
| Hypertree root | 32 bytes, and nothing else |

The changelog entry for the stateful-root check (L185-191) rests on two reasons: the library's signer never emits a root with stray bytes in the unused half, and the stateful path can never verify against one. Both reasons carry over to the hypertree root and the stateless path. The crate's note on the slot width says the same of every node value at a truncated profile (`src/lib.rs` L98-102), and section 2 shows that no stateless signature verifies. The one test of this check alters the stateful root only (dispatch L337-355).

## 2. One bundle through both paths

Take a 128s bundle with a correct stateful half, and set one of the last 16 bytes of the hypertree root to a non-zero value. Compute the commitment over the result.

| Step | Stateful path | Stateless path |
|---|---|---|
| Commitment matches the pinned one | yes (dispatch L159-166) | yes |
| `valid_public_key` | passes: the hypertree root is only checked for length | passes |
| Signature check | the stateful tree does not use the hypertree root, so a correct stateful signature verifies (dispatch L221-237) | the recomputed root is the output of a masked node hash, so its bytes past 16 are zero; it is compared with the stored root, which has a non-zero byte there (`src/sphincs_plus_c/hypertree.rs` L421-445 and L232) |
| Result | accepted | rejected for every signature |

The stateless result does not depend on the signer. The verifier feeds the stored root into the first digest (`src/sphincs_plus_c/mod.rs` L67-96), so a signer could use the same bytes there, but the final comparison is between a masked value and an unmasked one and cannot succeed. The helper that prepares a stateless signature for a separate verifier applies the same check and passes the same root on (dispatch L261-279).

## 3. Where such a bundle can come from

- **Not from this repository's signer.** The public root is built from masked node hashes (`src/sphincs_plus_c/hypertree.rs` L602-691), and key import recomputes both roots and rejects a mismatch (`src/sphincs_plus_c/key.rs` L335-343, `src/shrincs/key.rs` L190-216).
- **From anything that assembles a bundle itself.** A verifier sees only the four fields of the bundle. The Solana example installs a commitment at creation without seeing the bundle (example `processor.rs` L363-365), and its full rotation takes the next hypertree root from the caller and, for that root, checks only that the commitment equation holds (example `rotation.rs` L165-192).

So the path to harm is a wrong byte in the stateless half of a bundle at set-up or rotation, by a fault or by intent of whoever prepares it. The account then passes every stateful verification. The failure appears when the stateful leaves run out or the signer's state is lost, which is when the stateless path is the only one left.

## 4. What I did not check

- I did not build or run the library. The table in section 2 is from reading the code.
- I did not look at the Solidity verifier this crate mirrors. It is not among the pinned sources.
- `FND-005729` already reports that the example's rotation handlers skip the stateful-root check. If that is fixed by calling `valid_public_key` on the next bundle, the hypertree root would still pass, for the reason given here.
