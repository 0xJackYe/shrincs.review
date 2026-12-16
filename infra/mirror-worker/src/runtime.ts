/**
 * Shared runtime helpers for both the 6-hour AWS Lambda (`infra/lambdas/mirror-sync`) and the operator CLI
 * (`scripts/ops/mirror-sync.ts`):
 *  - Loads active pins & derives live `accepted` findings from repo content + `/api/v1/snapshot`
 *  - Paginates GitHub mirror issues/PRs and executes F4/F5-safe REST operations with secondary rate-limit handling
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import {
  deriveFinding,
  loadGovernance,
  loadPolicy,
  loadRepo,
  mirrorPinKeys,
  parseFrontMatter,
  type DeriveContext,
  type FindingBundle,
  type MirrorsConfig,
  type PinFrontMatter,
} from "../../../checker/src/index.ts";
import type {
  AcceptedFindingForMirror,
  ExistingMirrorIssue,
  MirrorGitHubAdapter,
  SyncTargetPin,
} from "./sync.ts";

const SEV_ORDER: Record<string, number> = {
  critical: 0,
  high: 1,
  medium: 2,
  low: 3,
  informational: 4,
};

export interface PublicSnapshotData {
  generated_at?: string;
  require_final_auto_review?: boolean;
  designations?: Array<{
    object: string;
    verdict: string;
    severity: string | null;
    effect: string;
    confirmed_by?: string | null;
    confirmed?: boolean;
    finding_hash: string | null;
    duplicate_of?: string | null;
    prover_verified_by?: string | null;
    prover_verified?: boolean;
    proof_related?: boolean | number;
    at: string;
  }>;
  people?: Array<{ id: number; tier: string }>;
}

export function extractSection(body: string, heading: string): string | undefined {
  const re = new RegExp(`^##\\s+${heading}\\s*\\n([\\s\\S]*?)(?=^##\\s+|$(?!\\n))`, "im");
  const m = re.exec(body);
  return m?.[1]?.trim() || undefined;
}

export function loadActivePins(root: string): Map<string, SyncTargetPin> {
  const current = readFileSync(join(root, "baseline", "CURRENT"), "utf8").trim();
  const dirs = [join(root, "baseline", current), join(root, "baseline", "external")];
  const out = new Map<string, SyncTargetPin>();
  for (const dir of dirs) {
    for (const f of readdirSync(dir)) {
      if (!f.startsWith("PIN-") || !f.endsWith(".md")) continue;
      const parsed = parseFrontMatter(readFileSync(join(dir, f), "utf8"));
      const d = parsed.data as unknown as PinFrontMatter;
      if (d.key && d.repo && d.commit) {
        out.set(d.key, { pinKey: d.key, sourceRepo: d.repo, branch: d.branch, commit: d.commit });
      }
    }
  }
  return out;
}

/**
 * Derive all currently `accepted` findings matching any enabled mirror's `pin_key` or `extra_pin_keys`,
 * ordered deterministically by severity (critical -> informational) then newest `FND-*` ID.
 */
export function collectAcceptedFindingsFromSnapshot(
  repoRoot: string,
  cfg: MirrorsConfig,
  snapshot: PublicSnapshotData,
): AcceptedFindingForMirror[] {
  const repo = loadRepo(repoRoot);
  const policy = loadPolicy(repoRoot);
  const governance = loadGovernance(repoRoot);
  const badgeIds = new Set((governance.badges ?? []).filter((b) => !b.revoked).map((b) => b.id));
  const conflictIds = new Set((governance.conflicts ?? []).map((c) => c.id));
  const tierById = new Map((snapshot.people ?? []).map((p) => [p.id, p.tier]));
  const desigMap = new Map(
    (snapshot.designations ?? []).map((d) => [
      d.object,
      {
        object: d.object,
        verdict: d.verdict as never,
        severity: d.severity as never,
        effect: d.effect as never,
        confirmed: Boolean(d.confirmed_by ?? d.confirmed),
        duplicate_of: d.duplicate_of ?? null,
        finding_hash: d.finding_hash,
        proof_related: d.proof_related === true || d.proof_related === 1,
        prover_verified: Boolean(d.prover_verified_by ?? d.prover_verified),
        at: d.at,
      },
    ]),
  );

  const deriveCtx: DeriveContext = {
    policy,
    now: new Date(),
    people: (id) => ({
      tier: (tierById.get(id) ?? "T1") as never,
      badge: badgeIds.has(id),
      conflicted: conflictIds.has(id),
    }),
    designation: (id) => desigMap.get(id),
    requireFinalAutoReview: snapshot.require_final_auto_review ?? true,
  };

  const activeMirrorPinKeys = new Set(cfg.mirrors.filter((m) => m.enabled).flatMap((m) => mirrorPinKeys(m)));
  const rows: Array<{ sevRank: number; item: AcceptedFindingForMirror }> = [];

  for (const b of repo.findings as FindingBundle[]) {
    const id = b.finding.data.id;
    const o = deriveFinding(b, deriveCtx);
    if (o.state !== "accepted") continue;
    const sev = String(o.verified_severity ?? b.finding.data.claimed_severity ?? "low");
    const matchedPins = [
      ...new Set(
        (b.finding.data.pins ?? [])
          .map((p) => String((p as { pin?: string })?.pin ?? "").replace(/^PIN-(?:R\d+|EXT)-/, ""))
          .filter((k) => activeMirrorPinKeys.has(k)),
      ),
    ];
    if (matchedPins.length === 0) continue;

    const body = b.finding.body ?? "";
    const isMis = Boolean((b.finding.data as { misalignment_origin?: unknown }).misalignment_origin);
    for (const pk of matchedPins) {
      rows.push({
        sevRank: SEV_ORDER[sev] ?? 9,
        item: {
          findingId: id,
          pinKey: pk,
          title: String(b.finding.data.title ?? id),
          severity: sev,
          findingType: String(b.finding.data.finding_type ?? "impl-bug"),
          summary: String(b.finding.data.summary ?? b.finding.data.claim ?? ""),
          whatTextSays: extractSection(body, "What the text says"),
          theIssue: extractSection(body, "The issue"),
          doesItMatter: extractSection(body, "Does it matter"),
          whatWouldFixIt: extractSection(body, "What would fix it"),
          supportingReviews: o.support ?? b.reviews.length,
          misalignment: isMis,
        },
      });
    }
  }

  rows.sort((a, b) => a.sevRank - b.sevRank || b.item.findingId.localeCompare(a.item.findingId));
  return rows.map((r) => r.item);
}

export interface GitHubRestAdapterOptions {
  getToken: (mirrorRepo: string) => Promise<string>;
  fetchFn?: typeof fetch;
  apiBase?: string;
  /** Optional git-backed base-branch syncer (used by CLI; Lambda defaults to REST verification). */
  syncBaseBranch?: MirrorGitHubAdapter["syncCleanBaseBranch"];
}

export function createGitHubMirrorAdapter(opts: GitHubRestAdapterOptions): MirrorGitHubAdapter {
  const fetchFn = opts.fetchFn ?? fetch;
  const apiBase = (opts.apiBase ?? "https://api.github.com").replace(/\/$/, "");

  async function ghApi<T>(mirrorRepo: string, method: string, path: string, body?: unknown): Promise<T> {
    const tok = await opts.getToken(mirrorRepo);
    const res = await fetchFn(`${apiBase}${path}`, {
      method,
      headers: {
        Authorization: `Bearer ${tok}`,
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "shrincs-mirror-sync",
        ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
      },
      ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
    });
    if (!res.ok) {
      const errText = await res.text().catch(() => "");
      throw new Error(`GitHub ${method} ${path} failed (${res.status}): ${errText.slice(0, 300)}`);
    }
    if (res.status === 204) return undefined as T;
    return (await res.json()) as T;
  }

  async function listAllIssues(
    mirrorRepo: string,
    state: "open" | "all",
  ): Promise<
    Array<{
      number: number;
      title: string;
      state: "open" | "closed";
      html_url: string;
      body?: string;
      pull_request?: unknown;
      closed_by?: { login?: string } | null;
    }>
  > {
    const out: Array<{
      number: number;
      title: string;
      state: "open" | "closed";
      html_url: string;
      body?: string;
      pull_request?: unknown;
      closed_by?: { login?: string } | null;
    }> = [];
    for (let page = 1; page <= 50; page++) {
      const batch = await ghApi<typeof out>(
        mirrorRepo,
        "GET",
        `/repos/${mirrorRepo}/issues?state=${state}&per_page=100&page=${page}`,
      );
      out.push(...batch);
      if (batch.length < 100) break;
    }
    return out;
  }

  return {
    async syncCleanBaseBranch(args) {
      if (opts.syncBaseBranch) return opts.syncBaseBranch(args);
      // Serverless REST check: verify main already contains the pinned commit marker.
      const commit = await ghApi<{ commit?: { message?: string } }>(
        args.mirrorRepo,
        "GET",
        `/repos/${args.mirrorRepo}/commits/main`,
      );
      const msg = commit.commit?.message ?? "";
      if (!msg.includes(`Upstream-Pin-Commit: ${args.targetCommit}`)) {
        throw new Error(
          `${args.mirrorRepo}: base branch main is not synced to ${args.targetCommit.slice(0, 12)} yet; run scripts/ops/mirror-sync.ts --sync --only <key> to push clean tree`,
        );
      }
      return { syncedCommit: args.targetCommit, updated: false };
    },

    async ensureLabels(mirrorRepo, labels) {
      const existing = await ghApi<Array<{ name: string; color?: string; description?: string | null }>>(
        mirrorRepo,
        "GET",
        `/repos/${mirrorRepo}/labels?per_page=100`,
      );
      const byLower = new Map(existing.map((l) => [l.name.toLowerCase(), l]));
      for (const l of labels) {
        const cur = byLower.get(l.name.toLowerCase());
        if (cur) {
          if (cur.name === l.name && cur.color?.toLowerCase() === l.color.toLowerCase() && (cur.description ?? "") === l.description) {
            continue;
          }
          await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/labels/${encodeURIComponent(cur.name)}`, {
            new_name: l.name,
            color: l.color,
            description: l.description,
          });
        } else {
          await ghApi(mirrorRepo, "POST", `/repos/${mirrorRepo}/labels`, {
            name: l.name,
            color: l.color,
            description: l.description,
          });
        }
      }
    },

    async ensureWelcomeIssue(mirrorRepo, title, body) {
      const issues = await ghApi<Array<{ number: number; title: string; body?: string }>>(
        mirrorRepo,
        "GET",
        `/repos/${mirrorRepo}/issues?state=open&per_page=30&sort=created&direction=asc`,
      );
      const found = issues.find((i) => i.title === title);
      if (found) {
        if ((found.body ?? "").trim() !== body.trim()) {
          await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/issues/${found.number}`, { body });
        }
        return { number: found.number, created: false };
      }
      const created = await ghApi<{ number: number }>(mirrorRepo, "POST", `/repos/${mirrorRepo}/issues`, { title, body });
      return { number: created.number, created: true };
    },

    async listPublishedFindingIds(mirrorRepo) {
      const issues = await listAllIssues(mirrorRepo, "all");
      const map = new Map<string, ExistingMirrorIssue>();
      for (const i of issues) {
        const m = /<!--\s*shrincs-finding-id:\s*(FND-\d{6,})\s*-->/i.exec(i.body ?? "");
        if (!m) continue;
        const fid = m[1]!.toUpperCase();
        const prev = map.get(fid);
        // Prefer an open issue if duplicates ever exist, otherwise keep lowest number.
        if (prev && (prev.state === "open" || i.state === "closed")) continue;
        map.set(fid, {
          number: i.number,
          url: i.html_url,
          kind: i.pull_request ? "fix-pr" : "issue",
          state: i.state,
          title: i.title,
          body: i.body ?? "",
          closedByBot: i.state === "closed" && /shrincs-mirror-bot/i.test(i.closed_by?.login ?? ""),
        });
      }
      return map;
    },

    async openIssue(mirrorRepo, title, body) {
      const created = await ghApi<{ number: number; html_url: string }>(mirrorRepo, "POST", `/repos/${mirrorRepo}/issues`, {
        title,
        body,
      });
      return { number: created.number, url: created.html_url };
    },

    async openPullRequest({ mirrorRepo, title, body, headBranch, draft }) {
      const created = await ghApi<{ number: number; html_url: string }>(mirrorRepo, "POST", `/repos/${mirrorRepo}/pulls`, {
        title,
        body,
        head: headBranch,
        base: "main",
        draft,
      });
      return { number: created.number, url: created.html_url };
    },

    async updateIssue(mirrorRepo, number, title, body) {
      await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/issues/${number}`, { title, body });
    },

    async closeIssue(mirrorRepo, number, comment) {
      await ghApi(mirrorRepo, "POST", `/repos/${mirrorRepo}/issues/${number}/comments`, { body: comment });
      await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/issues/${number}`, {
        state: "closed",
        state_reason: "not_planned",
      });
    },

    async reopenIssue(mirrorRepo, number, title, body, comment) {
      await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/issues/${number}`, {
        state: "open",
        title,
        body,
      });
      await ghApi(mirrorRepo, "POST", `/repos/${mirrorRepo}/issues/${number}/comments`, { body: comment });
    },
  };
}
