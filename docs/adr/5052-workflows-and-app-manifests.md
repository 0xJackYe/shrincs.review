# 5052 — Hosted workflows and GitHub App manifests: choices where the spec is silent

Status: PROPOSED
Date: 2026-12-10
Spec references: 03 §2.3 D (Apps 0–2, Rulesets, secret scanning), §2.3 E, T-22, T-24, T-25; 01 REQ-761, REQ-1310

## Decision
- **One `ci.yml`** holds `check` (the full `scripts/check-all.sh` suite), `ci-merge-group` (fast, `merge_group`
  only: lint, typecheck incl. `astro check`, validate, vitest, build) and `infra` (`tofu fmt -check -recursive
  infra`, `init -backend=false` + `validate` for `infra/bootstrap` and `infra/envs/prod`, OpenTofu 1.13.11).
  The old `infra.yml` draft is folded in; there is no path filter, so the suite always runs (pre-launch
  minutes: add `paths` filters later if needed).
- **No gitleaks job.** It would need a third-party action outside the reviewed pin list, or an unpinned
  binary download. GitHub Secret Scanning + Push Protection (03 §2.3 D) cover CI; a local pre-commit hook
  already runs gitleaks.
- **Policy is a test, not a third-party linter:** `scripts/test/workflows.test.ts` (part of `bun run check`)
  enforces the pin table, `pull_request_target` ban, per-job permissions, timeouts, `persist-credentials:
  false`, no `secrets.`/`aws-actions`/`AWS_`, no `${{ github.event.* }}` in `run:`, and the triggers.
- **`site-publish`** uses the preinstalled `gh` CLI (not an action) to update the release. It refuses to move the
  pointer unless the commit is `ahead` of the published one, and moves the `site-current` tag best-effort (superseded by ADR 5091: the tag never moves)
  (a warning if Ruleset T1 blocks it; `site-current.json` is authoritative).
- **Build variables:** `SITE_ORIGIN` defaults to `https://staging.shrincs.review` (owner decision: the first
  deploy serves staging only); `CONTENT_REPO`/`PLATFORM_REPO` default to `github.repository`. Optional
  `API_SNAPSHOT_URL`; without it the site builds with the empty snapshot (superseded by ADR 5097: required, with a
  last-good fallback; empty only when explicitly allowed).
- **App manifests:** `installation` and `installation_repositories` are not in the bot's `default_events`
  because GitHub delivers them to every App with a webhook (UNVERIFIED). The login App is `public: true` so any
  GitHub user can sign in; it has no permissions, so installing it anywhere grants nothing (UNVERIFIED whether
  a private App can be authorized by non-members). Device flow and user-token expiry are not manifest fields;
  the README lists them as post-creation settings. Manifest `redirect_url` is a loopback URL so the one-time
  conversion code never reaches a server.

## Consequences
The `infra` job fails until the HCL passes `tofu fmt -check` and `validate` (see the final report of this
work package). Action pins are owner-supplied and were not checked against GitHub from this environment.
