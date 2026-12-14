---
id: "PIN-R3-impl-chialisp"
type: "baseline-pin"
title: "chialisp-shrincs (CLVM verifier, family A)"
summary: "A verify-only port for the Chialisp virtual machine, targeting BIP window a5891ec5."
key: "impl-chialisp"
baseline: "R3"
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
date_pinned: "2026-12-14"
changed_since_previous: "From `PIN-R2-impl-chialisp`. Unchanged: same commit and fields as R2."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R3-impl-chialisp: chialisp-shrincs (CLVM verifier, family A)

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

## Changed since R2

From `PIN-R2-impl-chialisp`. Unchanged: same commit and fields as R2.
