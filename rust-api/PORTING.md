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
| `pre.schema` | Every table, index and trigger, when a test changed one. |
| `drawn` | Number of random-byte draws. |
| `call`, `out` | Instead of `req` and `res`: a direct call `fn(ctx, ...args)` by the test, as `{fn: "file.name", args}`, and its `ok` or `err`. `{"$": ...}` marks what JSON cannot hold: `undefined`, `date`, `map`, `set`, `number`, and `ctx.repo` for the app's own content. |
| `loaded` | State the step itself replaced, such as the content and governance an import read from a directory that no longer exists. Replay serves these when the code loads that directory. |
| `req`, `res` | Method, path, headers, body as `text` or `base64`. |
| `post` | Every table the step changed, whole. |

Random bytes: draw `i` of a step, block `b`, is `SHA-256("<step>:<i>:<b>")`, cut to length. `randomUUID` is one 16-byte draw with the version and variant bits set. Draws must happen in the same order as in TypeScript, or tokens, IDs and audit hashes will differ. The request ID is draw 0.

The test's stand-in for GitHub draws too: `startDeviceFlow` makes its device code from 6 random bytes. The replay makes that draw when it answers the call, if the recorded code is the one the draw gives.

## Steps that cannot be replayed

They count as failing. The replay names the reason when you select the trace with `--trace`.

17 steps are listed in `UNPLAYABLE` in `src/bin/replay/main.rs`:

- 6 sign-in steps: the test aborts a request, shuts the app down, overlaps requests, or starts a poll outside the recorder.
- 6 steps read signed protocol releases, 3 a copy of `protocol/protocol.txt` and 2 evidence files from a temporary directory that is gone. The recorder does not store files that a step reads outside an import. About 30 traces run in such a directory: a step of parts 7, 9 or 10 that needs `protocol/` there will fail too. Check the trace's `pre.repoRoot` before you look for a fault, and add the step to the list with its reason.

**Not compared:** the files `snapshot.exportData` writes. JSON cannot hold an infinity: the recorder wrote `null`, and the replay loads a `null` in a NOT NULL column as infinity.

Seven tests fail while recording, because they count database reads or milliseconds and the recorder adds its own. Their traces end at the failure.

## Rules

- **Read the TypeScript, then write it.** Keep its names, so that both can be read side by side. Keep the comments that explain a rule.
- **Never change a trace, a test or the TypeScript to make a step pass.** If TypeScript looks wrong, copy what it does and add a line under "Oddities".
- **Never hide a gap.** A route or branch that is not ported answers 501 and is counted as failing. So is a direct call without an entry in `calls/`.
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
| `src/bin/replay/` | The replay tool. `calls/` maps direct calls to Rust functions, `parts.rs` steps to parts |
| `src/bin/first_slice/` | The first experiment. Delete it when parts 9 and 10 are done |

**Choices that affect every part**

- **Handlers are plain synchronous functions.** `Ctx` holds the connection. There is one writer; a request of `Lane::Write` holds it from start to end, so everything between two outbound calls is atomic, as between two `await`s in TypeScript.
- **Choose the lane by what the code can write.** Authenticating can apply an exception; `throughput` and `probation` can write too. In the replay a `Lane::Read` route runs with `query_only`, so a wrong choice fails with "attempt to write a readonly database".
- **Outbound calls go through `ctx.call(dep, function, args)`,** with the names the trace uses. The writer is released during the call. A call inside `tx` is an error. `ctx.tell` is for `autoReview.log`, which is allowed there. `CallError::Pending` means that no answer came.
- **Content is replaced, not changed.** Load it through `ctx.app.loader`, and put it in force with `ctx.replace_content(...)`, which returns a context with the new content. Shadow `ctx` with it. A caller that goes on after an import takes `ctx.current()`.
- **Three kinds of error.** `Error::Api` is an `ApiError`. `Error::Internal` is any other exception. `Error::NotPorted` is 501. Where TypeScript has `if (e instanceof ApiError)`, match `Error::Api` only, or a gap will look like an answer.
- **`json_reply` or `json`.** `Reply::json_reply` is `jsonReply`. `Reply::json` is for values that an `HttpApi` handler returns, `jsonUnsafe` and `publicProjectionJson`: only those are stored by the 15 s cache.
- **Policy, governance extras and front matter stay JSON.** Read them with `ctx.policy.num(&["leases", "grace_minutes"])` and the like. Absent and wrongly typed values must do what TypeScript does.
- **Caches:** `repo.memo` replaces `WeakMap<RepoContent, T>`, `ctx.app.state` module variables and `WeakMap<Db, T>`, `ctx.memo` `WeakMap<Ctx, T>`. Wrap the value in a type of your own.
- **`Map` and `Set` iterate in insertion order.** Use `IndexMap` and `IndexSet` where the order can be seen.
- **JSON objects:** use `shift_remove`; `remove` changes the order. `None` in `json!` is `null`, but `undefined` in TypeScript drops the key.

## The replay tool

    cd rust-api && cargo build
    target/debug/replay                               # everything, about 6 s
    target/debug/replay -p 6                          # what counts for part 6
    target/debug/replay -r leases/claim -n 3          # one route, three failing steps
    target/debug/replay -r call:settle.settleLedger   # one function that tests call directly
    target/debug/replay -t "answered questions"       # by test name
    target/debug/replay --trace GAMu2kaG7pdYDhth/4 -f # one step in full, with its input and calls
    target/debug/replay -s                            # totals per part

It prints the first difference of each failing step, then a table per route and function. It exits with 0 only when every selected step passes. `--help` lists the options.

Each trace file runs on one app and one database in memory. All its steps run, also those a filter leaves out, because rate limits and caches carry over. After a failing step the recorded rows, `AUTOINCREMENT` counters and content are loaded, so the next step starts from the right state. A limit or cache in memory cannot be restored: it stays wrong until the step that should change it passes.

Compared for a request: status, headers and body. For a direct call: the result with its key order, or the error. For both: outbound calls, number of random draws, changed tables, and the content in force. A table that changes without being in `post` is a difference.

Parts 3 and 4 have no steps of their own: the functions of parts 5 to 10 run their code.

## Working in parallel

Give each agent its own worktree. The replay finds the test fixtures from its own checkout. Every TypeScript file that is still to be ported has an empty module, and an empty table in `src/bin/replay/calls/`, so the module lists need no edits. Files that two parts would share are split:

| TypeScript | Rust |
|---|---|
| `tasks.ts` | `tasks.rs` (part 5), `task_catalog.rs` (part 9) |
| `ops.ts` | `ops.rs` (part 8), `ops_community.rs` (part 7) |
| checker `knowledge-web.ts` | `locus.rs` (its section 1: strata, sublayers, mission tiers; part 4), `knowledge_web.rs` (the atlas; part 10) |
| routes in `app.ts` | `http_issue_map.rs` (6), `http_community.rs` (7), `http_public.rs` (9), `http_mcp.rs` (10) |

`calls/ops_community.rs` and `calls/task_catalog.rs` belong to the same parts. Still shared: `Cargo.toml`, `UNPLAYABLE`, and the tables in this file.

### Shared functions

These are ported. Call them; do not write a second version.

| Module | Functions |
|---|---|
| `tasks` | `task_row`, `next_id`, `bump_counter`, `repair_task_counters`, `ensure_synthetic` with `SynthSpec`, `slot_counts`, `all_slot_counts`, `live_slot_counts`, `merged_slots`, `all_merged_slots`, `live_state`, `answer_of`, `withheld`, `withheld_sets`, `closed_as_decided`, `retired_as_answered`, `question_pick_embargo`, `record_review_history`, `mark_matched`, `escalation_closed`, `closed_escalations`, `derive_ctx`, `derive_ctx_without_designations`, `memoized_reads`, `require_final_auto_review`, the reasons of `task.state` |
| `window` | `task_window`, `windowed`, `place_new_task`, `with_placement`, `window_on_offer`, `backlog_count`, `window_status`, `replay_window`, `replay_placement` |
| `leases` | `lease_row`, `parse_agent`, `parse_guardrail_flag`, `parse_guardrail_note`, `lease_fields`, `lease_public`, `in_grace`, `has_active_lease_room`, `stuck_state` |
| `guardrail` | all |
| `lint` | all |
| `implementers` | `is_implementer`, `offer_for`, `operator_audit`, `operator_audit_entries`, `reservations`, `pending_roster`, the subject suffixes |
| `questions` | `queue_policy`, the length limits |
| `graveyard_mission` | `is_misalignment_task`, `promoted_misalignment_designations` |
| `autoreview` | `designation_row`, `designation_lookup`, `effective_designations`, `designations_fingerprint`, `claimed_severity_of`, `public_designation`, `all_designations`, `hash_record`, `finding_content_hash` |
| `ops` | `post_ledger`, `reverse_ledger`, `ledger_entries` (the whole ledger, for the snapshot), `record_delivery`, `verify_hmac` |
| `http_internal` | every route; `verify_request` for a signed GET elsewhere (`GET /leases?include_grace=1`, part 9) |
| `release` | `release_version` |
| `snapshot` | `protocol_info`, `last_signed_protocol_version`, `status_object`, `follow_up_items` |
| `checker` | `envelope`, `lint_content`, `internal_hmac`, `minisign`, `campaigns` (lookups), `auto_review` (what a designation decides), `derive::{current_round, by_created, is_amnesty_promoted_graveyard}`, `points::{round_half_even, split_half_even, reconcile_ledger, is_reversal_event}`, `follow_ups::{derive_follow_ups, follow_up_views, similar}`, `knowledge_web::{record_content_sha256, compute_inputs_merkle_root}`, `text::neutralize` (= `neutralizeForContext`) |

### Functions that another part will port

They exist with their final signature and return the not-ported error, so you can write the calls now. `grep -n -A40 'signatures!' -r src` lists them. Each is in the file of the part that owns it; that part deletes the line and writes the function there.

| Owner | Signatures |
|---|---|
| 4 | `derive::{classify_reviews, derive_finding, derive_node_status, derive_graveyard, derive_all}`, `points::{points_for_outcomes, object_points}`, `locus::{build_locus_index, classify_record_mission, classify_target_id_stratum}`, `auto_review::parse_auto_review_output` |
| 5 | `tasks::{import_repo, settle_answered}`, `settle::settle_ledger`, `window::refill_window`, `follow_ups::auto_task_follow_ups`, `replenish::{replenish, sourcing_lease_for, check_sourced_question, require_sourcing_room, sourced_duplicate_of, after_sourced_question, sourcing_done, restore_sourcing_task, restore_digest_task}` |
| 6 | `leases::{sweep, sweep_if_stale, settle_lease, link_submission, void_foreign_submissions}`, `issue_map::{build_open_tasks_map, check_task_claimability, search_open_tasks}` |
| 7 | `graveyard_mission::{enroll_graveyard_mission, settle_misalignment_repo_deliverables, misalignment_finding_origin_credit, misalignment_origin_bonus_drafts, record_misalignment_guardrail_release, replay_graveyard_mission_audit, restore_misalignment_task}`, `implementers::{reserve, verify_fixed, subject_view, snapshot_section, restore_ask_task, restore_second_look}`, `questions::{ask_question, how_to_ask, queue_view, question_views, review_questions}`, `bugreport::{bug_json_schema, preview_bug, file_bug}` |
| 8 | `autoreview::{enqueue_from_import, replay_auto_review}`, `ops::{handle_event, verify_lease, held_ids}`, `internal::{queue_snapshot, approver_involvement, reassignable_leases}` |
| 9 | `task_catalog::{task_public, all_tasks_public}` |
| 10 | `knowledge_web::{build_knowledge_atlas, build_lease_knowledge_context, plan_digest_shards}` |

**Rules for signatures**

- **Change one only if it is wrong, in a commit of its own,** and tell the others. The result stays `Res<T>`, also when the function cannot fail.
- **Port such a function whole.** Until then its callers stop with 501, and that is right. A half of it that returns would look like an answer.
- **A missing one** that two parts need: add it to the owner's file with `signatures!` and push that first.

**How default arguments are written**

- **`boundary = newBoundary()`:** the parameter is `Option<&str>`. Pass None, and the function draws it where TypeScript would. `envelope` takes the `ctx` because it may have to draw again.
- **`now = ctx.now()` and `repo = ctx.repo`:** the caller passes them: `ctx.now()`, `ctx.repo.as_ref()`. None means null.
- **Other defaults:** the comment of the function names the value.

**`DeriveContext`** holds closures that own a clone of the `Ctx`, and with it the database connection. Drop it before the request ends: never put it in `ctx.memo` or `ctx.app.state`. Override a field with `DeriveContext { field: .., ..dctx.clone() }`.

**A rebuild** (part 9) sets `ctx.db.suppressed`; then `append_audit` writes nothing and new tasks start active. `AuditEntry` is the parsed form that the `replay_*` functions take.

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

## Adding a direct call

4,048 steps call a TypeScript function straight from a test, as `people.limits(ctx, person)`. They need an entry in `src/bin/replay/calls/<file>.rs`: the name in the trace, and a closure that decodes the arguments and encodes the result.

    ("people.limits", |ctx, a| Ok(people::limits(ctx, &a.get(0)?)?.to_json())),
    ("people.projectInputs", |ctx, a| Ok(people::project_inputs(ctx, a.get(0)?, a.date(1).unwrap())?.to_object().into())),

- **Arguments:** `a.get(0)?` is the first one after `ctx`, as any type that reads from JSON. A struct made with `row!` takes a whole or partial row. `a.date(i)` and `a.repo(ctx, i)` read a `Date` and a `RepoContent`; `a.at(i)` is the raw value.
- **Results:** `undefined(..)` for a function that returns nothing, `or_undefined(..)` for `T | undefined`, `json!(option)` for `T | null`, `set(..)` and `map(..)` for a `Set` and a `Map`.
- **No logic here.** If the Rust function returns less than the TypeScript one, change the Rust function.

Then `cargo build && target/debug/replay -r call:people.limits`. A function without an entry counts as not ported, and `-p N` lists those that are missing.

## Order

Status is `steps passing / steps`, from `replay -s`, for requests and for direct calls. Update it with every merge. A request of an unported route can pass when a check before the handler answers it (401, 403, 429).

| # | Part | TypeScript | Requests | Calls | Ported |
|---|---|---|---|---|---|
| 1 | Foundation: replay tool, state, clock, random, outbound calls, migrations, `tx`, canonical JSON, audit log, errors, HTTP boundary, idempotency, rate limits | `context` `db` `audit` `util` `http-boundary` `mutation-boundary` `ratelimit` `controls` | 62 / 62 | 31 / 31 | **done** |
| 2 | Sign-in, sessions, people, tiers, throughput | `auth` `http-session-writes` `people` `throughput` `onboarding`, checker `governance` `throughput` | 2,465 / 2,471 | 954 / 954 | **done**; the other 6 cannot be replayed |
| 3 | Content: loader, policy, governance, schema | checker `loader` `frontmatter` `policy` `schema` | none | none | loads, and equals the recorded fixture; refusals and validation are missing; compare on five commits |
| 4 | Decisions and points | checker `derive` `points` `follow-ups` `auto-review` | none | none | `deriveFollowUps`, `similar`, what a designation decides, `currentRound`, splitting and reconciling the ledger |
| 5 | Import and settlement | `tasks` `settle` `window` `replenish` `dedup` `linked-accounts` | none | 444 / 919 | live state, answered-question reads, `TitleIndex`, linked accounts, IDs, generated tasks, the derivation context, the window except `refillWindow` |
| 6 | Leases and dispatch | `leases` `http-lease-writes` `guardrail` `issue-map` `lint` | 21 / 1,707 | 152 / 758 | ranking, eligibility, attention, stuck leases, agent declarations, guardrail holds and pay, lint |
| 7 | Questions, implementers, reports, missions | `implementers` `questions` `bugreport` `issuefiler` `http-community*` `graveyard-mission` | 8 / 535 | 6 / 112 | `offerFor`, operator audit, reservations |
| 8 | Events, admin, auto-review | `ops` `autoreview` `internal` `pr-reconcile` `http-admin*` `http-internal` | 705 / 958 | 123 / 526 | ledger posts, signed requests, runner quotas, reading designations, the `/internal` routes without what they call |
| 9 | Reads: snapshot, board, live status, catalog, history | `snapshot` `live-status` `board` `http-catalog` `http-leases` | 125 / 353 | 615 / 702 | protocol, status, designations; 6 read routes exist in the first experiment |
| 10 | Atlas and MCP | checker `knowledge-web`, `mcp/*` | 0 / 246 | 0 / 46 | search exists in the first experiment, without derived states |
| 11 | Runtime: content sync, GitHub client, workers, shutdown | `contentsync` `github` `api-workers` `server` | none | none | the server runs and answers; everything named here is missing |

All: 5,711 / 10,380, on the traces recorded on 2026-12-15 with the repaired recorder.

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
- **Policy patterns:** with the `i` flag, `regress` takes `ſ` for `s` and the Kelvin sign for `k`. JavaScript does not without the `u` flag. It shows only in text that holds these two characters.
- **Slow and failed query warnings** (`sqlite.read_slow` and others) are not written.

## API changes on `main` since the ported commit

Not followed here.
