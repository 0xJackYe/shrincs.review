---
id: "PIN-R3-impl-rue"
type: "baseline-pin"
title: "rue-shrincs (Rue verifier with Rust driver, family A)"
summary: "A verify-only port in the Rue language with a Rust driver, targeting BIP window a5891ec5."
key: "impl-rue"
baseline: "R3"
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
date_pinned: "2026-12-14"
changed_since_previous: "From `PIN-R2-impl-rue`. Unchanged: same commit and fields as R2."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R3-impl-rue: rue-shrincs (Rue verifier with Rust driver, family A)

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

## Changed since R2

From `PIN-R2-impl-rue`. Unchanged: same commit and fields as R2.
