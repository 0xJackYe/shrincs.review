---
id: "PIN-R2-rel-camus"
type: "baseline-pin"
title: "camus-shrincs-kit (related work)"
summary: "A contest kit related to SHRINCS-style designs. Related work only."
key: "rel-camus"
baseline: "R2"
role: "Related work only (graph pin only)"
repo: "SimsGautam/camus-shrincs-kit"
commit: "dd96cef5daa95d13ab43d02e9665b8ed5e986f7d"
object_format: "sha1"
paths: {}
license: "MIT"
family: "-"
bip_window: "n/a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-rel-camus`. Unchanged: same commit and fields as R1."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-rel-camus: camus-shrincs-kit (related work)

Related work, graph pin only.

## Pin

- Repository: `SimsGautam/camus-shrincs-kit`
- Commit: `dd96cef5daa95d13ab43d02e9665b8ed5e986f7d` (SHA-1 object format, 40 hex digits)
- Role in this review: Related work only (graph pin only)
- Family: not an implementation family
- BIP window (spec commit it targets): n/a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/SimsGautam/camus-shrincs-kit/tree/dd96cef5daa95d13ab43d02e9665b8ed5e986f7d

## License

Upstream license as stated: `MIT`. MIT.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `SimsGautam/camus-shrincs-kit` at `dd96cef5daa95d13ab43d02e9665b8ed5e986f7d`, MIT, Copyright (c) as stated in the repository LICENSE.

## Changed since R1

From `PIN-R1-rel-camus`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.
