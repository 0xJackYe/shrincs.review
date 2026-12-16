# Porting the Task API to Rust

**Goal:** a Rust server that answers every request as the TypeScript API does and leaves the same rows in the database.
**Status:** experiment. Nothing here is deployed. Do not deploy it, and do not copy production data off its host.

**Ported commit: `2e1720d27`.** `main` changes hourly: port this commit only, and list later API changes at the end instead of following them.

## What "done" means

1. **Recorded tests.** `oracle/` runs the TypeScript API's own tests and records 551 traces, 6,332 requests, 4,631 of which write. Each step holds the request, clock, outbound calls, state the test changed itself, the response, and every table that changed. A step passes when status, body, headers and tables are all equal, byte for byte.
2. **Real content.** Import five real commits in turn with both versions and compare every table. The test fixtures are small and miss scale and odd records.
3. **Mock traffic with writes.** Sign-in, next, claim, heartbeat, submissions, events, a sync and a sweep against both, then compare the database. Then speed.

Record again with:

    ORACLE_OUT=<dir> bunx vitest run -c rust-api/oracle/vitest.config.ts     # Bun 1.4.5 on the PATH
    python3 rust-api/oracle/coverage.py <dir>

## Trace format

Gzipped JSON lines, one file per app, in order. In-memory state (rate limits, 15 s caches) carries over between the steps of a file.

| Field | Meaning |
|---|---|
| `test`, `step` | Where it came from. `step` also seeds the random bytes. |
| `at` | Clock in ms. |
| `pre` | State to set before the step: `db` (whole tables as value arrays in column order), `policy`, `governance`, `repo`, `config`, `secrets`, `repoRoot`, `flags`. Absent = unchanged. |
| `calls` | Outbound calls the step made, in order: `dep`, `fn`, `args`, and `ok` or `err`. Replay answers from this list and fails if the calls differ. |
| `randoms` | Values `ctx.random()` returned, in order. |
| `drawn` | Number of random-byte draws. |
| `req`, `res` | Method, path, headers, body as `text` or `base64`. |
| `post` | Every table the step changed, whole. |

Random bytes: draw `i` of a step, block `b`, is `SHA-256("<step>:<i>:<b>")`, cut to length. `randomUUID` is one 16-byte draw with the version and variant bits set. Draws must happen in the same order as in TypeScript, or tokens, IDs and audit hashes will differ. The request ID is one of them.

## Rules

- **Read the TypeScript, then write it.** Keep its names, so that both can be read side by side. Keep the comments that explain a rule.
- **Never change a trace, a test or the TypeScript to make a step pass.** If TypeScript looks wrong, copy what it does and add a line under "Oddities".
- **Never hide a gap.** A route or branch that is not ported answers 501 and is counted as failing.
- **Strings:** `.length`, `.slice` and caps count UTF-16 units. Some results are hashed.
- **Regular expressions:** policy files supply JavaScript patterns. Use `regress` for those, and for literals with lookaround. `\b`, `\w`, `\d` and `i` are ASCII in JavaScript without the `u` flag.
- **Sorting:** `localeCompare` is not byte order. `text::locale_cmp` covers ASCII; check what each call sorts.
- **Numbers:** JavaScript writes `1.0` as `1`. Division gives a float. Key order in JSON objects is insertion order.
- **YAML:** reject what `frontmatter.ts` rejects: forbidden characters, duplicate keys, aliases.
- **SQLite:** Bun uses 3.54.1. A query without `ORDER BY` may return rows in another order on another version.
- **Transactions:** `tx` is `BEGIN IMMEDIATE`, nested ones are savepoints. One writer, many readers.

## Order

Status is `steps passing / steps`, from the replay. Update it with every merge.

| # | Part | TypeScript | Status |
|---|---|---|---|
| 1 | Foundation: replay tool, state, clock, random, outbound calls, migrations, `tx`, canonical JSON, audit log, errors, HTTP boundary, idempotency, rate limits | `context` `db` `audit` `util` `http-boundary` `mutation-boundary` `ratelimit` `controls` | not started |
| 2 | Sign-in, sessions, people, tiers, throughput | `auth` `http-session-writes` `people` `throughput`, checker `governance` `throughput` | not started |
| 3 | Content: loader, policy, governance, schema | checker `loader` `frontmatter` `policy` `schema` | loader done in the first experiment; compare on five commits |
| 4 | Decisions and points | checker `derive` `points` `follow-ups` `auto-review` | not started |
| 5 | Import and settlement | `tasks` `settle` `window` `replenish` `dedup` `graveyard-mission` `linked-accounts` | not started |
| 6 | Leases and dispatch | `leases` `http-lease-writes` `guardrail` `issue-map` | not started |
| 7 | Questions, implementers, reports, missions | `implementers` `questions` `bugreport` `http-community*` `http-graveyard-mission` | not started |
| 8 | Events, admin, auto-review | `ops` `autoreview` `pr-reconcile` `http-admin*` `http-internal` | not started |
| 9 | Reads: snapshot, board, live status, catalog, history | `snapshot` `live-status` `http-catalog` `http-accounts` `http-leases` | 6 read routes done in the first experiment, without sessions or limits |
| 10 | Atlas and MCP | checker `knowledge-web`, `mcp/*` | search done in the first experiment, without derived states |
| 11 | Runtime: content sync, GitHub client, workers, shutdown | `contentsync` `github` `api-workers` `server` | not started |

## Oddities

TypeScript behavior that looks wrong and was copied.

## API changes on `main` since the ported commit

Not followed here.
