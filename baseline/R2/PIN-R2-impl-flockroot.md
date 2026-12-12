---
id: "PIN-R2-impl-flockroot"
type: "baseline-pin"
title: "flockroot (family A, BIP window unpinned)"
summary: "An implementation believed to follow family A, with no declared BIP window. Two copyright holders."
key: "impl-flockroot"
baseline: "R2"
role: "Tier-2"
repo: "starius/flockroot"
commit: "246f2559e7447f2471f5b0cddfb625232b7ce00d"
object_format: "sha1"
paths: {}
license: "MIT AND (MIT OR Apache-2.0)"
family: "A"
tier: "Tier-2"
bip_window: "unpinned"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-impl-flockroot`. Same commit as R1. BIP window confirmed absent from evidence at the pinned commit (LEAD-D, TASK-000304); not determinable: no spec commit is stated."
unverified: ["paths", "constant_time_claim", "family"]
---

# PIN-R2-impl-flockroot: flockroot (family A, BIP window unpinned)

Family membership is docs/02's inference, and the BIP window is not pinned. Its author also contributes to shrincs-bip (docs/02 §2.3, X6).

## Pin

- Repository: `starius/flockroot`
- Commit: `246f2559e7447f2471f5b0cddfb625232b7ce00d` (SHA-1 object format, 40 hex digits)
- Role in this review: Tier-2
- Family: A; tier Tier-2
- BIP window (spec commit it targets): unpinned
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/starius/flockroot/tree/246f2559e7447f2471f5b0cddfb625232b7ce00d

## License

Upstream license as stated: `MIT AND (MIT OR Apache-2.0)`. Three license files: LICENSE is MIT, Copyright (c) 2026 Boris Nagaev; LICENSE-MIT is MIT, Copyright (c) 2026 Succinct Labs, Benedikt Bunz and William Wang; LICENSE-APACHE is Apache-2.0 (docs/02 X6).

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d`, MIT, Copyright (c) 2026 Boris Nagaev; and MIT, Copyright (c) 2026 Succinct Labs, Benedikt Bunz and William Wang (also offered under Apache-2.0).

## Changed since R1

From `PIN-R1-impl-flockroot`. Same commit as R1. BIP window confirmed absent from evidence at the pinned commit (LEAD-D, TASK-000304); not determinable: no spec commit is stated.

Fields marked unverified: `paths`, `constant_time_claim`, `family`. They need checking against upstream before any finding relies on them.

## BIP window evidence (R2)

Position: not determinable: no spec commit is stated.

- `docs/implementation.md` (blob `ae056af753a1785e0cf8a56d102e1194cefc6533`), L47-68: describes an experimental `w = 2` WOTS+C and a vector generator that reuses the specification's Python "after applying this experimental parameter set"; no spec commit is named. https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/docs/implementation.md#L47-L68
- `tests/generate_vectors.py` (blob `b4a78f732adb74830e5c5eb8dac03a633853132e`), L32: `--shrincs-dir` takes an unpinned checkout. https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/tests/generate_vectors.py#L32-L32

No spec commit is stated anywhere at the pin (README, docs, Cargo.toml, tests and sources searched). The implementation also changes the stateful WOTS+C parameters (`w = 2`), so it is not a conforming implementation of any spec commit; differential testing against R1 stateful vectors will disagree by design.
