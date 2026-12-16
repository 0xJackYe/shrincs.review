// Pure Per-Pin Errata Overlay & Implementer Dossier aggregation over preloaded repo & derived finding data.
// Kept free of `data.ts` top-level I/O so unit tests run in O(1) milliseconds.
import {
  buildPinMap,
  pinKeyOf,
  type FindingState,
  type PinFrontMatter,
  type PinRef,
  type RepoContent,
  type Severity,
  type SnapshotImplementerEntry,
} from "@shrincs/checker";

export type FixStatus = "reported" | "implementer-context" | "addressed-upstream" | "verified-fixed";
export type CommitMatch = "exact-commit" | "older-commit";

export const SEVERITY_RANK: Readonly<Record<Severity, number>> = {
  informational: 0,
  low: 1,
  medium: 2,
  high: 3,
  critical: 4,
};

export const FIX_STATUS_LABELS: Readonly<Record<FixStatus, string>> = {
  reported: "Reported",
  "implementer-context": "Implementer context",
  "addressed-upstream": "Addressed upstream",
  "verified-fixed": "Verified fixed",
};

export interface SpecVersionChainEntry {
  commit: string;
  date?: string;
  label?: string;
  used_by?: string[];
  commits_behind_r1?: number;
}

export interface SpecVersionsDoc {
  baseline?: string;
  repo?: string;
  chain?: SpecVersionChainEntry[];
}

export interface ErrataFindingInput {
  id: string;
  title: string;
  finding_type: string;
  state: FindingState;
  claimed: Severity;
  verified: Severity | null;
  provisional?: boolean;
  summary?: string;
  claim?: string;
  plainTitle?: string;
  plainSummary?: string;
  pins: PinRef[];
  targets: string[];
  evidence: string[];
  created?: string;
  updated?: string;
}

export interface ErrataLinkRef {
  label: string;
  other: string;
}

export interface ErrataDossierSummary {
  id: string;
  title: string;
  summary: string;
  focus_entry: string;
  sources: string[];
  targets: string[];
  pins: string[];
  canonical_pins: string[];
  created: string;
  updated: string;
  authors: number[];
  path: string;
}

export interface ErrataProofChip {
  id: string;
  status: string | null;
}

export interface ErrataEntry {
  id: string;
  title: string;
  plain_title: string | null;
  summary: string;
  state: FindingState;
  provisional: boolean;
  is_accepted: boolean;
  severity: Severity;
  verified_severity: Severity | null;
  claimed_severity: Severity;
  finding_type: string;
  fix_status: FixStatus;
  source_pin: string;
  canonical_pin: string;
  commit_match: CommitMatch;
  source_commit: string;
  canonical_commit: string;
  commits_behind: number | null;
  path: string;
  lines: string | null;
  line_start: number | null;
  line_end: number | null;
  symbol: string | null;
  permalink: string | null;
  vectors: string[];
  proofs: ErrataProofChip[];
  evidence: string[];
}

export interface ErrataFileGroup {
  path: string;
  entries: ErrataEntry[];
  accepted_count: number;
  in_review_count: number;
  unaddressed_count: number;
}

export interface PinErrata {
  pin: PinFrontMatter;
  files: ErrataFileGroup[];
  dossiers: ErrataDossierSummary[];
  counts: {
    total: number;
    accepted: number;
    in_review: number;
    unaddressed: number;
    addressed_or_fixed: number;
    exact_commit: number;
    older_commit: number;
    files: number;
    dossiers: number;
  };
}

export interface ErrataBuildInput {
  repo: Pick<RepoContent, "baselineCurrent" | "pins" | "nodes">;
  activePins: readonly PinFrontMatter[];
  findings: readonly ErrataFindingInput[];
  specVersions?: SpecVersionsDoc | null;
  outgoing: (id: string) => Map<string, ErrataLinkRef[]>;
  backlinks: (id: string) => Map<string, ErrataLinkRef[]>;
  implementerEntriesFor: (subject: string) => SnapshotImplementerEntry[];
  fixStatus: (entries: SnapshotImplementerEntry[]) => FixStatus;
  proofStatus?: (id: string) => { label: string } | null;
}

const INCLUDED_IN_REVIEW_STATES = new Set<FindingState>([
  "in-review",
  "contested",
  "escalated-review",
  "maintainer-decision",
  "reopened",
]);

const VALID_REPO_RE = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;
const VALID_COMMIT_RE = /^[0-9a-f]{40}(?:[0-9a-f]{24})?$/;

/** Parse a pin line range string (`"126-160"` or `"42"`) into numeric bounds. */
export function parseLineRange(lines?: string | null): { start: number | null; end: number | null } {
  if (typeof lines !== "string") return { start: null, end: null };
  const m = /^(\d+)(?:-(\d+))?$/.exec(lines.trim());
  if (!m) return { start: null, end: null };
  const a = Number.parseInt(m[1]!, 10);
  const b = m[2] !== undefined ? Number.parseInt(m[2], 10) : a;
  if (!Number.isSafeInteger(a) || !Number.isSafeInteger(b) || a < 1) return { start: null, end: null };
  return a <= b ? { start: a, end: b } : { start: b, end: a };
}

/** Format a line range for human display (`L126–160`, `L42`, or `file`). */
export function formatLineRange(start: number | null, end: number | null): string {
  if (start === null) return "file";
  if (end === null || end === start) return `L${start}`;
  return `L${start}–${end}`;
}

/** Build a commit-pinned read-only GitHub blob permalink (never emits `owner/repo#n`). */
export function buildGitHubPermalink(
  repo: string,
  commit: string,
  path: string,
  start: number | null,
  end: number | null,
): string | null {
  if (!VALID_REPO_RE.test(repo) || !VALID_COMMIT_RE.test(commit)) return null;
  const clean = path.trim().replace(/^\.\/+/, "");
  if (!clean || clean.startsWith("/") || clean.includes("\\") || clean.split("/").includes("..")) return null;
  const encodedPath = clean.split("/").map((seg) => encodeURIComponent(seg)).join("/");
  const anchor = start === null ? "" : end !== null && end > start ? `#L${start}-L${end}` : `#L${start}`;
  return `https://github.com/${repo}/blob/${commit}/${encodedPath}${anchor}`;
}

function collectLinkedIds(
  findingId: string,
  prefix: string,
  outgoing: (id: string) => Map<string, ErrataLinkRef[]>,
  backlinks: (id: string) => Map<string, ErrataLinkRef[]>,
): string[] {
  const out = new Set<string>();
  for (const list of outgoing(findingId).values()) {
    for (const ref of list) if (ref.other.startsWith(prefix)) out.add(ref.other);
  }
  for (const list of backlinks(findingId).values()) {
    for (const ref of list) if (ref.other.startsWith(prefix)) out.add(ref.other);
  }
  return [...out].sort();
}

interface ActivePinLookup {
  byId: Map<string, PinFrontMatter>;
  byRepoCommit: Map<string, PinFrontMatter[]>;
  byKey: Map<string, PinFrontMatter>;
  byRepo: Map<string, PinFrontMatter[]>;
}

function buildActivePinLookup(activePins: readonly PinFrontMatter[]): ActivePinLookup {
  const byId = new Map<string, PinFrontMatter>();
  const byRepoCommit = new Map<string, PinFrontMatter[]>();
  const byKey = new Map<string, PinFrontMatter>();
  const byRepo = new Map<string, PinFrontMatter[]>();
  for (const p of activePins) {
    byId.set(p.id, p);
    byKey.set(p.key, p);
    const rcKey = `${p.repo}\0${p.commit}`;
    const rcList = byRepoCommit.get(rcKey);
    if (rcList) rcList.push(p);
    else byRepoCommit.set(rcKey, [p]);
    const rList = byRepo.get(p.repo);
    if (rList) rList.push(p);
    else byRepo.set(p.repo, [p]);
  }
  return { byId, byRepoCommit, byKey, byRepo };
}

function pickBestActiveCandidate(candidates: readonly PinFrontMatter[], source: PinFrontMatter, path?: string): PinFrontMatter {
  if (candidates.length === 1) return candidates[0]!;
  const sameKey = candidates.find((c) => c.key === source.key);
  if (sameKey) return sameKey;
  if (path) {
    const hasPath = candidates.find((c) => c.paths && Object.hasOwn(c.paths, path));
    if (hasPath) return hasPath;
  }
  if (source.lane) {
    const sameLane = candidates.find((c) => c.lane === source.lane);
    if (sameLane) return sameLane;
  }
  return candidates[0]!;
}

function resolveCanonicalPin(
  pinId: string,
  pinMap: ReturnType<typeof buildPinMap>,
  active: ActivePinLookup,
  path?: string,
): { canonical: PinFrontMatter; source: PinFrontMatter | null; commitMatch: CommitMatch } | null {
  const directActive = active.byId.get(pinId);
  if (directActive) {
    return { canonical: directActive, source: directActive, commitMatch: "exact-commit" };
  }
  const source = pinMap.get(pinId)?.data ?? null;
  if (source) {
    // 1. Exact (repo, commit) match takes priority over key so re-keyed pins (e.g. PIN-R1-bip-pr -> PIN-R4-bip)
    //    map to the exact repository and commit.
    const rcMatches = active.byRepoCommit.get(`${source.repo}\0${source.commit}`);
    if (rcMatches && rcMatches.length > 0) {
      const canonical = pickBestActiveCandidate(rcMatches, source, path);
      return { canonical, source, commitMatch: "exact-commit" };
    }
  }
  const key = source?.key ?? pinKeyOf(pinId);
  const byKey = active.byKey.get(key);
  if (byKey && (!source || source.repo === byKey.repo)) {
    const exact = source !== null && source.repo === byKey.repo && source.commit === byKey.commit;
    return { canonical: byKey, source, commitMatch: exact ? "exact-commit" : "older-commit" };
  }
  if (source) {
    // 2. If the historical pin's key moved to a different repo (e.g. PIN-R1-bip on SHRINCS/shrincs-bip vs
    //    PIN-R4-bip on SHRINCS/bips), map to the active pin tracking the same repository (e.g. PIN-R4-bip-src).
    const repoMatches = active.byRepo.get(source.repo);
    if (repoMatches && repoMatches.length > 0) {
      const canonical = pickBestActiveCandidate(repoMatches, source, path);
      return { canonical, source, commitMatch: canonical.commit === source.commit ? "exact-commit" : "older-commit" };
    }
  }
  if (!byKey) return null;
  return { canonical: byKey, source, commitMatch: "older-commit" };
}

function commitsBehindBetween(
  sourceCommit: string,
  canonicalCommit: string,
  specVersions: SpecVersionsDoc | null | undefined,
): number | null {
  if (!specVersions?.chain || sourceCommit === canonicalCommit) return sourceCommit === canonicalCommit ? 0 : null;
  const byCommit = new Map(specVersions.chain.map((c) => [c.commit, c]));
  const src = byCommit.get(sourceCommit);
  const dst = byCommit.get(canonicalCommit);
  if (
    src &&
    dst &&
    typeof src.commits_behind_r1 === "number" &&
    typeof dst.commits_behind_r1 === "number"
  ) {
    return Math.max(0, src.commits_behind_r1 - dst.commits_behind_r1);
  }
  return null;
}

/** Extract all `web/dossiers/DOS-*.md` records from `repo.nodes`, sorted newest first. */
export function collectImplementerDossiers(
  repo: Pick<RepoContent, "pins" | "nodes">,
  activePins: readonly PinFrontMatter[],
): ErrataDossierSummary[] {
  const pinMap = buildPinMap(repo.pins.map((p) => p.data));
  const activeLookup = buildActivePinLookup(activePins);
  const out: ErrataDossierSummary[] = [];

  for (const n of repo.nodes) {
    if (n.data.type !== "implementer-dossier") continue;
    const d = n.data as unknown as Record<string, unknown>;
    const rawPins = Array.isArray(d.pins)
      ? (d.pins as { pin?: unknown }[]).map((p) => (typeof p?.pin === "string" ? p.pin : "")).filter(Boolean)
      : [];
    const canonicalPins = new Set<string>();
    for (const pid of rawPins) {
      const resolved = resolveCanonicalPin(pid, pinMap, activeLookup);
      if (resolved) canonicalPins.add(resolved.canonical.id);
    }
    const sources = Array.isArray(d.sources) ? (d.sources as unknown[]).filter((x): x is string => typeof x === "string") : [];
    const targets = Array.isArray(d.targets) ? (d.targets as unknown[]).filter((x): x is string => typeof x === "string") : [];
    for (const t of targets) {
      if (t.startsWith("PIN-")) {
        const resolved = resolveCanonicalPin(t, pinMap, activeLookup);
        if (resolved) canonicalPins.add(resolved.canonical.id);
      }
    }
    out.push({
      id: String(d.id ?? ""),
      title: String(d.title ?? d.id ?? ""),
      summary: String(d.summary ?? ""),
      focus_entry: String(d.focus_entry ?? ""),
      sources,
      targets,
      pins: [...new Set(rawPins)],
      canonical_pins: [...canonicalPins].sort(),
      created: String(d.created ?? ""),
      updated: String(d.updated ?? d.created ?? ""),
      authors: Array.isArray(d.authors) ? (d.authors as unknown[]).filter((a): a is number => typeof a === "number") : [],
      path: n.path,
    });
  }
  return out.sort((a, b) => b.updated.localeCompare(a.updated) || b.id.localeCompare(a.id));
}

/** Build the complete Per-Pin Errata overlay map keyed by active baseline pin ID. */
export function buildErrataIndex(input: ErrataBuildInput): {
  byPin: Map<string, PinErrata>;
  list: PinErrata[];
  dossiers: ErrataDossierSummary[];
} {
  const pinMap = buildPinMap(input.repo.pins.map((p) => p.data));
  const activeLookup = buildActivePinLookup(input.activePins);
  const dossiers = collectImplementerDossiers(input.repo, input.activePins);
  const dossiersByPin = new Map<string, ErrataDossierSummary[]>();
  for (const dos of dossiers) {
    for (const pid of dos.canonical_pins) {
      let arr = dossiersByPin.get(pid);
      if (!arr) {
        arr = [];
        dossiersByPin.set(pid, arr);
      }
      arr.push(dos);
    }
  }

  const entriesByPinFile = new Map<string, Map<string, ErrataEntry[]>>();
  const seenKeys = new Set<string>();

  for (const f of input.findings) {
    const isAccepted = f.state === "accepted";
    const isInReview = INCLUDED_IN_REVIEW_STATES.has(f.state);
    if (!isAccepted && !isInReview) continue;
    if (!f.pins.length) continue;
    const isProvisional = isInReview && Boolean(f.provisional);

    const fix = input.fixStatus(input.implementerEntriesFor(f.id));
    const vectors = collectLinkedIds(f.id, "TVS-", input.outgoing, input.backlinks);
    const proofIds = collectLinkedIds(f.id, "PRF-", input.outgoing, input.backlinks);
    const proofs: ErrataProofChip[] = proofIds.map((id) => ({
      id,
      status: input.proofStatus?.(id)?.label ?? null,
    }));
    const severity: Severity = f.verified ?? f.claimed;
    const summary = (f.plainSummary ?? f.summary ?? f.claim ?? f.title).trim();

    for (const ref of f.pins) {
      if (!ref?.pin || !ref?.path) continue;
      const resolved = resolveCanonicalPin(ref.pin, pinMap, activeLookup, ref.path);
      if (!resolved) continue;

      const { canonical, source, commitMatch } = resolved;
      const { start, end } = parseLineRange(ref.lines);
      const dedupeKey = `${canonical.id}\0${ref.path}\0${f.id}\0${start ?? ""}-${end ?? ""}`;
      if (seenKeys.has(dedupeKey)) continue;
      seenKeys.add(dedupeKey);

      const linkPin = source ?? canonical;
      const permalink = buildGitHubPermalink(linkPin.repo, linkPin.commit, ref.path, start, end);
      const commitsBehind = commitsBehindBetween(linkPin.commit, canonical.commit, input.specVersions);

      const entry: ErrataEntry = {
        id: f.id,
        title: f.title,
        plain_title: f.plainTitle ?? null,
        summary,
        state: f.state,
        provisional: isProvisional,
        is_accepted: isAccepted,
        severity,
        verified_severity: f.verified,
        claimed_severity: f.claimed,
        finding_type: f.finding_type,
        fix_status: fix,
        source_pin: ref.pin,
        canonical_pin: canonical.id,
        commit_match: commitMatch,
        source_commit: linkPin.commit,
        canonical_commit: canonical.commit,
        commits_behind: commitsBehind,
        path: ref.path,
        lines: ref.lines ?? null,
        line_start: start,
        line_end: end,
        symbol: ref.symbol ?? null,
        permalink,
        vectors,
        proofs,
        evidence: f.evidence,
      };

      let fileMap = entriesByPinFile.get(canonical.id);
      if (!fileMap) {
        fileMap = new Map();
        entriesByPinFile.set(canonical.id, fileMap);
      }
      let arr = fileMap.get(ref.path);
      if (!arr) {
        arr = [];
        fileMap.set(ref.path, arr);
      }
      arr.push(entry);
    }
  }

  const byPin = new Map<string, PinErrata>();
  for (const pin of input.activePins) {
    const fileMap = entriesByPinFile.get(pin.id) ?? new Map<string, ErrataEntry[]>();
    const files: ErrataFileGroup[] = [];
    let accepted = 0;
    let inReview = 0;
    let unaddressed = 0;
    let addressedOrFixed = 0;
    let exactCommit = 0;
    let olderCommit = 0;

    for (const path of [...fileMap.keys()].sort((a, b) => a.localeCompare(b))) {
      const entries = (fileMap.get(path) ?? []).sort(
        (a, b) =>
          (a.line_start ?? Number.MAX_SAFE_INTEGER) - (b.line_start ?? Number.MAX_SAFE_INTEGER) ||
          (a.line_end ?? Number.MAX_SAFE_INTEGER) - (b.line_end ?? Number.MAX_SAFE_INTEGER) ||
          SEVERITY_RANK[b.severity] - SEVERITY_RANK[a.severity] ||
          a.id.localeCompare(b.id),
      );
      let fAccepted = 0;
      let fInReview = 0;
      let fUnaddressed = 0;
      for (const e of entries) {
        if (e.is_accepted) {
          fAccepted += 1;
          accepted += 1;
          if (e.fix_status === "reported" || e.fix_status === "implementer-context") {
            fUnaddressed += 1;
            unaddressed += 1;
          } else {
            addressedOrFixed += 1;
          }
          if (e.commit_match === "exact-commit") exactCommit += 1;
          else olderCommit += 1;
        } else {
          fInReview += 1;
          inReview += 1;
        }
      }
      files.push({
        path,
        entries,
        accepted_count: fAccepted,
        in_review_count: fInReview,
        unaddressed_count: fUnaddressed,
      });
    }

    const pinDossiers = dossiersByPin.get(pin.id) ?? [];
    byPin.set(pin.id, {
      pin,
      files,
      dossiers: pinDossiers,
      counts: {
        total: accepted + inReview,
        accepted,
        in_review: inReview,
        unaddressed,
        addressed_or_fixed: addressedOrFixed,
        exact_commit: exactCommit,
        older_commit: olderCommit,
        files: files.length,
        dossiers: pinDossiers.length,
      },
    });
  }

  const list = [...byPin.values()].sort(
    (a, b) =>
      b.counts.accepted - a.counts.accepted ||
      b.counts.in_review - a.counts.in_review ||
      a.pin.key.localeCompare(b.pin.key),
  );
  return { byPin, list, dossiers };
}

/**
 * Stratified O(1) pin sampler for `SITE_SAMPLE_ROUTES=1` verification builds.
 * Keeps up to 4 pins prioritizing `bip`, `libshrincs`, `net-node`, `net-wallet` when present,
 * or all pins when the fixture has `<= 4`.
 */
export function sampleErrataPins(all: readonly PinErrata[], max = 4): PinErrata[] {
  if (all.length <= max) return [...all];
  const preferredKeys = ["bip", "libshrincs", "net-node", "net-wallet"];
  const picked = new Map<string, PinErrata>();
  for (const key of preferredKeys) {
    if (picked.size >= max) break;
    const hit = all.find((p) => p.pin.key === key);
    if (hit) picked.set(hit.pin.id, hit);
  }
  for (const p of all) {
    if (picked.size >= max) break;
    picked.set(p.pin.id, p);
  }
  return [...picked.values()];
}

/** Machine-readable JSON payload for `/errata/[pin].json`. */
export function renderErrataJson(errata: PinErrata, generatedAt: string): Record<string, unknown> {
  return {
    schema: "shrincs-errata/1",
    generated_at: generatedAt,
    baseline: errata.pin.baseline,
    pin: {
      id: errata.pin.id,
      key: errata.pin.key,
      title: errata.pin.title,
      role: errata.pin.role,
      lane: errata.pin.lane ?? null,
      repo: errata.pin.repo,
      commit: errata.pin.commit,
      bip_window: errata.pin.bip_window,
      date_pinned: errata.pin.date_pinned,
    },
    counts: errata.counts,
    dossiers: errata.dossiers.map((d) => ({
      id: d.id,
      title: d.title,
      focus_entry: d.focus_entry,
      sources: d.sources,
      updated: d.updated,
      href: `/node/${d.id}/`,
    })),
    files: errata.files.map((f) => ({
      path: f.path,
      accepted_count: f.accepted_count,
      in_review_count: f.in_review_count,
      unaddressed_count: f.unaddressed_count,
      entries: f.entries,
    })),
  };
}

/**
 * Clean Markdown upstream errata checklist for `/errata/[pin].md`.
 * Lists accepted findings grouped by file path and line range; respects Protocol F5 (never emits `owner/repo#n`).
 */
export function renderErrataMarkdown(errata: PinErrata, siteOrigin: string, opts: { includeInReview?: boolean } = {}): string {
  const origin = siteOrigin.replace(/\/+$/, "");
  const includeInReview = opts.includeInReview === true;
  const lines: string[] = [
    `# Errata for ${errata.pin.id} (${errata.pin.title})`,
    "",
    `- **Repository:** \`${errata.pin.repo}\``,
    `- **Pinned commit:** \`${errata.pin.commit}\``,
    `- **Baseline:** ${errata.pin.baseline}`,
    `- **Accepted findings:** ${errata.counts.accepted} (${errata.counts.unaddressed} unaddressed, ${errata.counts.addressed_or_fixed} addressed/fixed)`,
    `- **Web view:** ${origin}/errata/${errata.pin.id}/`,
    `- **Machine JSON:** ${origin}/errata/${errata.pin.id}.json`,
    "",
  ];

  const matchingFiles = errata.files
    .map((f) => ({
      path: f.path,
      entries: f.entries.filter((e) => e.is_accepted || includeInReview),
    }))
    .filter((f) => f.entries.length > 0);

  if (matchingFiles.length === 0) {
    lines.push("No accepted errata entries are recorded against this pin yet.", "");
  } else {
    for (const f of matchingFiles) {
      lines.push(`## \`${f.path}\``, "");
      for (const e of f.entries) {
        const checked = e.fix_status === "addressed-upstream" || e.fix_status === "verified-fixed" ? "x" : " ";
        const range = formatLineRange(e.line_start, e.line_end);
        const drift = e.commit_match === "older-commit"
          ? ` · older pin \`${e.source_pin}\` (\`${e.source_commit.slice(0, 10)}\`)`
          : " · exact commit";
        const heading = e.plain_title ?? e.title;
        lines.push(`- [${checked}] **${e.id}** (${range} · \`${e.severity}\` · \`${e.finding_type}\` · ${FIX_STATUS_LABELS[e.fix_status]}${drift}): ${heading}`);
        if (e.summary && e.summary !== heading) {
          lines.push(`  - Summary: ${e.summary.replace(/\s+/g, " ")}`);
        }
        const refs: string[] = [`Finding: ${origin}/findings/${e.id}/`];
        if (e.permalink) refs.push(`Pinned source: ${e.permalink}`);
        if (e.vectors.length > 0) refs.push(`Vectors: ${e.vectors.join(", ")}`);
        if (e.proofs.length > 0) refs.push(`Proofs: ${e.proofs.map((p) => (p.status ? `${p.id} (${p.status})` : p.id)).join(", ")}`);
        if (e.evidence.length > 0) refs.push(`Evidence: ${e.evidence.join(", ")}`);
        lines.push(`  - ${refs.join(" | ")}`);
      }
      lines.push("");
    }
  }

  if (errata.dossiers.length > 0) {
    lines.push("## Related Implementer Dossiers", "");
    for (const d of errata.dossiers) {
      lines.push(`- **${d.id}** (focus \`${d.focus_entry}\`): ${d.title} — ${origin}/node/${d.id}/`);
    }
    lines.push("");
  }

  return lines.join("\n");
}
