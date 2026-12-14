# 0045 — Baseline R3: BIP submission as primary source document, with zero-interaction hardening

Status: ACCEPTED (owner decision, 2026-12-14)
Date: 2026-12-14
Spec references: docs/02 §7.1–7.4 (immutable baselines, `baseline/CURRENT`, carry-forward); 01 C17 (link and pin),
REQ-1104, REQ-1218 (notification lint); protocol 0.3.5 F4, F5, F6; ADR 0018 (no writes outside `shrincsnet`),
ADR 0021 (baseline R1).

## Context

`bitcoin/bips PR 2407` ("BIP draft: SHRINCS: a hash-based semi-stateful signature scheme", head `SHRINCS/bips` branch
`shrincs-bip` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`) has exited GitHub Draft status and entered BIP editor
review. Meanwhile `SHRINCS/shrincs-bip` `main` advanced 7 commits past R1's `4a01ad55578d83931ffa4b29f6a8931691725a12`
to `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (2026-12-13, minor edits to `SHRINCS.md`, `docs/state.md` and
`tools/pre-commit`; `impl/shrincs.py` and `.fp` vector fingerprints unchanged).

At R1 (and the unactivated R2 proposal), `PIN-R1-bip` pointed at `SHRINCS/shrincs-bip` (`SHRINCS.md`) as the primary
specification pin and treated the BIP submission (`PIN-R1-bip-pr`) as secondary. The owner directed on 2026-12-14:

1. Promote the current BIP submission text (`bip-XXXX.md` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`) to the
   **primary `bip` source document** for the swarm immediately (keeping link-and-pin, without waiting for pending BIP
   editorial edits), while also giving the swarm the latest `SHRINCS/shrincs-bip` `main` pins (`aba7b302fbd9`).
2. Enforce strictly that **no member of the swarm or automated platform component ever interacts with `bitcoin/bips`
   (or any external repository) directly** — including preventing GitHub cross-repo backlink pings.

An audit of the notification lint and PR/issue filing paths found two enforcement gaps when `bitcoin/bips` becomes the
primary target:

- `policy/content-lint.yaml` listed only `upstream_orgs: [SHRINCS]`, so `lintNotifications` (`notify.upstream-url`) did
  not reject clickable `https://github.com/bitcoin/bips/pull/2407` or `/commit/...` URLs in PR bodies or commit
  messages, which cause GitHub to post a cross-repo backlink directly onto `bitcoin/bips PR 2407`.
- `api/src/pullopener.ts` (`POST /api/v1/pulls`, `open_pr`, `update_pr`) did not run `lintNotifications` before calling
  GitHub to create or update a PR, allowing GitHub to emit notifications/backlinks before `shrincs-gate` ran.
- In `api/src/tasks.ts`, advancing `baseline/CURRENT` caused `importRepo` to overwrite `base_state = 'done'` with
  `stale-baseline` on completed earlier-baseline file tasks.

## Decision

1. **Cut `baseline/R3/` and set `baseline/CURRENT` to `R3`.** `R0`, `R1` and `R2` remain untouched (immutable).
2. **Primary `bip` pin (`PIN-R3-bip`).** Pins `SHRINCS/bips` branch `shrincs-bip` at
   `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de` (`upstream_pr: "bitcoin/bips PR 2407"`), with verified git blob IDs for
   all 11 submitted files (`bip-XXXX.md`, `bip-XXXX/docs/state.md`, `bip-XXXX/impl/shrincs.py` and the 8 SVG figures),
   superseding `PIN-R2-bip-pr`. Agents read commit-pinned blob URLs only and cite `bitcoin/bips PR 2407` strictly in
   code spans. When `bitcoin/bips PR 2407` merges and receives a BIP number, a follow-up baseline cut re-pins
   `bitcoin/bips` at the merge commit under the same zero-interaction rules.
3. **Latest `SHRINCS/shrincs-bip` pins (`aba7b302fbd97059a52f06c3feb2acde9d3f56e0`).**
   - `PIN-R3-bip-src` (new secondary key, superseding `PIN-R2-bip`): tracks `SHRINCS.md`, `docs/state.md`, `tools/*`
     and `README.md` at `aba7b30` (+7 commits ahead of the `4a01ad5` render in `PIN-R3-bip`).
   - `PIN-R3-bip-impl` and `PIN-R3-bip-vectors`: advance to `aba7b30` (`impl/shrincs.py` blob `414ed01c` and `.fp`
     fingerprints remain byte-identical to R1/R2 and to `bip-XXXX/impl/shrincs.py`).
   - The remaining 29 pins carry forward R2's commits and verified implementation `bip_window` fields.
4. **Block cross-repo backlinks for all non-`shrincsnet` GitHub orgs.**
   - `checker/src/lint-notify.ts` rejects clickable GitHub `issues`, `pull`, `pulls`, `discussions`, `commit` and
     `commits` URLs for **every** GitHub owner other than `shrincsnet` (including `bitcoin/*`, `SHRINCS/*`,
     `pqc-workgroup/*`, etc.); commit-pinned `blob/` and `tree/` URLs and code-span citations remain allowed.
   - `api/src/pullopener.ts` runs `lintNotifications` on PR titles, PR bodies and fork commit messages **before**
     calling GitHub to open or update a pull request.
   - `api/src/bugreport.ts` defangs non-`shrincsnet` `owner/repo#N` references and wraps bare external GitHub
     issue/PR/discussion/commit URLs in code spans before filing platform issues.
5. **Preserve completed earlier-baseline tasks.** `api/src/tasks.ts` keeps `base_state = 'done'` on completed file
   tasks when `baseline/CURRENT` advances.

## Consequences

- Every new task, question, focus lead, MCP `shrincs://baseline/current` read, `context_pack`, `/baseline/` and
  `/shrincs/` points swarm agents to `R3` and `PIN-R3-bip` (`bip-XXXX.md` at `7bfbd444c4dd`).
- Merged and in-flight R0/R1 findings, reviews and graveyard records remain valid against their own `baseline` pins;
  line numbers in `bip-XXXX.md` (`7bfbd44`) match `SHRINCS.md` at R1 (`4a01ad5`) 1-for-1 (3,447 lines).
- Neither contributor PRs (via GitHub or `open_pr`) nor platform bug reports can generate GitHub backlinks or pings on
  `bitcoin/bips`.
