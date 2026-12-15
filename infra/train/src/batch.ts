// Batch building (ADR 5098): one `--no-ff` merge commit per PR on the running tip, second parent = the PR's gated
// head, so GitHub closes each PR as merged when the batch reaches main. A PR that conflicts, adds a path an earlier
// PR in the batch added, or whose net change is not record-only is dropped alone: the rest of the batch is unaffected.
import { classify, EVIDENCE_PATH, GRAPH_PATH, parseRawZ, RECORD_PATH, type Scope } from "./scope.ts";
import { commitTree, diffRaw, mergeTree, revParse, type Git, type Identity } from "./git.ts";

export interface Candidate {
  number: number;
  /** The head the gate passed on. The batch uses exactly this commit or drops the PR. */
  headOid: string;
  title: string;
}

export type DropReason = "head-missing" | "head-moved" | "conflict" | "empty" | "not-record-only" | "history" | "checks-failed" | "gate-failed";

/**
 * A `--no-ff` merge brings every commit of the PR into main's history, not only its final tree (a squash did not).
 * So every commit the PR adds must itself touch record paths only, and none may be a merge commit: a file added and
 * later removed in the PR (a stray binary, a secret) would otherwise stay in main's history for good.
 * Returns the first offence, or undefined.
 */
export async function historyOffence(git: Git, tip: string, head: string): Promise<string | undefined> {
  const commits = (await git(["rev-list", "--parents", `${tip}..${head}`])).stdout.split("\n").filter(Boolean);
  if (commits.length > 50) return `more than 50 commits`;
  for (const line of commits) {
    const [c, ...parents] = line.split(" ");
    if (parents.length > 1) return `merge commit ${c!.slice(0, 12)}`;
    const raw = parents.length === 0
      ? await git(["diff-tree", "--root", "-r", "-z", "--raw", "--no-renames", "--no-commit-id", c!])
      : await git(["diff-tree", "-r", "-z", "--raw", "--no-renames", parents[0]!, c!]);
    for (const ch of parseRawZ(raw.stdout)) {
      if (!RECORD_PATH.test(ch.path) && !EVIDENCE_PATH.test(ch.path) && !GRAPH_PATH.test(ch.path)) return `commit ${c!.slice(0, 12)} touches ${ch.path}`;
    }
  }
  return undefined;
}

export interface BatchEntry {
  number: number;
  headOid: string;
  commit: string;
  /** What this PR adds on top of the tip before it. */
  scope: Scope;
}

export interface Batch {
  base: string;
  tip: string;
  entries: BatchEntry[];
  dropped: { number: number; reason: DropReason; detail?: string }[];
  /** The whole batch's diff from base, classified as ci.yml classifies a merge group. */
  scope: Scope;
}

/** The trailer paragraph of the PR head's commit (`Agent:`, `Task:`, `Signed-off-by:`), or "" when it has none. */
export async function headTrailers(git: Git, head: string): Promise<string> {
  const body = (await git(["log", "-1", "--format=%B", head])).stdout.trim();
  const last = body.split(/\n\s*\n/).at(-1)?.trim() ?? "";
  return /^Agent:/m.test(last) && /^Task:/m.test(last) ? last : "";
}

/** Author of the PR's head commit, or undefined when it has no usable name and email (the train is then the author). */
export async function headAuthor(git: Git, head: string): Promise<{ name: string; email: string } | undefined> {
  const [name, email] = (await git(["log", "-1", "--format=%an%x00%ae", head])).stdout.replace(/\n$/, "").split("\0");
  // git refuses angle brackets and newlines in identities; an empty or odd one falls back to the train.
  if (!name || !email || /[<>\n\r]/.test(name + email) || name.length > 200 || email.length > 200) return undefined;
  return { name, email };
}

export function mergeMessage(c: Pick<Candidate, "number" | "title">, trailers: string): string {
  const title = c.title.replace(/[\r\n]+/g, " ").trim().slice(0, 200);
  return trailers ? `${title} (#${c.number})\n\n${trailers}\n` : `${title} (#${c.number})\n`;
}

/** The commit the mirror holds for `refs/pull/<n>/head`, or null when it was not fetched. */
async function pullHead(git: Git, n: number): Promise<string | null> {
  try {
    return await revParse(git, `refs/pull/${n}/head`);
  } catch {
    return null;
  }
}

export async function buildBatch(git: Git, base: string, candidates: readonly Candidate[], who: Identity): Promise<Batch> {
  const batch: Batch = { base, tip: base, entries: [], dropped: [], scope: { records: false, graph: false, reason: "empty diff" } };
  for (const c of candidates) {
    const fetched = await pullHead(git, c.number);
    if (fetched === null) {
      batch.dropped.push({ number: c.number, reason: "head-missing" });
      continue;
    }
    // The mirror's ref moved past the gated head: the PR was pushed to. Never merge a head the gate did not see.
    if (fetched !== c.headOid) {
      batch.dropped.push({ number: c.number, reason: "head-moved", detail: fetched });
      continue;
    }
    const tree = await mergeTree(git, batch.tip, c.headOid);
    if (tree === null) {
      batch.dropped.push({ number: c.number, reason: "conflict" });
      continue;
    }
    const tipTree = (await git(["rev-parse", `${batch.tip}^{tree}`])).stdout.trim();
    if (tree === tipTree) {
      batch.dropped.push({ number: c.number, reason: "empty" });
      continue;
    }
    const scope = classify(parseRawZ((await git(["diff-tree", "-r", "-z", "--raw", "--no-renames", tipTree, tree])).stdout));
    if (!scope.records) {
      batch.dropped.push({ number: c.number, reason: "not-record-only", ...(scope.reason ? { detail: scope.reason } : {}) });
      continue;
    }
    const offence = await historyOffence(git, batch.tip, c.headOid);
    if (offence) {
      batch.dropped.push({ number: c.number, reason: "history", detail: offence });
      continue;
    }
    // The contributor stays the author on main's first-parent history, as with the queue's squash commits; the train
    // is the committer.
    const commit = await commitTree(git, tree, [batch.tip, c.headOid], mergeMessage(c, await headTrailers(git, c.headOid)), who, await headAuthor(git, c.headOid));
    batch.entries.push({ number: c.number, headOid: c.headOid, commit, scope });
    batch.tip = commit;
  }
  if (batch.entries.length > 0) batch.scope = classify(parseRawZ(await diffRaw(git, base, batch.tip)));
  return batch;
}
