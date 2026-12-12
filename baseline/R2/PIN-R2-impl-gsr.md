---
id: "PIN-R2-impl-gsr"
type: "baseline-pin"
title: "shrincs-gsr (script verifier on a GSR node, family A)"
summary: "A script-level verifier running on a GSR regtest node, targeting BIP window 4cd63a6. No license."
key: "impl-gsr"
baseline: "R2"
role: "Tier-3, script verifier on a GSR node"
repo: "bitcoin-gsr/shrincs-gsr"
commit: "83ec6cc7f2028736796c44b8cb67019930792ebb"
object_format: "sha1"
paths: {}
license: "none"
family: "A"
tier: "Tier-3"
bip_window: "4cd63a6497a0ba7c5e99699b94d33973546d9e37"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-impl-gsr`. Same commit as R1. BIP window filled in as the full commit `4cd63a6497a0ba7c5e99699b94d33973546d9e37` from evidence at the pinned commit (LEAD-D, TASK-000304); 207 commits behind R1's `4a01ad5` on the spec chain (an ancestor)."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-impl-gsr: shrincs-gsr (script verifier on a GSR node, family A)

Verify-only family-A code expressed as script for a GSR node.

## Pin

- Repository: `bitcoin-gsr/shrincs-gsr`
- Commit: `83ec6cc7f2028736796c44b8cb67019930792ebb` (SHA-1 object format, 40 hex digits)
- Role in this review: Tier-3, script verifier on a GSR node
- Family: A; tier Tier-3
- BIP window (spec commit it targets): 4cd63a6497a0ba7c5e99699b94d33973546d9e37
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/bitcoin-gsr/shrincs-gsr/tree/83ec6cc7f2028736796c44b8cb67019930792ebb

## License

Upstream license as stated: `none`. No license. Run only in isolated no-network CI containers, never vendored (Q-B6).

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template A, docs/02 §3.3)

> `bitcoin-gsr/shrincs-gsr` at commit `83ec6cc7f2028736796c44b8cb67019930792ebb`, https://github.com/bitcoin-gsr/shrincs-gsr/tree/83ec6cc7f2028736796c44b8cb67019930792ebb. Licensed as stated in that repository: no license stated. Not copied into this repository.

## Changed since R1

From `PIN-R1-impl-gsr`. Same commit as R1. BIP window filled in as the full commit `4cd63a6497a0ba7c5e99699b94d33973546d9e37` from evidence at the pinned commit (LEAD-D, TASK-000304); 207 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.

## BIP window evidence (R2)

Position: 207 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

- `gsr/verifiers.py` (blob `e2cda66904afe1dc650c098113c07684585d6d2b`), L31: `SHRINCS_COMMIT` constant. https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/verifiers.py#L31-L31
- `README.md` (blob `183621ab3a7cc52cd5d0f7699031abf81b3699fb`), L8: "SHRINCS draft" link at the full commit. https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/README.md#L8-L8
- `impl/shrincs.py` (blob `dbc961805821766ed9911a4daf7da5deab109298`), L1-1610: the vendored reference; its blob equals `impl/shrincs.py` of `SHRINCS/shrincs-bip` at this commit. https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/impl/shrincs.py#L1-L1610
