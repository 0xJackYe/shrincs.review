---
id: "PIN-R2-famB-c"
type: "baseline-pin"
title: "shrincs-c (C, family B)"
summary: "C implementation of the family-B specification. No license. Separate lane."
key: "famB-c"
baseline: "R2"
role: "separate lane"
repo: "BlockstreamResearch/shrincs-c"
commit: "345b0a64ce8d00c16c35952375dea6d13ec48c85"
object_format: "sha1"
paths: {}
license: "none"
family: "B"
bip_window: "n/a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-famB-c`. Unchanged: same commit and fields as R1."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-famB-c: shrincs-c (C, family B)

Family B C code.

## Pin

- Repository: `BlockstreamResearch/shrincs-c`
- Commit: `345b0a64ce8d00c16c35952375dea6d13ec48c85` (SHA-1 object format, 40 hex digits)
- Role in this review: separate lane
- Family: B
- BIP window (spec commit it targets): n/a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/BlockstreamResearch/shrincs-c/tree/345b0a64ce8d00c16c35952375dea6d13ec48c85

## License

Upstream license as stated: `none`. No license. Quotations: 50/150 words.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template A, docs/02 §3.3)

> `BlockstreamResearch/shrincs-c` at commit `345b0a64ce8d00c16c35952375dea6d13ec48c85`, https://github.com/BlockstreamResearch/shrincs-c/tree/345b0a64ce8d00c16c35952375dea6d13ec48c85. Licensed as stated in that repository: no license stated. Not copied into this repository.

## Changed since R1

From `PIN-R1-famB-c`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.
