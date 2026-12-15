import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { gunzipSync } from "node:zlib";
import { afterAll, describe, expect, it } from "vitest";
import { acceptsGzip, buildSnapshotInProcess, createWorkerBuilder, encodeSnapshot, SnapshotService, type SnapshotBuilder } from "../src/snapshot-offload.ts";
import { buildSnapshot } from "../src/snapshot.ts";
import { bunBuild } from "../../scripts/package/util.ts";
import { REAL_ROOT, makeEnv } from "./helpers.ts";


const dir = mkdtempSync(join(tmpdir(), "snapshot-offload-"));
// The worker entry is TypeScript. Node (vitest) cannot load it directly, so bundle it the way the release does (Bun runs it as is).
const WORKER_JS = join(dir, "snapshot-worker.js");
bunBuild("api/src/snapshot-worker.ts", WORKER_JS, REAL_ROOT, { target: "node" });
const worker = (ctx: Parameters<typeof createWorkerBuilder>[0], path: string, opts: { timeoutMs?: number } = {}) => createWorkerBuilder(ctx, path, { ...opts, url: pathToFileURL(WORKER_JS) });
afterAll(() => rmSync(dir, { recursive: true, force: true }));

/** A builder whose result is controlled by the test. */
function manual() {
  const calls: { nowMs: number; resolve: (generatedAt?: string) => void; reject: (e: Error) => void }[] = [];
  const build: SnapshotBuilder = (nowMs) => new Promise((resolve, reject) => {
    calls.push({
      nowMs, reject,
      resolve: (generatedAt = new Date(nowMs).toISOString()) => resolve({ gzip: new Uint8Array([1, 2, 3]), rawBytes: 10, generatedAt }),
    });
  });
  return { build, calls };
}

describe("SnapshotService", () => {
  it("shares one build between concurrent callers", async () => {
    const m = manual();
    const svc = new SnapshotService({ build: m.build, nowMs: () => 1_000 });
    const all = Promise.all([svc.get(), svc.get(), svc.get(), svc.refresh()]);
    expect(m.calls).toHaveLength(1);
    m.calls[0]!.resolve();
    const blobs = await all;
    expect(new Set(blobs).size).toBe(1);
    expect(svc.stats.builds).toBe(1);
  });

  it("serves the last good blob immediately while a stale one refreshes in the background", async () => {
    let now = 0;
    const m = manual();
    const svc = new SnapshotService({ build: m.build, nowMs: () => now, ttlMs: 15_000 });
    const first = svc.get();
    m.calls[0]!.resolve();
    const blob = await first;
    now = 14_000;
    expect(await svc.get()).toBe(blob);
    expect(m.calls).toHaveLength(1);
    now = 16_000;
    expect(await svc.get()).toBe(blob); // not awaited on the rebuild
    expect(await svc.get()).toBe(blob);
    expect(m.calls).toHaveLength(2); // one refresh, shared
    m.calls[1]!.resolve();
    await svc.stats; // let the refresh settle
    await new Promise((r) => setTimeout(r, 0));
    const next = await svc.get();
    expect(next).not.toBe(blob);
    expect(next.generatedAt).toBe(new Date(16_000).toISOString());
    expect(svc.age()).toBe(0);
  });

  it("keeps the last good blob, with its own generated_at, when a build fails, and backs off before retrying", async () => {
    let now = 0;
    const errors: unknown[] = [];
    const m = manual();
    const svc = new SnapshotService({ build: m.build, nowMs: () => now, ttlMs: 15_000, retryMs: 5_000, onError: (e) => errors.push(e) });
    const first = svc.get();
    m.calls[0]!.resolve();
    const good = await first;
    now = 20_000;
    await svc.get();
    m.calls[1]!.reject(new Error("worker crashed"));
    await new Promise((r) => setTimeout(r, 0));
    expect(errors).toHaveLength(1);
    const served = await svc.get();
    expect(served).toBe(good);
    expect(served.generatedAt).toBe(new Date(0).toISOString());
    expect(svc.age()).toBe(20_000);
    expect(m.calls).toHaveLength(2); // retry gated
    now = 25_001;
    await svc.get();
    expect(m.calls).toHaveLength(3);
    m.calls[2]!.resolve();
    await new Promise((r) => setTimeout(r, 0));
    expect((await svc.get()).generatedAt).toBe(new Date(25_001).toISOString());
  });

  it("rejects when there is no good blob yet and recovers on the next call", async () => {
    const m = manual();
    const svc = new SnapshotService({ build: m.build, nowMs: () => 0 });
    const first = svc.get();
    m.calls[0]!.reject(new Error("boom"));
    await expect(first).rejects.toThrow("boom");
    const second = svc.get();
    m.calls[1]!.resolve();
    expect((await second).rawBytes).toBe(10);
  });
});

describe("acceptsGzip", () => {
  it("reads Accept-Encoding", () => {
    expect(acceptsGzip("gzip, deflate, br")).toBe(true);
    expect(acceptsGzip("br;q=1, gzip;q=0.5")).toBe(true);
    expect(acceptsGzip("*")).toBe(true);
    expect(acceptsGzip("gzip;q=0")).toBe(false);
    expect(acceptsGzip("identity")).toBe(false);
    expect(acceptsGzip(null)).toBe(false);
  });
});

/** Rows enough for a build that visibly costs the event loop, still small for the 512 MB test heap. */
function seed(env: ReturnType<typeof makeEnv>, scale: number): void {
  const db = env.ctx.db;
  const t = "2026-12-10T11:00:00.000Z";
  db.exec("BEGIN");
  const person = db.prepare("INSERT INTO people (id, login, created_at, tier, updated_at) VALUES (?,?,?,?,?)");
  for (let i = 100; i < 100 + 200 * scale; i++) person.run(i, `user${i}`, t, "T1", t);
  const lease = db.prepare(`INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, ended_at, last_checkpoint_at)
    VALUES (?,?,0,?,'lead-research','{"name":"x","model":"y"}',?,?,?,?,'released',?,?)`);
  const lid = db.prepare("INSERT INTO lease_ids (id, lease, prefix, person, at) VALUES (?,?,?,?,?)");
  const note = db.prepare("INSERT INTO notes (lease, task, author, type, content, at) VALUES (?,?,?,?,?,?)");
  for (let i = 1; i <= 2_000 * scale; i++) {
    lease.run(`LEASE-B${i}`, "TASK-000001", 100 + (i % 200), t, t, t, t, t, t);
    lid.run(`FINDB-${i}`, `LEASE-B${i}`, "FIND", 100 + (i % 200), t);
    note.run(`LEASE-B${i}`, "TASK-000001", 100, "progress", "note content ".repeat(8), t);
  }
  const ledger = db.prepare("INSERT INTO ledger (seq, person, centipoints, event, subject, policy_version, at, agent) VALUES (?,?,?,?,?,?,?,?)");
  for (let i = 1; i <= 10_000 * scale; i++) ledger.run(1_000_000 + i, 100 + (i % 200), 100, "accepted", `SUBJ-${i}`, "pv-1", t, '{"model":"x"}');
  db.exec("COMMIT");
}

describe("worker build", () => {
  it("produces the byte-identical body of the in-process path, with generated_at from the requested instant", async () => {
    const env = makeEnv({ dbPath: join(dir, "equiv.sqlite") });
    seed(env, 1);
    const builder = worker(env.ctx, join(dir, "equiv.sqlite"));
    try {
      const nowMs = env.ctx.now().getTime();
      const viaWorker = await builder.build(nowMs);
      const body = gunzipSync(viaWorker.gzip).toString("utf8");
      const old = JSON.stringify(buildSnapshot({ ...env.ctx, now: () => new Date(nowMs) }));
      expect(body.length).toBe(old.length);
      expect(body === old).toBe(true);
      expect(JSON.parse(body).schema).toBe("shrincs-api-snapshot/1");
      expect(viaWorker.rawBytes).toBe(Buffer.byteLength(old));
      expect(viaWorker.generatedAt).toBe(new Date(nowMs).toISOString());
      expect(JSON.parse(body).generated_at).toBe(viaWorker.generatedAt);
      const inProcess = await buildSnapshotInProcess(env.ctx)(nowMs);
      expect(gunzipSync(inProcess.gzip).equals(gunzipSync(viaWorker.gzip))).toBe(true);
      // A later write shows up in the next build: the worker reads current committed state.
      env.ctx.db.exec("INSERT INTO people (id, login, created_at, tier, updated_at) VALUES (9999, 'late', '2026-12-10T11:00:00.000Z', 'T1', '2026-12-10T11:00:00.000Z')");
      const later = gunzipSync((await builder.build(nowMs)).gzip).toString("utf8");
      expect(later).toBe(JSON.stringify(buildSnapshot({ ...env.ctx, now: () => new Date(nowMs) })));
      expect(later).not.toBe(old);
    } finally {
      await builder.dispose();
    }
  }, 60_000);

  it("does not block the main event loop while it builds and compresses", async () => {
    const env = makeEnv({ dbPath: join(dir, "lag.sqlite") });
    seed(env, 5);
    const nowMs = env.ctx.now().getTime();
    // What the old path cost this loop for the same data.
    const t0 = performance.now();
    const inline = JSON.stringify(buildSnapshot({ ...env.ctx, now: () => new Date(nowMs) }));
    const inlineMs = performance.now() - t0;
    expect(inline.length).toBeGreaterThan(5_000_000);
    const builder = worker(env.ctx, join(dir, "lag.sqlite"));
    try {
      await builder.build(nowMs); // spawn and load code first: this test is about build work, not worker startup
      let last = performance.now();
      let maxGap = 0;
      const probe = setInterval(() => { const n = performance.now(); maxGap = Math.max(maxGap, n - last); last = n; }, 5);
      const s = performance.now();
      const out = await builder.build(nowMs);
      const buildMs = performance.now() - s;
      clearInterval(probe);
      expect(out.rawBytes).toBe(Buffer.byteLength(inline));
      // The build takes real time, yet the loop is never held for more than a small slice of it.
      expect(buildMs).toBeGreaterThan(50);
      expect(maxGap).toBeLessThan(Math.max(60, inlineMs / 3));
    } finally {
      await builder.dispose();
    }
  }, 60_000);

  it("fails the build, not the process, when the worker dies, and starts a fresh worker next time", async () => {
    const env = makeEnv({ dbPath: join(dir, "die.sqlite") });
    const builder = worker(env.ctx, join(dir, "die.sqlite"), { timeoutMs: 20 });
    try {
      const nowMs = env.ctx.now().getTime();
      await expect(builder.build(nowMs)).rejects.toThrow(/timed out|exited/);
    } finally {
      await builder.dispose();
    }
    const again = worker(env.ctx, join(dir, "die.sqlite"));
    try {
      expect((await again.build(env.ctx.now().getTime())).rawBytes).toBeGreaterThan(100);
    } finally {
      await again.dispose();
    }
  }, 60_000);
});

describe("GET /api/v1/snapshot with the offload", () => {
  it("serves the same JSON as the old route, gzip or plain, with accurate freshness headers", async () => {
    const oldEnv = makeEnv();
    const oldBody = await (await oldEnv.req("GET", "/api/v1/snapshot")).text();
    const env = makeEnv({ snapshotOffload: { build: async (nowMs) => encodeSnapshot(buildSnapshot({ ...oldEnv.ctx, now: () => new Date(nowMs) })) } });
    const gz = await env.req("GET", "/api/v1/snapshot", { headers: { "accept-encoding": "gzip" } });
    expect(gz.status).toBe(200);
    expect(gz.headers.get("content-encoding")).toBe("gzip");
    expect(gz.headers.get("content-type")).toContain("application/json");
    expect(gz.headers.get("cache-control")).toBe("public, max-age=15");
    expect(gz.headers.get("vary")).toContain("Accept-Encoding");
    expect(gunzipSync(Buffer.from(await gz.arrayBuffer())).toString("utf8")).toBe(oldBody);
    env.clock.advance(4_000);
    const plain = await env.req("GET", "/api/v1/snapshot", { headers: { "accept-encoding": "identity" } });
    expect(plain.headers.get("content-encoding")).toBeNull();
    expect(plain.headers.get("cache-control")).toBe("public, max-age=11");
    expect(plain.headers.get("age")).toBe("4");
    expect(await plain.text()).toBe(oldBody);
    expect(JSON.parse(oldBody).schema).toBe("shrincs-api-snapshot/1");
  });

  it("answers 503 before any build succeeded, then serves last-good when a later build fails", async () => {
    let fail = true;
    let n = 0;
    const env = makeEnv({
      snapshotOffload: {
        build: async (nowMs) => {
          n++;
          if (fail) throw new Error("worker down");
          return encodeSnapshot({ generated_at: new Date(nowMs).toISOString(), schema: "shrincs-api-snapshot/1", n } as never);
        },
      },
      console: { ...console, error: () => undefined } as never,
    });
    const cold = await env.req("GET", "/api/v1/snapshot");
    expect(cold.status).toBe(503);
    fail = false;
    env.clock.advance(6_000);
    const ok = await env.req("GET", "/api/v1/snapshot");
    expect(ok.status).toBe(200);
    const first = await ok.json() as { generated_at: string };
    fail = true;
    env.clock.advance(60_000);
    await env.req("GET", "/api/v1/snapshot"); // stale: served, refresh fails in the background
    await new Promise((r) => setTimeout(r, 10));
    const later = await env.req("GET", "/api/v1/snapshot");
    expect(later.status).toBe(200);
    expect((await later.json() as { generated_at: string }).generated_at).toBe(first.generated_at);
    expect(later.headers.get("cache-control")).toBe("public, max-age=0");
    expect(Number(later.headers.get("age"))).toBeGreaterThanOrEqual(60);
  });
});
