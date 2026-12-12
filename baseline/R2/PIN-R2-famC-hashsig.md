---
id: "PIN-R2-famC-hashsig"
type: "baseline-pin"
title: "hashsig (family C, inventory only)"
summary: "Code following the ePrint paper directly (family C). Out of review and CI scope."
key: "famC-hashsig"
baseline: "R2"
role: "inventory only (out of review/CI scope, Q-B2/Q-B6)"
repo: "andrepatta/hashsig"
commit: "da711b11f03c4af0d610996f89848e9e15770b73"
object_format: "sha1"
paths: {}
license: "MIT"
family: "C"
bip_window: "n/a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-famC-hashsig`. Unchanged: same commit and fields as R1."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-famC-hashsig: hashsig (family C, inventory only)

Family C: inventory only.

## Pin

- Repository: `andrepatta/hashsig`
- Commit: `da711b11f03c4af0d610996f89848e9e15770b73` (SHA-1 object format, 40 hex digits)
- Role in this review: inventory only (out of review/CI scope, Q-B2/Q-B6)
- Family: C
- BIP window (spec commit it targets): n/a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/andrepatta/hashsig/tree/da711b11f03c4af0d610996f89848e9e15770b73

## License

Upstream license as stated: `MIT`. MIT.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `andrepatta/hashsig` at `da711b11f03c4af0d610996f89848e9e15770b73`, MIT, Copyright (c) as stated in the repository LICENSE.

## Changed since R1

From `PIN-R1-famC-hashsig`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.
