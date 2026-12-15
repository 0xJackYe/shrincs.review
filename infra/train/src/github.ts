// GitHub access for the train (ADR 5098): GraphQL reads, and git fetch/push of the mirror. The token comes from
// broker-train (read-only in dry-run) or, for a local dry run, GH_TOKEN. It is passed to git through the environment
// (GIT_CONFIG_*), never on a command line, and never written to disk.
import type { Aws } from "./aws.ts";

export interface TokenSource {
  token(): Promise<string>;
  invalidate(): void;
}

export class BrokerTokens implements TokenSource {
  private cached: { token: string; expires_at: string } | undefined;
  constructor(private readonly aws: Aws, private readonly fn: string, private readonly now: () => number = Date.now) {}
  async token(): Promise<string> {
    const c = this.cached;
    if (c && Date.parse(c.expires_at) - 5 * 60_000 > this.now()) return c.token;
    const r = await this.aws.invoke<{ token: string; expires_at: string }>(this.fn, { action: "token" });
    if (!r || typeof r.token !== "string" || !r.token || typeof r.expires_at !== "string") throw new Error("broker-train: malformed token response");
    this.cached = r;
    return r.token;
  }
  invalidate(): void {
    this.cached = undefined;
  }
}

export class EnvToken implements TokenSource {
  constructor(private readonly value: string) {}
  async token(): Promise<string> {
    return this.value;
  }
  invalidate(): void {}
}

export interface RateLimit { cost: number; remaining: number; resetAt: string }

/** How long to wait after a 403/429: Retry-After seconds, else until X-RateLimit-Reset when nothing remains, else 60 s. */
export function rateLimitWaitMs(headers: { get(name: string): string | null }, nowMs: number): number {
  const clamp = (ms: number) => Math.min(10 * 60_000, Math.max(30_000, ms));
  const after = Number(headers.get("retry-after"));
  if (Number.isFinite(after) && after > 0) return clamp(after * 1000);
  const reset = Number(headers.get("x-ratelimit-reset"));
  if (headers.get("x-ratelimit-remaining") === "0" && Number.isFinite(reset) && reset > 0) return clamp(reset * 1000 - nowMs + 1000);
  return 60_000;
}

/** GitHub's own short error message (never the request): first 160 characters of `message`. */
async function errorMessage(res: Response): Promise<string> {
  try {
    const j = (await res.json()) as { message?: unknown };
    return typeof j.message === "string" ? j.message.slice(0, 160) : "";
  } catch {
    return "";
  }
}

export class GitHub {
  /** GraphQL points spent since start (the budget the ADR asks to write down). */
  spent = 0;
  lastRate: RateLimit | undefined;

  /** Called before each rate-limit wait (the host logs it). */
  onRateLimit?: (e: { status: number; waitMs: number; attempt: number; message: string }) => void;

  constructor(private readonly tokens: TokenSource, private readonly fetchImpl: typeof fetch = fetch, private readonly proxy?: string,
    private readonly sleep: (ms: number) => Promise<void> = (ms) => new Promise((r) => setTimeout(r, ms))) {}

  /** Rate-limit waits since start (status and logs). */
  rateLimitWaits = 0;

  /**
   * One GraphQL call. A 403 or 429 is GitHub's primary or secondary rate limit (the queue App is shared with the
   * merge-queue Lambda, and two scans at once trip the secondary limit): wait as long as `Retry-After` or
   * `X-RateLimit-Reset` says (at least 30 s, at most 10 minutes) and send the same request again, up to 8 times, so a
   * scan keeps its place instead of starting over. Incident 2026-12-15: without this the daemon restarted its whole
   * scan every 15 s and spent the limit the Lambda needs.
   */
  async graphql<T>(query: string, variables: Record<string, unknown>): Promise<T> {
    let limited = 0;
    for (let attempt = 0; ; attempt++) {
      const res = await this.fetchImpl("https://api.github.com/graphql", {
        method: "POST",
        headers: { authorization: `bearer ${await this.tokens.token()}`, "content-type": "application/json", "user-agent": "shrincs-merge-train" },
        body: JSON.stringify({ query, variables }),
        signal: AbortSignal.timeout(60_000),
        ...(this.proxy ? { proxy: this.proxy } : {}),
      } as RequestInit);
      if (res.status === 401 && attempt === 0) {
        this.tokens.invalidate();
        continue;
      }
      if ((res.status === 502 || res.status === 503) && attempt < 3) {
        await this.sleep(2000 * (attempt + 1));
        continue;
      }
      if ((res.status === 403 || res.status === 429) && limited < 8) {
        limited++;
        this.rateLimitWaits++;
        const wait = rateLimitWaitMs(res.headers, Date.now());
        this.onRateLimit?.({ status: res.status, waitMs: wait, attempt: limited, message: await errorMessage(res) });
        await this.sleep(wait);
        continue;
      }
      if (!res.ok) throw new Error(`graphql: HTTP ${res.status} ${await errorMessage(res)}`);
      const body = (await res.json()) as { data?: T & { rateLimit?: RateLimit }; errors?: { message: string; type?: string }[] };
      if (!body.data) throw new Error(`graphql: ${(body.errors ?? []).map((e) => e.type ?? e.message).join("; ").slice(0, 300)}`);
      if (body.data.rateLimit) {
        this.lastRate = body.data.rateLimit;
        this.spent += body.data.rateLimit.cost;
      }
      return body.data;
    }
  }

  /** REST calls made since start. */
  restCalls = 0;

  /** GET a REST path under the repository API; throws on a non-2xx answer. */
  async rest<T>(path: string): Promise<T> {
    if (!/^\/repos\/[A-Za-z0-9._-]+\/[A-Za-z0-9._-]+\/[A-Za-z0-9._/?=&-]+$/.test(path)) throw new Error("bad REST path");
    this.restCalls++;
    const res = await this.fetchImpl(`https://api.github.com${path}`, {
      headers: { authorization: `bearer ${await this.tokens.token()}`, accept: "application/vnd.github+json", "user-agent": "shrincs-merge-train" },
      signal: AbortSignal.timeout(30_000),
      ...(this.proxy ? { proxy: this.proxy } : {}),
    } as RequestInit);
    if (!res.ok) throw new Error(`GET ${path.replace(/\?.*/, "")}: HTTP ${res.status}`);
    return (await res.json()) as T;
  }

  /** Environment for a git child process: the token as an HTTP header for github.com only. */
  async gitEnv(): Promise<Record<string, string>> {
    const basic = Buffer.from(`x-access-token:${await this.tokens.token()}`).toString("base64");
    return { GIT_CONFIG_COUNT: "1", GIT_CONFIG_KEY_0: "http.https://github.com/.extraheader", GIT_CONFIG_VALUE_0: `AUTHORIZATION: basic ${basic}` };
  }
}
