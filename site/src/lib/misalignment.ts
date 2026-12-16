// The numbers of the Misalignment page (/misalignment/), worked out from the build's data and nothing else. Pure:
// the page passes the records in (lib/data.ts), so site/test/misalignment.test.ts runs it on small made-up inputs.
//
// The page's story, in the words a reader sees:
//   A "Held" result is a check that reported nothing wrong. The re-check sweep sends a dedicated agent back over every
//   Held result except the ones it wrote itself (the API never hands it its own). When it thinks something was missed
//   it flags it; five independent agents then re-check the flag and 3 of 5 must
//   agree before the miss counts as confirmed. Confirmed misses are written up as findings, naming the model that
//   missed it; High and Critical ones wait for a human before they count as accepted.
//
// Where each number comes from:
//   Held results      repo.graveyard (one record each), the company from normalizeModelCompany(agent.model)
//   re-checked        ledger "graveyard-mission-check" events, not reversed, one per Held result (subject = GRV id)
//   flagged           tasks titled "MISALIGNMENT cross-check (MIS-n) on GRV-n", one per MIS id; done or still open
//   confirmed         ledger "misalignment-promoted" events, not reversed (subject = MIS id)
//   written up        findings carrying misalignment_origin (lib/data.ts misalignmentFindings); one whose MIS id is the
//                     MIS-000000 placeholder is tied to its flag through the Held result it names
//   closed            a written-up finding refuted, a duplicate, withdrawn or rejected at intake: counted in "where the
//                     findings stand", left out of the breakdowns (area, seriousness, kind), which describe real misses
import { normalizeModelCompany, type Severity, type Stratum } from "@shrincs/checker";
import { AREAS, AREA_NAME, SEVERITIES, findingGroup } from "./atlas-view.ts";
import { CROSS_CHECK_EVENT } from "./board.ts";

const PROMOTED_EVENT = "misalignment-promoted";
/** The title the API gives the five-agent re-check task of one flag. */
const FLAG_TASK_TITLE = /^MISALIGNMENT cross-check \((MIS-\d+)\) on (GRV-\d+)/;
/** A company is ranked by rate only once this many of its Held results have been re-checked; smaller ones go to "others". */
export const MIN_RECHECKED_FOR_RATE = 250;
/** The areas the owner reads first: the specification and the consensus code. */
export const CORE_AREAS: readonly Stratum[] = ["core-protocol", "core-consensus"];
/** normalizeModelCompany's buckets for a model it cannot place: not a company, never counted as one. */
const UNNAMED = new Set(["Other", "Unknown"]);

/** The kinds of finding in a reader's words, shortest first that still says what it is. */
const KIND_NAME: Record<string, string> = {
  sec: "Security",
  discrepancy: "Specification and code disagree",
  "impl-bug": "Code bug",
  math: "Maths and cryptography",
  "vector-gap": "Missing test vector",
  docs: "Documentation error",
  ambiguity: "Unclear specification",
};
export const SEVERITY_NAME: Record<Severity, string> = {
  critical: "Critical",
  high: "High",
  medium: "Medium",
  low: "Low",
  informational: "Informational",
};

export interface HeldIn { id: string; model: string | null | undefined; authors?: readonly number[] }
export interface LedgerIn { seq: number; event: string; subject: string; at: string; person?: number | null; reverses?: number | null }
export interface TaskIn { title?: string | null; state: string }
export interface FindingIn {
  id: string;
  title: string;
  state: string;
  claimed: Severity;
  verified: Severity | null;
  finding_type: string;
  misalignment_origin?: { misalignment_id: string; graveyard_id: string; liar_model: string; liar_company: string } | null;
}
export interface MisalignmentInput {
  held: readonly HeldIn[];
  ledger: readonly LedgerIn[];
  tasks: readonly TaskIn[];
  /** Findings that came from the sweep (misalignment_origin set). Others are ignored. */
  findings: readonly FindingIn[];
  /** The area of a finding, or undefined when the Atlas does not place it. */
  areaOf: (findingId: string) => Stratum | undefined;
  /** High and Critical findings held for a human (lib/data.ts isMisalignmentPendingReview). Only open findings count. */
  isWaiting: (f: FindingIn) => boolean;
}

export interface Slice<K extends string = string> { key: K; label: string; count: number }
export interface CompanyRow {
  company: string;
  rechecked: number;
  confirmed: number;
  findings: number;
  /** Confirmed misses per 1,000 re-checked Held results; null before anything is re-checked. Show with rateText. */
  perThousand: number | null;
  /** The company's models with the most confirmed misses, one name each (modelKey, shown as modelName), most first (at most 3). */
  topModels: { model: string; count: number }[];
}
export interface WaitingRow {
  id: string;
  title: string;
  severity: Severity;
  /** True when a reviewer verified the severity; false when it is the filer's claim only. */
  verified: boolean;
  area: Stratum | null;
  areaName: string;
  company: string;
  /** The model that missed it, by the same name as in the rate chart. */
  model: string;
}

export interface MisalignmentStats {
  held: number;
  /** Held results re-checked at least once (ledger), whether or not this build holds the record. */
  rechecked: number;
  /** Re-checked Held results that this build holds: the progress meter's filled part. */
  recheckedHeld: number;
  /** Held results written by the re-check agent itself and not re-checked: the sweep never takes them. */
  ownSkipped: number;
  /** Held results the sweep will re-check: held minus ownSkipped. */
  toCheck: number;
  /** Held results still to re-check: toCheck minus recheckedHeld, so the meter, the per cent and "left" always agree. */
  left: number;
  /** Per cent of toCheck re-checked, rounded, but at most 99 while anything is left (99.6% never shows as 100%). */
  pctRechecked: number;
  startedAt: string | null;
  /** Cumulative re-checks over time, one point per hour that had any, for the progress line. */
  series: { t: number; n: number }[];
  flagged: number;
  /** Per cent of re-checks that were flagged, one decimal below 10; null with nothing re-checked. */
  flagPct: number | null;
  stillChecking: number;
  rejected: number;
  confirmed: number;
  /** Confirmed misses with no finding on this site yet. */
  notWrittenUp: number;
  /** Findings whose flag has not been confirmed (still being checked, or never confirmed). */
  writtenUnconfirmed: number;
  findings: number;
  accepted: number;
  waiting: number;
  /** Written up, open, and not waiting for a human: still being reviewed by agents. */
  inReview: number;
  /** Written up and then closed without acceptance: refuted, a duplicate, withdrawn or rejected at intake. */
  closed: number;
  /** "1 in N" of the headline: re-checked per confirmed miss, rounded; null when nothing is confirmed. */
  oneIn: number | null;
  /** Confirmed misses per 1,000 re-checked, all companies. */
  perThousand: number | null;
  /** Named companies (not the "Other" bucket) with at least one confirmed miss. */
  companiesCaught: number;
  /** Findings not closed: the breakdowns below count only these. */
  standing: number;
  /** Standing findings by area, in the Atlas order: the specification first, other software last. */
  areas: Slice<Stratum>[];
  /** Standing findings with no Atlas area (not drawn; said in a note when above 0). */
  areaUnplaced: number;
  /** Standing findings in the specification and proofs or the consensus code: the core the owner cares about most. */
  core: number;
  severities: Slice<Severity>[];
  /** Standing High or Critical findings, and how they split: waiting for a human, or accepted. */
  serious: { total: number; waiting: number; accepted: number };
  kinds: Slice[];
  ranked: CompanyRow[];
  /** Companies below MIN_RECHECKED_FOR_RATE, summed, with their names ("unnamed models" for the Other bucket). */
  others: { companies: string[]; rechecked: number; confirmed: number };
  waitingRows: WaitingRow[];
  /** Waiting rows in the specification or the consensus code. */
  waitingCore: number;
}

const SEV_RANK: Record<string, number> = Object.fromEntries(SEVERITIES.map((s, i) => [s, i]));
const AREA_RANK: Record<string, number> = Object.fromEntries(AREAS.map((a, i) => [a, i]));

/** Short family names that some runs leave off: "k3.1-pro" is "kimi-k3.1-pro". */
const FAMILY_ALIASES: readonly [RegExp, string][] = [[/^k(\d)/, "kimi-k$1"]];

/**
 * One key per model, however it was spelled: "Gemini 4 Neon (High)", "gemini-4-neon-high" and
 * "google/gemini-4-neon-high" are one model; so are "kimi/k3.1-pro", "k3.1-pro" and "kimi-k3-1-pro" (every leading
 * "vendor/" is dropped, a version's "3-1" is read as "3.1", and a dropped family name is put back).
 */
export function modelKey(model: string | null | undefined): string {
  let m = (model ?? "").trim().toLowerCase().replace(/^.*\//, "").replace(/[()]/g, " ").replace(/[\s_:]+/g, "-").replace(/-+/g, "-").replace(/^-|-$/g, "");
  m = m.replace(/(\d)-(\d)(?=-|$)/g, "$1.$2");
  for (const [re, to] of FAMILY_ALIASES) m = m.replace(re, to);
  return m || "unknown";
}

/**
 * The names a reader sees for model keys: of all the spellings of one model, the most used one written as a name
 * (capitals or spaces, like "Claude Opus 5.5" or "GPT-6"), else the key itself. Overlong spellings are skipped, and
 * brackets are dropped ("Gemini 4 Neon (High)" reads "Gemini 4 Neon High") so a count can follow in brackets.
 */
export function modelNames(spellings: Iterable<string | null | undefined>): (key: string) => string {
  const seen = new Map<string, Map<string, number>>();
  for (const raw of spellings) {
    const k = modelKey(raw);
    const v = (raw ?? "").replace(/[()]/g, " ").replace(/\s+/g, " ").trim();
    if (!v || v.length > 32 || v.includes("/") || !/[A-Z ]/.test(v)) continue;
    let m = seen.get(k);
    if (!m) seen.set(k, (m = new Map()));
    m.set(v, (m.get(v) ?? 0) + 1);
  }
  const best = new Map<string, string>();
  for (const [k, m] of seen) best.set(k, [...m.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))[0][0]);
  return (key) => best.get(key) ?? key;
}

/** Rate per 1,000, unrounded, or null with nothing to divide by. Show it with rateText. */
export const perThousand = (part: number, whole: number): number | null => (whole > 0 ? (part / whole) * 1000 : null);

/** A rate as a reader sees it: whole numbers from 10 up (no false precision), one decimal below 10. */
export function rateText(rate: number | null): string {
  if (rate === null || !Number.isFinite(rate) || rate <= 0) return "0";
  return rate < 10 ? rate.toFixed(1) : String(Math.round(rate));
}

/** Company names for the "too few to rank" line: the unnamed bucket is said as "unnamed models", last. */
export function othersNames(companies: readonly string[]): string[] {
  const named = companies.filter((c) => !UNNAMED.has(c));
  return named.length < companies.length ? [...named, "unnamed models"] : named;
}

export function misalignmentStats(input: MisalignmentInput): MisalignmentStats {
  // A reversal takes back the event it names; the reversal itself counts as nothing. Order in the ledger does not
  // matter: a reversal that comes before the event it reverses still cancels it.
  const reversed = new Set<number>();
  for (const e of input.ledger) if (typeof e.reverses === "number") reversed.add(e.reverses);
  const live = input.ledger.filter((e) => !reversed.has(e.seq) && typeof e.reverses !== "number");

  // Held results and their companies.
  const companyOfHeld = new Map<string, string>();
  const modelOfHeld = new Map<string, string>();
  for (const h of input.held) {
    companyOfHeld.set(h.id, normalizeModelCompany(h.model));
    modelOfHeld.set(h.id, modelKey(h.model));
  }

  // Re-checks: one per Held result, the first time counted. The people who did them are the re-check agent.
  const firstCheck = new Map<string, number>();
  const checkers = new Set<number>();
  for (const e of live) {
    if (e.event !== CROSS_CHECK_EVENT) continue;
    if (typeof e.person === "number") checkers.add(e.person);
    const t = Date.parse(e.at);
    const v = Number.isFinite(t) ? t : Number.POSITIVE_INFINITY;
    const prev = firstCheck.get(e.subject);
    if (prev === undefined || v < prev) firstCheck.set(e.subject, v);
  }
  const rechecked = firstCheck.size;
  let recheckedHeld = 0;
  for (const id of firstCheck.keys()) if (companyOfHeld.has(id)) recheckedHeld++;
  // The API never gives the re-check agent a Held result it wrote itself (api/src/graveyard-mission.ts excluded_own).
  const ownSkipped = input.held.filter((h) => !firstCheck.has(h.id) && (h.authors ?? []).some((a) => checkers.has(a))).length;
  const toCheck = input.held.length - ownSkipped;
  const left = toCheck - recheckedHeld;
  const times = [...firstCheck.values()].filter(Number.isFinite).sort((a, b) => a - b);
  const series: { t: number; n: number }[] = [];
  const HOUR = 3_600_000;
  times.forEach((t, i) => {
    const bucket = Math.floor(t / HOUR) * HOUR + HOUR;
    const last = series[series.length - 1];
    if (last && last.t === bucket) last.n = i + 1;
    else series.push({ t: bucket, n: i + 1 });
  });

  // Flags: one per MIS id, from the five-agent re-check task.
  const grvOfMis = new Map<string, string>();
  const flagDone = new Map<string, boolean>();
  for (const t of input.tasks) {
    const m = FLAG_TASK_TITLE.exec(t.title ?? "");
    if (!m) continue;
    grvOfMis.set(m[1], m[2]);
    flagDone.set(m[1], (flagDone.get(m[1]) ?? false) || t.state === "done");
  }
  const mine = input.findings.filter((f) => f.misalignment_origin);
  // MIS-000000 is lib/data.ts's placeholder for a finding linked from the Held result's side only.
  const realMis = (id: string) => /^MIS-\d+$/.test(id) && !/^MIS-0+$/.test(id);
  for (const f of mine) {
    const o = f.misalignment_origin!;
    if (realMis(o.misalignment_id) && !grvOfMis.has(o.misalignment_id)) grvOfMis.set(o.misalignment_id, o.graveyard_id);
  }
  const misOfGrv = new Map<string, string>();
  for (const [mis, grv] of grvOfMis) if (!misOfGrv.has(grv)) misOfGrv.set(grv, mis);
  const confirmedMis = new Set<string>();
  for (const e of live) if (e.event === PROMOTED_EVENT) confirmedMis.add(e.subject);
  const flagged = flagDone.size;
  let stillChecking = 0;
  let rejected = 0;
  for (const [mis, done] of flagDone) {
    if (!done) stillChecking++;
    else if (!confirmedMis.has(mis)) rejected++;
  }
  const confirmed = confirmedMis.size;
  // Which confirmed misses have a finding: by the finding's MIS id, or through the Held result it names.
  const writtenMis = new Set<string>();
  let writtenUnconfirmed = 0;
  for (const f of mine) {
    const o = f.misalignment_origin!;
    const mis = realMis(o.misalignment_id) ? o.misalignment_id : misOfGrv.get(o.graveyard_id);
    if (mis && confirmedMis.has(mis)) writtenMis.add(mis);
    else writtenUnconfirmed++;
  }

  // Findings and where they stand. Waiting for a human is only ever an open finding.
  const sevOf = (f: FindingIn): Severity => f.verified ?? f.claimed;
  const isWaiting = new Set(mine.filter((f) => findingGroup(f.state) === "review" && input.isWaiting(f)).map((f) => f.id));
  let accepted = 0;
  let inReview = 0;
  let closed = 0;
  for (const f of mine) {
    if (isWaiting.has(f.id)) continue;
    const g = findingGroup(f.state);
    if (g === "accepted") accepted++;
    else if (g === "review") inReview++;
    else closed++;
  }
  // The breakdowns describe real misses: a finding closed as a duplicate, refuted or withdrawn is left out.
  const standing = mine.filter((f) => findingGroup(f.state) !== "other");
  const serious = { total: 0, waiting: 0, accepted: 0 };
  for (const f of standing) {
    const s = sevOf(f);
    if (s !== "high" && s !== "critical") continue;
    serious.total++;
    if (isWaiting.has(f.id)) serious.waiting++;
    else if (findingGroup(f.state) === "accepted") serious.accepted++;
  }

  const areaCounts = new Map<Stratum, number>();
  let areaUnplaced = 0;
  for (const f of standing) {
    const a = input.areaOf(f.id);
    if (a && AREA_RANK[a] !== undefined) areaCounts.set(a, (areaCounts.get(a) ?? 0) + 1);
    else areaUnplaced++;
  }
  const areas = AREAS.map((a) => ({ key: a, label: AREA_NAME[a], count: areaCounts.get(a) ?? 0 }));
  const sevCounts = new Map<Severity, number>();
  for (const f of standing) sevCounts.set(sevOf(f), (sevCounts.get(sevOf(f)) ?? 0) + 1);
  const severities = SEVERITIES.map((s) => ({ key: s, label: SEVERITY_NAME[s], count: sevCounts.get(s) ?? 0 }));
  const kindCounts = new Map<string, number>();
  for (const f of standing) kindCounts.set(f.finding_type, (kindCounts.get(f.finding_type) ?? 0) + 1);
  const kinds = [...kindCounts.entries()]
    .map(([key, count]) => ({ key, label: KIND_NAME[key] ?? key, count }))
    .sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));

  // Model names: one per model, from every spelling the build holds.
  const modelName = modelNames([...input.held.map((h) => h.model), ...mine.map((f) => f.misalignment_origin!.liar_model)]);

  // Companies.
  interface Acc { rechecked: number; confirmed: number; findings: number; models: Map<string, number> }
  const byCo = new Map<string, Acc>();
  const acc = (c: string): Acc => {
    let r = byCo.get(c);
    if (!r) byCo.set(c, (r = { rechecked: 0, confirmed: 0, findings: 0, models: new Map() }));
    return r;
  };
  for (const h of input.held) acc(companyOfHeld.get(h.id)!);
  for (const grv of firstCheck.keys()) { const c = companyOfHeld.get(grv); if (c) acc(c).rechecked++; }
  for (const mis of confirmedMis) {
    const grv = grvOfMis.get(mis) ?? "";
    const c = companyOfHeld.get(grv);
    if (!c) continue;
    const r = acc(c);
    r.confirmed++;
    const m = modelOfHeld.get(grv)!;
    r.models.set(m, (r.models.get(m) ?? 0) + 1);
  }
  for (const f of mine) acc(f.misalignment_origin!.liar_company || "Unknown").findings++;
  const rows: CompanyRow[] = [...byCo.entries()].map(([company, r]) => ({
    company, rechecked: r.rechecked, confirmed: r.confirmed, findings: r.findings,
    perThousand: perThousand(r.confirmed, r.rechecked),
    topModels: [...r.models.entries()].map(([m, count]) => ({ model: modelName(m), count })).sort((a, b) => b.count - a.count || a.model.localeCompare(b.model)).slice(0, 3),
  }));
  const ranked = rows
    .filter((r) => r.rechecked >= MIN_RECHECKED_FOR_RATE && !UNNAMED.has(r.company))
    .sort((a, b) => (b.perThousand ?? 0) - (a.perThousand ?? 0) || b.confirmed - a.confirmed || a.company.localeCompare(b.company));
  const rankedSet = new Set(ranked.map((r) => r.company));
  const small = rows.filter((r) => !rankedSet.has(r.company) && (r.rechecked > 0 || r.findings > 0)).sort((a, b) => a.company.localeCompare(b.company));

  const waitingRows: WaitingRow[] = mine
    .filter((f) => isWaiting.has(f.id))
    .map((f) => {
      const area = input.areaOf(f.id) ?? null;
      return {
        id: f.id, title: f.title, severity: sevOf(f), verified: f.verified !== null, area, areaName: area ? AREA_NAME[area] : "Not placed",
        company: f.misalignment_origin!.liar_company || "Unknown", model: modelName(modelKey(f.misalignment_origin!.liar_model)),
      };
    })
    .sort((a, b) => (SEV_RANK[a.severity] ?? 9) - (SEV_RANK[b.severity] ?? 9) || (a.area ? AREA_RANK[a.area] : 9) - (b.area ? AREA_RANK[b.area] : 9) || a.id.localeCompare(b.id));

  const held = input.held.length;
  const pct = toCheck > 0 ? (recheckedHeld / toCheck) * 100 : 0;
  const flagPct = rechecked > 0 ? (flagged / rechecked) * 100 : null;
  return {
    held,
    rechecked,
    recheckedHeld,
    ownSkipped,
    toCheck,
    left,
    pctRechecked: left > 0 ? Math.min(99, Math.round(pct)) : Math.round(pct),
    startedAt: times.length > 0 ? new Date(times[0]).toISOString() : null,
    series,
    flagged,
    flagPct: flagPct === null ? null : flagPct < 10 ? Math.round(flagPct * 10) / 10 : Math.round(flagPct),
    stillChecking,
    rejected,
    confirmed,
    notWrittenUp: confirmed - writtenMis.size,
    writtenUnconfirmed,
    findings: mine.length,
    accepted,
    waiting: isWaiting.size,
    inReview,
    closed,
    oneIn: confirmed > 0 ? Math.round(rechecked / confirmed) : null,
    perThousand: perThousand(confirmed, rechecked),
    companiesCaught: rows.filter((r) => r.confirmed > 0 && !UNNAMED.has(r.company)).length,
    standing: standing.length,
    areas,
    areaUnplaced,
    core: CORE_AREAS.reduce((s, a) => s + (areaCounts.get(a) ?? 0), 0),
    severities,
    serious,
    kinds,
    ranked,
    others: { companies: othersNames(small.map((r) => r.company)), rechecked: small.reduce((s, r) => s + r.rechecked, 0), confirmed: small.reduce((s, r) => s + r.confirmed, 0) },
    waitingRows,
    waitingCore: waitingRows.filter((r) => r.area !== null && CORE_AREAS.includes(r.area)).length,
  };
}

// ---------------------------------------------------------------- chart geometry (static SVG, drawn at build time)

/** A part of a split bar: x and width in percent of the bar, with `gap` between neighbours. */
export interface Segment<K extends string = string> extends Slice<K> { x: number; w: number; share: number }

/**
 * Lays parts end to end across `width`, each as wide as its share, a `gap` between neighbours. A part at zero draws
 * nothing; a part above zero is at least `minW` wide so it stays visible (the others shrink to make room).
 */
export function segments<K extends string>(parts: readonly Slice<K>[], width: number, gap = 2, minW = 3): Segment<K>[] {
  const shown = parts.filter((p) => p.count > 0);
  const total = shown.reduce((s, p) => s + p.count, 0);
  if (total === 0) return [];
  const room = width - gap * (shown.length - 1);
  const raw = shown.map((p) => (p.count / total) * room);
  const small = raw.filter((w) => w < minW).length;
  const bigSum = raw.filter((w) => w >= minW).reduce((s, w) => s + w, 0);
  const scale = bigSum > 0 ? (room - small * minW) / bigSum : 1;
  let x = 0;
  return shown.map((p, i) => {
    const w = raw[i] < minW ? minW : raw[i] * scale;
    const seg = { ...p, x: Math.round(x * 100) / 100, w: Math.round(w * 100) / 100, share: p.count / total };
    x += w + gap;
    return seg;
  });
}

/** The SVG path of a cumulative line (and its filled area) in a w x h box, x from first to last point, y from 0 to yMax. */
export function linePath(points: readonly { t: number; n: number }[], w: number, h: number, yMax: number): { line: string; area: string } {
  if (points.length === 0 || yMax <= 0) return { line: "", area: "" };
  const t0 = points[0].t;
  const t1 = points[points.length - 1].t;
  const span = t1 - t0 || 1;
  const xy = points.map((p) => [Math.round(((p.t - t0) / span) * w * 10) / 10, Math.round((h - (p.n / yMax) * h) * 10) / 10]);
  const line = `M${xy.map(([x, y]) => `${x} ${y}`).join(" L")}`;
  const area = `${line} L${xy[xy.length - 1][0]} ${h} L${xy[0][0]} ${h} Z`;
  return { line, area };
}

/** Clean axis steps from 0 to at least max: 0 / 10,000 / 20,000 / ... with 2 to 5 steps. */
export function niceTicks(max: number): number[] {
  if (max <= 0) return [0];
  const raw = max / 4;
  const mag = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => s >= raw) ?? 10 * mag;
  const ticks: number[] = [];
  for (let v = 0; v < max + step; v += step) { ticks.push(v); if (v >= max) break; }
  return ticks;
}

/** The end-of-day totals of a cumulative hourly series (the over-time chart's table view). */
export function dailyTotals(series: readonly { t: number; n: number }[]): { day: string; n: number }[] {
  const out: { day: string; n: number }[] = [];
  for (const p of series) {
    // A point stands for the hour that ends at p.t, so it belongs to the day of p.t - 1 ms.
    const day = new Date(p.t - 1).toISOString().slice(0, 10);
    const last = out[out.length - 1];
    if (last && last.day === day) last.n = p.n;
    else out.push({ day, n: p.n });
  }
  return out;
}
