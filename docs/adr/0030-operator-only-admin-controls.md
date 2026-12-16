# 0030 — Operator-only admin controls: host CLI over AWS SSM, HTTP control routes off by default

Status: ACCEPTED (owner decision, session 13: close the public admin endpoint)
Amended by: ADR 5100 (the commands are `shrincs-api ctl` instead of `hostctl`)
Date: 2026-12-11
Spec references: 01 §6.1 (maintainer controls), REQ-312/REQ-1218 (audit), ADR 0020 (throughput grants), ADR 0025
(implementer reservations, private operator audit), ADR 5010 (host release layout).

## Context
`POST /api/v1/admin/control` and `GET /api/v1/admin/controls` were reachable from the internet behind a maintainer
browser session (≤ 15 min fresh, CSRF). The owner wants them off the public surface. The operator already reaches the API
host over AWS SSM, and the host release ships `app/hostctl.js`, which can open the API database with the API's own code.

## Decision
1. **Operator CLI on the API host.** `hostctl control <action> --reason <text> [key=value ...] [--body <json>]
   [--operator <name>]` and `hostctl controls`. `install.sh` installs the wrapper `host/shrincs-admin.sh` as
   `/usr/local/sbin/shrincs-admin`; it runs the current release's `app/hostctl.js` as the service user with the service
   environment via `systemd-run --pipe --wait` (the call is in the journal).
2. **Same functions, same validation.** The CLI calls `operatorControl()` in `api/src/ops.ts`, which calls the same
   `control()` as the HTTP route, for every action (`pause`, `resume`, `mode`, `cap`, `suspend`, `flag-cluster`,
   `redact`, `reimport`, `throughput`, `implementer-reserve`, `verify-fixed`). The actor is `operator:<name>` (default
   `operator:ssm`), checked against `^operator:[a-z0-9][a-z0-9-]{0,31}$`. `verify-fixed` writes an implementer entry
   authored by a maintainer, so on this path it needs `maintainer=<person id>` on the roster **[design choice]**.
3. **Audit.** Every CLI call, accepted or refused by validation, adds an `operator_audit` row (actor, op
   `operator.control.<action>`, object, reason, parameters, outcome). Accepted actions also write their usual audit
   entries with the operator actor (public log for public actions; private ones stay private, ADR 0025).
4. **HTTP routes behind a flag.** `ADMIN_HTTP_CONTROLS=1` registers the two routes as before. Unset (the default,
   and not in the cloud-init `api.env`), they are not registered and answer the normal
   `404 {"error":"invalid-input","reason":"not-found: route"}`. Other `/admin/*` routes (lease reassign/revoke, runner
   approval) are unchanged **[design choice: scope limited to the control routes the owner named]**.
5. **Callers.** No site page, script or workflow calls the control routes (checked: `site/`, `scripts/`, `.github/`,
   `infra/`). The API tests keep exercising the HTTP routes with the flag on (`api/test/helpers.ts`); new
   `api/test/operator-controls.test.ts` covers flag off, the operator path and the CLI. `api/README.md` and
   `infra/host/README.md` document the CLI. There is no maintainer pause button on the site; the emergency pause is
   `sudo shrincs-admin control pause --reason "<why>" scope=global`.

## Consequences
- Pausing needs SSM access to the API host (IAM), not a browser session. An operator without SSM access cannot pause;
  re-enabling `ADMIN_HTTP_CONTROLS=1` and restarting the API is the fallback.
- The CLI writes to the live SQLite database next to the running API (WAL, busy timeout 5 s). Controls are read from
  the database per request; public reads are cached for 15 s.
- Litestream replicates the operator_audit rows like any other table.
