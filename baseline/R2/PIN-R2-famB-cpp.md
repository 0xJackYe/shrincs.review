---
id: "PIN-R2-famB-cpp"
type: "baseline-pin"
title: "shrincs-cpp (C++, family B)"
summary: "C++ implementation of the family-B specification. Separate lane."
key: "famB-cpp"
baseline: "R2"
role: "separate lane"
repo: "BlockstreamResearch/shrincs-cpp"
commit: "7643d9530c568f8671b21b9502e51bd9722b2e8d"
object_format: "sha1"
paths: {}
license: "CC0-1.0"
family: "B"
bip_window: "n/a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-famB-cpp`. Unchanged: same commit and fields as R1."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-famB-cpp: shrincs-cpp (C++, family B)

Family B C++ code.

## Pin

- Repository: `BlockstreamResearch/shrincs-cpp`
- Commit: `7643d9530c568f8671b21b9502e51bd9722b2e8d` (SHA-1 object format, 40 hex digits)
- Role in this review: separate lane
- Family: B
- BIP window (spec commit it targets): n/a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/BlockstreamResearch/shrincs-cpp/tree/7643d9530c568f8671b21b9502e51bd9722b2e8d

## License

Upstream license as stated: `CC0-1.0`. CC0-1.0.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d`, CC0-1.0 (no conditions; credited as a courtesy).

## Changed since R1

From `PIN-R1-famB-cpp`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.
