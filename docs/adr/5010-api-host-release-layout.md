# 5010 — API host release tarball: layout and runtime content

Status: PROPOSED
Amended by: ADR 5100 (`bin/shrincs-api` takes the place of `app/server.js`, and writes the export)
Date: 2026-12-10
Spec references: 03 §2.3 A (API host, Data export), §2.3 G (backups), §5 phase 1; 01 §6, REQ-614, REQ-1303

## Context
The Task API reads repository content at runtime (`config/project.json`, `policy/*.yaml`, `governance/`, `tasks/`,
`protocol/protocol.txt` and record files that work packets embed). The host is in a private subnet without NAT; it
reaches the internet only through the egress proxy, whose allow-list blocks `github.com` (phase 1 exit criterion).
Before launch the repo is private and the host holds no GitHub token.

## Options considered
1. Ship a content snapshot inside each release (every git-tracked file at packaging time).
2. Sync content on the host from GitHub (`api.github.com` tarball endpoint; pre-launch needs `broker-webhost`).
3. Run `bun api/src/server.ts` from a full checkout with `node_modules`.

## Decision
Option 1. The release is `api-host-<version>/` with `bin/` (pinned Bun, Litestream), `app/server.js` and
`app/hostctl.js` (both `bun build --target bun`, all dependencies bundled), `content/` (all tracked files, about
2 MB), `host/` (install script, units, templates, pins) plus `release.json` and `SHA256SUMS`. `CONTENT_ROOT`
defaults to `/opt/shrincs/current/content`. Releases are activated by an atomic `/opt/shrincs/current` symlink swap;
the three newest previous releases are kept for rollback. The data export runs in a separate oneshot unit
(`hostctl export`) using the API's own `exportData()`, not inside the API process.

## Consequences
- Reproducible and self-contained: no `bun install`, no GitHub access on the host.
- Content is only as fresh as the last release: a merge to `main` that adds tasks or policy changes is not seen
  until a new release is installed. `push` events still trigger a re-import of the (unchanged) snapshot. A later
  content-sync unit (option 2) can write to `/var/lib/shrincs/content` and set `CONTENT_ROOT`; that needs an
  allow-listed source and, pre-launch, a `contents:read` token.
- The manifest is uploaded to `data/api-manifest.json` (beside `data/content-manifest.json`), segments to
  `data/api/*`; the host IAM policy must allow both keys.
