---
id: "PIN-R2-impl-mpc"
type: "baseline-pin"
title: "SHRINCS-MPC (Rust crate with MPC wrapper, family A)"
summary: "A Rust crate with a multi-party-computation wrapper, targeting an older BIP window with an older signature fingerprint."
key: "impl-mpc"
baseline: "R2"
role: "Tier-2 (needs a window-aware run)"
repo: "pGerhart/SHRINCS-MPC"
commit: "431a01456b2376fb9bb0082ba7da2b19af1822e0"
object_format: "sha1"
paths: {}
license: "MIT"
family: "A"
tier: "Tier-2"
bip_window: "0329bb2c0909a626c8135d1c8fbda01e50195b68"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-impl-mpc`. Same commit as R1. BIP window filled in as the full commit `0329bb2c0909a626c8135d1c8fbda01e50195b68` from evidence at the pinned commit (LEAD-D, TASK-000304); 176 commits behind R1's `4a01ad5` on the spec chain (an ancestor)."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-impl-mpc: SHRINCS-MPC (Rust crate with MPC wrapper, family A)

A signing Rust crate of family A with an MPC wrapper. It targets BIP commit `0329bb2`, so cross-tests must compare it against vectors regenerated at that window.

## Pin

- Repository: `pGerhart/SHRINCS-MPC`
- Commit: `431a01456b2376fb9bb0082ba7da2b19af1822e0` (SHA-1 object format, 40 hex digits)
- Role in this review: Tier-2 (needs a window-aware run)
- Family: A; tier Tier-2
- BIP window (spec commit it targets): 0329bb2c0909a626c8135d1c8fbda01e50195b68
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/pGerhart/SHRINCS-MPC/tree/431a01456b2376fb9bb0082ba7da2b19af1822e0

## License

Upstream license as stated: `MIT`. MIT.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0`, MIT, Copyright (c) as stated in the repository LICENSE.

## Changed since R1

From `PIN-R1-impl-mpc`. Same commit as R1. BIP window filled in as the full commit `0329bb2c0909a626c8135d1c8fbda01e50195b68` from evidence at the pinned commit (LEAD-D, TASK-000304); 176 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.

## BIP window evidence (R2)

Position: 176 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

- `README.md` (blob `bb4b3b146b18d2a9d4ca550f787aeb44433f4c31`), L30: known-answer vectors from `impl/shrincs.py` "at commit `0329bb2`" (short ID; the link itself points at `main`). https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L30-L30

The short ID resolves uniquely to the full commit on `SHRINCS/shrincs-bip`.
