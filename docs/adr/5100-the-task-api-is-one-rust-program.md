# 5100 — The Task API is one Rust program; its releases and the way back

Status: PROPOSED (owner decision 2026-12-16 to remove the TypeScript API; the choices below are the implementer's)
Date: 2026-12-16
Spec references: 03 §2.3 A (API host), §2.3 E (CI), §2.3 G (backups); REQ-614; ADRs 0030, 0035, 0036, 5010, 5012, 5013, 5099

## Context
The Rust server has served production since 2026-12-16, 18:07 UTC, through the switch of ADR 5099. The TypeScript server is
removed. Four things on the host still used its code: the public data export, the operator controls, the automatic-review commands
and the choice of the server. Going back must stay one command, without TypeScript and without a change to the database.

## Options considered
1. Keep `hostctl.js` with a copy of the old rules. Two versions of the rules would write to one ledger.
2. Give the server HTTP routes for operators. ADR 0030 decided against them.
3. Make the commands part of the server's program.

## Decision
Option 3.

- **`shrincs-api ctl`** has the commands of `hostctl` that need the API's rules: `control`, `controls`, `auto-review …` and
  `export`, with the same arguments, answers, exit codes and audit entries. `check` is new: whether the server could start here.
  - It never creates or migrates the database. Only the server does, so a timer in the middle of an upgrade cannot change the
    tables under the old server.
  - It settles with the content and the review gate of the server.
  - The export reads on a read-only connection and does not hold up the server.
- **`hostctl.js`** stays for what talks to AWS: secrets, the database snapshot, and the upload of the export. It knows neither
  rules nor tables. So the host still ships Bun.
- **The unit** starts `bin/shrincs-api` and names the services it calls. The program itself has no outside address.
- **Install.** A release needs `bin/shrincs-api`. The new program is checked on the host before anything changes. An upgrade of a
  healthy host that does not become healthy goes back by itself.
- **The way back** is `shrincs-release back`: it runs the `install.sh` of the release before, which is still on the host. The
  installer records which one that is and never prunes it.
- **Migrations must leave the release before able to work** on the new tables: add, do not rename or remove. What the release
  before still reads can go one release later. `shrincs-release` warns when the number of migrations differs.
- **The program is built in a container** with every version pinned (`scripts/package/rust-api.Dockerfile`), and carries a digest of
  its sources. The packager compares that with the checkout, and the migrations too.
- **CI** builds and tests `rust-api/` as a required part of every pull request and merge group that is not records only: clippy
  without warnings, the tests, the recorded requests of the old API, and the rules of `checker/` against the same rules in Rust.
  It adds one action to the reviewed list, `actions/cache`.

## Consequences
- The first release after this one can go back to the last release with both servers, and that one runs its Rust server as before.
- The rules exist twice, in `checker/` (site, gate, Lambdas, command line) and in `rust-api/src/checker/`. A change of one needs
  the other, and CI compares them.
- The server does not log slow or failed queries (`sqlite.read_slow`, `sqlite.write_slow` and others). No alarm and no runbook
  used them.
- `rebuild_from_audit` (REQ-614) is a function with tests, but no command, as before.
- A change of `ci.yml` changes the reviewed hash in the hygiene Lambda (ADR 0036): deploy it with the merge.
