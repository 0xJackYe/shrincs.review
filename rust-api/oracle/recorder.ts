// Records what the TypeScript API does while its own tests run, for the Rust port to replay. Loaded by vitest.config.ts in
// this directory, which routes `createApp` through `record` below. The API's source is not changed.
//
// One trace per app: a JSON line per HTTP request, with everything a replay needs. Random bytes are replaced by a stream
// derived from the trace and step, so a correct replay gives the same bytes: the same tokens, IDs and audit hashes.
import crypto, { createHash } from "node:crypto";
import { mkdirSync, writeFileSync } from "node:fs";
import { syncBuiltinESMExports } from "node:module";
import { join } from "node:path";
import { gzipSync } from "node:zlib";
import { expect } from "vitest";

const OUT = process.env.ORACLE_OUT!;
mkdirSync(OUT, { recursive: true });

// ---- deterministic randomness: draw i of a step is SHA-256("<seed>:<i>:<block>") ----
// Outside a request (the tests' own keys and tokens) one stream runs on, so that nothing repeats.
let seed = "outside";
let draws = 0;
let outside = 0;
function bytes(n: number): Buffer {
  const i = draws++;
  const blocks = Array.from({ length: Math.ceil(n / 32) || 1 }, (_, b) => createHash("sha256").update(`${seed}:${i}:${b}`).digest());
  return Buffer.concat(blocks).subarray(0, n);
}
function enter(step: string): void {
  outside = draws;
  seed = step;
  draws = 0;
}
/** Number of draws the step made. */
function leave(): number {
  const n = draws;
  seed = "outside";
  draws = outside;
  return n;
}
const mutable = crypto as unknown as Record<string, unknown>;
mutable.randomBytes = (n: number) => bytes(n);
mutable.randomUUID = () => {
  const b = bytes(16);
  b[6] = (b[6]! & 0x0f) | 0x40;
  b[8] = (b[8]! & 0x3f) | 0x80;
  const h = b.toString("hex");
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
};
syncBuiltinESMExports();

// ---- state ----
type Row = Record<string, unknown>;
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Any = any;

const plain = (v: unknown) => JSON.stringify(v, (_k, x) => (x instanceof Uint8Array ? { base64: Buffer.from(x).toString("base64") } : typeof x === "bigint" ? Number(x) : x));
const digest = (s: string) => createHash("sha256").update(s).digest("base64url").slice(0, 16);

function tables(db: Any): Record<string, string> {
  const out: Record<string, string> = {};
  for (const { name } of db.prepare("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name").all() as Row[]) {
    out[name as string] = plain((db.prepare(`SELECT * FROM "${name}"`).all() as Row[]).map((r) => Object.values(r)));
  }
  return out;
}

const counters = new Map<string, number>();

/** Above this, `repo` is the real checkout: the trace names it instead of holding it. */
const BIG_REPO = 2_000;

export function record(deps: Any, create: (deps: Any) => Any): Any {
  const test = `${expect.getState().testPath?.split("/").pop()?.replace(".test.ts", "")} > ${expect.getState().currentTestName ?? "setup"}`;
  const n = (counters.get(test) ?? 0) + 1;
  counters.set(test, n);
  const id = digest(`${test}#${n}`);
  const lines: string[] = [];
  let calls: unknown[] = [];
  let randoms: number[] = [];
  let active = 0;
  let broken: string | null = null;

  const spy = (dep: string, target: Any): Any => target && new Proxy(target, {
    get(t, k) {
      const v = t[k];
      if (typeof v !== "function") return v;
      return (...args: unknown[]) => {
        const entry: Row = { dep, fn: String(k), args: args.filter((a) => !(a instanceof AbortSignal)) };
        calls.push(entry);
        const ok = (value: unknown) => ((entry.ok = value ?? null), value);
        const bad = (e: unknown) => { entry.err = { name: (e as Error)?.name, message: (e as Error)?.message, ...(e as object) }; throw e; };
        try {
          const r = v.apply(t, args);
          return r instanceof Promise ? r.then(ok, bad) : ok(r);
        } catch (e) {
          return bad(e);
        }
      };
    },
  });

  const random = deps.random ?? Math.random;
  const app = create({
    ...deps,
    github: spy("github", deps.github),
    random: () => { const r = random(); randoms.push(r); return r; },
    ...(deps.issueFiler ? { issueFiler: spy("issueFiler", deps.issueFiler) } : {}),
    ...(deps.pullReader ? { pullReader: spy("pullReader", deps.pullReader) } : {}),
    ...(deps.autoReview ? { autoReview: spy("autoReview", deps.autoReview) } : {}),
    ...(deps.contentSync ? { contentSync: spy("contentSync", deps.contentSync) } : {}),
  });
  const { ctx } = app;
  const seen: Record<string, string> = {};
  let before: Record<string, string> = {};
  const save = () => writeFileSync(join(OUT, `${id}.jsonl.gz`), gzipSync(lines.join("\n")));

  /** Parts of the state that changed since the last step without a request (the test did it). */
  const changes = (): Row => {
    const out: Row = {};
    const state: Row = {
      config: ctx.config, secrets: ctx.secrets, policy: ctx.policy, governance: ctx.governance,
      repo: ctx.repo && (ctx.repo.tasks.length > BIG_REPO ? { real: true } : ctx.repo), repoRoot: ctx.repoRoot,
      flags: {
        autoReview: ctx.autoReview && { functionName: ctx.autoReview.functionName, model: ctx.autoReview.model, limits: ctx.autoReview.limits, maxInFlight: ctx.autoReview.maxInFlight },
        autoReviewGate: ctx.autoReviewGate, issueFilerAbsence: ctx.issueFilerAbsence, contentSync: Boolean(ctx.contentSync), pullReader: Boolean(ctx.pullReader),
        issueFiler: Boolean(ctx.issueFiler), startedAt: ctx.startedAt,
      },
    };
    for (const [k, v] of Object.entries(state)) {
      const json = plain(v) ?? "null";
      if (seen[k] !== json) {
        seen[k] = json;
        out[k] = JSON.parse(json);
      }
    }
    const now = tables(ctx.db);
    const db: Row = {};
    for (const [t, rows] of Object.entries(now)) if (before[t] !== rows) db[t] = JSON.parse(rows);
    if (Object.keys(db).length) out.db = db;
    before = now;
    return out;
  };

  const request = app.app.request.bind(app.app);
  const wrapped = async (input: Any, init?: RequestInit): Promise<Response> => {
    if (broken) return request(input, init);
    const req = input instanceof Request ? (init ? new Request(input, init) : input) : new Request(typeof input === "string" && input.startsWith("/") ? `http://localhost${input}` : input, { ...init, ...(init?.body instanceof ReadableStream ? { duplex: "half" } : {}) } as RequestInit);
    // Streams, aborts and overlapping requests are about the transport, which a replay one request at a time cannot show.
    if (active > 0 || init?.body instanceof ReadableStream || input instanceof Request && input.body && !init || (init?.signal ?? null)) {
      broken = active > 0 ? "overlapping requests" : "stream or signal";
      return request(input, init);
    }
    active++;
    try {
      const body = req.method === "GET" || req.method === "HEAD" ? null : Buffer.from(await req.clone().arrayBuffer());
      const step = `${id}/${lines.length}`;
      const pre = changes();
      calls = [];
      randoms = [];
      const at = deps.clock.now().getTime();
      enter(step);
      let res: Response, out: Buffer, drawn: number;
      try {
        res = await request(req);
        out = Buffer.from(await res.clone().arrayBuffer());
      } finally {
        drawn = leave();
      }
      const after = tables(ctx.db);
      const changed: Row = {};
      for (const [t, rows] of Object.entries(after)) if (before[t] !== rows) changed[t] = JSON.parse(rows);
      before = after;
      const text = (b: Buffer) => { const s = b.toString("utf8"); return Buffer.from(s, "utf8").equals(b) ? { text: s } : { base64: b.toString("base64") }; };
      lines.push(plain({
        test, step, at, pre, calls, randoms, drawn,
        req: { method: req.method, path: req.url.replace("http://localhost", ""), headers: [...req.headers], body: body && text(body) },
        res: { status: res.status, headers: [...res.headers], body: text(out) }, post: changed,
      }));
      save();
      return res;
    } finally {
      active--;
    }
  };
  app.app.request = wrapped;
  return app;
}
(globalThis as Any).__oracleRecord = record;
