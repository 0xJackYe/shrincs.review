#!/usr/bin/env bash
# Operator admin controls on the API host (ADR 0030). Installed by host/install.sh as /usr/local/sbin/shrincs-admin.
# Reach the host over AWS SSM (aws ssm start-session --target <instance-id>), then:
#   sudo shrincs-admin controls
#   sudo shrincs-admin control pause --reason "<why>" scope=global
#   sudo shrincs-admin control resume --reason "<why>" scope=global
#   sudo shrincs-admin control question-review --reason "<why>" maintainer=<id> 'decisions=[{"id":"ASK-000012","decision":"approve"}]'   (ADR 0041)
#   sudo shrincs-admin auto-review backfill [--kind finding|object] [--dry-run]
#   sudo shrincs-admin auto-review retry [--object <ID>] [--dry-run]   (requeue auto-review-failed jobs)
#   sudo shrincs-admin auto-review confirm FND-000123 --reason "<why>"   (high/critical designations)
#   sudo shrincs-admin auto-review status | clear <ID> --reason "<why>"
#   sudo shrincs-admin auto-review prover-verified FND-000123 --evidence "<proof dev, compiling CI run, verifier>"   (prover rule)
# Runs app/hostctl.js of the current release as the service user, with the service's environment, through
# systemd-run (so the call is in the journal). Each control call writes an operator_audit row with actor
# operator:ssm (or operator:<name> with --operator <name>) and the reason.
set -euo pipefail
[ "$(id -u)" -eq 0 ] || { echo "shrincs-admin: run with sudo" >&2; exit 1; }
case "${1:-}" in
  control|controls|auto-review) ;;
  *) echo "usage: shrincs-admin control <action> --reason <text> [key=value ...] | shrincs-admin controls | shrincs-admin auto-review <status|backfill|retry|confirm|clear|prover-verified> ..." >&2; exit 2 ;;
esac
PREFIX="${SHRINCS_PREFIX:-/opt/shrincs}"
exec systemd-run --quiet --pipe --wait --collect \
  --uid=shrincs --gid=shrincs \
  -p EnvironmentFile=/etc/shrincs/api.env \
  -E CONTENT_ROOT="$PREFIX/current/content" -E DB_PATH=/var/lib/shrincs/api.sqlite \
  -p WorkingDirectory=/var/lib/shrincs \
  "$PREFIX/current/bin/bun" "$PREFIX/current/app/hostctl.js" "$@"
