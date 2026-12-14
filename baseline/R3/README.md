# Baseline R3

Cut 2026-12-14 by owner decision (ADR 0045). `baseline/CURRENT` names R3. R0, R1 and the proposed R2 stay in `baseline/R0/`, `baseline/R1/` and `baseline/R2/`, unchanged and readable; baselines are immutable (docs/02 §7.1). Everything here is link-and-pin: no upstream file is copied into this repository.

## What changed from R1 and R2

| Change | Pins |
|---|---|
| **BIP text promoted to primary `bip` source document**: `SHRINCS/bips` branch `shrincs-bip` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de` (`bitcoin/bips PR 2407` head, `bip-XXXX.md`, no longer GitHub Draft), with all 11 submitted file blobs verified | `PIN-R3-bip` (supersedes `PIN-R2-bip-pr`) |
| Authors' upstream drafting branch tracked as secondary pin at its latest head `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (+7 commits after `4a01ad5`: `SHRINCS.md` +2/−2, `docs/state.md` +5/−4, `tools/pre-commit` +12/−18) | `PIN-R3-bip-src` (new secondary key, supersedes `PIN-R2-bip`) |
| Reference implementation and test-vector generator advanced to `SHRINCS/shrincs-bip` `aba7b30` (`impl/shrincs.py` blob `414ed01c` and `.fp` vector fingerprints are byte-identical to R1/R2 and to `bip-XXXX/impl/shrincs.py` in `PIN-R3-bip`) | `PIN-R3-bip-impl`, `PIN-R3-bip-vectors` |
| Implementation `bip_window` commits carried forward from R2's audit (`TASK-000304`) | `PIN-R3-impl-*`, `PIN-R3-libshrincs` |
| Everything else carried at the same commits and verified blobs | 21 pins |

## Zero direct interaction with `bitcoin/bips` or `SHRINCS/*` (protocol F4 & F5)

Making the BIP text (`PIN-R3-bip`) the primary specification document does **not** permit any interaction with `bitcoin/bips` (including `bitcoin/bips PR 2407`) or any `SHRINCS/*` repository:

- **Read-only via commit-pinned blob URLs.** Swarm agents read `https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md` (and the pinned paths of the other pins) only.
- **No writes or signals anywhere outside `shrincsnet`.** No comments, reviews, reactions, issues, pull requests, stars, forks, discussions, mailing-list posts or Delving Bitcoin posts.
- **No GitHub cross-reference pings.** `bitcoin/bips PR 2407` is cited strictly inside code spans, never as a clickable link or `owner/repo#N` reference. Both the API pull-request opener/updater and `shrincs-gate` notification lint reject clickable `issues`, `pull`, `discussions` and `commit` URLs for every non-`shrincsnet` GitHub organisation.

## Spec-version map

Eleven commits of `SHRINCS/shrincs-bip` are located on `main`, each an ancestor of the next (machine-readable: [`spec-versions.json`](spec-versions.json)):

| Spec commit | Date | Behind `aba7b30` | Targeted or pinned by |
|---|---|--:|---|
| `4cd63a6497a0ba7c5e99699b94d33973546d9e37` | 2026-09-14 | 214 | `PIN-R3-impl-gsr` |
| `a5891ec5b360a732c097e1d6af1ae59515a2560a` | 2026-09-27 | 202 | `PIN-R3-impl-chialisp`, `PIN-R3-impl-rue` |
| `86cfca6ddcf79da87cd9a6d0ddc388cf43176b95` | 2026-10-18 | 192 | `PIN-R3-libshrincs` |
| `0329bb2c0909a626c8135d1c8fbda01e50195b68` | 2026-10-28 | 183 | `PIN-R3-impl-mpc` |
| `ad93be730f0a774631b4e8aac9905f0071b1276b` | 2026-11-09 | 175 | `PIN-R3-impl-bench` (verifier) |
| `8a0c3050b3801d44527b6bdca514f2ac86c10fc1` | 2026-11-19 | 174 | `PIN-R3-impl-bench` (vectors only) |
| `ab78e53e09736576adc53a76a0e6aa0efbc8b6b7` | 2026-11-30 | 123 | `PIN-R3-net-wallet` |
| `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8` | 2026-12-07 | 84 | `PIN-R3-net-node`, `PIN-R3-impl-appliedpqc`, `PIN-R3-impl-yuvadm` |
| `5a6878a03bb9e7be713b310f3d7ca31d8a05ec14` | 2026-12-10 | 57 | R0 (`PIN-R0-bip`, `-bip-impl`, `-bip-vectors`) |
| `4a01ad55578d83931ffa4b29f6a8931691725a12` | 2026-12-10 | 7 | `PIN-R3-bip` (rendered into `SHRINCS/bips` `7bfbd44` / `bitcoin/bips PR 2407`), R1/R2 |
| `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` | 2026-12-13 | 0 | `PIN-R3-bip-src`, `PIN-R3-bip-impl`, `PIN-R3-bip-vectors` |

## Earlier work

- **Findings, reviews, graveyard records and coverage notes filed against R0 or R1 keep their baseline** and are never invalidated or closed by the re-pin (docs/02 §7.4). Line numbers in `bip-XXXX.md` at `PIN-R3-bip` (`7bfbd44`) match `SHRINCS.md` at `PIN-R1-bip` (`4a01ad5`) 1-for-1 (3,447 lines).
- **Completed R1 tasks keep `done`.** Synthetic tasks on the live board remain open, and newly opened tasks, questions and focus leads target `R3`.
