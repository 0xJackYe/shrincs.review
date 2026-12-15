// Incident 2026-12-15: a 403 mid-scan (secondary rate limit, App shared with the merge-queue Lambda) restarted the
// whole scan every 15 s. The client now waits as GitHub asks and retries the same request.
import { describe, expect, it } from "vitest";
import { EnvToken, GitHub, rateLimitWaitMs } from "../src/github.ts";

const h = (o: Record<string, string>) => ({ get: (k: string) => o[k] ?? null });

describe("GitHub client rate limits", () => {
  it("waits Retry-After, else until the reset when nothing remains, else a minute; never under 30 s or over 10 min", () => {
    expect(rateLimitWaitMs(h({ "retry-after": "90" }), 0)).toBe(90_000);
    expect(rateLimitWaitMs(h({ "retry-after": "1" }), 0)).toBe(30_000);
    expect(rateLimitWaitMs(h({ "retry-after": "99999" }), 0)).toBe(600_000);
    expect(rateLimitWaitMs(h({ "x-ratelimit-remaining": "0", "x-ratelimit-reset": "200" }), 100_000)).toBe(101_000);
    expect(rateLimitWaitMs(h({ "x-ratelimit-remaining": "5", "x-ratelimit-reset": "200" }), 100_000)).toBe(60_000);
    expect(rateLimitWaitMs(h({}), 0)).toBe(60_000);
  });

  it("retries the same request after a 403 and a 429, then succeeds", async () => {
    const bodies: string[] = [];
    const sleeps: number[] = [];
    const answers = [
      new Response(JSON.stringify({ message: "You have exceeded a secondary rate limit." }), { status: 403, headers: { "retry-after": "60" } }),
      new Response("{}", { status: 429 }),
      new Response(JSON.stringify({ data: { rateLimit: { cost: 12, remaining: 100, resetAt: "x" }, ok: true } }), { status: 200 }),
    ];
    const fetchImpl = (async (_u: unknown, init: RequestInit) => { bodies.push(String(init.body)); return answers.shift()!; }) as unknown as typeof fetch;
    const gh = new GitHub(new EnvToken("t"), fetchImpl, undefined, async (ms) => void sleeps.push(ms));
    const seen: string[] = [];
    gh.onRateLimit = (e) => seen.push(`${e.status}:${e.message}`);
    expect(await gh.graphql<{ ok: boolean }>("query", { after: "cursor-7" })).toMatchObject({ ok: true });
    expect(new Set(bodies).size).toBe(1); // the same request three times: the scan keeps its cursor
    expect(sleeps).toEqual([60_000, 60_000]);
    expect(seen).toEqual(["403:You have exceeded a secondary rate limit.", "429:"]);
    expect(gh.spent).toBe(12);
    expect(gh.rateLimitWaits).toBe(2);
  });

  it("gives up after 8 rate-limit waits with GitHub's message in the error", async () => {
    const fetchImpl = (async () => new Response(JSON.stringify({ message: "secondary rate limit" }), { status: 403 })) as unknown as typeof fetch;
    const gh = new GitHub(new EnvToken("t"), fetchImpl, undefined, async () => {});
    await expect(gh.graphql("q", {})).rejects.toThrow(/HTTP 403 secondary rate limit/);
    expect(gh.rateLimitWaits).toBe(8);
  });
});
