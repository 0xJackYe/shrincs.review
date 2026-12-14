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

export class GitHub {
  /** GraphQL points spent since start (the budget the ADR asks to write down). */
  spent = 0;
  lastRate: RateLimit | undefined;

  constructor(private readonly tokens: TokenSource, private readonly fetchImpl: typeof fetch = fetch, private readonly proxy?: string) {}

  async graphql<T>(query: string, variables: Record<string, unknown>): Promise<T> {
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
        await new Promise((r) => setTimeout(r, 2000 * (attempt + 1)));
        continue;
      }
      const body = (await res.json()) as { data?: T & { rateLimit?: RateLimit }; errors?: { message: string; type?: string }[] };
      if (!res.ok || !body.data) throw new Error(`graphql: HTTP ${res.status} ${(body.errors ?? []).map((e) => e.type ?? e.message).join("; ").slice(0, 300)}`);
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
