// Task API client for the `/internal/*` routes (01 §6.1, ADR 0007/4002, ADR 5022).
// Every internal call is signed with `signInternalNow` from checker/src/internal-hmac.ts (the one implementation).
// The HMAC key comes from a secret getter (Secrets Manager `INTERNAL_HMAC_SECRET_ARN` in production).
// Retries: only for calls that are idempotent on the server. Mutating routes deduplicate on the delivery ID, so a
// retry re-sends the SAME signed request (same timestamp + delivery); a 409 `duplicate-delivery` on a retry means the
// earlier attempt was applied.
import { randomUUID } from "node:crypto";
import * as Effect from "effect/Effect";
import type {
  ApproverInvolvementRequest,
  ApproverInvolvementResult,
  LeaseVerifyResult,
  OrchestratorCredentialResponse,
  QuotaRequest,
  QuotaResult,
  ReassignableLeaseInfo,
  ReassignablePage,
} from "../../../checker/src/internal-dto.ts";
import { signInternalNow } from "../../../checker/src/internal-hmac.ts";
import { httpAttempt, HttpPortFailure, retryDelay, runHttpClient } from "./http-attempt.ts";
import type { FetchLike, Sleep } from "./ports.ts";

export class TaskApiError extends Error {
  readonly _tag = "Lambda.TaskApiError";
  constructor(
    readonly status: number,
    readonly path: string,
    readonly error: string,
    readonly reason: string,
  ) {
    super(`task-api ${path} -> ${status} ${error}${reason ? ` (${reason})` : ""}`);
    this.name = "TaskApiError";
  }
}

export interface TaskApiClientOptions {
  /** https origin of the Task API (through CloudFront). */
  base: string;
  /** HMAC key (cached by the SecretStore). */
  secret: () => Promise<string>;
  fetch?: FetchLike;
  sleep?: Sleep;
  timeoutMs?: number;
  retries?: number;
  now?: () => Date;
}

export class TaskApiClient {
  private readonly base: string;
  private readonly fetchFn: FetchLike;
  private readonly timeoutMs: number;
  private readonly retries: number;
  private readonly now: () => Date;

  constructor(private readonly o: TaskApiClientOptions) {
    this.base = o.base.replace(/\/+$/, "");
    this.fetchFn = o.fetch ?? ((u, i) => fetch(u, i));
    this.timeoutMs = o.timeoutMs ?? 8000;
    this.retries = o.retries ?? 2;
    this.now = o.now ?? (() => new Date());
  }

  /**
   * One signed call. `idempotent` enables retries on network errors, timeouts and 5xx/429.
   * `delivery` defaults to a fresh UUID and is reused across retries.
   */
  async call<T>(method: "GET" | "POST", path: string, o: { body?: unknown; query?: Record<string, string | number | undefined>; idempotent: boolean; delivery?: string; signed?: boolean }): Promise<{ status: number; data: T; duplicate: boolean }> {
    const url = new URL(`${this.base}${path}`);
    for (const [k, v] of Object.entries(o.query ?? {})) if (v !== undefined) url.searchParams.set(k, String(v));
    const body = method === "GET" ? "" : JSON.stringify(o.body ?? {});
    const headers: Record<string, string> = { accept: "application/json", "user-agent": "shrincs-review-lambda" };
    if (method !== "GET") headers["content-type"] = "application/json";
    if (o.signed !== false) {
      const secret = await this.o.secret();
      Object.assign(headers, signInternalNow(secret, body, { now: this.now(), delivery: o.delivery ?? randomUUID() }));
    }
    const replayable = method === "GET" || (o.signed !== false &&
      ["/internal/events", "/internal/quotas/consume", "/internal/approvals/involvement"].includes(path));
    const send = httpAttempt(this.fetchFn, url.toString(), {
      method, headers, body: method === "GET" ? undefined : body, redirect: "manual",
    }, this.timeoutMs);
    const sleep = this.o.sleep;
    let attempts = 0;
    const attempt = Effect.gen(function* () {
      const i = attempts++;
      if (i > 0) yield* retryDelay(250 * 2 ** (i - 1), sleep);
      const { res, text } = yield* send;
      let data: unknown = undefined;
      try {
        data = text ? JSON.parse(text) : undefined;
      } catch {
        data = undefined;
      }
      if (res.ok) return { status: res.status, data: data as T, duplicate: false };
      const err = (data ?? {}) as { error?: string; reason?: string };
      // A caller-supplied delivery ID makes the call idempotent: a 409 duplicate-delivery means it was already applied
      // (this attempt or an earlier invocation). With a random delivery only our own retry can explain it.
      if (res.status === 409 && err.reason === "duplicate-delivery" && (i > 0 || o.delivery !== undefined)) return { status: 409, data: undefined as T, duplicate: true };
      return yield* Effect.fail(new TaskApiError(res.status, path, String(err.error ?? "http"), String(err.reason ?? "")));
    });
    return runHttpClient(Effect.retry(attempt, {
      times: o.idempotent && replayable ? this.retries : 0,
      while: (e) => e instanceof HttpPortFailure ? e.phase === "fetch" || e.phase === "body" : e.status >= 500 || e.status === 429,
    }));
  }

  /** POST /internal/events. Pass the upstream delivery ID (e.g. X-GitHub-Delivery) to make re-sends no-ops. */
  async postEvent(ev: Record<string, unknown>, delivery?: string): Promise<{ duplicate: boolean; result?: unknown }> {
    const r = await this.call<{ result?: unknown }>("POST", "/internal/events", { body: ev, idempotent: true, delivery });
    return { duplicate: r.duplicate, result: r.data?.result };
  }

  /** POST /internal/quotas/consume (idempotent by job_id on the server). */
  async consumeQuota(q: QuotaRequest): Promise<QuotaResult> {
    const r = await this.call<QuotaResult>("POST", "/internal/quotas/consume", { body: q, idempotent: true, delivery: `quota-${q.job_id}`.replace(/[^A-Za-z0-9-]/g, "-").slice(0, 100) });
    if (r.duplicate) {
      // The earlier attempt was applied; ask again under a new delivery: the server replays the stored decision.
      return (await this.call<QuotaResult>("POST", "/internal/quotas/consume", { body: q, idempotent: false })).data;
    }
    return r.data;
  }

  /** GET /internal/leases/verify. */
  async verifyLease(q: { lease: string; holder: number; finding?: string }): Promise<LeaseVerifyResult> {
    return (await this.call<LeaseVerifyResult>("GET", "/internal/leases/verify", { query: { lease: q.lease, holder: q.holder, finding: q.finding }, idempotent: true })).data;
  }

  /** GET /api/v1/leases?include_grace=1 (HMAC-signed read: active leases plus those inside the grace period). */
  async leasesWithGrace(): Promise<{ leases: Record<string, unknown>[] }> {
    return (await this.call<{ leases: Record<string, unknown>[] }>("GET", "/api/v1/leases", { query: { include_grace: 1 }, idempotent: true })).data;
  }

  /**
   * POST /internal/approvals/involvement (ADR 5014): tier and REQ-813 involvement per approver. Read-only on the
   * server (no delivery dedupe), so it is retried.
   */
  async approverInvolvement(q: ApproverInvolvementRequest): Promise<ApproverInvolvementResult> {
    return (await this.call<ApproverInvolvementResult>("POST", "/internal/approvals/involvement", { body: q, idempotent: true })).data;
  }

  /** GET /internal/leases/reassignable (ADR 5014): one page of expired/released, not-yet-reassigned leases. */
  async reassignableLeases(q: { after?: string; limit?: number } = {}): Promise<ReassignablePage> {
    return (await this.call<ReassignablePage>("GET", "/internal/leases/reassignable", { query: { after: q.after, limit: q.limit }, idempotent: true })).data;
  }

  /** All pages of reassignable leases, bounded by `maxPages` (default 10 × 500). */
  async allReassignableLeases(o: { limit?: number; maxPages?: number } = {}): Promise<ReassignableLeaseInfo[]> {
    const out: ReassignableLeaseInfo[] = [];
    let after: string | undefined;
    for (let i = 0; i < (o.maxPages ?? 10); i++) {
      const page = await this.reassignableLeases({ after, limit: o.limit ?? 500 });
      out.push(...page.leases);
      if (!page.next_after) break;
      after = page.next_after;
    }
    return out;
  }

  /** POST /internal/orchestrator/credential. Not retried: a lost response cannot be recovered. */
  async orchestratorCredential(runId: string): Promise<OrchestratorCredentialResponse> {
    return (await this.call<OrchestratorCredentialResponse>("POST", "/internal/orchestrator/credential", { body: { run_id: runId }, idempotent: false })).data;
  }

  /** Public, unsigned read (e.g. `/api/v1/snapshot`). */
  async publicGet<T>(path: string): Promise<T> {
    if (!path.startsWith("/api/v1/")) throw new Error("task-api: publicGet is for /api/v1/* only");
    return (await this.call<T>("GET", path, { idempotent: true, signed: false })).data;
  }

  /** Unsigned liveness check (`GET /healthz`). Returns true only on HTTP 200 with `{ ok: true }`. */
  async healthz(): Promise<boolean> {
    try {
      const r = await this.call<{ ok?: unknown }>("GET", "/healthz", { idempotent: false, signed: false });
      return r.status === 200 && r.data?.ok === true;
    } catch {
      return false;
    }
  }
}
