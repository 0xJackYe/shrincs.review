# Baseline R2 (proposed)

Proposed 2026-12-11 by a baseline-update deliverable for `TASK-000304` (LEAD-D: which spec commit does each
implementation lane target?). R1 stays in `baseline/R1/`, unchanged; baselines are immutable (docs/02 §7.1).
**`baseline/CURRENT` still names R1**: switching to R2 is the owner's decision and is not part of this PR.

Everything here is link-and-pin, as in R1: no upstream file is copied into this repository.

## What changed from R1

| Change | Pins |
|---|---|
| `bip_window` recorded as a full commit ID, with evidence (path, blob, line) at the pinned commit and the position on the spec chain | `PIN-R2-impl-appliedpqc`, `-impl-yuvadm`, `-impl-mpc`, `-impl-bench`, `-impl-chialisp`, `-impl-rue`, `-impl-gsr`, `-libshrincs` |
| `bip_window` confirmed **absent** (`unpinned`): no spec commit is stated at the pin, and the code changes the stateful WOTS+C parameters | `PIN-R2-impl-flockroot` |
| Everything else carried at the same commit and fields | 24 pins |

No pin moved to a new commit. The canonical spec pin is still `4a01ad5`. Each pin's `changed_since_previous` says
what changed against its R1 predecessor.

## Spec-version map

Ten commits of `SHRINCS/shrincs-bip` are now located. Each is an ancestor of the next on `main`. Machine-readable
data is in [`spec-versions.json`](spec-versions.json).

| Spec commit | Date | Behind `4a01ad5` | Targeted by | Evidence at the pin |
|---|---|--:|---|---|
| `4cd63a6497a0ba7c5e99699b94d33973546d9e37` | 2026-09-14 | 207 | `impl-gsr` | `gsr/verifiers.py` L31 `SHRINCS_COMMIT`; README L8; vendored `impl/shrincs.py` blob equals upstream at this commit |
| `a5891ec5b360a732c097e1d6af1ae59515a2560a` | 2026-09-27 | 195 | `impl-chialisp`, `impl-rue` | `vectors.json` `upstream_commit` in both; chialisp README L20; rue `driver/src/lib.rs` L8 |
| `86cfca6ddcf79da87cd9a6d0ddc388cf43176b95` | 2026-10-18 | 185 | `libshrincs` | `test/spec/gen_vectors.py` L26 `PINNED_COMMIT`; README L12 |
| `0329bb2c0909a626c8135d1c8fbda01e50195b68` | 2026-10-28 | 176 | `impl-mpc` | README L30, short ID `0329bb2` (unique) |
| `ad93be730f0a774631b4e8aac9905f0071b1276b` | 2026-11-09 | 168 | `impl-bench` (verifier) | README L18 |
| `8a0c3050b3801d44527b6bdca514f2ac86c10fc1` | 2026-11-19 | 167 | `impl-bench` (vectors only) | README L18 |
| `ab78e53e09736576adc53a76a0e6aa0efbc8b6b7` | 2026-11-30 | 116 | `net-wallet` (from R1) | R1 |
| `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8` | 2026-12-07 | 77 | `net-node` (from R1), `impl-appliedpqc`, `impl-yuvadm` | appliedpqc `Cargo.toml` L3 and `tests/kat.json` L3; yuvadm README L60 and `tests/data/README.md` L44 |
| `5a6878a03bb9e7be713b310f3d7ca31d8a05ec14` | 2026-12-10 | 50 | R0 | R1 |
| `4a01ad55578d83931ffa4b29f6a8931691725a12` | 2026-12-10 | 0 | R1 and R2 canonical spec | R1 |

The window positions come from the GitHub compare API on `SHRINCS/shrincs-bip`, in each case with status "ahead",
0 commits diverged.

## Notes for differential testing

- **The windows are old.** Only `impl-appliedpqc` and `impl-yuvadm` (`f6ec72b`) are as recent as the node.
  Every other implementation targets a commit 167-207 behind the canonical spec. A disagreement with R1 vectors
  is expected until the delta between its window and `4a01ad5` is accounted for.
- **Flockroot will disagree by design.** `impl-flockroot` changes the stateful WOTS+C parameters, so it should
  not be scored against R1 stateful vectors at all.
- **yuvadm is a young repository.** `impl-yuvadm` was created 2026-12-03 (GitHub API). Its agreement is one
  week's work, which is context for how much weight it carries, not a finding.

## Affected tasks, findings and nodes

As of 2026-12-11, when this baseline was proposed. Records filed after that date are not listed here.

- **Tasks:**
  - The open R1 tasks on these implementations (`TASK-000065`, `TASK-000366`) and the graph-curation tasks
    `TASK-000098` to `TASK-000106` can cite R2 windows once R2 is current.
  - The R0 tasks on them (`TASK-000042` to `TASK-000049`, `TASK-000064`, `TASK-000150` to `TASK-000158`) are
    unaffected beyond the existing R0 to R1 re-pin rule.
- **Nodes:**
  - The nine `IMP-` nodes in `graph/implementations/` state windows taken from R1's short IDs. They can link the
    R2 pins and full IDs when R2 is current.
  - The `COD-` nodes for these implementations (80 files) cite R0 or R1 pins at unchanged commits and need no
    change.
- **Findings:** none. The 15 coverage notes that cite these implementations keep their R0 pins, as in R1.
