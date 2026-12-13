// `auto-reviewer` Lambda (ADR 0035). Invoked asynchronously by the API with one AutoReviewJob. It fetches the cited
// excerpts from GitHub raw at the pinned commits (checking each path and line range exists), asks the model through
// the orchestrator's Bedrock provider (Converse, NO tools), validates the strict JSON output (one retry), and reports
// the result to the API over the HMAC /internal/events path. Budget: the worst-case cost of every call is checked
// against the item's remaining budget BEFORE the call; the API already reserved the item against the day and month caps.
import {
  AUTO_REVIEW_SYSTEM, RETRY_NOTE, buildAutoReviewPrompt, parseAutoReviewOutput, type AutoReviewJob, type CitationExcerpt, type CitationRef,
} from "@shrincs/checker";
import { actualMicros, rejectedBeforeInference, worstCaseMicros, type ModelProvider, type ModelRequest } from "../orchestrator/providers.ts";
import type { Price } from "../orchestrator/policy.ts";

export interface AutoReviewerDeps {
  provider: ModelProvider;
  price: Price | undefined;
  /** Fetch a URL's text; null on 404. */
  fetchText(url: string): Promise<string | null>;
  /** POST the event to /internal/events (HMAC). */
  report(ev: Record<string, unknown>): Promise<void>;
  log?: (line: string) => void;
  overheadTokens?: number;
  maxOutputTokens?: number;
}

/** Error prefix for a call the provider refused before inference; the API's retry resets such jobs' spend to zero. */
export const MODEL_CALL_REJECTED = "model call rejected before inference (nothing billed)";

const MAX_EXCERPT_LINES = 400;
const MAX_EXCERPT_BYTES = 40_000;

export function rawUrl(c: CitationRef): string {
  const path = c.path.split("/").map(encodeURIComponent).join("/");
  return `https://raw.githubusercontent.com/${c.repo}/${c.commit}/${path}`;
}

/** Slice the cited lines; `found: false` when the file or the range does not exist at the commit. */
export function excerpt(c: CitationRef, text: string | null): CitationExcerpt {
  if (text === null) return { ...c, found: false, text: "", note: "path not found at the pinned commit" };
  const lines = text.split("\n");
  if (!c.lines) return { ...c, found: true, text: lines.slice(0, MAX_EXCERPT_LINES).join("\n").slice(0, MAX_EXCERPT_BYTES) };
  const m = /^(\d+)(?:-(\d+))?$/.exec(c.lines);
  if (!m) return { ...c, found: false, text: "", note: `malformed line range ${c.lines}` };
  const a = Number(m[1]);
  const b = Number(m[2] ?? m[1]);
  if (a < 1 || b < a || b > lines.length) return { ...c, found: false, text: "", note: `line range ${c.lines} outside the file (${lines.length} lines)` };
  const from = Math.max(1, a - 3);
  const to = Math.min(lines.length, b + 3, from + MAX_EXCERPT_LINES - 1);
  const body = lines.slice(from - 1, to).map((l, i) => `${from + i}: ${l}`).join("\n").slice(0, MAX_EXCERPT_BYTES);
  return { ...c, found: true, text: body };
}

const SAFE = /^(?!\.\.?\/)[A-Za-z0-9._-]+\/(?!\.\.?$)[A-Za-z0-9._-]+$/;

export async function handle(job: AutoReviewJob, deps: AutoReviewerDeps): Promise<Record<string, unknown>> {
  const log = deps.log ?? ((l: string) => console.log(l));
  let spent = 0;
  const fail = async (error: string) => {
    log(`ALERT auto-review-failed ${JSON.stringify({ job: job.job_id, object: job.object, error })}`);
    const ev = { type: "auto-review.result", job_id: job.job_id, ok: false, error, cost_micros: spent, model: deps.provider.model };
    await deps.report(ev);
    return ev;
  };
  if (!deps.price) return fail(`no price for ${deps.provider.name}:${deps.provider.model}`);
  const FETCH_CONCURRENCY = 6;
  const urlCache = new Map<string, Promise<string | null>>();
  const cachedFetch = (url: string): Promise<string | null> => {
    let p = urlCache.get(url);
    if (!p) {
      p = deps.fetchText(url);
      urlCache.set(url, p);
    }
    return p;
  };
  const excerpts = Array.from<CitationExcerpt>({ length: job.citations.length });
  let nextIdx = 0;
  const worker = async () => {
    while (nextIdx < job.citations.length) {
      const i = nextIdx++;
      const c = job.citations[i]!;
      if (!SAFE.test(c.repo) || !/^[0-9a-f]{40}([0-9a-f]{24})?$/.test(c.commit) || c.path.includes("..")) {
        excerpts[i] = { ...c, found: false, text: "", note: "unsafe citation reference" };
        continue;
      }
      try {
        excerpts[i] = excerpt(c, await cachedFetch(rawUrl(c)));
      } catch (e) {
        excerpts[i] = { ...c, found: false, text: "", note: `fetch failed: ${String((e as Error).message).slice(0, 100)}` };
      }
    }
  };
  await Promise.all(Array.from({ length: Math.min(FETCH_CONCURRENCY, job.citations.length) }, () => worker()));
  const user = buildAutoReviewPrompt(job, excerpts);
  const maxTokens = deps.maxOutputTokens ?? 4000;
  for (let attempt = 1; attempt <= 2; attempt++) {
    const req: ModelRequest = { system: AUTO_REVIEW_SYSTEM, user: attempt === 1 ? user : user + RETRY_NOTE, maxTokens };
    const worst = worstCaseMicros(req, deps.price, deps.overheadTokens ?? 2000);
    if (spent + worst > job.budget_micros) return fail(`budget: call worst case ${worst} µUSD exceeds the item's remaining ${job.budget_micros - spent} µUSD`);
    let text: string;
    try {
      const res = await deps.provider.complete(req); // no tools: BedrockProvider never sends toolConfig
      spent += res.usage ? actualMicros(res.usage, deps.price) : worst;
      text = res.text;
    } catch (e) {
      // Rejected before inference (4xx, e.g. a ValidationException): nothing billed, book nothing for this call.
      // Anything else (5xx, timeout, network): unknown whether billed, book the worst case.
      const msg = `${String((e as Error).name ?? "Error")}: ${String((e as Error).message)}`.slice(0, 200);
      if (rejectedBeforeInference(e)) return fail(`${MODEL_CALL_REJECTED}: ${msg}`);
      spent += worst;
      return fail(`model call failed: ${msg}`);
    }
    const parsed = parseAutoReviewOutput(text, job.kind, job.citations);
    if (parsed.ok) {
      // Excerpts that were not found are recorded as such whatever the model said.
      const result = {
        ...parsed.value,
        citations: parsed.value.citations.map((c) => {
          const match = excerpts.find((e) => e.pin === c.pin && e.path === c.path && (e.lines ?? "") === (c.lines ?? ""))
            ?? excerpts.find((e) => e.pin === c.pin && e.path === c.path);
          return match?.found === false ? { ...c, check: "not-found" as const } : c;
        }),
      };
      const ev = { type: "auto-review.result", job_id: job.job_id, ok: true, result, input_citations: job.citations, cost_micros: spent, model: deps.provider.model, attempts: attempt };
      await deps.report(ev);
      return ev;
    }
    log(JSON.stringify({ msg: "auto-review.invalid-output", job: job.job_id, attempt, error: parsed.error }));
  }
  return fail("model output failed validation twice");
}
