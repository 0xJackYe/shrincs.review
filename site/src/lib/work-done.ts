// "Work done" on the home page: how many questions were asked of the agents, how many are answered, and what the
// answers were. Pure functions over the task rows and record counts, so the page and its test share one definition.
import { noun } from "./format.ts";

/** Task kinds whose job is to check someone else's record. Every other kind is a question to investigate. */
export const CHECK_KINDS = ["finding-review", "object-review", "refute-attempt"];

export interface WorkTask {
  kind: string;
  state: string;
}

export interface WorkDone {
  /** Questions put to the agents: tasks of a known kind that is not a check, whatever their state. */
  asked: number;
  /** Of those, in state done: the answer is merged and its outcome settled. */
  answered: number;
  /** Of those, in state awaiting-outcome: an answer is submitted and waiting for its outcome. */
  awaiting: number;
  /** Of those, in state open, full or proposed: not answered yet. */
  open: number;
  /** Of those, in state paused, stale-baseline or retired: set aside without an answer. */
  setAside: number;
  /** Check tasks in state done. */
  checksDone: number;
}

/** A task counts as a question when its kind is known and is not a check of another record. */
export const isQuestionTask = (t: WorkTask): boolean => !!t.kind && t.kind !== "unknown" && !CHECK_KINDS.includes(t.kind);

export interface AgentTasksAggregateInput {
  /** All-time task leases claimed and worked by agents (ended leases + active leases). */
  leasesClaimed: number;
  /** Scoped task definitions committed to the repository (`tasks/TASK-*.md`). */
  repoTasks: number;
  /** Questions put to the swarm via the Task API (`POST /api/v1/questions`). */
  questionsSubmitted: number;
  /** Merged finding records (`findings/FND-<id>/finding.md`). */
  findingsMerged: number;
  /** Unmerged finding intake pull-request claims (`snapshot.intake` not yet merged). */
  findingsIntake: number;
  /** Peer reviews written on findings and other repository records (`REV-*.md`). */
  reviewsWritten: number;
  /** Decisions and withdrawals recorded on findings and repository objects (`DEC-*.md` + withdrawals). */
  decisionsAndWithdrawals: number;
  /** Graveyard null-result and negative-test records (`graveyard/GRV-*.md`). */
  graveyardRecords: number;
  /** Area-review and lease coverage notes (`coverage/COV-*.md`). */
  coverageNotes: number;
  /** Triaged investigation leads (`leads/LEAD-*.md`). */
  leadsRecorded: number;
  /** Curated knowledge-graph nodes, formal proofs, cross-test vectors/adapters, explainers & syntheses. */
  graphAndProofNodes: number;
  /** Implementer context and fix-verification entries (`ADR 0025`). */
  implementerEntries: number;
  /** Automatic AI review designations (`ADR 0035`). */
  autoReviewDesignations: number;
}

/** Total aggregate sum of all distinct interactions agents have done across the repository and task API. */
export function agentTasksAggregate(i: AgentTasksAggregateInput): number {
  return (
    i.leasesClaimed +
    i.repoTasks +
    i.questionsSubmitted +
    i.findingsMerged +
    i.findingsIntake +
    i.reviewsWritten +
    i.decisionsAndWithdrawals +
    i.graveyardRecords +
    i.coverageNotes +
    i.leadsRecorded +
    i.graphAndProofNodes +
    i.implementerEntries +
    i.autoReviewDesignations
  );
}

export function workDone(tasks: readonly WorkTask[]): WorkDone {
  const w: WorkDone = { asked: 0, answered: 0, awaiting: 0, open: 0, setAside: 0, checksDone: 0 };
  for (const t of tasks) {
    if (!isQuestionTask(t)) {
      if (CHECK_KINDS.includes(t.kind) && t.state === "done") w.checksDone++;
      continue;
    }
    w.asked++;
    if (t.state === "done") w.answered++;
    else if (t.state === "awaiting-outcome") w.awaiting++;
    else if (t.state === "open" || t.state === "full" || t.state === "proposed" || t.state === "backlog") w.open++;
    else w.setAside++;
  }
  return w;
}


// ---------------------------------------------------------------- the funnel under the counters

/** How a bar segment is drawn. "carry" is the accent: the part the next row breaks down. Every part also has text. */
export type Tone = "carry" | "mid" | "low" | "hollow" | "crit";

export interface FunnelPart {
  key: string;
  n: number;
  text: string;
  tone: Tone;
}

export interface FunnelRow {
  key: string;
  /** The row's total and what it is a total of, e.g. 878 + "findings filed". */
  total: number;
  label: string;
  /** How this row follows from the accent part of the row above; empty for the first row. */
  from: string;
  parts: FunnelPart[];
}

export interface FunnelInput {
  work: WorkDone;
  nothingFound: number;
  /** Merged findings, by derived state. */
  findingStates: readonly string[];
  /** Verified severity of each accepted finding (null when the outcome carries none). */
  acceptedSeverities: readonly (string | null)[];
  /** States that count as "under review". */
  inReviewStates: readonly string[];
}

const SEVERITY_ROW: { key: string; tone: Tone }[] = [
  { key: "critical", tone: "crit" }, { key: "high", tone: "carry" }, { key: "medium", tone: "mid" }, { key: "low", tone: "low" }, { key: "informational", tone: "hollow" },
];

/**
 * Four rows, each breaking down the accent part of the row above: questions by where they stand, the records that
 * came back by kind, the findings by outcome, and the accepted findings by verified severity. Parts with a zero
 * count are left out, except the five severity levels; a row with a zero total is left out with everything under it.
 */
export function funnel(i: FunnelInput): FunnelRow[] {
  const count = (xs: readonly (string | null)[], pred: (x: string | null) => boolean) => xs.filter(pred).length;
  const findings = i.findingStates.length;
  const accepted = count(i.findingStates, (s) => s === "accepted");
  const inReview = count(i.findingStates, (s) => i.inReviewStates.includes(s ?? ""));
  const duplicate = count(i.findingStates, (s) => s === "duplicate");
  const refuted = count(i.findingStates, (s) => s === "refuted");
  const known = SEVERITY_ROW.map((r) => r.key);
  const rows: FunnelRow[] = [
    { key: "questions", total: i.work.asked, label: noun(i.work.asked, "question asked", "questions asked"), from: "", parts: [
      { key: "answered", n: i.work.answered, text: "answered", tone: "carry" },
      { key: "awaiting", n: i.work.awaiting, text: "answered, waiting for the outcome", tone: "mid" },
      { key: "open", n: i.work.open, text: "not answered yet", tone: "low" },
      { key: "set-aside", n: i.work.setAside, text: "set aside", tone: "hollow" },
    ] },
    { key: "records", total: findings + i.nothingFound, label: noun(findings + i.nothingFound, "record came back", "records came back"), from: "What the answers were", parts: [
      { key: "findings", n: findings, text: noun(findings, "finding: something is wrong", "findings: something is wrong"), tone: "carry" },
      { key: "nothing-found", n: i.nothingFound, text: "nothing found: looked, and it holds", tone: "mid" },
    ] },
    { key: "findings", total: findings, label: noun(findings, "finding filed", "findings filed"), from: "What happened to the findings", parts: [
      { key: "accepted", n: accepted, text: "accepted", tone: "carry" },
      { key: "in-review", n: inReview, text: "under review", tone: "mid" },
      { key: "duplicate", n: duplicate, text: noun(duplicate, "duplicate of an earlier finding", "duplicates of an earlier finding"), tone: "low" },
      { key: "refuted", n: refuted, text: "refuted", tone: "hollow" },
      { key: "other", n: findings - accepted - inReview - duplicate - refuted, text: "withdrawn or other", tone: "hollow" },
    ] },
    { key: "accepted", total: accepted, label: noun(accepted, "accepted finding", "accepted findings"), from: "How serious the accepted findings are", parts: [
      ...SEVERITY_ROW.map((r) => ({ key: r.key, n: count(i.acceptedSeverities, (s) => s === r.key), text: r.key, tone: r.tone })),
      { key: "unrated", n: count(i.acceptedSeverities, (s) => !known.includes(s ?? "")), text: "severity not settled", tone: "hollow" as Tone },
    ] },
  ];
  const out: FunnelRow[] = [];
  for (const r of rows) {
    if (r.total <= 0) break;
    // The severity row keeps its named levels at zero: "0 critical" is worth reading. They get text, not a segment.
    out.push({ ...r, parts: r.parts.filter((p) => p.n > 0 || (r.key === "accepted" && known.includes(p.key))) });
  }
  return out;
}

/**
 * Segment positions in a box `width` units wide: each part in proportion to its count, at least `min` units wide so
 * a small count stays visible, with `gap` units between neighbours. The parts always fill the box exactly.
 */
export function layoutBar(parts: readonly { n: number }[], width = 1000, gap = 2, min = 4): { x: number; w: number }[] {
  if (parts.length === 0) return [];
  if (parts.some((p) => p.n <= 0)) throw new Error("layoutBar: give only parts with a count above zero");
  const room = width - gap * (parts.length - 1);
  const total = parts.reduce((s, p) => s + p.n, 0) || 1;
  let w = parts.map((p) => Math.max(min, (p.n / total) * room));
  // Take what the minimum widths added back from the parts that can spare it.
  const over = w.reduce((s, v) => s + v, 0) - room;
  if (over > 0) {
    const spare = w.reduce((s, v) => s + Math.max(0, v - min), 0) || 1;
    w = w.map((v) => v - (Math.max(0, v - min) / spare) * over);
  }
  let x = 0;
  return w.map((v) => {
    const seg = { x: Math.round(x * 10) / 10, w: Math.round(v * 10) / 10 };
    x += v + gap;
    return seg;
  });
}

/** A part's share of its row as text: a whole percentage, or "under 1%" so a small part never reads as "0%". */
export function shareText(n: number, total: number): string {
  if (total <= 0) return "0%";
  const share = n / total;
  return n > 0 && share < 0.01 ? "under 1%" : `${Math.round(share * 100)}%`;
}
