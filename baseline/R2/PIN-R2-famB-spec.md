---
id: "PIN-R2-famB-spec"
type: "baseline-pin"
title: "Blockstream SHRINCS LaTeX specification (family B)"
summary: "A separate LaTeX specification of a scheme also called SHRINCS, incompatible with the BIP family. Separate review lane."
key: "famB-spec"
baseline: "R2"
role: "separate lane (Q-B2)"
repo: "BlockstreamResearch/shrincs-specification"
commit: "85e77944bed51e1f6d1e029827932acda3ab4f83"
object_format: "sha1"
paths: {}
license: "CC0-1.0"
family: "B"
bip_window: "n/a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-famB-spec`. Unchanged: same commit and fields as R1."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-famB-spec: Blockstream SHRINCS LaTeX specification (family B)

Family B: follows a different specification and cannot share test vectors with the BIP.

## Pin

- Repository: `BlockstreamResearch/shrincs-specification`
- Commit: `85e77944bed51e1f6d1e029827932acda3ab4f83` (SHA-1 object format, 40 hex digits)
- Role in this review: separate lane (Q-B2)
- Family: B
- BIP window (spec commit it targets): n/a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/BlockstreamResearch/shrincs-specification/tree/85e77944bed51e1f6d1e029827932acda3ab4f83

## License

Upstream license as stated: `CC0-1.0`. CC0-1.0.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83`, CC0-1.0 (no conditions; credited as a courtesy).

## Changed since R1

From `PIN-R1-famB-spec`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.
