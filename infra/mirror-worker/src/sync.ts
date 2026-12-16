/**
 * Clean organizational mirror sync & publisher worker (`infra/mirror-worker`).
 *
 * Responsibilities:
 * 1. Read-only fetch of each enabled mirror's pinned commit (from `baseline/CURRENT` / `baseline/external/`,
 *    or source branch when `sync_mode: "branch"`) and fast-forward update of the clean mirror repo's default branch
 *    in `shrincsnet/review-*` with zero extra commits.
 * 2. Ensure the standard human-friendly label catalog (`MIRROR_LABELS`) and pinned "Start Here" Welcome Issue exist.
 * 3. Publish derived `accepted` findings as plain-English Issues / Draft PRs / Fix PRs, hard-gating every title and
 *    body through `lintMirrorText()` (Protocol F5 + jargon check) before any GitHub write.
 * 4. Report every publication to the private Task API via HMAC-v2 `POST /internal/events` (`type: "mirror.published"`).
 */
import { signInternal } from "../../../checker/src/internal-hmac.ts";
import {
  MIRROR_LABELS,
  lintMirrorText,
  renderMirrorFindingPost,
  renderMirrorWelcomeIssue,
  type MirrorFindingInput,
  type MirrorLabelSpec,
} from "../../../checker/src/mirror-docs.ts";
import type { MirrorEntryConfig, MirrorsConfig } from "../../../checker/src/mirrors.ts";

export interface SyncTargetPin {
  pinKey: string;
  sourceRepo: string;
  branch?: string;
  commit: string;
}

export interface AcceptedFindingForMirror {
  findingId: string;
  pinKey: string;
  title: string;
  severity: string;
  findingType: string;
  summary: string;
  whatTextSays?: string;
  theIssue?: string;
  doesItMatter?: string;
  whatWouldFixIt?: string;
  supportingReviews: number;
  reproSummary?: string;
  fixBranch?: string;
  reproBranch?: string;
}

export interface MirrorGitHubAdapter {
  syncCleanBaseBranch: (opts: {
    sourceRepo: string;
    mirrorRepo: string;
    targetCommit: string;
    sourceBranch?: string;
    syncMode: "pin" | "branch";
  }) => Promise<{ syncedCommit: string; updated: boolean }>;
  ensureLabels: (mirrorRepo: string, labels: readonly MirrorLabelSpec[]) => Promise<void>;
  ensureWelcomeIssue: (mirrorRepo: string, title: string, body: string) => Promise<{ number: number; created: boolean }>;
  listPublishedFindingIds: (mirrorRepo: string) => Promise<Map<string, { number: number; url: string; kind: "issue" | "draft-pr" | "fix-pr" }>>;
  openIssue: (mirrorRepo: string, title: string, body: string) => Promise<{ number: number; url: string }>;
  openPullRequest: (opts: {
    mirrorRepo: string;
    title: string;
    body: string;
    headBranch: string;
    draft: boolean;
  }) => Promise<{ number: number; url: string }>;
}

export interface MirrorSyncOptions {
  config: MirrorsConfig;
  pinsByKey: ReadonlyMap<string, SyncTargetPin>;
  acceptedFindings: readonly AcceptedFindingForMirror[];
  siteOrigin: string;
  apiBase: string;
  internalHmacSecret: string;
  dryRun?: boolean;
}

export interface MirrorSyncDeps {
  github: MirrorGitHubAdapter;
  fetch: typeof fetch;
  now?: () => Date;
}

export interface MirrorSyncSummary {
  mirrorsProcessed: number;
  baseBranchesUpdated: number;
  published: Array<{ findingId: string; mirrorRepo: string; kind: "issue" | "draft-pr" | "fix-pr"; number: number; url: string }>;
  skippedExisting: number;
  blockedByLint: Array<{ findingId: string; rules: string[] }>;
}

async function notifyApiPublished(
  opts: MirrorSyncOptions,
  deps: MirrorSyncDeps,
  entry: {
    finding_id: string;
    mirror_key: string;
    mirror_repo: string;
    kind: "issue" | "draft-pr" | "fix-pr";
    github_number: number;
    github_url: string;
    branch: string | null;
    pinned_commit: string;
  },
): Promise<void> {
  const payload = { type: "mirror.published", state: "open", ...entry };
  const body = JSON.stringify(payload);
  const path = "/internal/events";
  const ts = String(Math.floor((deps.now ?? (() => new Date()))().getTime() / 1000));
  const delivery = `mirror-pub-${entry.finding_id}-${entry.mirror_key}-${entry.github_number}`;
  const headers = signInternal(opts.internalHmacSecret, ts, delivery, body, { method: "POST", pathWithQuery: path });
  const res = await deps.fetch(`${opts.apiBase.replace(/\/$/, "")}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...headers },
    body,
  });
  if (!res.ok) throw new Error(`mirror-worker: POST ${path} failed (${res.status})`);
}

function mirrorKindFor(f: AcceptedFindingForMirror, cfg: MirrorsConfig): { kind: "issue" | "draft-pr" | "fix-pr"; branch: string | null } | null {
  if (f.fixBranch) return { kind: "fix-pr", branch: f.fixBranch };
  if (f.reproBranch && cfg.defaults.draft_repro_prs) return { kind: "draft-pr", branch: f.reproBranch };
  if (cfg.defaults.issue_fallback) return { kind: "issue", branch: null };
  return null;
}

export async function runMirrorSyncCycle(opts: MirrorSyncOptions, deps: MirrorSyncDeps): Promise<MirrorSyncSummary> {
  const summary: MirrorSyncSummary = {
    mirrorsProcessed: 0,
    baseBranchesUpdated: 0,
    published: [],
    skippedExisting: 0,
    blockedByLint: [],
  };

  for (const mirror of opts.config.mirrors) {
    if (!mirror.enabled) continue;
    if (!mirror.mirror_repo.toLowerCase().startsWith("shrincsnet/")) {
      throw new Error(`mirror-worker: refusing mirror_repo ${mirror.mirror_repo} outside shrincsnet/ (Protocol F4)`);
    }
    const pin = opts.pinsByKey.get(mirror.pin_key);
    if (!pin) continue;

    summary.mirrorsProcessed++;
    const syncMode = mirror.sync_mode ?? opts.config.defaults.sync_mode;
    const synced = opts.dryRun
      ? { syncedCommit: pin.commit, updated: false }
      : await deps.github.syncCleanBaseBranch({
          sourceRepo: mirror.source_repo,
          mirrorRepo: mirror.mirror_repo,
          targetCommit: pin.commit,
          sourceBranch: pin.branch,
          syncMode,
        });
    if (synced.updated) summary.baseBranchesUpdated++;

    const welcome = renderMirrorWelcomeIssue({
      sourceRepo: mirror.source_repo,
      mirrorRepo: mirror.mirror_repo,
      pinnedCommit: synced.syncedCommit,
      siteOrigin: opts.siteOrigin,
      pinKey: mirror.pin_key,
    });
    const welcomeLint = lintMirrorText(`${welcome.title}\n${welcome.body}`);
    if (welcomeLint.length > 0) {
      throw new Error(`mirror-worker: welcome issue failed lint for ${mirror.key}: ${welcomeLint.map((i) => i.rule).join(",")}`);
    }
    if (!opts.dryRun) {
      await deps.github.ensureLabels(mirror.mirror_repo, MIRROR_LABELS);
      await deps.github.ensureWelcomeIssue(mirror.mirror_repo, welcome.title, welcome.body);
    }

    const existing = await deps.github.listPublishedFindingIds(mirror.mirror_repo);
    const matching = opts.acceptedFindings.filter((f) => f.pinKey === mirror.pin_key);

    for (const f of matching) {
      if (existing.has(f.findingId)) {
        summary.skippedExisting++;
        continue;
      }
      const target = mirrorKindFor(f, opts.config);
      if (!target) continue;

      const postInput: MirrorFindingInput = {
        findingId: f.findingId,
        title: f.title,
        severity: f.severity,
        findingType: f.findingType,
        sourceRepo: mirror.source_repo,
        pinnedCommit: synced.syncedCommit,
        siteOrigin: opts.siteOrigin,
        summary: f.summary,
        whatTextSays: f.whatTextSays,
        theIssue: f.theIssue,
        doesItMatter: f.doesItMatter,
        whatWouldFixIt: f.whatWouldFixIt,
        supportingReviews: f.supportingReviews,
        reproSummary: f.reproSummary,
        kind: target.kind,
        branch: target.branch ?? undefined,
      };
      const rendered = renderMirrorFindingPost(postInput);
      const lintIssues = lintMirrorText(`${rendered.title}\n${rendered.body}`);
      if (lintIssues.length > 0) {
        summary.blockedByLint.push({ findingId: f.findingId, rules: [...new Set(lintIssues.map((i) => i.rule))] });
        continue;
      }

      if (opts.dryRun) {
        summary.published.push({
          findingId: f.findingId,
          mirrorRepo: mirror.mirror_repo,
          kind: target.kind,
          number: 0,
          url: `https://github.com/${mirror.mirror_repo}/issues/0`,
        });
        continue;
      }

      const created =
        target.kind === "issue"
          ? await deps.github.openIssue(mirror.mirror_repo, rendered.title, rendered.body)
          : await deps.github.openPullRequest({
              mirrorRepo: mirror.mirror_repo,
              title: rendered.title,
              body: rendered.body,
              headBranch: target.branch!,
              draft: target.kind === "draft-pr",
            });

      await notifyApiPublished(opts, deps, {
        finding_id: f.findingId,
        mirror_key: mirror.key,
        mirror_repo: mirror.mirror_repo,
        kind: target.kind,
        github_number: created.number,
        github_url: created.url,
        branch: target.branch,
        pinned_commit: synced.syncedCommit,
      });

      summary.published.push({
        findingId: f.findingId,
        mirrorRepo: mirror.mirror_repo,
        kind: target.kind,
        number: created.number,
        url: created.url,
      });
    }
  }

  return summary;
}

export type { MirrorEntryConfig };
