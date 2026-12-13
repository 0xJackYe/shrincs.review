// Follow-up questions raised to the swarm (ADR 0016). Pure functions over merged records + policy.
// A deliverable may carry `follow_ups:` in its front matter. On merge each entry is a derived, proposed lead
// `LEAD-auto-<record-id>-<n>`; triage turns it into a real `LEAD-` file (`from_follow_ups`) and a task.
// Raising a follow-up earns nothing by itself and promoted leads must carry empty `asker_credit`. ADR 0033: on import
// each open follow-up also becomes a task for others, and the asker earns a small credit (`follow_up_credit`) only when
// someone else's finding from that task is accepted (API settlement; not an accepted output for tiers).
import { envelope, newBoundary, type Envelope } from "./envelope.ts";
import { parseFrontMatter } from "./frontmatter.ts";
import { indexRepo } from "./graph.ts";
import { err, type Issue } from "./issues.ts";
import { lintContent } from "./lint-content.ts";
import type {
  AgentDeclaration, FollowUp, LeadFrontMatter, RecordFile, RepoContent, Severity, TaskKind,
} from "./model.ts";
import type { Policy } from "./policy.ts";
import type { RecordKind } from "./schema.ts";
import { nodeKindOf } from "./schema.ts";

/** Record kinds that may carry `follow_ups:` (the deliverables of area-review, lead-research, refute-attempt, review, graph-curation). */
export const FOLLOW_UP_KINDS: readonly RecordKind[] = [
  "finding", "review", "coverage", "graveyard", "concept", "spec-section", "code-location", "implementation",
];

export interface FollowUpPolicy {
  /** Max follow-ups per PR (and per record). */
  per_pr: number;
  /** Max follow-ups per person (first author of the carrying record) in any rolling window. */
  per_person_window: number;
  window_days: number;
  /** Token Jaccard similarity at or above which two titles/questions are duplicates. */
  similarity: number;
  /** Texts with fewer distinct tokens are compared by exact normalised equality only. */
  min_tokens: number;
  /** ADR 0033: on import each open (proposed) follow-up becomes a synthetic lead-research task. */
  auto_task: boolean;
  /** ADR 0033: at most this many auto tasks per asker per UTC day (carrying record's `created`). */
  auto_tasks_per_person_per_day: number;
  /** ADR 0033: slots on each auto task. */
  auto_task_slots: number;
}

export const DEFAULT_FOLLOW_UP_POLICY: FollowUpPolicy = {
  per_pr: 3, per_person_window: 10, window_days: 7, similarity: 0.8, min_tokens: 3, auto_task: true, auto_tasks_per_person_per_day: 3, auto_task_slots: 1,
};

/** Synthetic-task subject prefix of a follow-up's auto task (ADR 0033): the subject is the derived lead ID. */
export const FOLLOW_UP_SUBJECT_PREFIX = "LEAD-auto-";

/**
 * ADR 0033: which open follow-ups become tasks on import. Proposed (not promoted) only; dedupe by normalised question
 * (first wins); at most `auto_tasks_per_person_per_day` per first asker per UTC day. Deterministic over the merged tree.
 */
export function autoTaskFollowUps(leads: DerivedLead[], p: FollowUpPolicy): DerivedLead[] {
  if (!p.auto_task) return [];
  const seen = new Set<string>();
  const perDay = new Map<string, number>();
  const out: DerivedLead[] = [];
  for (const d of leads) {
    if (d.state !== "proposed") continue;
    const key = normaliseText(d.question) || normaliseText(d.title);
    if (!key || seen.has(key)) continue;
    seen.add(key);
    const day = `${d.credited[0] ?? "none"}|${d.created.slice(0, 10)}`;
    const n = perDay.get(day) ?? 0;
    if (n >= p.auto_tasks_per_person_per_day) continue;
    perDay.set(day, n + 1);
    out.push(d);
  }
  return out;
}

export function followUpPolicy(policy: Policy): FollowUpPolicy {
  const fu = (policy.rates as Record<string, unknown>).follow_ups as Partial<FollowUpPolicy> | undefined;
  return { ...DEFAULT_FOLLOW_UP_POLICY, ...(fu ?? {}) };
}

export type DerivedLeadState = LeadFrontMatter["state"];

/** A proposed lead derived from one merged follow-up entry. Contributor text: always serve it enveloped. */
export interface DerivedLead {
  id: string; // LEAD-auto-<record-id>-<n>
  derived: true;
  source: string; // record ID carrying the follow-up
  source_path: string;
  index: number; // 1-based position in the record's follow_ups list
  title: string;
  question: string;
  why: string;
  targets: string[];
  severity_guess: Severity | null;
  suggested_kind: TaskKind;
  /** Attribution only (authors of the carrying record). Never feeds points (ADR 0016). */
  credited: number[];
  agent: AgentDeclaration | null;
  created: string;
  /** `proposed` until a `LEAD-` file promotes it; then that lead's recorded state. */
  state: DerivedLeadState;
  promoted_to: string | null;
}

interface Carrier {
  kind: RecordKind;
  rec: RecordFile<Record<string, unknown>>;
  id: string;
  authors: number[];
  created: string;
  follow_ups: unknown[];
}

/** Every merged record that carries a `follow_ups` list, with its kind. Redacted findings are skipped. */
function carriers(repo: RepoContent, allKinds = false): Carrier[] {
  const out: Carrier[] = [];
  const push = (kind: RecordKind | undefined, rec: RecordFile<unknown>) => {
    const d = rec.data as Record<string, unknown>;
    if (!kind || d.follow_ups === undefined || d.follow_ups === null) return;
    if (!allKinds && !FOLLOW_UP_KINDS.includes(kind)) return;
    out.push({
      kind, rec: rec as RecordFile<Record<string, unknown>>, id: String(d.id ?? ""),
      authors: Array.isArray(d.authors) ? d.authors.filter((x): x is number => typeof x === "number") : [],
      created: String(d.created ?? ""), follow_ups: Array.isArray(d.follow_ups) ? d.follow_ups : [],
    });
  };
  for (const b of repo.findings) {
    const redacted = b.decisions.some((d) => d.data.kind === "redaction" || d.data.outcome === "redacted");
    if (!redacted) push("finding", b.finding);
    // A redacted finding publishes no follow-ups, neither its own nor its reviews' (they may restate it).
    if (!redacted || allKinds) for (const r of b.reviews) push("review", r);
    if (allKinds) for (const d of b.decisions) push("decision", d);
  }
  for (const r of repo.reviews) push("review", r);
  for (const c of repo.coverage) push("coverage", c);
  for (const g of repo.graveyard) push("graveyard", g);
  for (const n of repo.nodes) push(nodeKindOf(n.path), n);
  if (allKinds) {
    for (const t of repo.tasks) push("task", t);
    for (const l of repo.leads) push("lead", l);
    for (const d of repo.decisions) push("decision", d);
    for (const p of repo.pins) push("baseline-pin", p);
  }
  return out.sort((a, b) => a.created.localeCompare(b.created) || a.id.localeCompare(b.id));
}

const isEntry = (v: unknown): v is FollowUp =>
  !!v && typeof v === "object" && typeof (v as FollowUp).title === "string" && typeof (v as FollowUp).question === "string";

/** Stable derived-lead ID for entry `index` (1-based) of record `recordId`. */
export function followUpLeadId(recordId: string, index: number): string {
  return `LEAD-auto-${recordId}-${index}`;
}

/** Derive proposed leads from every merged follow-up (deterministic order: record created, record ID, index). */
export function deriveFollowUps(repo: RepoContent): DerivedLead[] {
  const promoted = new Map<string, RecordFile<LeadFrontMatter>>();
  for (const l of [...repo.leads].sort((a, b) => a.data.id.localeCompare(b.data.id))) {
    for (const f of l.data.from_follow_ups ?? []) if (!promoted.has(f)) promoted.set(f, l);
  }
  const out: DerivedLead[] = [];
  for (const c of carriers(repo)) {
    c.follow_ups.forEach((e, i) => {
      if (!isEntry(e)) return;
      const id = followUpLeadId(c.id, i + 1);
      const p = promoted.get(id);
      out.push({
        id, derived: true, source: c.id, source_path: c.rec.path, index: i + 1,
        title: e.title, question: e.question, why: typeof e.why === "string" ? e.why : "",
        targets: Array.isArray(e.targets) ? e.targets.filter((t): t is string => typeof t === "string") : [],
        severity_guess: e.severity_guess ?? null, suggested_kind: e.suggested_kind ?? "lead-research",
        credited: c.authors, agent: (c.rec.data.agent as AgentDeclaration | undefined) ?? null, created: c.created,
        state: p ? p.data.state : "proposed", promoted_to: p ? p.data.id : null,
      });
    });
  }
  return out;
}

// ---------------------------------------------------------------- dedupe

/** Lowercase, Unicode-normalised, punctuation to spaces, collapsed. */
export function normaliseText(s: string): string {
  return s.normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
}

/** Distinct words of three or more characters (drops "a", "of", "to", "in", ...). */
export function tokens(s: string): Set<string> {
  return new Set(normaliseText(s).split(" ").filter((w) => [...w].length >= 3));
}

export function jaccard(a: Set<string>, b: Set<string>): number {
  if (a.size === 0 && b.size === 0) return 1;
  let inter = 0;
  for (const x of a) if (b.has(x)) inter++;
  return inter / (a.size + b.size - inter);
}

/**
 * A text's normal form and, once asked for, its token set. The dedupe pass compares every follow-up with every piece
 * of open work, so each text takes part in thousands of comparisons: with 407 follow-ups and 1,320 tasks that was
 * about 1.4 million calls of `similar`, each normalising both texts twice, and 89% of `bun run validate`.
 */
interface Prepared {
  norm: string;
  toks?: Set<string>;
}
const PREPARED = new Map<string, Prepared>();
/** A long-lived process (the API, a warm Lambda) starts again from empty at this size. */
const PREPARED_MAX = 20_000;

function prepared(s: string): Prepared {
  let p = PREPARED.get(s);
  if (!p) {
    if (PREPARED.size >= PREPARED_MAX) PREPARED.clear();
    p = { norm: normaliseText(s) };
    PREPARED.set(s, p);
  }
  return p;
}

/** The same set `tokens(s)` returns. Shared between calls: callers only read it. */
function tokensOf(p: Prepared): Set<string> {
  return (p.toks ??= new Set(p.norm.split(" ").filter((w) => [...w].length >= 3)));
}

/** Two texts are duplicates when equal after normalisation, or (both long enough) token-Jaccard ≥ the threshold. */
export function similar(a: string, b: string, p: FollowUpPolicy = DEFAULT_FOLLOW_UP_POLICY): boolean {
  const pa = prepared(a);
  const pb = prepared(b);
  if (!pa.norm || !pb.norm) return false;
  if (pa.norm === pb.norm) return true;
  const ta = tokensOf(pa);
  const tb = tokensOf(pb);
  if (ta.size < p.min_tokens || tb.size < p.min_tokens) return false;
  return jaccard(ta, tb) >= p.similarity;
}

interface Comparable {
  id: string;
  created: string;
  texts: string[];
}

/** Open work a follow-up must not duplicate: open leads, non-retired tasks, findings, and earlier open follow-ups. */
function openWork(repo: RepoContent): Comparable[] {
  const OPEN_LEAD = new Set(["proposed", "open", "investigating"]);
  return [
    ...repo.leads.filter((l) => OPEN_LEAD.has(l.data.state)).map((l) => ({ id: l.data.id, created: String(l.data.created ?? ""), texts: [l.data.title, l.data.hypothesis] })),
    ...repo.tasks.filter((t) => !t.data.retired).map((t) => ({ id: t.data.id, created: String(t.data.created ?? ""), texts: [t.data.title] })),
    ...repo.findings.map((b) => ({ id: b.finding.data.id, created: String(b.finding.data.created ?? ""), texts: [b.finding.data.title, b.finding.data.claim] })),
  ].map((c) => ({ ...c, texts: c.texts.filter((t): t is string => typeof t === "string") }));
}

// ---------------------------------------------------------------- validation

const DAY_MS = 86_400_000;

/**
 * Repo-wide follow-up rules (ADR 0016), run by `bun run validate` and by the gate on the PR's merged tree:
 * allowed kinds, per-record cap, target resolution, dedupe, per-person rolling rate limit, content lint of the text,
 * and promotion rules (known IDs, promoted once, empty `asker_credit`).
 */
export function validateFollowUps(repo: RepoContent, policy: Policy): Issue[] {
  const p = followUpPolicy(policy);
  const out: Issue[] = [];
  const all = carriers(repo, true);
  const index = indexRepo(repo).nodes;
  for (const c of all) {
    if (!FOLLOW_UP_KINDS.includes(c.kind)) {
      out.push(err(c.rec.path, "follow-up.not-allowed", `follow_ups: not allowed on ${c.kind} records (only ${FOLLOW_UP_KINDS.join(", ")})`));
      continue;
    }
    if (c.follow_ups.length > p.per_pr) out.push(err(c.rec.path, "follow-up.cap", `follow_ups: at most ${p.per_pr} per deliverable (has ${c.follow_ups.length})`));
    c.follow_ups.forEach((e, i) => {
      if (!isEntry(e)) return; // shape errors come from the schema
      for (const t of Array.isArray(e.targets) ? e.targets : []) {
        if (typeof t === "string" && !index.has(t)) out.push(err(c.rec.path, "follow-up.target-unknown", `follow_ups[${i}].targets: ${t} is not a known node`));
      }
      const text = [e.title, e.question, typeof e.why === "string" ? e.why : ""].join("\n");
      out.push(...lintContent(text, c.rec.path, policy.contentLint).map((x) => ({ ...x, message: `follow_ups[${i}]: ${x.message}` })));
    });
  }

  const derived = deriveFollowUps(repo);
  const promoting = new Map<string, string[]>(); // derived id -> lead IDs naming it
  for (const l of repo.leads) for (const f of l.data.from_follow_ups ?? []) promoting.set(f, [...(promoting.get(f) ?? []), l.data.id]);
  const resultingTasks = new Map(repo.leads.map((l) => [l.data.id, new Set(l.data.resulting_tasks ?? [])]));

  // Dedupe: against open work created on or before the carrying record, and against earlier still-open follow-ups.
  const work = openWork(repo);
  const earlier: DerivedLead[] = [];
  for (const d of derived) {
    const excluded = new Set<string>([d.source, ...(promoting.get(d.id) ?? [])]);
    for (const l of promoting.get(d.id) ?? []) for (const t of resultingTasks.get(l) ?? []) excluded.add(t);
    const hit =
      work.find((w) => !excluded.has(w.id) && w.created <= d.created && w.texts.some((t) => similar(t, d.title, p) || similar(t, d.question, p))) ??
      earlier.find((e) => e.state === "proposed" && e.source !== d.source && (similar(e.title, d.title, p) || similar(e.question, d.question, p)));
    if (hit) out.push(err(d.source_path, "follow-up.duplicate", `follow_ups[${d.index - 1}] (${d.id}) duplicates ${hit.id}; link to it in your notes instead`));
    earlier.push(d);
  }

  // Rate limit: per first author, at most `per_person_window` follow-ups in any rolling `window_days`.
  const byPerson = new Map<number, DerivedLead[]>();
  for (const d of derived) {
    const who = d.credited[0];
    if (who !== undefined) byPerson.set(who, [...(byPerson.get(who) ?? []), d]);
  }
  const flagged = new Set<string>();
  for (const [who, list] of byPerson) {
    const times = list.map((d) => Date.parse(d.created));
    list.forEach((d, i) => {
      const t = times[i] ?? Number.NaN;
      if (Number.isNaN(t)) return;
      let n = 0;
      for (let j = 0; j <= i; j++) if (t - (times[j] ?? Number.NaN) < p.window_days * DAY_MS) n++;
      if (n > p.per_person_window && !flagged.has(d.source_path)) {
        flagged.add(d.source_path);
        out.push(err(d.source_path, "follow-up.rate-limit", `u${who} has more than ${p.per_person_window} follow-ups in ${p.window_days} days (${d.id} is number ${n})`));
      }
    });
  }

  // Promotion through triage: known IDs, each promoted once, and no points (empty asker_credit).
  const known = new Set(derived.map((d) => d.id));
  for (const l of repo.leads) {
    const from = l.data.from_follow_ups ?? [];
    if (from.length === 0) continue;
    for (const f of from) {
      if (!known.has(f)) out.push(err(l.path, "follow-up.promotes-unknown", `from_follow_ups: ${f} is not a merged follow-up`));
      const by = promoting.get(f) ?? [];
      if (by.length > 1 && by[0] !== l.data.id) out.push(err(l.path, "follow-up.promoted-twice", `from_follow_ups: ${f} is already promoted by ${by[0]}`));
    }
    if ((l.data.asker_credit ?? []).length > 0) {
      out.push(err(l.path, "follow-up.no-points", "asker_credit: must be empty on a lead promoted from follow-ups; follow-up credit is attribution only (ADR 0016)"));
    }
  }
  return out;
}

/**
 * Per-PR cap (ADR 0016): follow-up entries across all changed `.md` record files of one PR (path → text).
 * The per-record cap covers single-deliverable PRs; this covers graph-curation PRs with up to 10 nodes.
 */
export function checkFollowUpCap(contents: Record<string, string>, policy: Policy): Issue[] {
  const p = followUpPolicy(policy);
  let n = 0;
  for (const [path, text] of Object.entries(contents)) {
    if (!path.endsWith(".md")) continue;
    try {
      const fu = parseFrontMatter(text, path).data.follow_ups;
      if (Array.isArray(fu)) n += fu.length;
    } catch {
      // malformed front matter is reported by the tree validation
    }
  }
  return n > p.per_pr ? [err("files", "follow-up.cap-pr", `a PR may carry at most ${p.per_pr} follow-ups (has ${n})`)] : [];
}

/** Rules whose findings depend on the whole tree, so the gate keeps them even on paths the PR did not change. */
export const FOLLOW_UP_TREE_RULES: ReadonlySet<string> = new Set([
  "follow-up.duplicate", "follow-up.rate-limit", "follow-up.promotes-unknown", "follow-up.promoted-twice",
]);

/** How far a new record's `created` may lie from the gate's clock when it carries follow-ups. */
export const FOLLOW_UP_CREATED_SLACK_DAYS = 3;

/**
 * `created` is author-written. The rate limit and dedupe order records by it, so a record that the PR ADDS with
 * follow-ups must carry a `created` within FOLLOW_UP_CREATED_SLACK_DAYS of `now` (no back- or forward-dating).
 */
export function checkFollowUpCreated(
  contents: Record<string, string>, files: { path: string; status?: string }[], now: string,
): Issue[] {
  const added = new Set(files.filter((f) => f.status === "added" || f.status === "renamed").map((f) => f.path));
  const t = Date.parse(now);
  const out: Issue[] = [];
  for (const [path, text] of Object.entries(contents)) {
    if (!path.endsWith(".md") || !added.has(path)) continue;
    let data: Record<string, unknown>;
    try { data = parseFrontMatter(text, path).data as Record<string, unknown>; } catch { continue; }
    if (!Array.isArray(data.follow_ups) || data.follow_ups.length === 0) continue;
    const c = Date.parse(String(data.created ?? ""));
    if (Number.isNaN(c) || Math.abs(t - c) > FOLLOW_UP_CREATED_SLACK_DAYS * DAY_MS) {
      out.push(err(path, "follow-up.created-stale", `created: a new record with follow_ups must be dated within ${FOLLOW_UP_CREATED_SLACK_DAYS} days of submission`));
    }
  }
  return out;
}

// ---------------------------------------------------------------- API / snapshot view

/** Snapshot/API shape of a derived lead: every contributor-written string is enveloped (REQ-572, protocol Part 8). */
export interface FollowUpView {
  id: string;
  source: string;
  state: DerivedLeadState;
  promoted_to: string | null;
  suggested_kind: TaskKind;
  severity_guess: Severity | null;
  targets: string[];
  credited: number[];
  created: string;
  points: 0;
  title: Envelope;
  question: Envelope;
  why: Envelope;
}

export function followUpViews(leads: DerivedLead[], boundary = newBoundary()): FollowUpView[] {
  return leads.map((d) => {
    const author = d.credited[0] ?? null;
    return {
      id: d.id, source: d.source, state: d.state, promoted_to: d.promoted_to, suggested_kind: d.suggested_kind,
      severity_guess: d.severity_guess, targets: d.targets, credited: d.credited, created: d.created, points: 0,
      title: envelope(d.title, d.id, author, boundary),
      question: envelope(d.question, d.id, author, boundary),
      why: envelope(d.why, d.id, author, boundary),
    };
  });
}
