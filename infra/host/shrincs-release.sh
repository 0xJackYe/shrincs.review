#!/usr/bin/env bash
# Which release runs on the API host, and the way back to the one before it (ADR 5100; runbook infra/docs/runbooks/api-release.md).
# Installed by host/install.sh as /usr/local/sbin/shrincs-release.
#   sudo shrincs-release status
#   sudo shrincs-release back               to the release that ran before this one; again: back to this one
#   sudo shrincs-release back <version>     to another installed release
#
# `back` runs the install.sh of that release, which is still on the host: its units, its program, its commands. It changes nothing in
# the database. When that release does not become healthy, the one that ran comes back.
# Exit codes: 0 done, 1 refused or the other release runs again, 2 wrong usage, 3 nothing healthy runs.
set -euo pipefail

PREFIX="${SHRINCS_PREFIX:-/opt/shrincs}"
UNIT=shrincs-api.service
ENV_FILE="${SHRINCS_ENV_FILE:-/etc/shrincs/api.env}"
DROP_IN=/etc/systemd/system/$UNIT.d/50-rust.conf
SELF=/usr/local/sbin/shrincs-release
# Seconds until the release must be healthy. It imports the content before it listens.
TIMEOUT=${SHRINCS_HEALTHZ_TIMEOUT:-120}

say() { echo "shrincs-release: $*" 2>/dev/null || true; logger -t shrincs-release -- "$*" || true; }
die() { say "$1"; exit "${2:-1}"; }
# The lines of install.sh, which would end at a message that nobody reads any more.
shown() { while IFS= read -r line; do say "$line"; done; }
usage() { echo "usage: shrincs-release status | back [<version>]" >&2; exit 2; }

case "${1:-}" in
  status) [ "$#" -eq 1 ] || usage ;;
  back) [ "$#" -le 2 ] || usage ;;
  *) usage ;;
esac
[ "$(id -u)" -eq 0 ] || { echo "shrincs-release: run with sudo" >&2; exit 1; }
PORT=$(sed -n 's/^API_PORT=\([0-9]*\)[[:space:]]*$/\1/p' "$ENV_FILE" | tail -n 1)
PORT=${PORT:-8080}

link() { basename "$(readlink "$PREFIX/$1" 2>/dev/null || true)"; }
pid() { systemctl show -p MainPID --value "$UNIT"; }
# The file that runs, not the one that was asked for.
program() { readlink "/proc/$(pid)/exe" 2>/dev/null || true; }
healthy() { curl -fsS --max-time 2 --noproxy '*' "http://127.0.0.1:$PORT/healthz" >/dev/null 2>&1; }
# How many database migrations a release knows: the mark in its program, or nothing.
migrations() { grep -aoE 'shrincs-api:migrations=[0-9]{3};' "$PREFIX/releases/$1/bin/shrincs-api" 2>/dev/null | head -n 1 | grep -oE '[0-9]{3}' || true; }

status() {
  local p before; p=$(pid); before=$(link previous)
  echo "running:  $(program | grep . || echo nothing) (pid $p, healthz $(healthy && echo ok || echo FAILS))"
  echo "release:  $(link current)"
  echo "before:   ${before:-none: there is no way back with one command}"
  [ "$p" = 0 ] || journalctl -q -o cat "_PID=$p" -u "$UNIT" 2>/dev/null | grep -E '"msg":"(content\.boot|clients)"|listening on|ALERT' | tail -n 12 | sed 's/^/log:      /' || true
}

# run_install VERSION: makes an installed release the one that runs. True when its program is healthy.
run_install() {
  local kept=/etc/shrincs/before/$1
  # The last release with both servers ran Rust through a drop-in that it checks against its own files. Without it, it would start
  # TypeScript.
  if [ -f "$kept/50-rust.conf" ]; then
    install -D -o root -g root -m 0644 "$kept/50-rust.conf" "$DROP_IN"
    install -o root -g root -m 0755 "$PREFIX/releases/$1/host/rust/shrincs-server.sh" /usr/local/sbin/shrincs-server || true
  fi
  SHRINCS_NO_BACK=1 SHRINCS_HEALTHZ_TIMEOUT="$TIMEOUT" "$PREFIX/releases/$1/host/install.sh" 2>&1 | shown || return 1
  case "$(program)" in
    "$PREFIX/releases/$1/bin/shrincs-api") return 0 ;;
    *) say "release $1 runs $(program), not its bin/shrincs-api"; return 1 ;;
  esac
}

back() {
  local from to=$1 new old; from=$(link current)
  [ -n "$to" ] || to=$(link previous)
  [ -n "$to" ] || die "no release is known that ran before this one; installed: $(ls "$PREFIX/releases" | tr '\n' ' ')"
  [[ "$to" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$ ]] && [ -x "$PREFIX/releases/$to/host/install.sh" ] || die "release $to is not installed"
  [ "$to" != "$from" ] || die "release $to runs already"
  [ -x "$PREFIX/releases/$to/bin/shrincs-api" ] || die "release $to has no bin/shrincs-api"
  new=$(migrations "$from"); old=$(migrations "$to")
  if [ -n "$new" ] && [ -n "$old" ] && [ "$((10#$old))" -lt "$((10#$new))" ]; then
    say "WARNING: release $from knows $((10#$new)) database migrations, $to only $((10#$old)). The database stays as it is; migrations are written so that the release before can go on (ADR 5100)."
  fi
  say "going from release $from to $to"
  if run_install "$to"; then
    [ "${SHRINCS_FROM_FAILED:-0}" = 1 ] || ln -sfn "releases/$from" "$PREFIX/previous"
    say "release $to is healthy"
    return 0
  fi
  [ "${SHRINCS_FROM_FAILED:-0}" != 1 ] || die "RELEASE $to IS NOT HEALTHY EITHER. systemd keeps trying; see journalctl -u $UNIT" 3
  say "release $to did not become healthy; going back to $from"
  if run_install "$from"; then
    ln -sfn "releases/$to" "$PREFIX/previous"
    die "release $from runs again"
  fi
  die "RELEASE $from IS NOT HEALTHY EITHER. systemd keeps trying; see journalctl -u $UNIT" 3
}

if [ "$1" = status ]; then status; exit 0; fi
# A lost session must not end it: what cannot be shown is still in the journal.
trap '' PIPE HUP
# It runs as a unit of its own: it goes on when this session ends, and a second one cannot start beside it.
if [ "${SHRINCS_RELEASE_UNIT:-}" != 1 ]; then
  case "$(systemctl show -p ActiveState --value shrincs-release-switch.service)" in
    active|activating|deactivating) die "another change of the release is running: journalctl -f -t shrincs-release" ;;
  esac
  exec systemd-run --quiet --pipe --wait --collect --unit=shrincs-release-switch \
    -E SHRINCS_RELEASE_UNIT=1 -E SHRINCS_HEALTHZ_TIMEOUT="$TIMEOUT" -E SHRINCS_FROM_FAILED="${SHRINCS_FROM_FAILED:-0}" -E SHRINCS_PREFIX="$PREFIX" -E SHRINCS_ENV_FILE="$ENV_FILE" "$SELF" "$@"
fi
back "${2:-}"
