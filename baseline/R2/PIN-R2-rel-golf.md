---
id: "PIN-R2-rel-golf"
type: "baseline-pin"
title: "shrincs.golf (related work: Lean contest kit)"
summary: "A Lean contest kit for new signature designs. Related work only; not the BIP algorithms."
key: "rel-golf"
baseline: "R2"
role: "Related work only (graph pin only; Lean contest kit for new designs, not the BIP)"
repo: "Layr-Labs/shrincs.golf"
branch: "master"
commit: "248bc2094066e6566975fd8dfd486af571b9af6d"
object_format: "sha1"
paths: {}
license: "Apache-2.0"
family: "-"
bip_window: "n/a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-rel-golf`. Unchanged: same commit and fields as R1."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-rel-golf: shrincs.golf (related work: Lean contest kit)

Related work, graph pin only.

## Pin

- Repository: `Layr-Labs/shrincs.golf` (branch `master`)
- Commit: `248bc2094066e6566975fd8dfd486af571b9af6d` (SHA-1 object format, 40 hex digits)
- Role in this review: Related work only (graph pin only; Lean contest kit for new designs, not the BIP)
- Family: not an implementation family
- BIP window (spec commit it targets): n/a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/Layr-Labs/shrincs.golf/tree/248bc2094066e6566975fd8dfd486af571b9af6d

## License

Upstream license as stated: `Apache-2.0`. Apache-2.0.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template D, docs/02 §3.3)

> `Layr-Labs/shrincs.golf` at `248bc2094066e6566975fd8dfd486af571b9af6d`, Apache License 2.0. NOTICE: see the repository's NOTICE file (if any) at https://github.com/Layr-Labs/shrincs.golf/tree/248bc2094066e6566975fd8dfd486af571b9af6d. No files from it are included in this repository.

## Changed since R1

From `PIN-R1-rel-golf`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.
