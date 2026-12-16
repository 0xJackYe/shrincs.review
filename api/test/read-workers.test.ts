import { mkdtempSync, readdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { gunzipSync } from "node:zlib";
import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";
import { bunBuild } from "../../scripts/package/util.ts";
import { createApp } from "../src/app.ts";
import { allAudit } from "../src/audit.ts";
import { defaultConfig } from "../src/context.ts";
import { openDb } from "../src/db.ts";
import { corpus, scorer, score } from "../src/mcp/corpus.ts";
import { SearchIndex } from "../src/mcp/search-index.ts";
import { InvalidParams, callTool, runTool } from "../src/mcp/tools.ts";
import type { SnapshotBody } from "../src/read-worker-protocol.ts";
import { ReadWorker, ReadWorkerUnavailable } from "../src/read-workers.ts";
import { SnapshotService, acceptsGzip } from "../src/snapshot-service.ts";
import { buildSnapshot } from "../src/snapshot.ts";
import { FIXTURE, FakeGitHub, POLICY, REAL_ROOT, makeEnv } from "./helpers.ts";

const dir = mkdtempSync(join(tmpdir(), "read-workers-"));
const url = pathToFileURL(join(dir, "read-worker.js"));
const now = new Date("2026-12-11T12:00:00Z");
const open: { app: { dispose(): Promise<void> } }[] = [];

// Node cannot load the TypeScript entry: bundle it as the release does.
beforeAll(() => bunBuild("api/src/read-worker.ts", join(dir, "read-worker.js"), REAL_ROOT, { target: "node" }), 60_000);
afterAll(async () => {
  await Promise.all(open.map((e) => e.app.dispose()));
  rmSync(dir, { recursive: true, force: true });
});

let files = 0;
function start(opts: { url?: URL; log?: (line: string) => void } = {}) {
  const spoolDir = mkdtempSync(join(dir, "spool-"));
  const env = createApp({
    db: openDb(join(dir, `db-${files++}.sqlite`)), clock: { now: () => now }, github: new FakeGitHub(), repoRoot: FIXTURE, config: defaultConfig(), policy: structuredClone(POLICY),
    secrets: { internalHmacKey: "0".repeat(64), addressHashKey: "0".repeat(32), botRequestKey: "0".repeat(32) },
    autoReviewGate: true, readWorkers: { spoolDir, url: opts.url ?? url },
    console: { ...console, log: opts.log ?? (() => undefined) } as never,
  });
  open.push(env);
  return { ...env, spoolDir };
}
/** Each call wraps untrusted text in a fresh random boundary. */
const unbound = (text: string) => text.replace(/[0-9a-f]{32}/g, "BOUNDARY");

describe("read workers", () => {
  it("serves the snapshot the main thread would build, plain and gzipped", async () => {
    const { app, ctx, spoolDir } = start();
    const plain = await app.request("/api/v1/snapshot");
    const body = await plain.text();
    expect(plain.status).toBe(200);
    expect(plain.headers.get("cache-control")).toBe("public, max-age=15");
    expect(plain.headers.get("vary")).toBe("Accept-Encoding");
    expect(unbound(body)).toBe(unbound(JSON.stringify(buildSnapshot(ctx))));
    expect(JSON.parse(body)).toMatchObject({ require_final_auto_review: buildSnapshot(ctx).require_final_auto_review });
    const zipped = await app.request("/api/v1/snapshot", { headers: { "accept-encoding": "br, gzip" } });
    expect(zipped.headers.get("content-encoding")).toBe("gzip");
    expect(gunzipSync(new Uint8Array(await zipped.arrayBuffer())).toString()).toBe(body);
    expect(readdirSync(spoolDir)).toEqual([]);
  });

  it("answers MCP tools as the main thread does, errors included", async () => {
    const { ctx } = start();
    const tool = vi.spyOn(ctx.toolWorker!, "tool");
    const finding = ctx.repo!.findings[0]!.finding.data;
    const calls: [string, unknown][] = [
      ["search", { query: finding.title }], ["search", { query: finding.id }], ["get", { id: finding.id }], ["graph_neighbors", { id: finding.id }],
      ["context_pack", { target: finding.id }], ["context_pack", { question: finding.title }], ["list_findings", {}], ["baseline", {}], ["atlas_map", {}],
    ];
    for (const [name, args] of calls) expect(unbound(await runTool(ctx, name, args)), name).toBe(unbound(callTool(ctx, name, args)));
    expect(tool).toHaveBeenCalledTimes(calls.length);
    await expect(Promise.all(tool.mock.results.map((r) => r.value as Promise<string>))).resolves.toHaveLength(calls.length);
    await expect(runTool(ctx, "search", {})).rejects.toBeInstanceOf(InvalidParams);
    await expect(runTool(ctx, "get", { id: "FND-999999" })).rejects.toThrow("no record FND-999999");
  });

  it("charges anonymous MCP calls for the worker's time, not for waiting on it", async () => {
    const { app, ctx } = start();
    Object.assign(ctx.policy.rates, { mcp_anonymous_work_burst_ms: 1_000, mcp_anonymous_work_share: 0.001 });
    const call = async () => (await app.request("/api/v1/mcp", {
      method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream" },
      body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "baseline", arguments: {} } }),
    })).status;
    const real = ctx.toolWorker!;
    const answerAfter = (waitMs: number, workedMs: number): typeof real => ({
      tool: async (_name, _args, _auth, onWorked) => {
        await new Promise((r) => setTimeout(r, waitMs));
        onWorked?.(workedMs);
        return "{}";
      },
    });
    ctx.toolWorker = answerAfter(1_200, 5);
    expect([await call(), await call()]).toEqual([200, 200]);
    ctx.toolWorker = answerAfter(1_200, 1_200);
    expect([await call(), await call()]).toEqual([200, 429]);
    const worked: number[][] = [];
    await runTool({ ...ctx, toolWorker: real }, "baseline", {}, { person: null, onWorker: (...ms) => worked.push(ms) });
    expect(worked).toHaveLength(1);
    expect(worked[0]![1]).toBeGreaterThan(0);
    expect(worked[0]![0]).toBeGreaterThanOrEqual(worked[0]![1]!);
  });

  it("runs reads on the main thread, and says so, when the worker cannot start", async () => {
    const lines: string[] = [];
    const { app, ctx } = start({ url: pathToFileURL(join(dir, "missing.js")), log: (l) => lines.push(l) });
    const res = await app.request("/api/v1/snapshot");
    expect(res.status).toBe(200);
    expect(unbound(await res.text())).toBe(unbound(JSON.stringify(buildSnapshot(ctx))));
    expect(unbound(await runTool(ctx, "baseline", {}))).toBe(unbound(callTool(ctx, "baseline", {})));
    expect(lines.some((l) => l.startsWith("ALERT api-worker-failed"))).toBe(true);
  });

  it("has the main thread write the throughput audit entry a worker finds missing", async () => {
    const { app, ctx } = start();
    const expires = "2026-12-12T00:00:00.000Z";
    const profile = Object.keys(ctx.policy.throughput!.profiles)[0]!;
    ctx.db.prepare("INSERT INTO people (id, login, created_at, tier, updated_at) VALUES (77, 'x', ?, 'T1', ?)").run(now.toISOString(), now.toISOString());
    ctx.governance.throughput = [{ id: 77, login: "x", profile, granted_by: "m", granted_at: "2026-12-10T00:00:00.000Z", expires, reason: "test" }] as never;
    const written = () => allAudit(ctx.db).filter((a) => a.op === "throughput.apply" && a.object === "u77").length;
    expect(written()).toBe(0);
    expect((await app.request("/api/v1/snapshot")).status).toBe(200);
    expect(written()).toBe(1);
  });

  it("rejects waiting reads when the worker is disposed", async () => {
    const { ctx } = start();
    const worker = new ReadWorker(ctx, { dbPath: ":memory:", spoolDir: dir, url }, () => undefined);
    const read = worker.snapshot(now.getTime());
    await Promise.all([expect(read).rejects.toBeInstanceOf(ReadWorkerUnavailable), worker.dispose()]);
  });
});

describe("SearchIndex", () => {
  it("scores every entry as score() does, and follows changes", () => {
    const { ctx } = makeEnv();
    const c = corpus(ctx);
    const index = new SearchIndex(dir);
    const entries = new Map(c.entries);
    const words = [...new Set([...entries.values()].flatMap((e) => Object.values(e.text).join(" ").toLowerCase().split(/[^a-z0-9]+/)))].filter((w) => w.length > 2);
    const check = () => {
      for (let i = 0; i < words.length; i += 7) {
        const q = new Set([words[i]!, words[(i * 31) % words.length]!]);
        const got = index.scores(entries, q, "")!;
        for (const e of entries.values()) expect(got.get(e.id) ?? 0).toBe(score(e, q, ""));
      }
    };
    check();
    expect(index.sync(new Map(entries))).toBe(0);
    const [a, b] = [...entries.values()];
    entries.delete(a!.id);
    entries.set(b!.id, { ...b!, text: { title: "zebra crossing", summary: words[0]! } });
    const changed = new Map(entries);
    expect(index.sync(changed)).toBe(1);
    expect(index.scores(changed, new Set(["zebra"]), "")).toEqual(new Map([[b!.id, 3]]));
    check();
    expect(index.scores(changed, new Set(["naïve"]), "")).toBeNull();
    expect(index.scores(changed, new Set(), b!.id.toLowerCase())).toEqual(new Map([[b!.id, 1000]]));
    expect(scorer(ctx, c, new Set(["naïve"]), "")(b!)).toBe(0);
    index.close();
  });
});

describe("SnapshotService", () => {
  const body = (n: number): SnapshotBody => ({ raw: new Uint8Array([n]), gzip: new Uint8Array([n]), generatedAt: String(n) });

  it("builds once for concurrent requests, refreshes in the background, and waits when the body is too old", async () => {
    let t = 0;
    const builds: { resolve: (b: SnapshotBody) => void; reject: (e: Error) => void }[] = [];
    const s = new SnapshotService(() => new Promise((resolve, reject) => builds.push({ resolve, reject })), () => t);
    const first = Promise.all([s.get(), s.get()]);
    expect(builds).toHaveLength(1);
    builds[0]!.resolve(body(1));
    expect((await first).map((b) => b.generatedAt)).toEqual(["1", "1"]);
    t = 16_000;
    expect((await s.get()).generatedAt).toBe("1");
    expect(builds).toHaveLength(2);
    builds[1]!.reject(new Error("x"));
    await new Promise((r) => setImmediate(r));
    expect((await s.get()).generatedAt).toBe("1");
    expect(builds).toHaveLength(2);
    t = 90_000;
    const waiting = s.get();
    builds[2]!.resolve(body(3));
    expect((await waiting).generatedAt).toBe("3");
  });

  it("rejects when there is nothing to serve", async () => {
    await expect(new SnapshotService(() => Promise.reject(new Error("down")), () => 0).get()).rejects.toThrow("down");
  });

  it("reads Accept-Encoding", () => {
    expect(["gzip", "br, gzip;q=0.5", "*"].every(acceptsGzip)).toBe(true);
    expect([undefined, "", "br", "gzip;q=0", "*, gzip;q=0", "identity"].some(acceptsGzip)).toBe(false);
  });
});
