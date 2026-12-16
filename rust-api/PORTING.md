# Porting the Task API to Rust

**Goal:** a Rust server that answers every request as the TypeScript API does and leaves the same rows in the database.
**Status:** experiment. Nothing here is deployed. Do not deploy it, and do not copy production data off its host.

**Ported commit: `2e1720d27`.** `main` changes hourly: port this commit only, and list later API changes at the end instead of following them.

## What "done" means

1. **Recorded tests.** `oracle/` runs the TypeScript API's own tests and records 842 traces with 10,380 steps: 6,332 HTTP requests and 4,048 direct calls of 201 API functions. 5,979 steps write. Each step holds the request, clock, outbound calls, state the test changed itself, the response, and every table that changed. A step passes when status, body, headers and tables are all equal, byte for byte.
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
| `call`, `out` | Instead of `req` and `res`: a direct call `fn(ctx, ...args)` by the test, as `{fn: "file.name", args}`, and its `ok` or `err`. `{"$": ...}` marks what JSON cannot hold: `undefined`, `date`, `map`, `set`, `number`, and `ctx.repo` for the app's own content. |
| `loaded` | State the step itself replaced, such as the content and governance an import read from a directory that no longer exists. Replay serves these when the code loads that directory. |
| `req`, `res` | Method, path, headers, body as `text` or `base64`. |
| `post` | Every table the step changed, whole. |

Random bytes: draw `i` of a step, block `b`, is `SHA-256("<step>:<i>:<b>")`, cut to length. `randomUUID` is one 16-byte draw with the version and variant bits set. Draws must happen in the same order as in TypeScript, or tokens, IDs and audit hashes will differ. The request ID is draw 0.

The test's stand-in for GitHub draws too: `startDeviceFlow` makes its device code from 6 random bytes. The replay makes that draw when it answers the call (`draws_of_call` in `src/bin/replay.rs`).

## Traces that cannot be replayed

They count as failing.

- **12 sign-in steps,** listed with their reasons in `UNPLAYABLE` in `src/bin/replay.rs`: the test aborts a request, shuts the app down, overlaps requests, or replaces the GitHub client with one the recorder does not see.
- **Steps that call a dependency the recorder did not wrap.** The recorder wraps what `createApp` is given. Some tests set the dependency on `ctx` afterwards, so its answers are missing from `calls`. The replay reports such a step as "cannot be replayed" once the Rust handler makes the call.

| Dependency | Tests | Steps |
|---|---|---|
| `issueFiler` | `bugreport`, `bugreport-effect`, `issuefiler` | up to 109 of the 115 `POST /api/v1/reports/bug`, and 12 `report_bug` calls through MCP |
| `contentSync` | `contentsync` | 1 `POST /internal/events` |
| `github` | `github` | 6, among the 12 above |
| `autoReview` | `auto-review`, `autoreview-sql`, `round4-api` | none: no recorded request runs with automatic review on, so the traces do not test it |

To fix this, make `recorder.ts` wrap dependencies that are set on `ctx` later too, and record again. Do that before part 7, and before counting on part 8's `auto-review.result` events.

JSON cannot hold an infinity: the recorder wrote `null`. The replay loads a `null` in a NOT NULL column as infinity (`tasks.slots` in one test).

## Rules

- **Read the TypeScript, then write it.** Keep its names, so that both can be read side by side. Keep the comments that explain a rule.
- **Never change a trace, a test or the TypeScript to make a step pass.** If TypeScript looks wrong, copy what it does and add a line under "Oddities".
- **Never hide a gap.** A route or branch that is not ported answers 501 and is counted as failing.
- **Strings:** `.length`, `.slice` and caps count UTF-16 units. Some results are hashed.
- **Regular expressions:** policy files supply JavaScript patterns. Use `regress` for those, and for literals with lookaround. `\b`, `\w`, `\d` and `i` are ASCII in JavaScript without the `u` flag.
- **Sorting:** `localeCompare` is not byte order. `text::locale_cmp` covers ASCII; check what each call sorts.
- **Numbers:** JavaScript writes `1.0` as `1`. Division gives a float. Key order in JSON objects is insertion order.
- **YAML:** reject what `frontmatter.ts` rejects: forbidden characters, duplicate keys, aliases.
- **SQLite:** Bun uses 3.54.1, and so does `rusqlite` 0.43 (the same source ID). Do not upgrade it: 0.44 bundles 3.55. A query without `ORDER BY` may return rows in another order on another version.
- **Transactions:** `tx` is `BEGIN IMMEDIATE`, nested ones are savepoints. One writer, many readers.

## Layout

One Rust module per TypeScript file of `api/src`, with the same name; functions keep their names in snake case. A file that is only partly ported says so at its top.

| Module | What it gives you |
|---|---|
| `context` | `App` (the process), `Ctx` (one request: `ctx.db`, `ctx.policy`, `ctx.governance`, `ctx.repo`, `ctx.now()`, `ctx.random_token()`, `ctx.call()`) |
| `app` | Routes, lanes, rate limits, the 15 s cache, `require_auth`, `optional_person` |
| `http_*` | One table of routes (`ROUTES`) per TypeScript file, with their handlers |
| `http_boundary` | `TaskRequest`, `Reply`, body limits, headers, path decoding |
| `mutation_boundary` | Roles, CSRF, idempotency, for every `mutation(...)` route |
| `db` | Queries, `row!`, `Args` for `IN (...)`, `tx` |
| `js` | JavaScript semantics: `stringify`, `parse`, `iso`, `parse_date`, `len`, `slice`, `trim`, `regex`, `num` |
| `util` | `ApiError`, `Error`, `Res`, `canonical`, `sha256`, `aliased` |
| `checker/*` | The parts of `checker/src` the API uses |
| `src/main.rs` | The server. It runs the same `App::run` as the replay |
| `src/bin/first_slice/` | The first experiment. Delete it when parts 9 and 10 are done |

**Choices that affect every part**

- **Handlers are plain synchronous functions.** `Ctx` holds the connection. There is one writer; a request of `Lane::Write` holds it from start to end, so everything between two outbound calls is atomic, as between two `await`s in TypeScript.
- **Choose the lane by what the code can write.** Authenticating can apply an exception; `throughput` and `probation` can write too. In the replay a `Lane::Read` route runs with `query_only`, so a wrong choice fails with "attempt to write a readonly database".
- **Outbound calls go through `ctx.call(dep, function, args)`,** with the names the trace uses. The writer is released during the call. A call inside `tx` is an error.
- **Three kinds of error.** `Error::Api` is an `ApiError`. `Error::Internal` is any other exception. `Error::NotPorted` is 501. Where TypeScript has `if (e instanceof ApiError)`, match `Error::Api` only, or a gap will look like an answer.
- **`json_reply` or `json`.** `Reply::json_reply` is `jsonReply`. `Reply::json` is for values that an `HttpApi` handler returns, `jsonUnsafe` and `publicProjectionJson`: only those are stored by the 15 s cache.
- **Policy, governance extras and front matter stay JSON.** Read them with `ctx.policy.num(&["leases", "grace_minutes"])` and the like. Absent and wrongly typed values must do what TypeScript does.
- **Caches:** `repo.memo` replaces `WeakMap<RepoContent, T>`, `ctx.app.state` module variables and `WeakMap<Db, T>`, `ctx.memo` `WeakMap<Ctx, T>`. Wrap the value in a type of your own.
- **`Map` and `Set` iterate in insertion order.** Use `IndexMap` and `IndexSet` where the order can be seen.
- **JSON objects:** use `shift_remove`; `remove` changes the order. `None` in `json!` is `null`, but `undefined` in TypeScript drops the key.

## The replay tool

    cd rust-api && cargo build
    target/debug/replay                          # everything, about 4 s
    target/debug/replay -r leases/claim -n 3     # one route, three failing steps
    target/debug/replay -t "answered questions"  # by test name
    target/debug/replay --trace GAMu2kaG7pdYDhth/4 -f   # one step in full, with its request and calls
    target/debug/replay -s                       # totals only

It prints the first difference of each failing step, then a table per route. It exits with 0 only when every selected step passes. `--help` lists the options.

Each trace file runs on one app and one database in memory. All its steps run, also those a filter leaves out, because rate limits and caches carry over. After a failing step the recorded rows are loaded, so the next step starts from the right state. Only rows can be restored: a limit or cache that your route should have changed stays wrong until it passes.

Status, headers, body, outbound calls, number of random draws and changed tables are compared. A table that changes without being in `post` is a difference.

| Part | Routes to replay |
|---|---|
| 6 | `-r "POST /api/v1/leases" -r ids/reserve -r claimability -r tasks/map -r tasks/search -r guardrails` |
| 7 | `-r question -r implementer -r reports -r mis -r confirm-human` |
| 8 | `-r admin -r internal` |
| 9 | `-r board -r "GET /api/v1/tasks" -r queue -r protocol -r status -r designations -r "GET /api/v1/leases" -r snapshot -r follow-ups -r /findings` |
| 10 | `-r mcp` |

Parts 3, 4 and 5 have no routes of their own. `POST /internal/events` and `POST /api/v1/admin/control` (`reimport`) run them, and so does settling a lease.

The database counters of `AUTOINCREMENT` tables are restored with the rows.

## Working in parallel

Give each agent its own worktree. The replay finds the test fixtures from its own checkout. Every TypeScript file that is still to be ported already has an empty module, so `lib.rs` and `checker/mod.rs` should not need edits. These files are shared:

| File | Parts |
|---|---|
| `src/tasks.rs` | 5, 6, 9 |
| `src/leases.rs` | 6, 9 |
| `src/ops.rs` | 7, 8 |
| `src/http_public.rs` | 6, 7, 9, 10 |
| `src/http_community.rs` | 7, 9 |
| `src/bin/replay.rs`: `draws_of_call`, `UNPLAYABLE` | any |
| `Cargo.toml`, the tables in this file | any |

Keep edits there small, and merge often.

## Adding a route

Every route is already in a table and answers 501. As an example, this is `GET /api/v1/auth/sessions`.

1. **Find the stub.** In `src/http_accounts.rs` the route was in `ROUTES`, and its handler in the list of stubs:

       plain("GET", "/api/v1/auth/sessions", Lane::Write, sessions),

       crate::stubs! {
           handler sessions "listSessions";
       }

2. **Port the function** into the module named after its TypeScript file, here `src/auth.rs`:

       pub fn list_sessions(ctx: &Ctx, person: i64, current: &str) -> Res<Value> {
           let now = ctx.now_iso();
           let rows = ctx.db.all::<SessionRow>("SELECT * FROM sessions WHERE person = ? AND ...", params![person, now, now])?;
           Ok(rows.into_iter().map(|s| json!({ "session_id": s.id, "role": s.role, ... })).collect())
       }

3. **Delete the stub line and write the handler:**

       fn sessions(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
           let a = app::require_auth(ctx, c)?;
           Ok(Reply::json_reply(&json!({ "sessions": list_sessions(ctx, a.person, &a.session.id)? })))
       }

4. **Replay it:** `cargo build && target/debug/replay -r auth/sessions`. Read the first difference, fix, repeat.
5. **Check the rest** with `target/debug/replay -s`. No step that passed may fail now.

A route with an `Idempotency-Key` is a `mutation(...)`. Its function only returns the body of the 200: `profile` in `src/http_community_writes.rs` is the shortest example. A branch you leave out returns `not_ported("name")`.

## Order

Status is `steps passing / steps`, from the replay. Update it with every merge. A step of an unported route can pass when a check before the handler answers it (401, 403, 429).

| # | Part | TypeScript | Status |
|---|---|---|---|
| 1 | Foundation: replay tool, state, clock, random, outbound calls, migrations, `tx`, canonical JSON, audit log, errors, HTTP boundary, idempotency, rate limits | `context` `db` `audit` `util` `http-boundary` `mutation-boundary` `ratelimit` `controls` | **done**, 62 / 62 (audit history and unknown routes) |
| 2 | Sign-in, sessions, people, tiers, throughput | `auth` `http-session-writes` `people` `throughput`, checker `governance` `throughput` | **done**, 2,459 / 2,471; the other 12 cannot be replayed |
| 3 | Content: loader, policy, governance, schema | checker `loader` `frontmatter` `policy` `schema` | loads, and equals the recorded fixture; refusals and validation are missing; compare on five commits |
| 4 | Decisions and points | checker `derive` `points` `follow-ups` `auto-review` | `deriveFollowUps`, `similar` done |
| 5 | Import and settlement | `tasks` `settle` `window` `replenish` `dedup` `graveyard-mission` `linked-accounts` | `refreshAllTiers`, `TitleIndex`, `linkedAccounts`, answered-question reads done |
| 6 | Leases and dispatch | `leases` `http-lease-writes` `guardrail` `issue-map` | 21 / 1,707; ranking, eligibility, attention and stuck leases done |
| 7 | Questions, implementers, reports, missions | `implementers` `questions` `bugreport` `http-community*` `http-graveyard-mission` | 8 / 524; up to 109 bug reports cannot be replayed as recorded |
| 8 | Events, admin, auto-review | `ops` `autoreview` `pr-reconcile` `http-admin*` `http-internal` | 31 / 958 |
| 9 | Reads: snapshot, board, live status, catalog, history | `snapshot` `live-status` `http-catalog` `http-accounts` `http-leases` | 22 / 364; 6 read routes exist in the first experiment |
| 10 | Atlas and MCP | checker `knowledge-web`, `mcp/*` | 0 / 246; search exists in the first experiment, without derived states |
| 11 | Runtime: content sync, GitHub client, workers, shutdown | `contentsync` `github` `api-workers` `server` | the server runs and answers; everything named here is missing |

All: 2,603 / 6,332.

Part 2 reaches into parts 5 and 6: signing in and `GET /me` name a first task, so they run the whole ranking of next-task without taking a lease. `next_task` can start from `rank_candidates`.

## Oddities

TypeScript behavior that looks wrong and was copied.

- **Dates:** JavaScriptCore reads 2026-02-30 as 2 March. An unreadable `authenticated_at` is never too old for a maintainer check, and an unreadable OAuth state time never expires.
- **Throughput audit:** reading a person's limits can write an audit entry (`throughput.apply`, `throughput.expire`), also on a GET.

## Differences kept

Behavior that is not copied. Only some of the steps that cannot be replayed show any of it.

- **Cancellation:** TypeScript stops an outbound call when the client disconnects or the server shuts down. These handlers finish.
- **Output checks:** TypeScript checks some answers against a schema and turns a mismatch into a 503 (`checkedOutput`, `AuditPage`). Rust does not.
- **JSON:** nesting deeper than 2,000 levels and lone surrogates (`"\ud800"`) are refused. JavaScript accepts both.
- **Row types:** a column read as a number fails with a 503 when it holds text. `tasks.slots` can, in some tests of the board and catalog: read it there as `AnyCell`.
- **Slow and failed query warnings** (`sqlite.read_slow` and others) are not written.

## API changes on `main` since the ported commit

Not followed here.
