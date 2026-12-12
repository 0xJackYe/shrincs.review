---
id: "PIN-R2-impl-yuvadm"
type: "baseline-pin"
title: "yuvadm shrincs (Rust no_std, family A)"
summary: "A no_std Rust implementation of the BIP draft. Same vector fingerprints as R0 at its BIP window."
key: "impl-yuvadm"
baseline: "R2"
role: "Tier-1 differential target (Rust, no_std)"
repo: "yuvadm/shrincs"
commit: "fa5eb85a664562efc74a50a99b69e4cdf71819ca"
object_format: "sha1"
paths: {}
license: "MIT"
family: "A"
tier: "Tier-1"
bip_window: "f6ec72bce4835a4b881a759c464c34c1aeb6d7a8"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-impl-yuvadm`. Same commit as R1. BIP window filled in as the full commit `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8` from evidence at the pinned commit (LEAD-D, TASK-000304); 77 commits behind R1's `4a01ad5` on the spec chain (an ancestor)."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-impl-yuvadm: yuvadm shrincs (Rust no_std, family A)

A signing and verifying `no_std` Rust implementation of family A, targeting BIP commit `f6ec72b`. Its author also contributes to shrincs-bip (docs/02 §2.3). A Tier-1 differential target.

## Pin

- Repository: `yuvadm/shrincs`
- Commit: `fa5eb85a664562efc74a50a99b69e4cdf71819ca` (SHA-1 object format, 40 hex digits)
- Role in this review: Tier-1 differential target (Rust, no_std)
- Family: A; tier Tier-1
- BIP window (spec commit it targets): f6ec72bce4835a4b881a759c464c34c1aeb6d7a8
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/yuvadm/shrincs/tree/fa5eb85a664562efc74a50a99b69e4cdf71819ca

## License

Upstream license as stated: `MIT`. MIT (copyright holder as stated in the repository's LICENSE file).

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `yuvadm/shrincs` at `fa5eb85a664562efc74a50a99b69e4cdf71819ca`, MIT, Copyright (c) as stated in the repository LICENSE.

## Changed since R1

From `PIN-R1-impl-yuvadm`. Same commit as R1. BIP window filled in as the full commit `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8` from evidence at the pinned commit (LEAD-D, TASK-000304); 77 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.

## BIP window evidence (R2)

Position: 77 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

- `README.md` (blob `76731ef7b8015d573b08721a25ab16ade4881380`), L60: spec link at the full commit. https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/README.md#L60-L60
- `tests/data/README.md` (blob `efcffb05c506d8a33d8a51993930968712542e67`), L44: Python reference link at the full commit; vector fingerprints `d63891b6…` (L14) and `bb95274a…` (L28) match R1's. https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/tests/data/README.md#L44-L44

The repository was created 2026-12-03T10:20:24Z (GitHub API), eight days before the audit: a young Tier-1 differential target. That is context for the weight its agreement carries, not a finding.
