# Runbook: a release of the Task API, and the way back (ADR 5100)

The API is one program, `bin/shrincs-api`, built from `rust-api/`. **During a change of the release the API does not
answer**, as with any restart: it imports the content before it listens.

## Make it
On the admin machine, from the merged commit, with Docker and Bun 1.4.5:
```sh
bun run package:rust-api                                  # the program for the host: dist/rust-api/shrincs-api, about five minutes
bun run package -- --host-only --litestream <asset>       # the release around it
```
The build runs in a container with pinned versions, so every machine gives the same file. The packager refuses a program that
was built from other sources than the checkout. `--no-cache` builds everything again, to compare the SHA-256.

## Install it
Upload the tarball, then on the host (SSM Run Command):
```sh
sudo /usr/local/sbin/shrincs-install-release <version> <sha256>
```
- **Before anything changes,** the new program has to run on the host and accept its settings and content. If not, the
  installer says `nothing changed`.
- **If the new release does not become healthy** within 120 seconds, or ends twice, the installer goes back to the release
  before by itself. It then ends with an error and says which release runs.

## Go back
```sh
sudo shrincs-release status
sudo shrincs-release back
```
`back` starts the release that ran before, from the files that are still on the host. It changes nothing in the database. A second
`back` returns to the newer one. If the older release does not become healthy, the one that ran comes back. A lost session does
no harm: read the result with `journalctl -t shrincs-release`.

`sudo shrincs-release back <version>` goes to any installed release (`ls /opt/shrincs/releases`).

**Go back at once, look for the cause later,** if one of these happens:
- `ALERT api-` or `ALERT content-sync-failed` in the log that does not stop after one round,
- the service restarts by itself, or its memory nears the 12 GB limit,
- more answers with status 5xx than before, or sign-in, claims or pull request checks fail,
- `/api/v1/audit/verify` does not say `"ok":true`,
- points of people change without a merge that explains it,
- the Litestream log shows errors, or a restore test fails.

## Watch after a release
1. `sudo shrincs-release status`. `running` must show `/opt/shrincs/releases/<version>/bin/shrincs-api` and `healthz ok`. The log
   lines must name `https://github.com`, `https://api.github.com` and the Lambda address. If one is `null`, sign-in, content
   sync or bug reports are off: go back.
2. `journalctl -fu shrincs-api`
3. `curl -s localhost:8080/api/v1/audit/verify`
4. `cat /var/lib/shrincs/content/state.json` after the next merge to `main`: the commit must move.
5. `systemctl status litestream shrincs-snapshot.timer shrincs-export.timer`, and the restore test of
   `infra/host/README.md` within the first hour.

## The first release without the TypeScript server
The release before it (`13f37e232b` or later) has both servers and ran the Rust one through a drop-in of `shrincs-server`. The
installer moves the drop-in to `/etc/shrincs/before/<version>/` and removes `shrincs-server`. `shrincs-release back` puts both
back, so that release runs its Rust server again.

**Only from that release** can one still go to the TypeScript server: after `back`, run `sudo shrincs-server typescript`. This ends
when a later release removes it from the host: the installer keeps the current release, the one before and three others.

## Good to know
- If `shrincs-release` itself fails, do what it does: `sudo /opt/shrincs/releases/<version>/host/install.sh`.
- A release whose database has more migrations than the one before says so on the way back. The older program then works on
  the newer tables. Migrations are written so that it can (ADR 5100).
- Never start two servers on one database.
