# Task API in Rust: an experiment

The full port is in progress: see [PORTING.md](PORTING.md). This page describes the first slice, now the binary `first-slice`.

The busiest read routes of `api/`, rewritten to see what Rust would change. **Not deployed, and not a replacement:** it cannot write.

## Covered

`GET /healthz`, `/internal/designations`, `/internal/leases/verify` (except active leases), `/api/v1/tasks`, `/api/v1/tasks/:id`, `/api/v1/audit`, and the MCP `search` tool. The whole content checkout is loaded and parsed.

## Not covered

- The other 85 routes, and all writes: leases, submissions, settlement, events, sign-in.
- Content sync. Content is read once, at startup.
- Rate limits and sessions.
- Finding and node states in search, and graveyard entries derived from decided findings. They need `checker/src/derive.ts`.

Anything not covered answers 501.

## Same answers

`compare/parity.ts` sends the same requests to both servers, on a mock database with a fixed clock, and compares status, body and the main headers. Every covered route matched on 2026-12-16, apart from the search gaps above. All 62,887 content records also parse to the same JSON.

The scripts in `compare/` keep the absolute paths of the machine they ran on.

## Speed

Mock traffic on a 12-core desktop that was also running other work, 64 connections, as fast as possible. Both servers cache as the API does.

| Requests a second | TypeScript | Rust | Rust, one core |
|---|---|---|---|
| `/internal/leases/verify` | 5,330 | 148,555 | 29,324 |
| `/internal/designations` | 4,587 | 20,697 | 8,860 |
| `/api/v1/tasks/:id` | 20,223 | 265,876 | 88,428 |
| `/api/v1/audit` | 10,998 | 123,117 | 48,230 |
| MCP `search` | 13 | 5,262 | 785 |

Search gains most from its design, not the language: it looks words up in an index in memory, where the TypeScript queries SQLite and then scores every entry.

## Run

    cargo build --release
    CONTENT_ROOT=<checkout> DB_PATH=<api.sqlite> INTERNAL_HMAC_KEY=<key> PORT=8080 target/release/first-slice

`FIXED_NOW` fixes the clock. `target/release/load` is the load generator.
