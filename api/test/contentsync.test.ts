// Content sync from main (ADR 0031): fetch, verify, import, swap; keep the last good content on any failure.
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readlinkSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { bootContentRoot, ContentSync, GitHubContentFetcher, type CommitInfo, type ContentFetcher } from "../src/contentsync.ts";
import { taskRow } from "../src/tasks.ts";
import { FIXTURE, REAL_ROOT, makeEnv } from "./helpers.ts";

const SHA_A = "a".repeat(40);
const SHA_B = "b".repeat(40);
const SHA_C = "c".repeat(40);
const tmps: string[] = [];
const tmp = (): string => {
  const d = mkdtempSync(join(tmpdir(), "csync-"));
  tmps.push(d);
  return d;
};
afterEach(() => {
  vi.unstubAllGlobals();
  for (const d of tmps.splice(0)) rmSync(d, { recursive: true, force: true });
});

/** The fixture repo plus policy/ and config/ from the real repo, i.e. a loadable content root. */
function contentTree(extraTask?: string): string {
  const d = tmp();
  cpSync(FIXTURE, d, { recursive: true });
  cpSync(join(REAL_ROOT, "policy"), join(d, "policy"), { recursive: true });
  cpSync(join(REAL_ROOT, "config"), join(d, "config"), { recursive: true });
  if (extraTask) {
    const src = readFileSync(join(FIXTURE, "tasks", "TASK-000001.md"), "utf8").replace("TASK-000001", extraTask).replace("Area review of the signing state machine", "Synced task");
    writeFileSync(join(d, "tasks", `${extraTask}.md`), src);
  }
  return d;
}

function tarOf(tree: string, top: string): Uint8Array {
  const stage = tmp();
  cpSync(tree, join(stage, top), { recursive: true });
  const out = join(tmp(), "c.tar.gz");
  const r = spawnSync("tar", ["-czf", out, "-C", stage, top]);
  expect(r.status).toBe(0);
  return readFileSync(out);
}

class StubFetcher implements ContentFetcher {
  head: CommitInfo | null = null;
  tars = new Map<string, Uint8Array>();
  dates = new Map<string, string>();
  calls = 0;
  async latest(): Promise<CommitInfo | null> {
    this.calls++;
    return this.head;
  }
  async commit(sha: string): Promise<CommitInfo> {
    this.calls++;
    return { sha, date: this.dates.get(sha) ?? "2026-12-11T03:00:00Z" };
  }
  async tarball(sha: string): Promise<Uint8Array> {
    const t = this.tars.get(sha);
    if (!t) throw new Error("HTTP 404");
    return t;
  }
}

function setup() {
  const env = makeEnv();
  const stateDir = join(tmp(), "content");
  const f = new StubFetcher();
  const lines: string[] = [];
  const sync = new ContentSync(env.ctx, { stateDir, fetcher: f, log: (l) => lines.push(l) }, { sha: SHA_A, date: "2026-12-10T16:00:00Z" });
  env.ctx.contentSync = sync;
  return { env, stateDir, f, sync, lines };
}

describe("content sync (ADR 0031)", () => {
  it("imports the latest main into a versioned dir, then swaps current", async () => {
    const { env, stateDir, f, sync } = setup();
    expect(taskRow(env.ctx, "TASK-000900")).toBeFalsy();
    f.head = { sha: SHA_B, date: "2026-12-11T03:00:00Z" };
    f.tars.set(SHA_B, tarOf(contentTree("TASK-000900"), `shrincsnet-shrincs.review-${SHA_B.slice(0, 7)}`));
    const out = await sync.sync();
    expect(out.status).toBe("imported");
    expect(taskRow(env.ctx, "TASK-000900")?.title).toBe("Synced task");
    expect(readlinkSync(join(stateDir, "current"))).toBe(SHA_B);
    expect(env.ctx.repoRoot).toBe(join(stateDir, SHA_B));
    expect(JSON.parse(readFileSync(join(stateDir, "state.json"), "utf8")).sha).toBe(SHA_B);
    expect((await sync.sync()).status).toBe("unchanged");
  });

  it("rejects a tarball whose top directory names another commit, and keeps the last good content", async () => {
    const { env, stateDir, f, sync, lines } = setup();
    const before = env.ctx.repoRoot;
    f.head = { sha: SHA_B, date: "2026-12-11T03:00:00Z" };
    f.tars.set(SHA_B, tarOf(contentTree("TASK-000901"), `shrincsnet-shrincs.review-${SHA_C.slice(0, 7)}`));
    const out = await sync.sync();
    expect(out.status).toBe("failed");
    expect(env.ctx.repoRoot).toBe(before);
    expect(taskRow(env.ctx, "TASK-000901")).toBeFalsy();
    expect(existsSync(join(stateDir, "current"))).toBe(false);
    expect(lines.some((l) => l.startsWith("ALERT content-sync-failed"))).toBe(true);
  });

  it("rejects content the repo's own loader refuses (malformed front matter)", async () => {
    const { env, f, sync } = setup();
    const tree = contentTree();
    writeFileSync(join(tree, "tasks", "TASK-000902.md"), "---\nid: [unclosed\n---\n");
    f.head = { sha: SHA_B, date: "2026-12-11T03:00:00Z" };
    f.tars.set(SHA_B, tarOf(tree, `shrincsnet-shrincs.review-${SHA_B.slice(0, 7)}`));
    expect((await sync.sync()).status).toBe("failed");
    expect(env.ctx.repoRoot).toBe(FIXTURE);
  });

  it("keeps the last good content when the fetch fails, and never goes back to an older commit", async () => {
    const { env, f, sync } = setup();
    f.head = { sha: SHA_B, date: "2026-12-11T03:00:00Z" };
    expect((await sync.sync()).status).toBe("failed"); // no tarball: HTTP 404
    f.head = { sha: SHA_C, date: "2026-12-01T00:00:00Z" };
    expect((await sync.sync()).status).toBe("older");
    expect(env.ctx.repoRoot).toBe(FIXTURE);
  });

  it("an earlier commit date does not block main when the content in use does not contain it", async () => {
    // Merge-queue commits carry the date their group was built, and a release can be cut from a later-dated commit.
    const { env, f, sync } = setup();
    f.tars.set(SHA_C, tarOf(contentTree("TASK-000904"), `shrincsnet-shrincs.review-${SHA_C.slice(0, 7)}`));
    f.head = { sha: SHA_C, date: "2026-12-01T00:00:00Z" };
    const asked: string[] = [];
    (f as ContentFetcher).contains = async (head, sha) => { asked.push(`${head}>${sha}`); return false; };
    expect((await sync.sync()).status).toBe("imported");
    expect(asked).toHaveLength(1);
    expect(taskRow(env.ctx, "TASK-000904")).toBeTruthy();
    // Contained in what is in use: still skipped.
    f.head = { sha: SHA_B, date: "2026-11-30T00:00:00Z" };
    (f as ContentFetcher).contains = async () => true;
    expect((await sync.sync()).status).toBe("older");
  });

  it("a delayed push for a parent dated after its child does not roll the child back", async () => {
    // Merge queue: the child C was built in a group dated before its parent P was committed, so dates run backwards.
    const { env, stateDir, f, sync } = setup();
    const [P, C] = [SHA_B, SHA_C];
    f.dates.set(P, "2026-12-11T05:00:00Z");
    f.dates.set(C, "2026-12-11T04:00:00Z");
    f.tars.set(P, tarOf(contentTree("TASK-000905"), `shrincsnet-shrincs.review-${P.slice(0, 7)}`));
    f.tars.set(C, tarOf(contentTree("TASK-000906"), `shrincsnet-shrincs.review-${C.slice(0, 7)}`));
    const parent = new Map([[P, SHA_A], [C, P]]);
    (f as ContentFetcher).contains = async (head, sha) => {
      for (let h: string | undefined = head; h; h = parent.get(h)) if (h === sha) return true;
      return false;
    };
    expect((await sync.sync(C)).status).toBe("imported"); // C's push arrives first
    expect((await sync.sync(P)).status).toBe("older"); // P's delayed push: C already contains it
    expect(sync.currentSha).toBe(C);
    expect(readlinkSync(join(stateDir, "current"))).toBe(C);
    expect(env.ctx.repoRoot).toBe(join(stateDir, C));
    expect(taskRow(env.ctx, "TASK-000906")).toBeTruthy();
  });

  it("a failed sync is retried by the next poll of an unchanged main, without another push", async () => {
    // GitHubContentFetcher against a fake GitHub: main stays at B with one ETag throughout.
    const env = makeEnv();
    const stateDir = join(tmp(), "content");
    const tgz = tarOf(contentTree("TASK-000907"), `shrincsnet-shrincs.review-${SHA_B.slice(0, 7)}`);
    let compareFails = 1;
    let tarballFails = 1;
    const calls: string[] = [];
    vi.stubGlobal("fetch", async (url: string | URL, init?: RequestInit): Promise<Response> => {
      const path = new URL(String(url)).pathname.replace("/repos/shrincsnet/shrincs.review/", "");
      const auth = new Headers(init?.headers).get("Authorization");
      if (auth !== "Bearer t") return new Response("", { status: 401 });
      if (path === "commits/main") {
        const hit = new Headers(init?.headers).get("If-None-Match") === '"e-b"';
        calls.push(`${path} ${hit ? 304 : 200}`);
        if (hit) return new Response(null, { status: 304 });
        return Response.json({ sha: SHA_B, commit: { committer: { date: "2026-12-11T03:00:00Z" } } }, { headers: { etag: '"e-b"' } });
      }
      calls.push(path.split("/")[0] as string);
      if (path === `compare/${SHA_B}...${SHA_A}`) return compareFails-- > 0 ? new Response("", { status: 502 }) : Response.json({ status: "diverged" });
      if (path === `tarball/${SHA_B}`) return tarballFails-- > 0 ? new Response("", { status: 502 }) : new Response(tgz);
      return new Response("", { status: 404 });
    });
    const sync = new ContentSync(env.ctx, { stateDir, fetcher: new GitHubContentFetcher("shrincsnet/shrincs.review", async () => "t"), log: () => {} }, { sha: SHA_A, date: "2026-12-10T16:00:00Z" });
    expect((await sync.sync()).status).toBe("failed"); // the compare fails
    expect((await sync.sync()).status).toBe("failed"); // main again (no 304), then the tarball fails
    expect(taskRow(env.ctx, "TASK-000907")).toBeFalsy();
    expect((await sync.sync()).status).toBe("imported"); // main again, same head, no push in between
    expect(taskRow(env.ctx, "TASK-000907")).toBeTruthy();
    expect(calls).toEqual(["commits/main 200", "compare", "commits/main 200", "compare", "tarball", "commits/main 200", "compare", "tarball"]);
    // Dealt with: now the ETag holds, and an unchanged main costs one conditional request and no compare.
    calls.length = 0;
    expect((await sync.sync()).status).toBe("unchanged");
    expect(calls).toEqual(["commits/main 304"]);
  });

  it("a push event to main triggers a sync of the pushed commit", async () => {
    const { env, f, sync } = setup();
    f.tars.set(SHA_B, tarOf(contentTree("TASK-000903"), `shrincsnet-shrincs.review-${SHA_B.slice(0, 7)}`));
    const res = await env.internal("/internal/events", { type: "push", ref: "refs/heads/main", after: SHA_B });
    expect(res.status).toBe(200);
    expect(JSON.stringify(await res.json())).toContain(SHA_B);
    await sync.sync(SHA_B); // joins the run the push started
    expect(taskRow(env.ctx, "TASK-000903")).toBeTruthy();
  });

  it("boot uses synced content only when it is newer than the release", () => {
    const rel = tmp();
    mkdirSync(join(rel, "content"));
    writeFileSync(join(rel, "release.json"), JSON.stringify({ git_commit: SHA_A, git_commit_date: "2026-12-11T02:50:00Z" }));
    const state = tmp();
    mkdirSync(join(state, SHA_B));
    writeFileSync(join(state, "state.json"), JSON.stringify({ sha: SHA_B, date: "2026-12-11T03:10:00Z", at: "x" }));
    expect(bootContentRoot(join(rel, "content"), state).source).toBe("synced");
    writeFileSync(join(state, "state.json"), JSON.stringify({ sha: SHA_B, date: "2026-12-11T01:00:00Z", at: "x" }));
    expect(bootContentRoot(join(rel, "content"), state).source).toBe("release");
    writeFileSync(join(rel, "release.json"), JSON.stringify({ git_commit: SHA_A })); // no date: the release wins
    expect(bootContentRoot(join(rel, "content"), state).source).toBe("release");
  });

  it("minGapMs: triggers inside the gap collapse into one later run of the latest main", async () => {
    const env = makeEnv();
    const stateDir = mkdtempSync(join(tmpdir(), "cs-gap-"));
    let latestCalls = 0;
    const f: ContentFetcher = { latest: async () => { latestCalls++; return null; }, commit: async () => { throw new Error("unused"); }, tarball: async () => { throw new Error("unused"); } };
    const sync = new ContentSync(env.ctx, { stateDir, fetcher: f, log: () => {}, minGapMs: 300 });
    await sync.sync();
    expect(latestCalls).toBe(1);
    for (let i = 0; i < 20; i++) sync.trigger();
    await new Promise((r) => setTimeout(r, 100));
    expect(latestCalls).toBe(1); // held back
    await new Promise((r) => setTimeout(r, 400));
    expect(latestCalls).toBe(2); // one run for all twenty
    sync.stop();
    const free = new ContentSync(env.ctx, { stateDir, fetcher: f, log: () => {} });
    await free.sync();
    free.trigger();
    await new Promise((r) => setTimeout(r, 50));
    expect(latestCalls).toBe(4); // no gap configured: runs at once, as before
  });

  it("re-import skips no-op task UPDATE writes when task definitions are unchanged", async () => {
    const { env, f, sync } = setup();
    const before = taskRow(env.ctx, "TASK-000001")?.imported_at;
    expect(before).toBeTruthy();
    env.clock.advance(60_000);
    f.head = { sha: SHA_B, date: "2026-12-11T03:00:00Z" };
    f.tars.set(SHA_B, tarOf(contentTree("TASK-000912"), `shrincsnet-shrincs.review-${SHA_B.slice(0, 7)}`));
    const out = await sync.sync();
    expect(out.status).toBe("imported");
    expect(taskRow(env.ctx, "TASK-000912")).toBeTruthy();
    expect(taskRow(env.ctx, "TASK-000001")?.imported_at).toBe(before);
  });
});
