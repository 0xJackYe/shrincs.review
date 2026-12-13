// Production entry point: `bun api/src/server.ts`. Configuration via environment (see api/README.md).
import { asyncLambdaInvoker, autoReviewEnabled, dispatch, resettleForTest } from "./autoreview.ts";
import { BrokerIssueFiler, brokerReadToken, issueFilerEnabled, lambdaInvoker } from "./issuefiler.ts";
import { existsSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { parseKeyring } from "@shrincs/checker";
import { createApp } from "./app.ts";
import { bootContentRoot, ContentSync, GitHubContentFetcher, releaseInfo } from "./contentsync.ts";
import { defaultConfig } from "./context.ts";
import { openDb } from "./db.ts";
import { HttpGitHubClient } from "./github.ts";
import { exportData } from "./snapshot.ts";
import { systemClock } from "./util.ts";

function need(name: string): string {
  const v = process.env[name];
  if (!v) throw new Error(`missing required environment variable ${name}`);
  return v;
}

const releaseRoot = resolve(process.env.CONTENT_ROOT ?? join(import.meta.dirname, "..", ".."));
// ADR 0031: content synced from main lives outside the release; boot from whichever of the two is newer.
const contentStateDir = process.env.CONTENT_STATE_DIR ?? "/var/lib/shrincs/content";
const contentSyncOn = process.env.CONTENT_SYNC !== "0";
const boot = contentSyncOn ? bootContentRoot(releaseRoot, contentStateDir) : { root: releaseRoot, source: "release" as const, sha: releaseInfo(releaseRoot).sha ?? null, date: null };
const repoRoot = boot.root;
console.log(JSON.stringify({ msg: "content.boot", source: boot.source, sha: boot.sha, root: repoRoot }));
const project = JSON.parse(readFileSync(join(repoRoot, "config", "project.json"), "utf8")) as { siteOrigin: string; apiBase: string; protocolVersion: string; contentRepo: string; minisignPubkey?: string | null; exceptionTemplate?: string };
const siteOrigin = process.env.SITE_ORIGIN ?? project.siteOrigin;
const config = defaultConfig({
  siteOrigin,
  apiBase: process.env.API_BASE ?? project.apiBase,
  protocolVersion: process.env.PROTOCOL_VERSION ?? project.protocolVersion,
  contentRepo: process.env.CONTENT_REPO ?? project.contentRepo,
  ...(project.exceptionTemplate ? { exceptionTemplate: project.exceptionTemplate } : {}),
  jobQuotaPerDay: Number(process.env.JOB_QUOTA_PER_DAY ?? 5),
  minisignPubkey: process.env.MINISIGN_PUBKEY ?? project.minisignPubkey ?? null,
  adminHttpControls: process.env.ADMIN_HTTP_CONTROLS === "1",
  minisignKeys: existsSync(join(repoRoot, "protocol", "signing-keys.json")) ? parseKeyring(readFileSync(join(repoRoot, "protocol", "signing-keys.json"), "utf8")) : [],
});

const db = openDb(process.env.DB_PATH ?? process.env.DATABASE_PATH ??join(repoRoot, "api", "data", "api.sqlite"));
// Recheck tier reads public data by login (ADR 4004 amendment): GITHUB_APP_READ_TOKEN when set (dev, emergency),
// else a short-lived installation token from broker-reporter. ISSUE_FILER=0 does not turn this off.
const brokerInvoker = process.env.BROKER_REPORTER_FUNCTION_NAME ? await lambdaInvoker(process.env) : null;
const readCredential = process.env.GITHUB_APP_READ_TOKEN || (brokerInvoker ? brokerReadToken(brokerInvoker, process.env.BROKER_REPORTER_FUNCTION_NAME!) : null);
const github = new HttpGitHubClient(need("GITHUB_CLIENT_ID"), need("GITHUB_CLIENT_SECRET"), `${siteOrigin}/auth/github/callback`, readCredential);
const { app, sweep, ctx } = createApp({
  db,
  clock: systemClock,
  github,
  repoRoot,
  config,
  secrets: { internalHmacKey: need("INTERNAL_HMAC_KEY"), addressHashKey: need("ADDRESS_HASH_KEY"), botRequestKey: need("BOT_REQUEST_KEY") },
});

// Bug reports file through broker-reporter ({issues: write}) unless ISSUE_FILER=0 (ADR 0029 amendment; ADR 0034: proxied invoke, 8 s deadline, disabled/unconfigured reasons).
const reporterBroker = issueFilerEnabled(process.env);
if (reporterBroker) ctx.issueFiler = new BrokerIssueFiler(brokerInvoker ?? (await lambdaInvoker(process.env)), reporterBroker, config.contentRepo);
else ctx.issueFilerAbsence = process.env.ISSUE_FILER === "0" ? "disabled" : "unconfigured";

// ADR 0035: automatic AI review. Off with AUTO_REVIEW=0 or without AUTO_REVIEW_FUNCTION_NAME.
const autoReviewCfg = autoReviewEnabled(process.env);
let dispatching = false;
let dispatchAgain = false;
const kickDispatch = () => {
  if (!ctx.autoReview) return;
  if (dispatching) {
    dispatchAgain = true;
    return;
  }
  dispatching = true;
  void dispatch(ctx)
    .catch((e) => console.log(`ALERT auto-review-failed ${JSON.stringify({ stage: "dispatch", error: String(e).slice(0, 300) })}`))
    .finally(() => {
      dispatching = false;
      if (dispatchAgain) {
        dispatchAgain = false;
        kickDispatch();
      }
    });
};
let resettleTimer: ReturnType<typeof setTimeout> | null = null;
let resettleReqId = "auto-review";
const scheduleResettle = (requestId: string) => {
  resettleReqId = requestId;
  if (resettleTimer) return;
  resettleTimer = setTimeout(() => {
    resettleTimer = null;
    try {
      resettleForTest(ctx, resettleReqId);
    } catch (e) {
      console.log(`ALERT auto-review-failed ${JSON.stringify({ stage: "resettle", error: String(e).slice(0, 300) })}`);
    }
  }, 2_000);
};
if (autoReviewCfg) {
  ctx.autoReview = {
    ...autoReviewCfg,
    invoke: await asyncLambdaInvoker(process.env),
    onResult: kickDispatch,
    scheduleResettle,
  };
}
const sweepTimer = setInterval(() => {
  sweep();
  kickDispatch();
}, 30_000);
let contentTimer: ReturnType<typeof setInterval> | null = null;
let contentSyncInst: ContentSync | null = null;
if (contentSyncOn) {
  const bootInfo = { ...(boot.sha ? { sha: boot.sha } : {}), ...(boot.date ? { date: boot.date } : {}) };
  const sync = new ContentSync(ctx, { stateDir: contentStateDir, fetcher: new GitHubContentFetcher(config.contentRepo, readCredential), minGapMs: Math.max(0, Number(process.env.CONTENT_SYNC_MIN_GAP_SECONDS ?? 300)) * 1000 }, bootInfo);
  contentSyncInst = sync;
  ctx.contentSync = sync;
  void sync.sync(); // first boot: move to the latest main now if it is newer than what we booted from
  const every = Math.max(30, Number(process.env.CONTENT_SYNC_INTERVAL_SECONDS ?? 150)) * 1000;
  contentTimer = setInterval(() => sync.trigger(), every);
}
const exportDir = process.env.EXPORT_DIR;
const exportTimer = exportDir ? setInterval(() => exportData(ctx, exportDir), 15 * 60_000) : null;

// The API host listens on 0.0.0.0:${API_PORT:-8080} in the private subnet; CloudFront reaches it through a VPC origin
// (infra/host/README.md). /healthz is answered here, outside the app's rate limits.
const port = Number(process.env.API_PORT ?? process.env.PORT ?? 8080);
const hostname = process.env.HOST ?? "0.0.0.0";
const healthz = (): Response => {
  let ok = true;
  try {
    db.prepare("SELECT 1").get();
  } catch {
    ok = false;
  }
  return new Response(`${JSON.stringify({ ok })}\n`, { status: ok ? 200 : 503, headers: { "Content-Type": "application/json", "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" } });
};
const fetchHandler = (r: Request): Response | Promise<Response> =>
  new URL(r.url).pathname === "/healthz" && (r.method === "GET" || r.method === "HEAD") ? healthz() : app.fetch(r);
// Keep idleTimeout above two sequential GitHub calls (2 × GITHUB_TIMEOUT_MS) so Bun doesn't drop sockets before 503.
const server = Bun.serve({ port, hostname, fetch: fetchHandler, maxRequestBodySize: 512 * 1024, idleTimeout: 30 });
console.log(`task api listening on ${hostname}:${port}`);

const SHUTDOWN_DRAIN_MS = 15_000;
let shuttingDown = false;
async function shutdown(signal: string): Promise<void> {
  if (shuttingDown) return;
  shuttingDown = true;
  console.log(`task api shutting down (${signal})`);
  clearInterval(sweepTimer);
  if (contentTimer) clearInterval(contentTimer);
  contentSyncInst?.stop();
  if (exportTimer) clearInterval(exportTimer);
  if (resettleTimer) {
    clearTimeout(resettleTimer);
    resettleTimer = null;
    try { resettleForTest(ctx, resettleReqId); } catch {}
  }
  let drainTimer: ReturnType<typeof setTimeout> | undefined;
  try {
    const drained = await Promise.race([
      Promise.resolve(server.stop()).then(() => true),
      new Promise<boolean>((r) => { drainTimer = setTimeout(() => r(false), SHUTDOWN_DRAIN_MS); }),
    ]);
    if (!drained) await server.stop(true);
  } catch {
    // ignore stop errors on already-closing server
  } finally {
    if (drainTimer) clearTimeout(drainTimer);
  }
  try {
    db.close();
  } catch {
    // ignore close errors on already-closed db
  }
  process.exit(0);
}
process.once("SIGTERM", () => { void shutdown("SIGTERM"); });
process.once("SIGINT", () => { void shutdown("SIGINT"); });

declare const Bun: { serve(o: { port: number; hostname: string; fetch: (r: Request) => Response | Promise<Response>; maxRequestBodySize: number; idleTimeout?: number }): { stop(closeActiveConnections?: boolean): void | Promise<void> } };
