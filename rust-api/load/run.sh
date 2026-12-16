#!/bin/bash
# One server on this machine, one copy of a database, one run of the traffic of mock agents. Nothing outside 127.0.0.1 is reached.
#   BUN=.. WORK=.. TREE=.. run.sh SCALE SECONDS SYNC_AT NAME
# SCALE 1 is the busiest minute of 2026-12-16 for reads, with an assumed share of writes. SYNC_AT: the second at which main gets new
# content. WORK holds base.db and tars/, and gets the results in NAME/. TREE is the content at the start. CPUs 0-7 serve, 8-11 drive.
#
# To make WORK:
#   base.db   start the server once with CONTENT_ROOT=TREE and DB_PATH=base.db (see ../README.md) and stop it, then
#             bun rows.ts TREE base.db && bun grow.ts base.db && bun sessions.ts base.db   (the last again after 30 minutes)
#   tars/     <40 times 1>.tar.gz and <40 times 5>.tar.gz: TREE and newer content, as GitHub packs them (see fake-github.ts)
set -u
sha() { curl -s -H 'x-forwarded-for: 10.200.0.2' "http://127.0.0.1:18181/api/v1/status/live" | python3 -I -c 'import json,re,sys; m=re.search(r"\"latest_sha\": ?\"([0-9a-f]+)", sys.stdin.read()); print(m.group(1) if m else "none")'; }
scale=$1 secs=$2 sync=$3 name=$4; here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd); w=$WORK/$name; A=$(printf '1%.0s' $(seq 40)); B=$(printf '5%.0s' $(seq 40))
rm -rf "${w:?}"; mkdir -p "$w/state"; cp "$WORK/base.db" "$w/api.db"
HEAD_SHA=$A taskset -c 8-11 "$BUN" "$here/fake-github.ts" 18180 "$WORK/tars" > "$w/github.log" 2>&1 & g=$!
export API_PORT=18181 HOST=127.0.0.1 DB_PATH=$w/api.db CONTENT_ROOT=$TREE CONTENT_STATE_DIR=$w/state CONTENT_SYNC_MIN_GAP_SECONDS=0 CONTENT_SYNC_INTERVAL_SECONDS=${INTERVAL:-15} \
   GITHUB_CLIENT_ID=mock GITHUB_CLIENT_SECRET=mock INTERNAL_HMAC_KEY=$(printf '0%.0s' $(seq 64)) ADDRESS_HASH_KEY=$(printf '0%.0s' $(seq 32)) BOT_REQUEST_KEY=$(printf '0%.0s' $(seq 32)) GITHUB_API_BASE=http://127.0.0.1:18180 ${RUST_ENV:-}
t=$(date +%s%N)
(cd "$root" && exec taskset -c 0-7 "${RUST_BIN:-$root/rust-api/target/release/shrincs-api}") > "$w/server.log" 2>&1 &
s=$!; trap 'kill $s $g 2>/dev/null' EXIT
for _ in $(seq 600); do curl -sf -o /dev/null http://127.0.0.1:18181/healthz && break; kill -0 $s 2>/dev/null || { echo "server ended"; tail -5 "$w/server.log"; exit 1; }; sleep 0.1; done
echo "$name: ready after $(( ($(date +%s%N) - t) / 1000000 )) ms"
# Let the first sync of the same content finish, and the caches fill.
for _ in $(seq 240); do grep -q tarball "$w/github.log" && [ "$(sha)" = "$A" ] && break; sleep 0.5; done; sleep 10
# Bun keeps at most 256 requests open otherwise, and those that wait in the client count as slow.
BUN_CONFIG_MAX_HTTP_REQUESTS=4000 taskset -c 8-11 "$BUN" "$here/drive.ts" 18181 "$WORK/base.db" "$scale" "$secs" "$sync" 18180 "$B" $s "$w/out.json" 2>&1
echo "content now: $(sha | cut -c1-4)..."; grep VmHWM /proc/$s/status; echo "audit chain: $(curl -s -H 'x-forwarded-for: 10.200.0.1' http://127.0.0.1:18181/api/v1/audit/verify | cut -c1-160)"
kill $s; wait $s 2>/dev/null; echo "exit $?"; grep -cE "ALERT|rror" "$w/server.log"
