// The merge-train cycle end to end against a local bare repository standing in for GitHub (ADR 5098).
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterAll, beforeEach, describe, expect, it } from "vitest";
import type { GqlPull } from "../src/candidates.ts";
import type { GitHub } from "../src/github.ts";
import { Train, type CheckRunner, type CycleReport, type StateSink, type VerdictFn } from "../src/train.ts";

const root = mkdtempSync(join(tmpdir(), "train-cycle-"));
afterAll(() => rmSync(root, { recursive: true, force: true }));
const ENV = { ...process.env, GIT_AUTHOR_NAME: "t", GIT_AUTHOR_EMAIL: "t@e", GIT_COMMITTER_NAME: "t", GIT_COMMITTER_EMAIL: "t@e", GIT_CONFIG_NOSYSTEM: "1", HOME: root };
const g = (dir: string, ...args: string[]) => execFileSync("git", ["-C", dir, ...args], { encoding: "utf8", env: ENV }).trim();

let n = 0;
let remote: string;
let work: string;
let heads: Map<number, string>;

/** A fresh "GitHub": a bare repo with main and refs/pull/<n>/head for each PR (each adds one review record). */
function setup(prs: number[], extra: Record<number, Record<string, string>> = {}) {
  n++;
  remote = join(root, `remote-${n}.git`);
  work = join(root, `work-${n}`);
  const src = join(root, `src-${n}`);
  g(root, "init", "-q", "--bare", "-b", "main", remote);
  g(root, "init", "-q", "-b", "main", src);
  writeFileSync(join(src, "README.md"), "x\n");
  g(src, "add", "-A");
  g(src, "commit", "-qm", "init");
  const base = g(src, "rev-parse", "HEAD");
  heads = new Map();
  for (const p of prs) {
    g(src, "checkout", "-q", "--detach", base);
    const files = extra[p] ?? { [`reviews/REV-${String(p).padStart(6, "0")}.md`]: `review ${p}\n` };
    for (const [path, text] of Object.entries(files)) {
      mkdirSync(join(src, path, ".."), { recursive: true });
      writeFileSync(join(src, path), text);
    }
    g(src, "add", "-A");
    g(src, "commit", "-qm", `PR ${p}\n\nAgent: t/none\nTask: none\nSigned-off-by: t <t@e>`);
    heads.set(p, g(src, "rev-parse", "HEAD"));
    g(src, "push", "-q", remote, `HEAD:refs/pull/${p}/head`);
  }
  g(src, "push", "-q", remote, `${base}:refs/heads/main`);
  return base;
}

function pull(p: number, over: Partial<GqlPull> = {}): GqlPull {
  const head = heads.get(p)!;
  return {
    number: p, id: `PR_${p}`, isDraft: false, headRefName: `t/TASK-${p}/1`, headRefOid: head, baseRefName: "main", isCrossRepository: true, mergeable: "MERGEABLE",
    changedFiles: 1, isInMergeQueue: false, title: `PR ${p}`, updatedAt: "2026-12-14T10:00:00Z", labels: { nodes: [] }, files: null,
    commits: { nodes: [{ commit: { oid: head, checkSuites: { nodes: [
      { app: { slug: "shrincs-review-bot" }, checkRuns: { nodes: [{ databaseId: p * 10, name: "shrincs-gate", status: "COMPLETED", conclusion: "SUCCESS", externalId: `pr:${p}`, completedAt: `2026-12-14T10:00:${String(p).padStart(2, "0")}Z` }] } },
      { app: { slug: "github-actions" }, checkRuns: { nodes: [{ databaseId: p * 10 + 1, name: "record-pr", status: "COMPLETED", conclusion: "SUCCESS", externalId: null, completedAt: null }] } },
    ] } } }] },
    ...over,
  };
}

/** GraphQL by query shape: the open-PR scan, the per-number refresh and the hold query. */
function fakeGitHub(pulls: () => GqlPull[], queueEntries = () => 0, enqueuedAt = () => new Date().toISOString()): GitHub {
  return {
    spent: 0,
    lastRate: undefined,
    async graphql(query: string) {
      if (query.includes("mergeQueue")) return { repository: { mergeQueue: { entries: { totalCount: queueEntries(), nodes: queueEntries() ? [{ enqueuedAt: enqueuedAt() }] : [] } } } };
      if (query.includes("pullRequests(states: OPEN")) return { repository: { pullRequests: { pageInfo: { hasNextPage: false, endCursor: "" }, nodes: pulls() } } };
      const repo: Record<string, GqlPull> = {};
      for (const p of pulls()) if (query.includes(`p${p.number}: pullRequest`)) repo[`p${p.number}`] = { ...p, state: "OPEN" };
      return { repository: repo };
    },
    async gitEnv() {
      return {};
    },
  } as unknown as GitHub;
}

const states: [number, string][] = [];
const sink: StateSink = { report: async (_r: CycleReport) => {}, prState: async (pr, st) => void states.push([pr, st]) };
const pass: CheckRunner = async () => ({ ok: true, steps: [{ name: "validate", ok: true, code: 0, ms: 1, tail: "" }] });
const allGreen: VerdictFn = async (prs) => new Map(prs.map((p) => [p.number, { conclusion: "success" as const, reasons: ["ok"] }]));
const cfg = (mode: "dry-run" | "live") => ({
  mode, owner: "o", name: "r", base: "main", mirrorDir: join(work, "mirror.git"), workDir: work, maxBatch: 100, remoteUrl: remote,
  identity: { name: "train[bot]", email: "train@e" },
});

beforeEach(() => void (states.length = 0));

describe("Train.cycle (ADR 5098)", () => {
  it("with holdForQueue it holds while GitHub's queue has entries", async () => {
    const base = setup([1, 2]);
    const t = new Train({ ...cfg("live"), holdForQueue: true }, fakeGitHub(() => [pull(1), pull(2)], () => 3), pass, sink, allGreen);
    await t.ensureMirror();
    const r = await t.cycle();
    expect(r.held).toBe("github-queue-has-3-entries");
    expect(r.batch).toBeUndefined();
    expect(g(remote, "rev-parse", "main")).toBe(base);
  });

  it("by default it pushes while GitHub's queue has entries, and yields once the head of that queue has waited too long", async () => {
    const base = setup([1, 2]);
    let enqueued = new Date(Date.now() - 5 * 60_000).toISOString();
    let open = [pull(1)];
    const t = new Train({ ...cfg("live"), queueStarveMs: 20 * 60_000 }, fakeGitHub(() => open, () => 1, () => enqueued), pass, sink, allGreen);
    await t.ensureMirror();
    const r = await t.cycle();
    expect(r.held).toBeUndefined();
    expect(r.pushed).toMatchObject({ prs: [1], dryRun: false });
    const after = g(remote, "rev-parse", "main");
    expect(after).not.toBe(base);
    // The same entry has now waited 25 minutes: the train yields to it.
    enqueued = new Date(Date.now() - 25 * 60_000).toISOString();
    open = [pull(2)];
    const held = await t.cycle();
    expect(held.held).toBe("github-queue-entry-waiting-25-min");
    expect(g(remote, "rev-parse", "main")).toBe(after);
  });

  it("dry-run builds and checks a batch but never pushes", async () => {
    const base = setup([1, 2]);
    const t = new Train(cfg("dry-run"), fakeGitHub(() => [pull(1), pull(2)]), pass, sink, allGreen);
    await t.ensureMirror();
    const r = await t.cycle();
    expect(r.pushed).toMatchObject({ prs: [1, 2], dryRun: true });
    expect(g(remote, "rev-parse", "main")).toBe(base);
    expect(states).toEqual([[1, "would-merge"], [2, "would-merge"]]);
    // Already reported: not batched again while it stays open.
    expect((await t.cycle()).candidates).toBe(0);
  });

  it("live pushes one merge commit per PR, a fast-forward of main, with each PR head as a parent", async () => {
    const base = setup([1, 2, 3]);
    const t = new Train(cfg("live"), fakeGitHub(() => [pull(1), pull(2), pull(3)]), pass, sink, allGreen);
    await t.ensureMirror();
    const r = await t.cycle();
    expect(r.pushed).toMatchObject({ prs: [1, 2, 3], dryRun: false });
    const tip = g(remote, "rev-parse", "main");
    expect(tip).toBe(r.pushed!.tip);
    expect(g(remote, "rev-list", "--first-parent", "--count", `${base}..main`)).toBe("3");
    for (const p of [1, 2, 3]) expect(g(remote, "merge-base", "--is-ancestor", heads.get(p)!, "main")).toBe("");
    expect(g(remote, "log", "--first-parent", "--format=%s", `${base}..main`).split("\n")).toEqual(["PR 3 (#3)", "PR 2 (#2)", "PR 1 (#1)"]);
  });

  it("a PR the merge-group gate refuses is left out and the rest is rebuilt, re-checked and pushed in the same cycle", async () => {
    const base = setup([1, 2, 3]);
    const asked: number[][] = [];
    const verdict: VerdictFn = async (prs) => {
      asked.push(prs.map((p) => p.number));
      return new Map(prs.map((p) => [p.number, p.number === 2 ? { conclusion: "failure" as const, reasons: ["lease-invalid"] } : { conclusion: "success" as const, reasons: ["ok"] }]));
    };
    let checked = 0;
    const checks: CheckRunner = async (b) => { checked++; return pass(b); };
    const parkFile = join(work, "parked.json");
    const t = new Train({ ...cfg("live"), parkFile }, fakeGitHub(() => [pull(1), pull(2), pull(3)]), checks, sink, verdict);
    await t.ensureMirror();
    const first = await t.cycle();
    expect(first.pushed).toMatchObject({ prs: [1, 3], dryRun: false });
    expect(first.batch?.verdict).toEqual({ failed: [2], unavailable: [] });
    expect(first.batch?.dropped).toContainEqual({ number: 2, reason: "gate-failed", detail: "merge-group gate: lease-invalid" });
    expect(checked).toBe(2); // the first tree, then the rebuilt one
    expect(asked).toEqual([[1, 2, 3]]); // the verdict is not asked again for the PRs that passed
    // What reached main is the rebuilt tree: PR 2's head is not in it.
    expect(g(remote, "rev-list", "--first-parent", "--count", `${base}..main`)).toBe("2");
    expect(() => g(remote, "merge-base", "--is-ancestor", heads.get(2)!, "main")).toThrow();
    // A restart keeps PR 2 parked (same head and gate): it is not offered again.
    const again = new Train({ ...cfg("live"), parkFile }, fakeGitHub(() => [pull(2)]), checks, sink, verdict);
    expect((await again.cycle()).candidates).toBe(0);
    expect(asked).toHaveLength(1);
  });

  it("when the gate refuses every PR nothing is pushed", async () => {
    const base = setup([1]);
    const verdict: VerdictFn = async (prs) => new Map(prs.map((p) => [p.number, { conclusion: "failure" as const, reasons: ["no-lease"] }]));
    const t = new Train(cfg("live"), fakeGitHub(() => [pull(1)]), pass, sink, verdict);
    await t.ensureMirror();
    expect((await t.cycle()).pushed).toBeUndefined();
    expect(g(remote, "rev-parse", "main")).toBe(base);
  });

  it("a check failure that names a record drops that PR only, and the rest is checked again and pushed", async () => {
    setup([1, 2, 3]);
    let calls = 0;
    const checks: CheckRunner = async () => {
      calls++;
      return calls === 1 ? { ok: false, steps: [{ name: "validate", ok: false, code: 1, ms: 1, tail: "error reviews/REV-000002.md: bad front matter" }] } : await pass({} as never);
    };
    const t = new Train(cfg("live"), fakeGitHub(() => [pull(1), pull(2), pull(3)]), checks, sink, allGreen);
    await t.ensureMirror();
    const r = await t.cycle();
    expect(calls).toBe(2);
    expect(r.batch?.dropped).toEqual([{ number: 2, reason: "checks-failed", detail: "failed the record-group checks" }]);
    expect(r.pushed).toMatchObject({ prs: [1, 3] });
  });

  it("never pushes a head that moved after the batch was built", async () => {
    const base = setup([1]);
    let moved = false;
    const gh = fakeGitHub(() => [moved ? pull(1, { headRefOid: "f".repeat(40) }) : pull(1)]);
    const checks: CheckRunner = async () => {
      moved = true;
      return pass({} as never);
    };
    const t = new Train(cfg("live"), gh, checks, sink, allGreen);
    await t.ensureMirror();
    const r = await t.cycle();
    expect(r.pushed).toBeUndefined();
    expect(r.batch?.dropped).toContainEqual({ number: 1, reason: "head-moved", detail: "changed before the push" });
    expect(g(remote, "rev-parse", "main")).toBe(base);
  });

  it("a head that moves after the build is left out and the rest is rebuilt, checked again and pushed in the same cycle", async () => {
    const base = setup([1, 2, 3]);
    let moved = false;
    let checked = 0;
    const gh = fakeGitHub(() => [pull(1), moved ? pull(2, { headRefOid: "f".repeat(40) }) : pull(2), pull(3)]);
    const checks: CheckRunner = async () => {
      checked++;
      moved = true;
      return pass({} as never);
    };
    const t = new Train(cfg("live"), gh, checks, sink, allGreen);
    await t.ensureMirror();
    const r = await t.cycle();
    expect(r.pushed).toMatchObject({ prs: [1, 3], dryRun: false });
    expect(r.batch?.dropped).toContainEqual({ number: 2, reason: "head-moved", detail: "changed before the push" });
    expect(r.batch?.rebuilds).toBe(1);
    expect(checked).toBe(2); // the pushed tree is one the checks passed
    expect(g(remote, "rev-list", "--first-parent", "--count", `${base}..main`)).toBe("2");
    expect(() => g(remote, "merge-base", "--is-ancestor", heads.get(2)!, "main")).toThrow();
  });

  it("two live cycles in a row: pushed PRs are not rebuilt while GitHub still shows them open, new ones are", async () => {
    setup([1, 2, 3]);
    let open = [1, 2];
    let clock = Date.parse("2026-12-14T12:00:00Z");
    const gh = fakeGitHub(() => open.map((p) => pull(p)));
    const t = new Train(cfg("live"), gh, pass, sink, allGreen, () => new Date(clock));
    await t.ensureMirror();
    expect((await t.cycle()).pushed?.prs).toEqual([1, 2]);
    clock += 30_000;
    open = [1, 2, 3]; // 1 and 2 not yet closed by GitHub's push processing; 3 is new
    const second = await t.cycle();
    expect(second.pushed?.prs).toEqual([3]);
    expect(second.batch?.dropped ?? []).toEqual([]);
    clock += 11 * 60_000;
    open = [1, 2, 3]; // still open ten minutes later: reported
    const third = await t.cycle();
    expect(third.unconfirmed?.sort()).toEqual([1, 2, 3]);
    expect(third.candidates).toBe(0);
  });

  it("a poison PR the checks fail without naming it is bisected down and parked; the others still merge", async () => {
    setup([1, 2, 3, 4]);
    const checks: CheckRunner = async (batch) => {
      const bad = batch.entries.some((e) => e.number === 3);
      return { ok: !bad, steps: [{ name: "validate", ok: !bad, code: bad ? 1 : 0, ms: 1, tail: bad ? "TypeError: something broke" : "" }] };
    };
    const t = new Train(cfg("live"), fakeGitHub(() => [pull(1), pull(2), pull(3), pull(4)]), checks, sink, allGreen);
    await t.ensureMirror();
    const merged: number[] = [];
    for (let i = 0; i < 4; i++) merged.push(...((await t.cycle()).pushed?.prs ?? []));
    expect(merged.sort()).toEqual([1, 2, 4]);
    expect((await t.cycle()).candidates).toBe(0); // 3 stays parked until its head or gate changes
  });

  it("re-reads PRs that wait on a check: a PR that turns green without a new updatedAt is picked up", async () => {
    setup([1]);
    let green = false;
    let clock = Date.parse("2026-12-14T12:00:00Z");
    const withoutRecordPr = (): GqlPull => {
      const p = pull(1);
      p.commits.nodes[0]!.commit.checkSuites.nodes = p.commits.nodes[0]!.commit.checkSuites.nodes.filter((s) => s.app?.slug !== "github-actions");
      return p;
    };
    // The scan sees the PR once (same updatedAt every time); only a re-read by number sees the finished check.
    let scans = 0;
    const gh = {
      spent: 0, lastRate: undefined, async gitEnv() { return {}; },
      async graphql(query: string) {
        if (query.includes("mergeQueue")) return { repository: { mergeQueue: { entries: { totalCount: 0 } } } };
        if (query.includes("pullRequests(states: OPEN")) {
          scans++;
          return { repository: { pullRequests: { pageInfo: { hasNextPage: false, endCursor: "" }, nodes: scans === 1 ? [withoutRecordPr()] : [] } } };
        }
        return { repository: { p1: { ...(green ? pull(1) : withoutRecordPr()), state: "OPEN" } } };
      },
    } as unknown as GitHub;
    const t = new Train(cfg("live"), gh, pass, sink, allGreen, () => new Date(clock));
    await t.ensureMirror();
    expect((await t.cycle()).candidates).toBe(0);
    green = true;
    clock += 60_000;
    expect((await t.cycle()).candidates).toBe(0); // within 5 minutes: not re-read yet
    clock += 5 * 60_000;
    expect((await t.cycle()).pushed?.prs).toEqual([1]);
  });

  it("caps PRs per hour", async () => {
    setup([1, 2, 3]);
    let clock = Date.parse("2026-12-14T12:00:00Z");
    const t = new Train({ ...cfg("dry-run"), maxPerHour: 2 }, fakeGitHub(() => [pull(1), pull(2), pull(3)]), pass, sink, allGreen, () => new Date(clock));
    await t.ensureMirror();
    expect((await t.cycle()).pushed?.prs).toEqual([1, 2]);
    clock += 10 * 60_000;
    expect((await t.cycle()).candidates).toBe(0);
    clock += 51 * 60_000;
    expect((await t.cycle()).pushed?.prs).toEqual([3]);
  });

  it("with a token that cannot see the gate's App (the queue App), confirms the gate over REST before batching", async () => {
    setup([1, 2]);
    const hidden = (p: number): GqlPull => {
      const x = pull(p);
      x.commits.nodes[0]!.commit.checkSuites.nodes[0]!.app = null;
      return x;
    };
    const gh = fakeGitHub(() => [hidden(1), hidden(2)]);
    const asked: string[] = [];
    (gh as unknown as { rest: unknown }).rest = async (path: string) => {
      asked.push(path);
      const sha = /commits\/([0-9a-f]{40})\//.exec(path)![1]!;
      const n = sha === heads.get(1) ? 1 : 2;
      // PR 2's newest gate run is someone else's.
      return { check_runs: n === 1
        ? [{ id: 10, status: "completed", conclusion: "success", external_id: "pr:1", app: { slug: "shrincs-review-bot" } }]
        : [{ id: 20, status: "completed", conclusion: "success", external_id: "pr:2", app: { slug: "shrincs-review-bot" } }, { id: 21, status: "completed", conclusion: "success", external_id: "pr:2", app: { slug: "impostor" } }] };
    };
    const t = new Train(cfg("live"), gh, pass, sink, allGreen);
    await t.ensureMirror();
    const r = await t.cycle();
    expect(r.pushed?.prs).toEqual([1]);
    expect(r.gateRejected).toEqual([2]);
    expect(asked.every((p) => p.includes("check_name=shrincs-gate"))).toBe(true);
    // Confirmed once per head and gate; PR 2 stays parked.
    asked.length = 0;
    expect((await t.cycle()).candidates).toBe(0);
    expect(asked).toEqual([]);
  });

  it("holds without scanning while the GraphQL budget is below the floor", async () => {
    setup([1]);
    const gh = fakeGitHub(() => [pull(1)]);
    gh.lastRate = { cost: 1, remaining: 2000, resetAt: "2999-01-01T00:00:00Z" };
    const t = new Train({ ...cfg("live"), minGraphqlRemaining: 3000 }, gh, pass, sink, allGreen);
    await t.ensureMirror();
    const r = await t.cycle();
    expect(r.held).toBe("graphql-budget-low-2000");
    expect(r.candidates).toBe(0);
  });

  it("refuses live mode without the hygiene verdict", () => {
    setup([]);
    expect(() => new Train(cfg("live"), fakeGitHub(() => []), pass, sink)).toThrow(/verdict/);
  });
});
