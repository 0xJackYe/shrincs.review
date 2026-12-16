// The Task API for tests: it gives the answers of tests/fixtures/task-api.json and refuses every other request. The API's own test
// (rust-api/tests/contract.rs) checks that it still answers so. When a test needs another request, add it to the story there, or a
// new story with what it begins with, and run `UPDATE=1 cargo test --test contract` in rust-api/.
import { readFileSync } from "node:fs";
import { isDeepStrictEqual } from "node:util";
import { verifyInternal } from "../../../checker/src/internal-hmac.ts";
import { TaskApiClient } from "../lib/task-api.ts";

interface Step { method: string; path: string; body?: unknown; status: number; answer: unknown }
const { stories } = JSON.parse(readFileSync(new URL("../../../tests/fixtures/task-api.json", import.meta.url), "utf8")) as { stories: Record<string, Step[]> };

/** The time of every story. */
export const NOW = new Date("2026-12-10T12:00:00Z");
const KEY = "hmac";

/** `asked` gets each request that was answered. */
export function recordedTaskApi(story: string, o: { key?: string; retries?: number; asked?: string[] } = {}): TaskApiClient {
  const steps = stories[story];
  if (!steps) throw new Error(`no story ${story} in tests/fixtures/task-api.json`);
  return new TaskApiClient({
    base: "https://api.shrincs.test", secret: async () => o.key ?? KEY, now: () => NOW, sleep: async () => {}, retries: o.retries ?? 0,
    fetch: async (url, init) => {
      const u = new URL(url), path = `${u.pathname}${u.search}`, method = init?.method ?? "GET", raw = (init?.body as string | undefined) ?? "", h = new Headers(init?.headers);
      const signed = verifyInternal(KEY, {
        timestamp: h.get("x-shrincs-timestamp") ?? undefined, delivery: h.get("x-shrincs-delivery") ?? undefined,
        signature: h.get("x-shrincs-signature-256") ?? undefined, signatureV2: h.get("x-shrincs-signature-v2-256") ?? undefined,
      }, raw, NOW, { method, pathWithQuery: path });
      if (!signed.ok) return Response.json({ error: "unauthenticated", reason: signed.reason }, { status: 401 });
      const step = steps.find((s) => s.method === method && s.path === path && isDeepStrictEqual(s.body, raw ? JSON.parse(raw) : undefined));
      if (!step) throw new Error(`the story ${story} has no answer to ${method} ${path} ${raw}`);
      o.asked?.push(`${method} ${path}`);
      return Response.json(step.answer, { status: step.status });
    },
  });
}

export const recordedSnapshot = (): Record<string, unknown> => stories.snapshot![0]!.answer as Record<string, unknown>;
