---
id: "PIN-R2-impl-appliedpqc"
type: "baseline-pin"
title: "AppliedPQC shrincs-rs (Rust, family A)"
summary: "Rust implementation of the BIP draft with full API and component functions. Same vector fingerprints as R0 at its BIP window."
key: "impl-appliedpqc"
baseline: "R2"
role: "Tier-1 differential target (Rust, full API + components)"
repo: "AppliedPQC/shrincs-rs"
commit: "e4b37e8c7536ae54f616f55d7e5f73970ad18918"
object_format: "sha1"
paths: {}
license: "CC0-1.0"
family: "A"
tier: "Tier-1"
bip_window: "f6ec72bce4835a4b881a759c464c34c1aeb6d7a8"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-impl-appliedpqc`. Same commit as R1. BIP window filled in as the full commit `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8` from evidence at the pinned commit (LEAD-D, TASK-000304); 77 commits behind R1's `4a01ad5` on the spec chain (an ancestor)."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-impl-appliedpqc: AppliedPQC shrincs-rs (Rust, family A)

A signing and verifying Rust implementation of family A, targeting BIP commit `f6ec72b`, which produces the same vector fingerprints as R0. A Tier-1 differential cross-test target.

## Pin

- Repository: `AppliedPQC/shrincs-rs`
- Commit: `e4b37e8c7536ae54f616f55d7e5f73970ad18918` (SHA-1 object format, 40 hex digits)
- Role in this review: Tier-1 differential target (Rust, full API + components)
- Family: A; tier Tier-1
- BIP window (spec commit it targets): f6ec72bce4835a4b881a759c464c34c1aeb6d7a8
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/AppliedPQC/shrincs-rs/tree/e4b37e8c7536ae54f616f55d7e5f73970ad18918

## License

Upstream license as stated: `CC0-1.0`. CC0-1.0 (no conditions; credited as a courtesy).

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `AppliedPQC/shrincs-rs` at `e4b37e8c7536ae54f616f55d7e5f73970ad18918`, CC0-1.0 (no conditions; credited as a courtesy).

## Changed since R1

From `PIN-R1-impl-appliedpqc`. Same commit as R1. BIP window filled in as the full commit `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8` from evidence at the pinned commit (LEAD-D, TASK-000304); 77 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.

## BIP window evidence (R2)

Position: 77 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

- `Cargo.toml` (blob `aa2929147f5853342bad372380026c1bf0da2ac9`), L3: package version `0.1.0+f6ec72b`. https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/Cargo.toml#L3-L3
- `tests/kat.json` (blob `d128fbb06d32235eb50665431024e6abf673ef8d`), L2-3: `_source` shrincs-bip, `_commit` the full ID. https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/tests/kat.json#L2-L3
