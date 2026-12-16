// The data of the Atlas pages, computed once per build from the Knowledge Atlas (lib/atlas.ts) and the records
// (lib/data.ts): the four area summaries, every topic in the Atlas order, and each topic page's complete lists.
// Every number on the pages comes from here; nothing is hard-coded. The words and orderings are in lib/atlas-view.ts.
import { followUpPolicy, type Stratum, type TopicCluster } from "@shrincs/checker";
import { knowledgeAtlas, recordHref } from "./atlas.ts";
import {
  AREAS,
  AREA_NAME,
  SUBAREA_NAME,
  compareTopics,
  emptySev,
  findingGroup,
  fromSevRecord,
  heldTitle,
  isCore,
  otherKind,
  ownSubarea,
  SEVERITIES,
  type OtherCounts,
  type SevVector,
} from "./atlas-view.ts";
import { askedQuestions, followUps, outcomes, policy, repo, taskById } from "./data.ts";
import { readingNotes } from "./reading-notes.ts";

const SUPPORT = new Set(["valid", "valid-narrower"]);
const REFUTE = new Set(["invalid", "not-reproducible", "out-of-scope", "trivial"]);
const sevIndex = (s: string | null | undefined) => Math.max(0, SEVERITIES.indexOf((s ?? "informational") as (typeof SEVERITIES)[number]));

// ---------------------------------------------------------------- topics of the Atlas list

export interface AtlasTopic {
  id: string;
  slug: string;
  title: string;
  area: Stratum;
  /** The topic's own sub-area, or null when its sub-layer belongs to another area. */
  sub: string | null;
  /** Accepted findings by severity. */
  acc: SevVector;
  /** Findings under review by severity (the finder's claim until the review settles it). */
  rev: SevVector;
  review: number;
  held: number;
  /** Findings that are neither accepted nor under review (refuted, duplicate, withdrawn). */
  other: number;
  /** The same findings by kind. */
  otherBy: OtherCounts;
  findingIds: string[];
}

function toAtlasTopic(t: TopicCluster): AtlasTopic {
  const rev = emptySev();
  const otherBy: OtherCounts = { refuted: 0, duplicate: 0, withdrawn: 0, closed: 0 };
  for (const id of t.finding_ids) {
    const r = knowledgeAtlas.records.get(id);
    if (!r) continue;
    const group = findingGroup(r.state);
    if (group === "review") rev[sevIndex(r.severity)]++;
    else if (group === "other") otherBy[otherKind(r.state)]++;
  }
  return {
    id: t.id,
    slug: t.slug,
    title: t.title,
    area: t.stratum,
    sub: ownSubarea(t.stratum, t.sublayer),
    acc: fromSevRecord(t.counts.severities_accepted),
    rev,
    review: t.counts.breaks_in_review,
    held: t.counts.holds_active,
    other: t.counts.breaks_refuted_or_other,
    otherBy,
    findingIds: t.finding_ids,
  };
}

const allTopics: AtlasTopic[] = AREAS.flatMap((s) => knowledgeAtlas.strata[s].topic_ids)
  .map((id) => knowledgeAtlas.topics.get(id))
  .filter((t): t is TopicCluster => !!t)
  .map(toAtlasTopic)
  .sort(compareTopics);

const sum = (v: readonly number[]) => v.reduce((x, y) => x + y, 0);
const accepted = (t: AtlasTopic) => sum(t.acc);

/** Topics with at least one accepted or under-review finding, most serious first, core areas first. */
export const listedTopics: AtlasTopic[] = allTopics.filter((t) => accepted(t) + t.review > 0);
/** Topics with no finding at all and at least one check held: core first, then most checks held. */
export const checksOnlyTopics: AtlasTopic[] = allTopics
  .filter((t) => t.findingIds.length === 0 && t.held > 0)
  .sort((a, b) => Number(isCore(b.area)) - Number(isCore(a.area)) || b.held - a.held || a.title.localeCompare(b.title) || a.slug.localeCompare(b.slug));
/** Topics whose findings were all refuted, duplicates or withdrawn: every finding stays reachable from the Atlas. */
export const refutedOnlyTopics: AtlasTopic[] = allTopics
  .filter((t) => t.findingIds.length > 0 && accepted(t) + t.review === 0)
  .sort((a, b) => Number(isCore(b.area)) - Number(isCore(a.area)) || b.other - a.other || b.held - a.held || a.title.localeCompare(b.title));

/** The kinds of finding (refuted, duplicate, withdrawn, closed) in a list of topics, summed: names the refuted-only fold. */
export function otherKindsOf(topics: readonly AtlasTopic[]): OtherCounts {
  const c: OtherCounts = { refuted: 0, duplicate: 0, withdrawn: 0, closed: 0 };
  for (const t of topics) for (const k of Object.keys(c) as (keyof OtherCounts)[]) c[k] += t.otherBy[k];
  return c;
}

/** The sub-areas the filter offers for an area: the area's own, each used by at least one listed topic of that area. */
export function subareaOptions(topics: readonly AtlasTopic[], area: Stratum): { id: string; name: string }[] {
  const used = new Set(topics.filter((t) => t.area === area && t.sub).map((t) => t.sub!));
  return Object.keys(SUBAREA_NAME).filter((id) => used.has(id)).map((id) => ({ id, name: SUBAREA_NAME[id]! }));
}

// ---------------------------------------------------------------- the four areas

export interface AreaSummary {
  id: Stratum;
  name: string;
  accepted: number;
  acc: SevVector;
  review: number;
  held: number;
  /** Topics of the area with findings (the listed ones). */
  listed: number;
  /** The area's most serious topics: the first of the area in the Atlas order. */
  top: AtlasTopic[];
}

export const areaSummaries: AreaSummary[] = AREAS.map((s) => {
  const c = knowledgeAtlas.strata[s].counts;
  const listed = listedTopics.filter((t) => t.area === s);
  return {
    id: s,
    name: AREA_NAME[s],
    accepted: c.findings_accepted,
    acc: fromSevRecord(c.severities_accepted),
    review: c.findings_in_review,
    held: c.graveyard_active_holds,
    listed: listed.length,
    top: listed.slice(0, s === "auxiliary-apps" ? 5 : 4),
  };
});

// ---------------------------------------------------------------- one topic page

/** How many leads (follow-up questions) one piece of work may carry: the checker's cap (policy/rates.yaml follow_ups). */
export const leadsPerWork: number = followUpPolicy(policy).per_pr;

export interface RecordRow {
  id: string;
  href: string;
  title: string;
}
export interface FindingRowView extends RecordRow {
  state: string;
  severity: string;
  /** True when the severity is still the finder's claim. */
  claimed: boolean;
  agree: number;
  reviews: number;
}
export interface HeldRowView extends RecordRow {
  agree: number;
  reviews: number;
}
export interface TaskRowView extends RecordRow {
  slots: number;
  active: number;
  fulfilled: number;
  state: string;
}
export interface LeadRowView extends RecordRow {
  state: string;
}
export interface QuestionRowView extends RecordRow {
  date: string;
  done: boolean;
}
export interface TopicPage {
  accepted: FindingRowView[];
  review: FindingRowView[];
  other: FindingRowView[];
  held: HeldRowView[];
  tasks: TaskRowView[];
  leads: LeadRowView[];
  questions: QuestionRowView[];
  anchors: number;
}

const bundleById = new Map(repo.findings.map((b) => [b.finding.data.id, b]));
const objectReviews = new Map<string, { verdict: string }[]>();
for (const r of repo.reviews) {
  const list = objectReviews.get(r.data.subject) ?? [];
  list.push({ verdict: String(r.data.verdict ?? "") });
  objectReviews.set(r.data.subject, list);
}
const leadById = new Map(followUps.map((l) => [l.id, l]));
const questionsByTarget = new Map<string, typeof askedQuestions>();
const questionsByTask = new Map<string, typeof askedQuestions>();
for (const x of askedQuestions) {
  for (const t of new Set(x.q.targets)) questionsByTarget.set(t, [...(questionsByTarget.get(t) ?? []), x]);
  if (x.q.task) questionsByTask.set(x.q.task, [...(questionsByTask.get(x.q.task) ?? []), x]);
}

function findingRow(id: string): FindingRowView | null {
  const r = knowledgeAtlas.records.get(id);
  if (!r) return null;
  const b = bundleById.get(id);
  const o = outcomes.get(id);
  const reviews = b?.reviews ?? [];
  const group = findingGroup(r.state);
  const agree =
    group === "other"
      ? r.state === "duplicate"
        ? reviews.filter((v) => v.data.verdict === "duplicate-of").length
        : reviews.filter((v) => REFUTE.has(String(v.data.verdict))).length
      : reviews.filter((v) => SUPPORT.has(String(v.data.verdict))).length;
  return {
    id,
    href: recordHref(id),
    title: readingNotes.get(id)?.plainTitle ?? r.title,
    state: r.state,
    severity: r.severity ?? "informational",
    claimed: group === "review" && !o?.verified_severity,
    agree,
    reviews: reviews.length,
  };
}

/** Everything filed against a topic, complete: no list is cut. */
export function topicPage(t: TopicCluster): TopicPage {
  const findings = t.finding_ids.map(findingRow).filter((r): r is FindingRowView => !!r);
  const bySevThenId = (a: FindingRowView, b: FindingRowView) => sevIndex(a.severity) - sevIndex(b.severity) || a.id.localeCompare(b.id);
  const held = [...t.hold_ids].sort().map((id): HeldRowView => {
    const reviews = objectReviews.get(id) ?? [];
    return {
      id,
      href: recordHref(id),
      title: heldTitle(knowledgeAtlas.records.get(id)?.title ?? id),
      agree: reviews.filter((v) => SUPPORT.has(v.verdict)).length,
      reviews: reviews.length,
    };
  });
  const tasks = t.open_task_ids.map((id): TaskRowView => {
    const live = taskById.get(id);
    const rec = knowledgeAtlas.records.get(id);
    return {
      id,
      href: recordHref(id),
      title: live?.title ?? rec?.title ?? id,
      slots: live?.slots ?? 1,
      active: live?.active ?? 0,
      fulfilled: live?.fulfilled ?? 0,
      state: live?.state ?? rec?.state ?? "open",
    };
  });
  const leads = [...t.follow_up_ids].sort().map((id): LeadRowView => {
    const l = leadById.get(id);
    return { id, href: recordHref(id), title: l?.title ?? knowledgeAtlas.records.get(id)?.title ?? id, state: l?.state ?? "proposed" };
  });
  // Questions people asked: every question that names one of the topic's anchor records, or whose task belongs to it.
  const asked = new Map<string, (typeof askedQuestions)[number]>();
  for (const a of t.anchors) for (const x of questionsByTarget.get(a) ?? []) asked.set(x.q.id, x);
  for (const task of t.task_ids) for (const x of questionsByTask.get(task) ?? []) asked.set(x.q.id, x);
  const questions = [...asked.values()]
    .sort((a, b) => (a.q.at < b.q.at ? 1 : a.q.at > b.q.at ? -1 : b.q.id.localeCompare(a.q.id)))
    .map((x): QuestionRowView => ({
      id: x.q.id,
      href: recordHref(x.q.id),
      title: x.title || x.q.id,
      date: x.q.at.slice(0, 10),
      done: x.q.task_state === "done",
    }));
  return {
    accepted: findings.filter((f) => findingGroup(f.state) === "accepted").sort(bySevThenId),
    review: findings.filter((f) => findingGroup(f.state) === "review").sort(bySevThenId),
    other: findings.filter((f) => findingGroup(f.state) === "other").sort((a, b) => a.id.localeCompare(b.id)),
    held,
    tasks,
    leads,
    questions,
    anchors: t.anchors.length,
  };
}
