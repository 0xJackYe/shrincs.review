# 5013 — API host runtime contract (listen address, health, api.env, smoke checks)

Status: PROPOSED
Amended by: ADR 5100 (the API is `bin/shrincs-api`)
Date: 2026-12-10
Spec references: 03 §2.3 A, §2.3 G (Route 53 health check on /healthz), §5 phases 1–2; 01 §6.3; ADR 4001

## Context
CloudFront reaches the API host through a VPC origin over HTTP; there is no TLS on the host (ACM at CloudFront only).
The cloud-init writer (another package) and the host release must agree on one configuration file.

## Decision
- `api/src/server.ts` listens on `${HOST:-0.0.0.0}:${API_PORT:-${PORT:-8080}}` and answers `GET|HEAD /healthz` with
  `{"ok":true}` after a `SELECT 1` (503 otherwise), outside the app's rate limiter. `DB_PATH` is accepted as an alias
  of `DATABASE_PATH`.
- `/etc/shrincs/api.env` is the single contract; keys and validation are listed in `infra/host/README.md`.
  `install.sh` parses it (never `source`s it) and refuses secret values in it.
- `bun run smoke` checks the deployed edge: 200 on `/` and the key pages, the exact 03 §2.3 A CSP, `nosniff` and HSTS
  on every static page, no `Set-Cookie` on static pages, `/healthz`, `/api/v1/queue` JSON, `401` on unsigned
  `/internal/events`, the 01 §6.3 error shape on an unknown API route, and `Content-Security-Policy: sandbox` on an
  artifacts log path when given. `phase-exit --phase 1|2` adds the HTTP-observable exit criteria and prints the
  manual evidence checklist.

## Consequences
- CloudFront must route `/healthz` to the API origin (the current `web-host` module routes only `/api/*`, `/auth/*`,
  `/internal/*`, `/findings/FND-*`), or the Route 53 health check and the smoke check hit S3.
- The Task API has no `GET /api/v1/queue` route yet (03 §2.3 A names it); the smoke check fails until it exists.
- Local development now binds `0.0.0.0:8080` by default; set `HOST=127.0.0.1` to restrict.
