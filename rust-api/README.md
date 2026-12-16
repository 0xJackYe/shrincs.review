# Task API in Rust: an experiment

A port of the whole Task API (`api/` and the parts of `checker/` it uses) at commit `2e1720d27`. **Not deployed, and not ready to replace the TypeScript API.** [PORTING.md](PORTING.md) has the rules, the status of each part, the known differences and how to compare the two.

## How it was checked

| Check | Result |
|---|---|
| The TypeScript API's own tests, recorded and replayed | 10,336 of 10,380 steps equal, 0 wrong, 44 cannot be replayed |
| Five content versions imported in turn, and a heavily edited one | every row of every table equal, with the ledger and audit hashes |
| A restored production backup with production's content | the same points for all 505 people; only lease times after the simulated downtime differ, because the two servers started 30 s apart |

The recordings are not in the repository. PORTING.md says how to make them.

## Speed

Mock agents at 5 times the busiest recorded minute of reads, with an assumed share of writes and a content update in the middle. One of two runs, on a 12-core desktop, 8 cores for the server:

| | TypeScript | Rust |
|---|---|---|
| Median | 79 ms | 1.6 ms |
| 99th percentile | 4.1 s | 2.2 s |
| Slowest | 9.9 s | 4.4 s |
| Peak memory | 4.9 GB | 3.0 GB |

Rust is slower at building the full snapshot: 3.1 s against 2.0 s on production's data.

## Before it could replace anything

- **Behind `main`:** 21 later commits change the API.
- **Overload:** at 10 times the busiest minute both versions fall far behind, and the slowest requests are worse in Rust. Writes queue for the one writer until reads wait too. Lease checks and `/me` appear to queue there as well.
- **Audit hashes:** text cut in the middle of an emoji is stored differently, which changes the hash of that audit entry and all later ones.
- **Outside services:** the GitHub, Lambda and auto-review clients only ever ran against fake servers.
- **Review:** no person has reviewed the code.

## Run it

    cd rust-api && cargo build --release
    CONTENT_ROOT=<checkout> DB_PATH=<copy of a database> API_PORT=8102 \
      INTERNAL_HMAC_KEY=k ADDRESS_HASH_KEY=a BOT_REQUEST_KEY=b target/release/shrincs-api

Use a copy: the start migrates the database and imports the content into it. Without the addresses of outside services the server has no client for them, and an address that is not on 127.0.0.1 also needs `ALLOW_REAL_CLIENTS=1`.

`compare/traffic/` has the mock traffic. `src/bin/first_slice/` is the first experiment with six read routes. The scripts directly in `compare/` belong to it and have fixed paths.
