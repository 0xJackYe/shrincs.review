// Merge-train verdict (ADR 5098): the merge-group gate, asked for synchronously by the merge-train host for the PRs
// of a batch it is about to push. Each PR is evaluated exactly as a merge group evaluates it (`evaluatePr(…,
// "merge_group", n)`: lease, approvals, author tier, body and form, path rules), with two parts left to the train
// because it already does them: the tree check (the train runs `validate` on the whole combined batch tree, as the
// queue's `ci-merge-group` does) and the queue-head comparison (the train re-reads every head before pushing and
// sends the head it built; a different head here is a failure). Nothing is written: no check run, label or comment.
import { evaluatePr, type HygieneDeps } from "./handler.ts";

export const TRAIN_VERDICT_KIND = "train.verdict";
/** At most this many PRs per invocation: about 7 GitHub calls each against the 120-call budget. */
export const MAX_TRAIN_VERDICT_PRS = 10;

export interface TrainVerdictRequest {
  kind: typeof TRAIN_VERDICT_KIND;
  delivery: string;
  repo: string | null;
  train: { prs: { number: number; head_sha: string }[] };
}

export interface TrainVerdict {
  number: number;
  head_sha: string;
  /** `unavailable`: could not be evaluated now (an outage); the train treats it as not passing and retries later. */
  conclusion: "success" | "failure" | "unavailable";
  reasons: string[];
}

export interface TrainVerdictResult {
  verdicts: TrainVerdict[];
}

export function isTrainVerdictRequest(e: unknown): e is TrainVerdictRequest {
  return typeof e === "object" && e !== null && (e as { kind?: unknown }).kind === TRAIN_VERDICT_KIND;
}

/** Shape checks on the request: integers, full SHAs, 1..MAX PRs, no duplicates. Throws on anything else. */
export function trainVerdictPrs(e: TrainVerdictRequest): { number: number; head_sha: string }[] {
  const prs = e.train?.prs;
  if (!Array.isArray(prs) || prs.length === 0 || prs.length > MAX_TRAIN_VERDICT_PRS) throw new Error(`train.verdict: 1 to ${MAX_TRAIN_VERDICT_PRS} PRs`);
  const seen = new Set<number>();
  for (const p of prs) {
    if (!p || !Number.isSafeInteger(p.number) || p.number <= 0 || typeof p.head_sha !== "string" || !/^[0-9a-f]{40}$/.test(p.head_sha)) throw new Error("train.verdict: bad PR entry");
    if (seen.has(p.number)) throw new Error("train.verdict: duplicate PR");
    seen.add(p.number);
  }
  return prs.map((p) => ({ number: p.number, head_sha: p.head_sha }));
}

export async function trainVerdict(deps: HygieneDeps, prs: readonly { number: number; head_sha: string }[]): Promise<TrainVerdictResult> {
  // The combined tree is validated by the train; never fetch or validate a per-PR tree here.
  const noTree: HygieneDeps = { ...deps, validateTree: async () => [] };
  const verdicts = await Promise.all(prs.map(async (p): Promise<TrainVerdict> => {
    try {
      const { pr, decision } = await evaluatePr(noTree, "merge_group", p.number);
      if (pr.head_sha !== p.head_sha) return { ...p, conclusion: "failure", reasons: ["head-moved"] };
      return { ...p, conclusion: decision.conclusion, reasons: [...decision.reasons] };
    } catch {
      return { ...p, conclusion: "unavailable", reasons: [] };
    }
  }));
  return { verdicts };
}
