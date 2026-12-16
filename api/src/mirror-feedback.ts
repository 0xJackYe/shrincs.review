/**
 * Clean organizational mirror publications & three-tier maintainer/trusted feedback loop.
 *
 * Governance & immutability invariants:
 * - Never mutates `findings/FND-<id>/finding.md` or invalidates `designations.finding_hash`.
 * - Stores all publications and feedback add-only in SQLite (`v25`) and records every mutation in the hash-chained `audit` log.
 * - Three-tier authority model:
 *     1. Authoritative (final say on mirror classification): `upstream_maintainer`, `implementer`, `shrincs_maintainer`.
 *     2. Trusted (`trusted` — `config/mirrors.yaml` `trusted_reviewers`, `governance/trusted-reporters.yaml`, or repo collaborators
 *        with `triage`/`write` permission): can comment and provide a provisional suggestion, never overriding an authoritative verdict.
 *     3. Community (`community`): comments captured safely (enveloped), cannot change classification.
 * - When an authoritative maintainer/implementer flags `invalid`, `intended-behavior`, or `severity-too-high`, automatically
 *   opens or attaches to a fresh `<FND>#second-look` review task so the swarm re-evaluates with their feedback integrated.
 */
import {
  envelope,
  isAuthoritativeMirrorTier,
  loadMirrorsConfig,
  neutralizeForContext,
  newBoundary,
  parseMirrorSignals,
  type Envelope,
  type MirrorActorTier,
  type MirrorDisposition,
  type MirrorSeveritySignal,
  type MirrorUsefulness,
  type SnapshotMirrorFeedbackEntry,
  type SnapshotMirrorPublication,
  type SnapshotMirrors,
} from "@shrincs/checker";
import { Effect } from "effect";
import { SqlClient } from "effect/sql";
import { appendAudit } from "./audit.ts";
import type { Ctx } from "./context.ts";
import { tx } from "./db.ts";
import { isImplementer, triggerSecondLookFromMirror } from "./implementers.ts";
import { isMaintainer } from "./people.ts";
import { runSqlSync } from "./sqlite-client.ts";
import { runSqlRead } from "./sqlite-reads.ts";
import { ApiError, iso, parseJson } from "./util.ts";

export interface MirrorPublicationRow {
  finding_id: string;
  mirror_key: string;
  mirror_repo: string;
  kind: "issue" | "draft-pr" | "fix-pr";
  github_number: number;
  github_url: string;
  branch: string | null;
  pinned_commit: string;
  state: "open" | "closed" | "merged";
  published_at: string;
  updated_at: string;
}

export interface MirrorFeedbackRow {
  id: string;
  finding_id: string;
  mirror_key: string;
  mirror_repo: string;
  github_number: number;
  github_event_id: string;
  actor_github_id: number;
  actor_login: string;
  actor_tier: MirrorActorTier;
  authoritative: number;
  usefulness: MirrorUsefulness | null;
  disposition: MirrorDisposition | null;
  severity_signal: MirrorSeveritySignal | null;
  body: string;
  labels_json: string;
  second_look_task: string | null;
  created_at: string;
}

export interface ResolvedMirrorClassification {
  finding_id: string;
  authoritative: boolean;
  actor_tier: MirrorActorTier;
  actor_login: string;
  usefulness: MirrorUsefulness | null;
  disposition: MirrorDisposition | null;
  severity_signal: MirrorSeveritySignal | null;
  second_look_task: string | null;
  at: string;
}

export interface FindingMirrorView {
  publications: SnapshotMirrorPublication[];
  classification: ResolvedMirrorClassification | null;
  feedback: SnapshotMirrorFeedbackEntry[];
}

export interface MirrorUtilityStats {
  useful: number;
  not_useful: number;
  needs_info: number;
}

const VALID_KINDS = new Set(["issue", "draft-pr", "fix-pr"]);
const VALID_STATES = new Set(["open", "closed", "merged"]);
const MAX_FEEDBACK_BODY = 16_000;

function matchIdentity(list: ReadonlyArray<number | string>, githubId: number, login: string): boolean {
  const lower = login.toLowerCase();
  for (const item of list) {
    if (typeof item === "number" && item === githubId) return true;
    if (typeof item === "string") {
      if (/^\d+$/.test(item) && Number(item) === githubId) return true;
      if (item.toLowerCase() === lower) return true;
    }
  }
  return false;
}

/**
 * Determine actor trust tier for a mirror repository event.
 * Upstream maintainers, shrincs implementers, and shrincs maintainers have final say (`authoritative = true`).
 */
export function resolveMirrorActorTier(
  ctx: Ctx,
  mirrorKey: string,
  actorGithubId: number,
  actorLogin: string,
  repoPermission?: string | null,
): MirrorActorTier {
  const cfg = loadMirrorsConfig(ctx.repoRoot);
  const mirror = cfg?.mirrors.find((m) => m.key === mirrorKey);
  if (mirror && matchIdentity(mirror.upstream_maintainers, actorGithubId, actorLogin)) {
    return "upstream_maintainer";
  }
  if (isImplementer(ctx, actorGithubId)) return "implementer";
  if (isMaintainer(ctx, actorGithubId)) return "shrincs_maintainer";

  const perm = (repoPermission ?? "").toLowerCase();
  if (perm === "admin" || perm === "maintain") return "upstream_maintainer";
  if (mirror && matchIdentity(mirror.trusted_reviewers, actorGithubId, actorLogin)) return "trusted";
  if (ctx.governance.trusted_reporters?.some((r) => r.id === actorGithubId)) return "trusted";
  if (perm === "write" || perm === "triage") return "trusted";
  return "community";
}

function nextFeedbackId(ctx: Ctx): string {
  const rows = runSqlRead(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      return yield* sql<{ max_n: number | null }>`
        SELECT MAX(CAST(SUBSTR(id, 5) AS INTEGER)) AS max_n FROM mirror_feedback WHERE id LIKE 'MFB-%'
      `;
    }),
  );
  const n = (rows[0]?.max_n ?? 0) + 1;
  return `MFB-${String(n).padStart(6, "0")}`;
}

/** Record (or update) a finding's publication on a clean organizational mirror fork (`POST /internal/events`). */
export function recordMirrorPublished(ctx: Ctx, ev: Record<string, unknown>, requestId: string): Record<string, unknown> {
  const findingId = String(ev.finding_id ?? "");
  const mirrorKey = String(ev.mirror_key ?? "");
  const mirrorRepo = String(ev.mirror_repo ?? "");
  const kind = String(ev.kind ?? "");
  const githubNumber = Number(ev.github_number);
  const githubUrl = String(ev.github_url ?? "");
  const branch = typeof ev.branch === "string" && ev.branch.trim() ? ev.branch.trim() : null;
  const pinnedCommit = String(ev.pinned_commit ?? "");
  const state = String(ev.state ?? "open");

  if (!/^FND-\d{6,}$/.test(findingId)) throw new ApiError("invalid-input", "finding_id");
  if (!mirrorKey || !mirrorRepo.toLowerCase().startsWith("shrincsnet/")) {
    throw new ApiError("invalid-input", "mirror_repo must be inside shrincsnet/");
  }
  if (!VALID_KINDS.has(kind)) throw new ApiError("invalid-input", "kind");
  if (!Number.isInteger(githubNumber) || githubNumber <= 0) throw new ApiError("invalid-input", "github_number");
  if (!githubUrl.startsWith(`https://github.com/shrincsnet/`)) {
    throw new ApiError("invalid-input", "github_url must be inside shrincsnet/");
  }
  if (!/^[0-9a-f]{40,64}$/i.test(pinnedCommit)) throw new ApiError("invalid-input", "pinned_commit");
  if (!VALID_STATES.has(state)) throw new ApiError("invalid-input", "state");

  const now = iso(ctx.now());
  tx(ctx.db, () => {
    runSqlSync(
      ctx.db,
      Effect.gen(function* () {
        const sql = yield* SqlClient.SqlClient;
        yield* sql`
          INSERT INTO mirror_publications (
            finding_id, mirror_key, mirror_repo, kind, github_number, github_url, branch, pinned_commit, state, published_at, updated_at
          ) VALUES (
            ${findingId}, ${mirrorKey}, ${mirrorRepo}, ${kind}, ${githubNumber}, ${githubUrl}, ${branch}, ${pinnedCommit}, ${state}, ${now}, ${now}
          )
          ON CONFLICT(finding_id, mirror_key) DO UPDATE SET
            kind = excluded.kind,
            github_number = excluded.github_number,
            github_url = excluded.github_url,
            branch = excluded.branch,
            pinned_commit = excluded.pinned_commit,
            state = excluded.state,
            updated_at = excluded.updated_at
        `;
      }),
    );
    appendAudit(ctx.db, {
      at: now,
      actor: "mirror-bridge",
      op: "mirror.published",
      object: findingId,
      new_state: `${mirrorRepo}#${githubNumber}:${kind}:${state}`,
      request_id: requestId,
    });
  });

  return { recorded: true, finding_id: findingId, mirror_repo: mirrorRepo, github_number: githubNumber, kind, state };
}

/**
 * Ingest feedback (labels, comment, PR review, or close/merge) from a clean mirror fork (`POST /internal/events`).
 * Idempotent on `github_event_id`. Authoritative pushback automatically queues a `<FND>#second-look` review round.
 */
export function recordMirrorFeedback(ctx: Ctx, ev: Record<string, unknown>, requestId: string): Record<string, unknown> {
  const findingId = String(ev.finding_id ?? "");
  const mirrorKey = String(ev.mirror_key ?? "");
  const mirrorRepo = String(ev.mirror_repo ?? "");
  const githubNumber = Number(ev.github_number);
  const githubEventId = String(ev.github_event_id ?? "");
  const actorGithubId = Number(ev.actor_github_id);
  const actorLogin = String(ev.actor_login ?? "").trim();
  const repoPermission = typeof ev.repo_permission === "string" ? ev.repo_permission : null;
  const labels = Array.isArray(ev.labels) ? ev.labels.map(String) : [];
  const rawBody = typeof ev.body === "string" ? ev.body.slice(0, MAX_FEEDBACK_BODY) : "";
  const sanitizedBody = neutralizeForContext(rawBody);

  if (!/^FND-\d{6,}$/.test(findingId)) throw new ApiError("invalid-input", "finding_id");
  if (!mirrorKey || !mirrorRepo.toLowerCase().startsWith("shrincsnet/")) {
    throw new ApiError("invalid-input", "mirror_repo must be inside shrincsnet/");
  }
  if (!Number.isInteger(githubNumber) || githubNumber <= 0) throw new ApiError("invalid-input", "github_number");
  if (!githubEventId) throw new ApiError("invalid-input", "github_event_id");
  if (!Number.isInteger(actorGithubId) || actorGithubId <= 0) throw new ApiError("invalid-input", "actor_github_id");
  if (!actorLogin) throw new ApiError("invalid-input", "actor_login");

  // Idempotent on github_event_id so webhook retries & reconciler replays never duplicate entries.
  const existing = runSqlRead(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      const rows = yield* sql<MirrorFeedbackRow>`SELECT * FROM mirror_feedback WHERE github_event_id = ${githubEventId} LIMIT 1`;
      return rows[0] ?? null;
    }),
  );
  if (existing) {
    return {
      duplicate: true,
      id: existing.id,
      finding_id: existing.finding_id,
      actor_tier: existing.actor_tier,
      authoritative: existing.authoritative === 1,
      second_look_task: existing.second_look_task,
    };
  }

  const actorTier = resolveMirrorActorTier(ctx, mirrorKey, actorGithubId, actorLogin, repoPermission);
  const authoritative = isAuthoritativeMirrorTier(actorTier);
  const canClassify = authoritative || actorTier === "trusted";
  const parsed = canClassify
    ? parseMirrorSignals(labels, rawBody)
    : { usefulness: null, disposition: null, severity_signal: null, triggers_second_look: false };

  // Also honor explicit PR approval / merge signal from authoritative maintainers when no label contradicts it.
  const prReviewState = typeof ev.review_state === "string" ? ev.review_state.toLowerCase() : "";
  let usefulness = parsed.usefulness;
  let disposition = parsed.disposition;
  const severitySignal = parsed.severity_signal;
  if (!usefulness && authoritative && (prReviewState === "approved" || ev.pr_merged === true)) {
    usefulness = "useful";
    disposition = "confirmed";
  }

  const now = iso(ctx.now());
  return tx(ctx.db, () => {
    const id = nextFeedbackId(ctx);
    let secondLookTask: string | null = null;
    if (authoritative && parsed.triggers_second_look) {
      const sl = triggerSecondLookFromMirror(ctx, findingId, actorGithubId, `mirror:${actorLogin}`, requestId);
      secondLookTask = sl?.round_task ?? null;
    }
    const labelsJson = JSON.stringify(labels);
    runSqlSync(
      ctx.db,
      Effect.gen(function* () {
        const sql = yield* SqlClient.SqlClient;
        yield* sql`
          INSERT INTO mirror_feedback (
            id, finding_id, mirror_key, mirror_repo, github_number, github_event_id,
            actor_github_id, actor_login, actor_tier, authoritative,
            usefulness, disposition, severity_signal, body, labels_json, second_look_task, created_at
          ) VALUES (
            ${id}, ${findingId}, ${mirrorKey}, ${mirrorRepo}, ${githubNumber}, ${githubEventId},
            ${actorGithubId}, ${actorLogin}, ${actorTier}, ${authoritative ? 1 : 0},
            ${usefulness}, ${disposition}, ${severitySignal}, ${sanitizedBody}, ${labelsJson}, ${secondLookTask}, ${now}
          )
        `;
      }),
    );
    appendAudit(ctx.db, {
      at: now,
      actor: `mirror:${actorLogin}`,
      op: "mirror.feedback",
      object: findingId,
      new_state: `${id}:${actorTier}:${disposition ?? usefulness ?? "comment"}${secondLookTask ? `:second-look=${secondLookTask}` : ""}`,
      request_id: requestId,
    });
    const resolved = resolveClassificationForFinding(ctx, findingId);
    return {
      recorded: true,
      id,
      finding_id: findingId,
      actor_tier: actorTier,
      authoritative,
      usefulness,
      disposition,
      severity_signal: severitySignal,
      second_look_task: secondLookTask,
      classification: resolved,
    };
  });
}

function rowToEntry(r: MirrorFeedbackRow, boundary: string): SnapshotMirrorFeedbackEntry {
  const bodyEnv: Envelope | null = r.body.trim()
    ? envelope(r.body, r.id, r.actor_github_id, boundary)
    : null;
  return {
    id: r.id,
    finding_id: r.finding_id,
    mirror_key: r.mirror_key,
    mirror_repo: r.mirror_repo,
    github_number: r.github_number,
    actor_github_id: r.actor_github_id,
    actor_login: r.actor_login,
    actor_tier: r.actor_tier,
    authoritative: r.authoritative === 1,
    usefulness: r.usefulness,
    disposition: r.disposition,
    severity_signal: r.severity_signal,
    body: bodyEnv,
    labels: parseJson<string[]>(r.labels_json, []),
    second_look_task: r.second_look_task,
    created_at: r.created_at,
  };
}

/**
 * Compute the effective mirror classification for a finding:
 * - Authoritative entries (`upstream_maintainer`, `implementer`, `shrincs_maintainer`) ALWAYS have final say.
 * - If no authoritative classification exists yet, the latest `trusted` classification is returned with `authoritative: false`.
 */
export function resolveClassificationFromRows(rows: readonly MirrorFeedbackRow[]): ResolvedMirrorClassification | null {
  const classifying = rows.filter((r) => r.usefulness !== null || r.disposition !== null || r.severity_signal !== null);
  if (classifying.length === 0) return null;
  const authoritative = classifying.filter((r) => r.authoritative === 1);
  const chosen = (authoritative.length > 0 ? authoritative[0] : classifying.find((r) => r.actor_tier === "trusted")) ?? null;
  if (!chosen) return null;
  return {
    finding_id: chosen.finding_id,
    authoritative: chosen.authoritative === 1,
    actor_tier: chosen.actor_tier,
    actor_login: chosen.actor_login,
    usefulness: chosen.usefulness,
    disposition: chosen.disposition,
    severity_signal: chosen.severity_signal,
    second_look_task: chosen.second_look_task,
    at: chosen.created_at,
  };
}

export function resolveClassificationForFinding(ctx: Ctx, findingId: string): ResolvedMirrorClassification | null {
  const rows = runSqlRead(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      return yield* sql<MirrorFeedbackRow>`
        SELECT * FROM mirror_feedback WHERE finding_id = ${findingId} ORDER BY created_at DESC, id DESC
      `;
    }),
  );
  return resolveClassificationFromRows(rows);
}

/** Full enveloped mirror view for a finding (for workPacket, MCP `get`, auto-review, and API reads). */
export function mirrorViewForFinding(ctx: Ctx, findingId: string, boundary = newBoundary()): FindingMirrorView {
  const { pubs, fb } = runSqlRead(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      const pubs = yield* sql<MirrorPublicationRow>`
        SELECT * FROM mirror_publications WHERE finding_id = ${findingId} ORDER BY published_at ASC
      `;
      const fb = yield* sql<MirrorFeedbackRow>`
        SELECT * FROM mirror_feedback WHERE finding_id = ${findingId} ORDER BY created_at DESC, id DESC
      `;
      return { pubs: [...pubs], fb: [...fb] };
    }),
  );
  return {
    publications: pubs,
    classification: resolveClassificationFromRows(fb),
    feedback: fb.map((r) => rowToEntry(r, boundary)),
  };
}

/** Public snapshot section exported every 15m to S3 for the static site. */
export function mirrorSnapshotData(ctx: Ctx, boundary = newBoundary()): SnapshotMirrors {
  const { pubs, fb } = runSqlRead(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      const pubs = yield* sql<MirrorPublicationRow>`SELECT * FROM mirror_publications ORDER BY published_at DESC, finding_id`;
      const fb = yield* sql<MirrorFeedbackRow>`SELECT * FROM mirror_feedback ORDER BY created_at DESC, id DESC`;
      return { pubs: [...pubs], fb: [...fb] };
    }),
  );
  return {
    publications: pubs,
    feedback: fb.map((r) => rowToEntry(r, boundary)),
  };
}

/**
 * Aggregate resolved classifications across all findings, keyed by finding_id and by mirror_key (pin_key),
 * for swarm learning (`buildFindingWeb`, `buildLeaseKnowledgeContext`, `rankAreas`).
 */
export function mirrorLearningIndex(ctx: Ctx): {
  byFinding: Map<string, ResolvedMirrorClassification>;
  utilityByPinKey: Map<string, MirrorUtilityStats>;
} {
  const rows = runSqlRead(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      return yield* sql<MirrorFeedbackRow>`SELECT * FROM mirror_feedback ORDER BY created_at DESC, id DESC`;
    }),
  );
  const grouped = new Map<string, MirrorFeedbackRow[]>();
  for (const r of rows) {
    let list = grouped.get(r.finding_id);
    if (!list) {
      list = [];
      grouped.set(r.finding_id, list);
    }
    list.push(r);
  }
  const byFinding = new Map<string, ResolvedMirrorClassification>();
  const utilityByPinKey = new Map<string, MirrorUtilityStats>();
  for (const [findingId, list] of grouped) {
    const resolved = resolveClassificationFromRows(list);
    if (!resolved) continue;
    byFinding.set(findingId, resolved);
    const mirrorKey = list[0]!.mirror_key;
    const stats = utilityByPinKey.get(mirrorKey) ?? { useful: 0, not_useful: 0, needs_info: 0 };
    if (resolved.usefulness === "useful") stats.useful++;
    else if (resolved.usefulness === "not-useful") stats.not_useful++;
    else if (resolved.usefulness === "needs-info") stats.needs_info++;
    utilityByPinKey.set(mirrorKey, stats);
  }
  return { byFinding, utilityByPinKey };
}
