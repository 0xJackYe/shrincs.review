---
id: "PIN-R2-impl-chialisp"
type: "baseline-pin"
title: "chialisp-shrincs (CLVM verifier, family A)"
summary: "A verify-only port for the Chialisp virtual machine, targeting BIP window a5891ec5."
key: "impl-chialisp"
baseline: "R2"
role: "Tier-3, verify only (CLVM)"
repo: "bramcohen/chialisp-shrincs"
commit: "285fd6f38ae30e5a55eb55da69b470e6db193ba8"
object_format: "sha1"
paths: {}
license: "Apache-2.0"
family: "A"
tier: "Tier-3"
bip_window: "a5891ec5b360a732c097e1d6af1ae59515a2560a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-impl-chialisp`. Same commit as R1. BIP window filled in as the full commit `a5891ec5b360a732c097e1d6af1ae59515a2560a` from evidence at the pinned commit (LEAD-D, TASK-000304); 195 commits behind R1's `4a01ad5` on the spec chain (an ancestor)."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-impl-chialisp: chialisp-shrincs (CLVM verifier, family A)

Verify-only family-A code for CLVM. Supports only empty `ctx` per the coverage matrix in docs/02 §6.5.

## Pin

- Repository: `bramcohen/chialisp-shrincs`
- Commit: `285fd6f38ae30e5a55eb55da69b470e6db193ba8` (SHA-1 object format, 40 hex digits)
- Role in this review: Tier-3, verify only (CLVM)
- Family: A; tier Tier-3
- BIP window (spec commit it targets): a5891ec5b360a732c097e1d6af1ae59515a2560a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/bramcohen/chialisp-shrincs/tree/285fd6f38ae30e5a55eb55da69b470e6db193ba8

## License

Upstream license as stated: `Apache-2.0`. Apache-2.0.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template D, docs/02 §3.3)

> `bramcohen/chialisp-shrincs` at `285fd6f38ae30e5a55eb55da69b470e6db193ba8`, Apache License 2.0. NOTICE: see the repository's NOTICE file (if any) at https://github.com/bramcohen/chialisp-shrincs/tree/285fd6f38ae30e5a55eb55da69b470e6db193ba8. No files from it are included in this repository.

## Changed since R1

From `PIN-R1-impl-chialisp`. Same commit as R1. BIP window filled in as the full commit `a5891ec5b360a732c097e1d6af1ae59515a2560a` from evidence at the pinned commit (LEAD-D, TASK-000304); 195 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.

## BIP window evidence (R2)

Position: 195 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

- `README.md` (blob `416d58e0345b6970824bd07b3eec57b71f87b751`), L20: spec link at the full commit; reference fetched at the same commit (L28, L49). https://github.com/bramcohen/chialisp-shrincs/blob/285fd6f38ae30e5a55eb55da69b470e6db193ba8/README.md#L20-L20
- `vectors.json` (blob `ed0fa64d75150f0d154487e83f60f2bb66d1f3e1`), L2: `upstream_commit`. https://github.com/bramcohen/chialisp-shrincs/blob/285fd6f38ae30e5a55eb55da69b470e6db193ba8/vectors.json#L2-L2
