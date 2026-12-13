// scripts/maintainer/queue-health.sh with a stub `gh` on PATH (no GitHub). Same pattern as enqueue-pr.test.ts:
// the stub serves fixture JSON and logs every call.
import { spawnSync } from "node:child_process";
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { afterAll, describe, expect, it } from "vitest";

const SCRIPT = resolve(import.meta.dirname, "..", "maintainer", "queue-health.sh");
const NOW = Date.parse("2026-12-12T23:45:00Z") / 1000;
const at = (minutesAgo: number) => new Date((NOW - minutesAgo * 60) * 1000).toISOString().replace(".000Z", "Z");
const roots: string[] = [];
afterAll(() => {
  for (const d of roots) rmSync(d, { recursive: true, force: true });
});

const GH_STUB = `#!/usr/bin/env bash
printf '%s\\x1f' "$@" >> "$FIX/calls.log"; echo >> "$FIX/calls.log"
case "$1 $2" in
  "api graphql")
    case "$*" in
      *mergeQueue*) [ -f "$FIX/queue-fail" ] && { echo "GraphQL: not allowed" >&2; exit 1; }; cat "$FIX/queue.json" ;;
      *"-f c="*) cat "$FIX/open-2.json" ;;
      *) cat "$FIX/open-1.json" ;;
    esac ;;
  "api repos/"*"/actions/runs"*) [ -f "$FIX/waiting-fail" ] && exit 1; cat "$FIX/waiting.json" ;;
  "api repos/"*) echo main ;;
  *) echo "stub gh: unexpected $*" >&2; exit 9 ;;
esac
`;

type Run = { name: string; status: string; conclusion: string | null; startedAt: string; completedAt: string | null };
const ci = (conclusion: string | null, doneMinutesAgo = 5): Run => ({ name: "ci-merge-group", status: conclusion ? "COMPLETED" : "IN_PROGRESS", conclusion, startedAt: at(doneMinutesAgo + 2), completedAt: conclusion ? at(doneMinutesAgo) : null });
const gate = (conclusion: string, doneMinutesAgo = 4): Run => ({ name: "shrincs-gate", status: "COMPLETED", conclusion, startedAt: at(doneMinutesAgo), completedAt: at(doneMinutesAgo) });
function entry(position: number, pr: number, queuedMinutesAgo: number, actions: Run[] = [], bot: Run[] = []) {
  return {
    position, state: actions.length ? "AWAITING_CHECKS" : "QUEUED", enqueuedAt: at(queuedMinutesAgo), pullRequest: { number: pr },
    headCommit: { oid: "c".repeat(40), checkSuites: { nodes: [{ app: { slug: "github-actions" }, checkRuns: { nodes: actions } }, { app: { slug: "shrincs-review-bot" }, checkRuns: { nodes: bot } }] } },
  };
}
const merged = (number: number, minutesAgo: number, by = "shrincs-review-bot", queued = true) => ({ number, mergedAt: at(minutesAgo), mergedBy: { login: by }, timelineItems: { nodes: queued ? [{ __typename: "AddedToMergeQueueEvent" }] : [] } });
function openPr(number: number, over: Record<string, unknown> = {}, removal?: { reason: string; minutesAgo: number }) {
  return {
    number, isDraft: false, isInMergeQueue: false, mergeable: "MERGEABLE", headRefName: `t/TASK-${number}`, author: { login: "alice" },
    commits: { nodes: [{ commit: { committedDate: at(30), checkSuites: { nodes: [{ app: { slug: "shrincs-review-bot" }, checkRuns: { nodes: [{ name: "shrincs-gate" }] } }] } } }] },
    timelineItems: { nodes: removal ? [{ createdAt: at(removal.minutesAgo), reason: removal.reason }] : [] }, ...over,
  };
}

interface Fixture {
  entries?: ReturnType<typeof entry>[];
  merged?: ReturnType<typeof merged>[];
  open?: ReturnType<typeof openPr>[];
  open2?: ReturnType<typeof openPr>[];
  waiting?: { head_branch: string; actor: { login: string } }[];
  queueFail?: boolean;
  waitingFail?: boolean;
}

function sandbox(f: Fixture = {}) {
  const base = mkdtempSync(join(tmpdir(), "queue-health-"));
  roots.push(base);
  const bin = join(base, "bin");
  const fix = join(base, "fix");
  mkdirSync(bin);
  mkdirSync(fix);
  writeFileSync(join(bin, "gh"), GH_STUB);
  chmodSync(join(bin, "gh"), 0o755);
  const entries = f.entries ?? [];
  writeFileSync(join(fix, "queue.json"), JSON.stringify({ data: { repository: {
    mergeQueue: { all: { totalCount: entries.length, nodes: entries.map((e) => ({ state: e.state, enqueuedAt: e.enqueuedAt })) }, head: { nodes: entries.slice(0, 5) } },
    merged: { nodes: f.merged ?? [] },
  } } }));
  const page = (nodes: unknown[], next: boolean) => JSON.stringify({ data: { repository: { pullRequests: { pageInfo: { hasNextPage: next, endCursor: next ? "CUR" : null }, nodes } } } });
  writeFileSync(join(fix, "open-1.json"), page(f.open ?? [], !!f.open2));
  writeFileSync(join(fix, "open-2.json"), page(f.open2 ?? [], false));
  writeFileSync(join(fix, "waiting.json"), JSON.stringify({ workflow_runs: f.waiting ?? [] }));
  if (f.queueFail) writeFileSync(join(fix, "queue-fail"), "");
  if (f.waitingFail) writeFileSync(join(fix, "waiting-fail"), "");
  const run = (args: string[] = [], env: Record<string, string> = {}) => {
    const r = spawnSync("bash", [SCRIPT, ...args], { encoding: "utf8", env: { ...process.env, PATH: `${bin}:${process.env.PATH}`, FIX: fix, QUEUE_HEALTH_NOW: String(NOW), GH_REPO: "", ...env } });
    return { code: r.status, out: r.stdout, err: r.stderr };
  };
  // One record per call: arguments end with \x1f, the record with a newline (a query holds newlines itself).
  const calls = () => readFileSync(join(fix, "calls.log"), "utf8").split("\x1f\n").filter(Boolean).map((l) => l.split("\x1f"));
  return { run, calls };
}
const noGate = (minutesAgo: number) => ({ commits: { nodes: [{ commit: { committedDate: at(minutesAgo), checkSuites: { nodes: [{ app: { slug: "github-actions" }, checkRuns: { nodes: [{ name: "shrincs-gate" }] } }, { app: { slug: "shrincs-review-bot" }, checkRuns: { nodes: [] } }] } } }] } });
const json = (out: string) => JSON.parse(out) as { head_groups_without_gate: number[]; queued: number; building: number; head: { pr: number; ci: Run | null; gate: Run | null }[]; minutes_since_last_merge: number | null; merged_in_window: number; direct_merges_in_window: { pr: number; by: string }[]; held: { pr: number; why: string }[]; stalled: string[] };

describe("queue-health.sh", () => {
  it("is valid bash", () => {
    expect(spawnSync("bash", ["-n", SCRIPT]).status).toBe(0);
  });

  it("an empty queue is fine, and every call is a read", () => {
    const s = sandbox({ merged: [merged(10, 90)] });
    const r = s.run();
    expect(r.code).toBe(0);
    expect(r.out).toContain("0 queued, 0 building");
    expect(r.out).toContain("OK: the queue is empty");
    for (const c of s.calls()) {
      expect(c.slice(0, 1)).toEqual(["api"]);
      expect(c.join(" ")).not.toMatch(/mutation|--method|-X |\bPOST\b|\bPATCH\b|\bDELETE\b/);
    }
  });

  it("a moving queue: exit 0, the head with its checks, and the last merge", () => {
    const s = sandbox({ entries: [entry(1, 50, 3, [ci(null)]), entry(2, 51, 2)], merged: [merged(49, 1), merged(48, 4)] });
    const r = s.run(["--branch", "main"]);
    expect(r.code).toBe(0);
    expect(r.out).toContain("2 queued, 1 building");
    expect(r.out).toContain("last merge: 1 min ago; 2 merged in the last 60 min");
    expect(r.out).toContain("#1 PR #50 awaiting_checks, queued 3 min, ci-merge-group in_progress, shrincs-gate none");
    expect(r.out).toContain("OK: the queue is moving");
    // --branch given: the default branch is not looked up.
    expect(s.calls().some((c) => c[1] === "repos/shrincsnet/shrincs.review")).toBe(false);
  });

  it("stalled: nothing merged for the threshold while the head has waited that long", () => {
    const s = sandbox({ entries: [entry(1, 50, 40, [ci(null)])], merged: [merged(49, 22)] });
    const r = s.run();
    expect(r.code).toBe(1);
    expect(r.out).toContain("STALLED: nothing merged for 22 minutes and PR #50 has been at the head for 40 minutes");
    // A head that only just arrived is not a stall, however old the last merge is.
    expect(sandbox({ entries: [entry(1, 50, 2, [ci(null)])], merged: [merged(49, 300)] }).run().code).toBe(0);
    // The threshold is configurable.
    expect(s.run([], { QUEUE_STALL_MINUTES: "45" }).code).toBe(0);
  });

  it("stalled: the head group passed CI and has no gate from the bot (2026-12-12, PR 1297)", () => {
    const s = sandbox({ entries: [entry(1, 1297, 12, [ci("SUCCESS", 12)])], merged: [merged(49, 13)] });
    const r = s.run();
    expect(r.code).toBe(1);
    expect(r.out).toContain("STALLED: the head group (PR #1297) passed ci-merge-group 720 seconds ago and has no shrincs-gate from shrincs-review-bot");
    // Inside the wait, or with the gate posted, it is not a stall.
    expect(sandbox({ entries: [entry(1, 1297, 3, [ci("SUCCESS", 1)])], merged: [merged(49, 2)] }).run().code).toBe(0);
    expect(sandbox({ entries: [entry(1, 1297, 12, [ci("SUCCESS", 12)], [gate("SUCCESS")])], merged: [merged(49, 2)] }).run().code).toBe(0);
    // Groups behind the head without a gate are reported, and are not a stall by themselves.
    const behind = sandbox({ entries: [entry(1, 60, 9, [ci("SUCCESS", 8)], [gate("SUCCESS")]), entry(2, 61, 9, [ci("SUCCESS", 8)]), entry(3, 62, 9, [ci("SUCCESS", 8)])], merged: [merged(49, 2)] });
    expect(behind.run().code).toBe(0);
    expect(behind.run().out).toContain("2 of the first 3 groups passed ci-merge-group and have no shrincs-gate: PR #61, #62");
    expect(json(behind.run(["--json"]).out).head_groups_without_gate).toEqual([61, 62]);
    // A gate with the right name from another App does not count.
    const forged = entry(1, 1297, 12, [ci("SUCCESS", 12), gate("SUCCESS")]);
    expect(sandbox({ entries: [forged], merged: [merged(49, 2)] }).run().code).toBe(1);
  });

  it("stalled: a failed gate that stays at the head", () => {
    const r = sandbox({ entries: [entry(1, 60, 9, [ci("SUCCESS", 8)], [gate("FAILURE", 7)])], merged: [merged(49, 2)] }).run();
    expect(r.code).toBe(1);
    expect(r.out).toContain("STALLED: the head group (PR #60) has shrincs-gate failure and is still at the head");
  });

  it("counts merges that skipped the queue, inside the window only", () => {
    const s = sandbox({ entries: [entry(1, 50, 1)], merged: [merged(49, 1), merged(1406, 3, "maint", false), merged(1446, 20, "maint", false), merged(900, 200, "maint", false)] });
    const r = s.run(["--json"]);
    expect(r.code).toBe(0);
    const j = json(r.out);
    expect(j.merged_in_window).toBe(3);
    expect(j.direct_merges_in_window.map((d) => d.pr)).toEqual([1446, 1406]);
    expect(s.run().out).toContain("merged without the queue in the last 60 min: 2 (every one restarts all running merge groups)");
    expect(json(s.run(["--json"], { QUEUE_WINDOW_MINUTES: "10" }).out).direct_merges_in_window.map((d) => d.pr)).toEqual([1406]);
  });

  it("lists the open PRs held outside the queue, with the reason, across pages", () => {
    const s = sandbox({
      entries: [entry(1, 50, 1)], merged: [merged(49, 1)],
      open: [
        openPr(1232, {}, { reason: "FAILED_CHECKS", minutesAgo: 30 }),
        openPr(1297, {}, { reason: "manual", minutesAgo: 5 }),
        openPr(1300, { isInMergeQueue: true }, { reason: "failed_checks", minutesAgo: 50 }),
        openPr(1301, { isDraft: true, mergeable: "CONFLICTING" }),
        openPr(1302),
        // No gate from the bot (a run of that name from another App does not count): held once the head is 10 minutes old.
        openPr(1409, noGate(30)),
        openPr(1410, noGate(4)),
      ],
      open2: [openPr(1173, { mergeable: "CONFLICTING" }, { reason: "merge_conflict", minutesAgo: 80 }), openPr(1397, { headRefName: "r/REV-000527", author: { login: "newcomer" } }), openPr(1398, { headRefName: "r/REV-000527" })],
      waiting: [{ head_branch: "r/REV-000527", actor: { login: "newcomer" } }],
    });
    const r = s.run(["--json"]);
    expect(r.code).toBe(0);
    const held = Object.fromEntries(json(r.out).held.map((h) => [h.pr, h.why]));
    expect(Object.keys(held).map(Number)).toEqual([1173, 1232, 1297, 1397, 1409]);
    expect(held[1409]).toBe("no shrincs-gate on its head, committed 30 minutes ago");
    // The gate name goes into the query, so GitHub returns only those runs.
    expect(s.calls().some((c) => c.includes("g=shrincs-gate"))).toBe(true);
    expect(held[1232]).toContain("removed from the queue (failed_checks)");
    expect(held[1297]).toContain("removed from the queue (manual)");
    expect(held[1173]).toContain("merge conflict");
    expect(held[1397]).toContain("waits for a maintainer to approve");
    expect(s.calls().filter((c) => c[1] === "graphql").length).toBe(3);
    expect(s.run().out).toContain("held outside the queue: 5");
  });

  it("a failed read of the queue is exit 2; a failed read of waiting runs is not fatal", () => {
    const r = sandbox({ queueFail: true }).run();
    expect(r.code).toBe(2);
    expect(r.err).toContain("cannot read the merge queue");
    expect(sandbox({ waitingFail: true, entries: [entry(1, 50, 1)], merged: [merged(49, 1)] }).run().code).toBe(0);
  });

  it("rejects bad arguments", () => {
    const s = sandbox();
    expect(s.run(["--repo", "not a repo"]).code).toBe(2);
    expect(s.run(["--bogus"]).code).toBe(2);
    expect(s.run([], { QUEUE_STALL_MINUTES: "soon" }).code).toBe(2);
  });
});
