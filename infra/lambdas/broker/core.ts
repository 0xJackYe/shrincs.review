// Per-caller GitHub token broker (03 §2.3 D "Where private keys live" step 3; 01 REQ-762; ADR 5023).
// One zip, deployed once per caller; each deployment has a FIXED scope from its own environment. The caller's event
// can never widen or choose the scope, the repository or the installation: only `action` is read from it.
// Modes:
// - `installation-token` (default): mint an installation token restricted to CONTENT_REPO's name and BROKER_SCOPE,
//   cache it in memory for 50 minutes, return {token, expires_at, permissions}.
// - `reconciler`: never returns a token or JWT. Performs `GET /app/hook/deliveries` and
//   `POST /app/hook/deliveries/{id}/attempts` itself with an App JWT, and the lease-unverified listing
//   (`GET /repos/{o}/{r}/issues?labels=hygiene:lease-unverified`) with an internal read-only installation token
//   (RESYNC_SCOPE, label fixed here), and returns only the results (ADR 5035, 5061).
// Delivery IDs travel as decimal strings: GitHub's are int64 and a JSON number above 2^53 loses digits (ADR 5061).
import { GitHubClient, hookDeliveryId, type GhHookDelivery } from "../lib/github.ts";
import type { FetchLike, Signer, Sleep } from "../lib/ports.ts";
import { StaticTokenSource } from "../lib/broker-client.ts";

export const TOKEN_CACHE_MS = 50 * 60_000;
/** JWT lifetime: GitHub allows at most 10 minutes; iat is back-dated 60 s for clock drift. */
export const JWT_BACKDATE_S = 60;
export const JWT_LIFETIME_S = 9 * 60;
/** At most this many redeliveries per reconciler call (GitHub API budget, REQ-762). */
export const MAX_REDELIVER = 25;
/** The only label the reconciler broker lists, and the fixed read-only scope it uses for that (ADR 5061). */
export const RESYNC_LABEL = "hygiene:lease-unverified";
export const RESYNC_SCOPE: Record<string, "read"> = { issues: "read", pull_requests: "read" };
/** Maximum GitHub issues page accepted by `list-lease-unverified` (10 × 100 = 1,000 issues). */
export const MAX_ISSUE_PAGES = 10;

const LEVELS: Record<string, number> = { read: 1, write: 2, admin: 3 };
const PERMISSION_NAME = /^[a-z_]{1,64}$/;

export type BrokerMode = "installation-token" | "reconciler";

export interface BrokerConfig {
  app: string; // informational: "bot" | "orchestrator"
  mode: BrokerMode;
  scope: Record<string, "read" | "write">;
  keyId: string;
  appId: string;
  installationId: string;
  contentRepo: string; // owner/name
  apiBase?: string;
}

export interface BrokerDeps {
  signer: Signer;
  fetch?: FetchLike;
  sleep?: Sleep;
  now?: () => number;
}

export type BrokerEvent = { action?: unknown; ids?: unknown; since?: unknown; max_pages?: unknown; cursor?: unknown; page?: unknown; per_page?: unknown } | null | undefined;

export interface TokenResult {
  token: string;
  expires_at: string;
  permissions: Record<string, string>;
}

export interface DeliveriesResult {
  deliveries: Pick<GhHookDelivery, "id" | "guid" | "delivered_at" | "redelivery" | "status_code" | "event" | "action">[];
  truncated: boolean;
  next_cursor?: string;
}

export interface RedeliverResult {
  results: { id: string; ok: boolean; status?: number }[];
}

export interface UnverifiedResult {
  issues: { number: number; pull_request: boolean }[];
}

export class BrokerConfigError extends Error {
  override name = "BrokerConfigError";
}
export class BrokerRequestError extends Error {
  override name = "BrokerRequestError";
}

/** Parse and validate BROKER_SCOPE. Only `read`/`write` levels; `administration`, `workflows` etc. are refused. */
export function parseScope(json: string | undefined, mode: BrokerMode): Record<string, "read" | "write"> {
  if (mode === "reconciler") return {};
  let v: unknown;
  try {
    v = JSON.parse(json ?? "");
  } catch {
    throw new BrokerConfigError("BROKER_SCOPE must be a JSON object");
  }
  if (!v || typeof v !== "object" || Array.isArray(v)) throw new BrokerConfigError("BROKER_SCOPE must be a JSON object");
  const out: Record<string, "read" | "write"> = {};
  for (const [k, lvl] of Object.entries(v as Record<string, unknown>)) {
    if (!PERMISSION_NAME.test(k)) throw new BrokerConfigError(`BROKER_SCOPE: bad permission name ${JSON.stringify(k)}`);
    if (FORBIDDEN.has(k)) throw new BrokerConfigError(`BROKER_SCOPE: ${k} is never brokered`);
    if (lvl !== "read" && lvl !== "write") throw new BrokerConfigError(`BROKER_SCOPE: ${k} must be read or write`);
    out[k] = lvl;
  }
  if (Object.keys(out).length === 0) throw new BrokerConfigError("BROKER_SCOPE is empty");
  return out;
}

/** Permissions no broker ever mints (03 §2.3 D: Administration, Workflows, Secrets, Environments = None). */
const FORBIDDEN = new Set(["administration", "workflows", "secrets", "environments", "organization_administration", "members_write"]);

export const b64url = (b: Buffer | string) => Buffer.from(b).toString("base64url");

/** RS256 GitHub App JWT signed by KMS: iat = now − 60 s, exp = now + 9 min (≤ 10 min), iss = App ID. */
export async function mintAppJwt(signer: Signer, keyId: string, appId: string, nowMs: number): Promise<string> {
  const now = Math.floor(nowMs / 1000);
  const header = b64url(JSON.stringify({ alg: "RS256", typ: "JWT" }));
  const claims = b64url(JSON.stringify({ iat: now - JWT_BACKDATE_S, exp: now + JWT_LIFETIME_S, iss: appId }));
  const input = `${header}.${claims}`;
  const sig = await signer.signRs256(keyId, Buffer.from(input, "ascii"));
  return `${input}.${b64url(sig)}`;
}

/** True when `granted` stays within `scope` (GitHub always adds `metadata: read`). */
export function withinScope(granted: Record<string, string>, scope: Record<string, string>): boolean {
  for (const [k, lvl] of Object.entries(granted)) {
    if (k === "metadata" && lvl === "read") continue;
    const want = scope[k];
    if (!want || (LEVELS[lvl] ?? 99) > (LEVELS[want] ?? 0)) return false;
  }
  return true;
}

export class Broker {
  private readonly cache = new Map<string, { value: TokenResult; at: number }>();
  private readonly now: () => number;

  constructor(
    readonly config: BrokerConfig,
    private readonly deps: BrokerDeps,
  ) {
    this.now = deps.now ?? Date.now;
    if (!/^\d+$/.test(config.appId)) throw new BrokerConfigError("GITHUB_APP_ID must be numeric");
    if (!/^\d+$/.test(config.installationId)) throw new BrokerConfigError("GITHUB_INSTALLATION_ID must be numeric");
    if (!/^[^/]+\/[^/]+$/.test(config.contentRepo)) throw new BrokerConfigError("CONTENT_REPO must be owner/name");
  }

  private appClient(): GitHubClient {
    // A fresh JWT per client; the JWT never leaves this function.
    const tokens = new StaticTokenSource(() => mintAppJwt(this.deps.signer, this.config.keyId, this.config.appId, this.now()));
    return new GitHubClient({ tokens, repo: this.config.contentRepo, baseUrl: this.config.apiBase, fetch: this.deps.fetch, sleep: this.deps.sleep, budget: 60, maxWaitMs: 10_000 });
  }

  async handle(event: BrokerEvent): Promise<TokenResult | DeliveriesResult | RedeliverResult | UnverifiedResult> {
    const action = typeof event?.action === "string" ? event.action : this.config.mode === "reconciler" ? "" : "token";
    if (this.config.mode === "installation-token") {
      if (action !== "token") throw new BrokerRequestError(`unsupported action for an installation-token broker`);
      return this.installationToken();
    }
    if (action === "list-deliveries") return this.listDeliveries(event);
    if (action === "redeliver") return this.redeliver(event);
    if (action === "list-lease-unverified") return this.listLeaseUnverified(event);
    throw new BrokerRequestError("reconciler broker supports only list-deliveries, redeliver and list-lease-unverified");
  }

  async installationToken(): Promise<TokenResult> {
    if (this.config.mode !== "installation-token") throw new BrokerRequestError("this broker never returns tokens");
    return this.mint(this.config.scope);
  }

  /** Mint (or reuse) an installation token for CONTENT_REPO with exactly `scope`. Callers decide whether it leaves. */
  private async mint(scope: Record<string, "read" | "write">): Promise<TokenResult> {
    const key = JSON.stringify(scope);
    const c = this.cache.get(key);
    const now = this.now();
    // Reuse for 50 minutes, and never hand out a token with less than 5 minutes left.
    if (c && now - c.at < TOKEN_CACHE_MS && Date.parse(c.value.expires_at) - now > 5 * 60_000) return c.value;
    const repoName = this.config.contentRepo.split("/")[1]!;
    const r = await this.appClient().createInstallationToken(this.config.installationId, { repositories: [repoName], permissions: { ...scope } });
    if (!withinScope(r.permissions ?? {}, scope)) throw new BrokerRequestError("GitHub granted permissions outside the fixed scope; refusing the token");
    const value: TokenResult = { token: r.token, expires_at: r.expires_at, permissions: r.permissions };
    this.cache.set(key, { value, at: now });
    return value;
  }

  /** Open issues/PRs labelled RESYNC_LABEL, one page; the read-only token never leaves the broker. */
  private async listLeaseUnverified(event: BrokerEvent): Promise<UnverifiedResult> {
    const int = (v: unknown, d: number, max: number) => (typeof v === "number" && Number.isSafeInteger(v) && v >= 1 ? Math.min(v, max) : d);
    const t = await this.mint(RESYNC_SCOPE);
    const gh = new GitHubClient({ tokens: new StaticTokenSource(t.token), repo: this.config.contentRepo, baseUrl: this.config.apiBase, fetch: this.deps.fetch, sleep: this.deps.sleep, budget: 10, maxWaitMs: 10_000 });
    const q = { state: "open", labels: RESYNC_LABEL, per_page: int(event?.per_page, 100, 100), page: int(event?.page, 1, MAX_ISSUE_PAGES) };
    const r = await gh.request<{ number: number; pull_request?: unknown }[]>("GET", `/repos/${this.config.contentRepo}/issues`, { query: q });
    return { issues: (Array.isArray(r.data) ? r.data : []).filter((i) => Number.isSafeInteger(i?.number)).map((i) => ({ number: i.number, pull_request: !!i.pull_request })) };
  }

  private async listDeliveries(event: BrokerEvent): Promise<DeliveriesResult> {
    const since = typeof event?.since === "string" ? Date.parse(event.since) : NaN;
    const maxPages = typeof event?.max_pages === "number" && event.max_pages >= 1 ? Math.min(5, Math.floor(event.max_pages)) : 2;
    const gh = this.appClient();
    const out: DeliveriesResult["deliveries"] = [];
    let cursor: string | undefined = typeof event?.cursor === "string" && event.cursor.length > 0 ? event.cursor : undefined;
    let truncated = false;
    for (let page = 0; page < maxPages; page++) {
      const r = await gh.listHookDeliveries({ perPage: 100, cursor });
      let reachedSince = false;
      for (const d of r.deliveries) {
        if (Number.isFinite(since) && Date.parse(d.delivered_at) < since) {
          reachedSince = true;
          break;
        }
        out.push({ id: d.id, guid: d.guid, delivered_at: d.delivered_at, redelivery: d.redelivery, status_code: d.status_code, event: d.event, action: d.action });
      }
      cursor = r.next;
      if (reachedSince || !cursor) break;
      if (page === maxPages - 1) truncated = true;
    }
    return { deliveries: out, truncated, ...(truncated && cursor ? { next_cursor: cursor } : {}) };
  }

  private async redeliver(event: BrokerEvent): Promise<RedeliverResult> {
    const raw = Array.isArray(event?.ids) ? event.ids : [];
    if (raw.length > MAX_REDELIVER) throw new BrokerRequestError(`at most ${MAX_REDELIVER} ids per call`);
    let ids: string[];
    try {
      // Decimal strings (exact int64, what list-deliveries returns) or safe-integer numbers.
      ids = raw.map(hookDeliveryId);
    } catch {
      throw new BrokerRequestError("ids must be positive int64 decimal strings (or safe integers)");
    }
    const gh = this.appClient();
    const results: RedeliverResult["results"] = [];
    for (const id of ids) {
      try {
        await gh.redeliverHookDelivery(id);
        results.push({ id, ok: true });
      } catch (e) {
        results.push({ id, ok: false, status: (e as { status?: number }).status });
      }
    }
    return { results };
  }
}
