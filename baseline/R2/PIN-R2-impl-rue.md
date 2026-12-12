---
id: "PIN-R2-impl-rue"
type: "baseline-pin"
title: "rue-shrincs (Rue verifier with Rust driver, family A)"
summary: "A verify-only port in the Rue language with a Rust driver, targeting BIP window a5891ec5."
key: "impl-rue"
baseline: "R2"
role: "Tier-3, verify only + Rust driver"
repo: "Rigidity/rue-shrincs"
commit: "fd732341731364bc2963dcf75276d983432d0a45"
object_format: "sha1"
paths: {}
license: "Apache-2.0"
family: "A"
tier: "Tier-3"
bip_window: "a5891ec5b360a732c097e1d6af1ae59515a2560a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-impl-rue`. Same commit as R1. BIP window filled in as the full commit `a5891ec5b360a732c097e1d6af1ae59515a2560a` from evidence at the pinned commit (LEAD-D, TASK-000304); 195 commits behind R1's `4a01ad5` on the spec chain (an ancestor)."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-impl-rue: rue-shrincs (Rue verifier with Rust driver, family A)

Verify-only family-A code plus a Rust driver that can also sign. Apache-2.0 with NOTICE.

## Pin

- Repository: `Rigidity/rue-shrincs`
- Commit: `fd732341731364bc2963dcf75276d983432d0a45` (SHA-1 object format, 40 hex digits)
- Role in this review: Tier-3, verify only + Rust driver
- Family: A; tier Tier-3
- BIP window (spec commit it targets): a5891ec5b360a732c097e1d6af1ae59515a2560a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/Rigidity/rue-shrincs/tree/fd732341731364bc2963dcf75276d983432d0a45

## License

Upstream license as stated: `Apache-2.0`. Apache-2.0 with a NOTICE file.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template D, docs/02 §3.3)

> `Rigidity/rue-shrincs` at `fd732341731364bc2963dcf75276d983432d0a45`, Apache License 2.0. NOTICE: see the repository's NOTICE file (if any) at https://github.com/Rigidity/rue-shrincs/tree/fd732341731364bc2963dcf75276d983432d0a45. No files from it are included in this repository.

## Changed since R1

From `PIN-R1-impl-rue`. Same commit as R1. BIP window filled in as the full commit `a5891ec5b360a732c097e1d6af1ae59515a2560a` from evidence at the pinned commit (LEAD-D, TASK-000304); 195 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.

## BIP window evidence (R2)

Position: 195 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

- `driver/src/lib.rs` (blob `fda357cf7aa8889abe63ce395e02e89f3af9f0aa`), L8: "at SHRINCS BIP revision" with the full commit. https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/lib.rs#L8-L8
- `vectors/vectors.json` (blob `ed0fa64d75150f0d154487e83f60f2bb66d1f3e1`), L2: `upstream_commit`; the file is byte-identical to chialisp-shrincs's `vectors.json`. https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/vectors/vectors.json#L2-L2
