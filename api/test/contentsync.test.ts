// Content sync from main (ADR 0031): fetch, verify, import, swap; keep the last good content on any failure.
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readlinkSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { bootContentRoot, ContentSync, type CommitInfo, type ContentFetcher } from "../src/contentsync.ts";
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
});
