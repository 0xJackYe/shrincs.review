#!/usr/bin/env bash
# Read-only health report for GitHub's merge queue (docs/runbooks/merge-queue.md; ADR 5034, 5092).
#
#   scripts/maintainer/queue-health.sh [--repo owner/name] [--branch main] [--json]
#
# Prints the queue depth, the head entry and its checks, how long ago the last PR merged, the merges of the last
# hour that did not go through the queue (each one makes GitHub rebuild every merge group that was running), and
# the open PRs that are held outside the queue with the reason (removed and not retried, no gate, conflict, workflow
# run not approved). It changes nothing: every call is a read.
#
# Exit 0: flowing or empty. Exit 1: stalled (a line starting `STALLED:` says why). Exit 2: usage or a failed read.
# Thresholds (environment): QUEUE_STALL_MINUTES (15), QUEUE_GATE_WAIT_SECONDS (180), QUEUE_WINDOW_MINUTES (60),
# QUEUE_PR_GATE_WAIT_MINUTES (10).
# QUEUE_HEALTH_NOW (epoch seconds) replaces the clock in tests. Needs `gh` (any login that can read the repo) and `jq`.
set -euo pipefail

REPO="${GH_REPO:-shrincsnet/shrincs.review}"
BRANCH=""
JSON=0
GATE="${SHRINCS_GATE_CHECK:-shrincs-gate}"
GATE_APP="${SHRINCS_GATE_APP:-shrincs-review-bot}"
CI_CHECK="${SHRINCS_CI_CHECK:-ci-merge-group}"
STALL_MIN="${QUEUE_STALL_MINUTES:-15}"
GATE_WAIT="${QUEUE_GATE_WAIT_SECONDS:-180}"
WINDOW_MIN="${QUEUE_WINDOW_MINUTES:-60}"
NOGATE_MIN="${QUEUE_PR_GATE_WAIT_MINUTES:-10}"
NOW="${QUEUE_HEALTH_NOW:-$(date -u +%s)}"

die() { echo "queue-health: $*" >&2; exit 2; }
usage() { echo "usage: $0 [--repo owner/name] [--branch name] [--json]" >&2; exit 2; }

while [ $# -gt 0 ]; do
  case "$1" in
    --repo) [ $# -ge 2 ] || usage; REPO="$2"; shift 2 ;;
    --branch) [ $# -ge 2 ] || usage; BRANCH="$2"; shift 2 ;;
    --json) JSON=1; shift ;;
    *) usage ;;
  esac
done
[[ "$REPO" =~ ^[A-Za-z0-9-]{1,39}/[A-Za-z0-9._-]{1,100}$ ]] || die "bad --repo: $REPO"
for n in "$STALL_MIN" "$GATE_WAIT" "$WINDOW_MIN" "$NOGATE_MIN" "$NOW"; do [[ "$n" =~ ^[0-9]{1,12}$ ]] || die "thresholds and QUEUE_HEALTH_NOW must be whole numbers"; done
command -v gh >/dev/null || die "gh not found"
command -v jq >/dev/null || die "jq not found"
if [ -z "$BRANCH" ]; then BRANCH=$(gh api "repos/$REPO" --jq .default_branch) || die "cannot read the default branch of $REPO"; fi
[[ "$BRANCH" =~ ^[A-Za-z0-9._/-]{1,200}$ ]] || die "bad --branch: $BRANCH"
OWNER="${REPO%%/*}"
NAME="${REPO#*/}"
# The answers go through files: a few hundred open PRs do not fit on a command line.
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# 1. The queue (depth, states, the first five entries with their checks) and the last 100 merged PRs.
queue_query='query($o: String!, $n: String!, $b: String!) { repository(owner: $o, name: $n) {
  mergeQueue(branch: $b) {
    all: entries(first: 100) { totalCount nodes { state enqueuedAt } }
    head: entries(first: 5) { nodes { position state enqueuedAt pullRequest { number }
      headCommit { oid checkSuites(first: 10) { nodes { app { slug } checkRuns(first: 20) { nodes { name status conclusion startedAt completedAt } } } } } } }
  }
  merged: pullRequests(states: MERGED, baseRefName: $b, first: 100, orderBy: {field: UPDATED_AT, direction: DESC}) {
    nodes { number mergedAt mergedBy { login } timelineItems(itemTypes: [ADDED_TO_MERGE_QUEUE_EVENT], last: 1) { nodes { __typename } } } }
} }'
gh api graphql -f query="$queue_query" -f o="$OWNER" -f n="$NAME" -f b="$BRANCH" > "$TMP/queue.json" || die "cannot read the merge queue of $REPO"

# 2. Open PRs that are not in the queue, with their last removal from it and the checks on their head. Pages of 50
#    (GitHub refuses the query at 100 for its size), at most 20 pages.
open_query='query($o: String!, $n: String!, $b: String!, $g: String!, $c: String) { repository(owner: $o, name: $n) {
  pullRequests(states: OPEN, baseRefName: $b, first: 50, after: $c) { pageInfo { hasNextPage endCursor }
    nodes { number isDraft isInMergeQueue mergeable headRefName author { login }
      commits(last: 1) { nodes { commit { committedDate checkSuites(first: 10) { nodes { app { slug } checkRuns(first: 3, filterBy: {checkName: $g}) { nodes { name } } } } } } }
      timelineItems(itemTypes: [REMOVED_FROM_MERGE_QUEUE_EVENT], last: 1) { nodes { ... on RemovedFromMergeQueueEvent { createdAt reason } } } } }
} }'
cursor=""
for i in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20; do
  page="$TMP/open-$i.json"
  if [ -n "$cursor" ]; then gh api graphql -f query="$open_query" -f o="$OWNER" -f n="$NAME" -f b="$BRANCH" -f g="$GATE" -f c="$cursor" > "$page" || die "cannot list open PRs of $REPO"
  else gh api graphql -f query="$open_query" -f o="$OWNER" -f n="$NAME" -f b="$BRANCH" -f g="$GATE" > "$page" || die "cannot list open PRs of $REPO"; fi
  [ "$(jq -r '.data.repository.pullRequests.pageInfo.hasNextPage' "$page")" = true ] || break
  cursor=$(jq -r '.data.repository.pullRequests.pageInfo.endCursor' "$page")
done
jq -s '[.[].data.repository.pullRequests.nodes[]?]' "$TMP"/open-*.json > "$TMP/open.json"

# 3. Workflow runs of fork PRs that wait for a maintainer's approval. Without the run the PR never gets its
#    `ci-merge-group` status and cannot be queued (ADR 5092). A failed read is not fatal: the list is left empty.
gh api "repos/$REPO/actions/runs?status=action_required&event=pull_request&per_page=100" > "$TMP/waiting.json" 2>/dev/null || echo '{"workflow_runs":[]}' > "$TMP/waiting.json"

report=$(jq -n --slurpfile qf "$TMP/queue.json" --slurpfile openf "$TMP/open.json" --slurpfile waitingf "$TMP/waiting.json" --argjson now "$NOW" \
  --argjson stall "$STALL_MIN" --argjson gatewait "$GATE_WAIT" --argjson window "$WINDOW_MIN" --argjson nogate "$NOGATE_MIN" \
  --arg gate "$GATE" --arg gateapp "$GATE_APP" --arg ci "$CI_CHECK" '
  $qf[0] as $q | $openf[0] as $open | $waitingf[0] as $waiting |
  def ts: if . == null then null else fromdateiso8601 end;
  def age: if . == null then null else $now - . end;
  ($q.data.repository.mergeQueue // {all: {totalCount: 0, nodes: []}, head: {nodes: []}}) as $mq
  | ($q.data.repository.merged.nodes // []) as $merged
  | ($mq.head.nodes | map({
      position, state, pr: .pullRequest.number, queued_seconds: (.enqueuedAt | ts | age),
      runs: [.headCommit.checkSuites.nodes[]? | .app.slug as $app | .checkRuns.nodes[]? | {app: $app, name, status, conclusion, startedAt, completedAt}]
    } | . + {
      ci: ([.runs[] | select(.name == $ci)] | sort_by(.startedAt // "") | last),
      gate: ([.runs[] | select(.name == $gate and .app == $gateapp)] | sort_by(.startedAt // "") | last)
    } | del(.runs))) as $head
  | ($merged | map(select(.mergedAt != null)) | map(.mergedAt | ts) | max) as $last
  | ($merged | map(select(.mergedAt != null and (.mergedAt | ts) >= $now - $window * 60))) as $recent
  | ($recent | map(select((.timelineItems.nodes | length) == 0))) as $direct
  | ([$waiting.workflow_runs[]? | {branch: .head_branch, login: .actor.login}] | unique) as $wait
  | ($open | map(select(.isInMergeQueue | not) | . as $p | {
      pr: .number,
      removed: (.timelineItems.nodes[0] // null),
      why: (if .isDraft then null
        elif (.timelineItems.nodes[0].reason // "" | ascii_downcase) as $r | ($r == "failed_checks" or $r == "manual") then "removed from the queue (\(.timelineItems.nodes[0].reason | ascii_downcase)); the bot will not retry it until the head or the gate changes"
        elif ([.commits.nodes[0].commit.checkSuites.nodes[]? | select(.app.slug == $gateapp) | .checkRuns.nodes[]? | select(.name == $gate)] | length) == 0 and (.commits.nodes[0].commit.committedDate | ts | age) != null and (.commits.nodes[0].commit.committedDate | ts | age) >= $nogate * 60
          then "no \($gate) on its head, committed \((.commits.nodes[0].commit.committedDate | ts | age) / 60 | floor) minutes ago"
        elif .mergeable == "CONFLICTING" then "merge conflict with the base branch"
        elif any($wait[]; .branch == $p.headRefName and .login == $p.author.login) then "workflow run waits for a maintainer to approve it"
        else null end)
    } | select(.why != null) | del(.removed))) as $held
  | ($head[0] // null) as $h
  | ([
      (if $mq.all.totalCount > 0 and $h != null and $h.queued_seconds >= $stall * 60 and ($last == null or ($last | age) >= $stall * 60)
        then "nothing merged for \(if $last == null then "the last 100 merged PRs on record" else "\(($last | age) / 60 | floor) minutes" end) and PR #\($h.pr) has been at the head for \($h.queued_seconds / 60 | floor) minutes" else empty end),
      (if $h != null and $h.ci != null and $h.ci.conclusion == "SUCCESS" and $h.gate == null and ($h.ci.completedAt | ts | age) >= $gatewait
        then "the head group (PR #\($h.pr)) passed \($ci) \($h.ci.completedAt | ts | age) seconds ago and has no \($gate) from \($gateapp); it blocks the queue until the check timeout" else empty end),
      (if $h != null and $h.gate != null and $h.gate.status == "COMPLETED" and $h.gate.conclusion != "SUCCESS" and ($h.gate.completedAt | ts | age) >= $gatewait
        then "the head group (PR #\($h.pr)) has \($gate) \($h.gate.conclusion | ascii_downcase) and is still at the head" else empty end)
    ]) as $stalled
  | {
      queued: $mq.all.totalCount,
      building: ($mq.all.nodes | map(select(.state == "AWAITING_CHECKS")) | length),
      head: $head,
      head_groups_without_gate: ($head | map(select(.ci != null and .ci.conclusion == "SUCCESS" and .gate == null and (.ci.completedAt | ts | age) >= $gatewait)) | map(.pr)),
      minutes_since_last_merge: (if $last == null then null else (($last | age) / 60 | floor) end),
      window_minutes: $window,
      merged_in_window: ($recent | length),
      direct_merges_in_window: ($direct | map({pr: .number, at: .mergedAt, by: .mergedBy.login}) | sort_by(.at)),
      held: ($held | sort_by(.pr)),
      stalled: $stalled
    }')

if [ "$JSON" = 1 ]; then
  printf '%s\n' "$report"
else
  jq -r --arg repo "$REPO" --arg branch "$BRANCH" --arg ci "$CI_CHECK" --arg gate "$GATE" '
    def run: if . == null then "none" elif .status != "COMPLETED" then (.status | ascii_downcase) else (.conclusion | ascii_downcase) end;
    "merge queue of \($repo) (\($branch)): \(.queued) queued, \(.building) building",
    "last merge: \(if .minutes_since_last_merge == null then "none on record" else "\(.minutes_since_last_merge) min ago" end); \(.merged_in_window) merged in the last \(.window_minutes) min",
    (.head[] | "  #\(.position) PR #\(.pr) \(.state | ascii_downcase), queued \(.queued_seconds / 60 | floor) min, \($ci) \(.ci | run), \($gate) \(.gate | run)"),
    (if (.head_groups_without_gate | length) > 0 then "\(.head_groups_without_gate | length) of the first \(.head | length) groups passed \($ci) and have no \($gate): PR \(.head_groups_without_gate | map("#\(.)") | join(", "))" else empty end),
    (if (.direct_merges_in_window | length) > 0 then
      "merged without the queue in the last \(.window_minutes) min: \(.direct_merges_in_window | length) (every one restarts all running merge groups)",
      (.direct_merges_in_window[] | "  PR #\(.pr) at \(.at) by \(.by)")
    else "merged without the queue in the last \(.window_minutes) min: 0" end),
    (if (.held | length) > 0 then "held outside the queue: \(.held | length)", (.held[] | "  PR #\(.pr): \(.why)") else "held outside the queue: 0" end),
    (.stalled[] | "STALLED: \(.)"),
    (if (.stalled | length) == 0 then (if .queued == 0 then "OK: the queue is empty" else "OK: the queue is moving" end) else empty end)
  ' <<<"$report"
fi
[ "$(jq -r '.stalled | length' <<<"$report")" = 0 ] || exit 1
