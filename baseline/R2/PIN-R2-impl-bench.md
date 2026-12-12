---
id: "PIN-R2-impl-bench"
type: "baseline-pin"
title: "shrincs-bench (verify-only benchmark port, family A)"
summary: "A verify-only benchmarking port by a BIP author, targeting an older BIP window. No license."
key: "impl-bench"
baseline: "R2"
role: "Tier-2, verify only"
repo: "jonasnick/shrincs-bench"
commit: "13dd66d11acad092b0bf2dae64c511eb5570bd67"
object_format: "sha1"
paths: {}
license: "none"
family: "A"
tier: "Tier-2"
bip_window: "ad93be730f0a774631b4e8aac9905f0071b1276b"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-impl-bench`. Same commit as R1. BIP window filled in as the full commit `ad93be730f0a774631b4e8aac9905f0071b1276b` from evidence at the pinned commit (LEAD-D, TASK-000304); 168 commits behind R1's `4a01ad5` on the spec chain (an ancestor)."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-impl-bench: shrincs-bench (verify-only benchmark port, family A)

Verify-only family-A code targeting BIP commit `ad93be7`. Its author is a listed BIP author (docs/02 §2.3).

## Pin

- Repository: `jonasnick/shrincs-bench`
- Commit: `13dd66d11acad092b0bf2dae64c511eb5570bd67` (SHA-1 object format, 40 hex digits)
- Role in this review: Tier-2, verify only
- Family: A; tier Tier-2
- BIP window (spec commit it targets): ad93be730f0a774631b4e8aac9905f0071b1276b
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/jonasnick/shrincs-bench/tree/13dd66d11acad092b0bf2dae64c511eb5570bd67

## License

Upstream license as stated: `none`. No license. Built and run only inside isolated no-network CI containers, never vendored (Q-B6). Quotations: 50/150 words.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template A, docs/02 §3.3)

> `jonasnick/shrincs-bench` at commit `13dd66d11acad092b0bf2dae64c511eb5570bd67`, https://github.com/jonasnick/shrincs-bench/tree/13dd66d11acad092b0bf2dae64c511eb5570bd67. Licensed as stated in that repository: no license stated. Not copied into this repository.

## Changed since R1

From `PIN-R1-impl-bench`. Same commit as R1. BIP window filled in as the full commit `ad93be730f0a774631b4e8aac9905f0071b1276b` from evidence at the pinned commit (LEAD-D, TASK-000304); 168 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.

## BIP window evidence (R2)

Position: 168 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

- `README.md` (blob `fb83631b9c14539b926854afafc74cacba7592d0`), L18: `verifier/shrincs_verify.cpp` follows `shrincs_verify` "as of commit `ad93be73…`, the last to change it"; vectors generated and checked at `8a0c3050b3801d44527b6bdca514f2ac86c10fc1`. https://github.com/jonasnick/shrincs-bench/blob/13dd66d11acad092b0bf2dae64c511eb5570bd67/README.md#L18-L18

Two commits are named: `ad93be7` for the verification logic (the window recorded here) and `8a0c305` for the vectors, which is the next commit on the spec chain (167 behind R1). The README says `ad93be7` was the last commit to change `shrincs_verify` before the vectors were made.
