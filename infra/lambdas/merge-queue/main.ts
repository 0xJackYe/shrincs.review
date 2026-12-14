// Lambda entrypoint for `merge-queue` (Node 22, ESM). GitHub calls use an installation
// token from `broker-merge` (contents:write, pull_requests:write). The platform path list is read from
// `policy/paths.yaml` at the base branch and cached for five minutes per warm worker.
import { parse as parseYaml } from "yaml";
import { isPlatformPath } from "../../../checker/src/pr.ts";
import type { Policy } from "../../../checker/src/policy.ts";
import { LambdaInvoker } from "../lib/aws/lambda.ts";
import { S3ObjectStore } from "../lib/aws/s3.ts";
import { BrokerTokenSource } from "../lib/broker-client.ts";
import { DEFAULT_REPO, makeLogger, readEnv, type Logger } from "../lib/env.ts";
import { GitHubClient, GitHubError, RateLimitedError } from "../lib/github.ts";
import type { FetchLike, FunctionInvoker, ObjectStore, TokenSource } from "../lib/ports.ts";
import { MergeQueue, type MergeQueueEvent, type MergeQueueResult } from "./handler.ts";
import type { CheckRun, MergeQueueConfig, MergeQueueGithubPort, OpenPull, PullDetail, PullSummary, QueueGroup, ScanCursorState } from "./ports.ts";
import type { NormalizedEvent } from "../webhook-ingest/core.ts";

export const REQUIRED_ENV = ["AWS_REGION", "CONTENT_REPO", "BROKER_FUNCTION_NAME"] as const; // broker-merge
export const SCAN_CURSOR_KEY = "merge-queue/scan-cursor.json";

export function configFromEnv(env: Record<string, string | undefined>): MergeQueueConfig {
  const missing = REQUIRED_ENV.filter((k) => !env[k]);
  if (missing.length) throw new Error(`merge-queue: missing env ${missing.join(", ")}`);
  if (env.DIRECT_MERGE_RECORDS === "true" && env.HAND_OFF_RECORDS_TO_TRAIN === "true") {
    throw new Error("merge-queue: DIRECT_MERGE_RECORDS and HAND_OFF_RECORDS_TO_TRAIN are exclusive (ADR 5098)");
  }
  const int = (k: string, d: number) => {
    const n = Number(env[k] ?? d);
    if (!Number.isInteger(n) || n < 1) throw new Error(`merge-queue: ${k} must be a positive integer`);
    return n;
  };
  return {
    baseRef: env.BASE_REF ?? "main",
    gateCheckName: env.GATE_CHECK_NAME ?? "shrincs-gate",
    gateAppSlug: env.GATE_APP_SLUG ?? "shrincs-review-bot",
    maxEnqueuePerRun: int("MAX_ENQUEUE_PER_RUN", 50),
    maxApiCalls: int("MAX_API_CALLS_PER_RUN", 300),
    pageSize: Math.min(100, int("PAGE_SIZE", 100)),
    ignoredChecks: (env.IGNORED_CHECKS ?? "").split(",").map((s) => s.trim()).filter(Boolean),
    waitForChecks: env.WAIT_FOR_CHECKS === "true",
    requireCiMergeGroup: env.REQUIRE_CI_MERGE_GROUP === "true",
    ciMergeGroupCheck: env.CI_MERGE_GROUP_CHECK ?? "ci-merge-group",
    maxQueueRemovals: int("MAX_QUEUE_REMOVALS", 2),
    ...(env.MAX_SCAN_PAGES ? { maxScanPages: int("MAX_SCAN_PAGES", 20) } : {}),
    ...(env.DIRECT_MERGE_RECORDS === "true" ? { directMergeRecords: true } : {}),
    ...(env.HAND_OFF_RECORDS_TO_TRAIN === "true" ? { handOffRecordsToTrain: true } : {}),
    ...(env.DIRECT_MERGE_PACE_MS !== undefined ? { directMergePaceMs: Math.max(0, Number(env.DIRECT_MERGE_PACE_MS) || 0) } : {}),
  };
}

type RawPull = PullSummary & Partial<Pick<PullDetail, "state" | "mergeable" | "mergeable_state" | "changed_files">>;

const summary = (p: RawPull): PullSummary => ({
  number: p.number, node_id: p.node_id, draft: p.draft === true, head: { sha: p.head.sha, ref: p.head.ref }, base: { ref: p.base.ref },
  labels: (p.labels ?? []).map((l) => ({ name: l.name })),
});

interface OpenPullNode {
  number: number; id: string; isDraft: boolean; baseRefName: string; headRefName: string; headRefOid: string; mergeable: string; updatedAt?: string;
  labels: { nodes: { name: string }[] } | null;
  changedFiles?: number;
  files?: { nodes: { path: string; changeType: string }[] } | null;
  mergeQueueEntry: { state: string } | null;
  timelineItems: { nodes: { createdAt: string; reason?: string | null }[] };
  commits?: { nodes: { commit: { oid: string; checkSuites: {
    pageInfo: { hasNextPage: boolean };
    nodes: {
      checkRuns: { pageInfo: { hasNextPage: boolean }; nodes: { status: string; conclusion: string | null; completedAt: string | null }[] } | null;
      ciRuns?: { pageInfo: { hasNextPage: boolean }; nodes: { status: string; conclusion: string | null }[] } | null;
    }[];
  } | null } }[] };
}

// The gate's runs on the head commit, whichever App posted them: the scan only uses them to leave out PRs with
// no passing run at all. Which App, which run is newest and whose `external_id` it carries is read over REST.
// When `ciGate` adds a second `checkRuns` alias per suite, tighten inner connection limits and cap `first` at 20 so
// GitHub's GraphQL complexity/resource ceiling never trips `RESOURCE_LIMITS_EXCEEDED`.
const gateRunsFragment = (ciGate: boolean) => `commits(last: 1) { nodes { commit { oid checkSuites(first: 10) { pageInfo { hasNextPage } nodes {
  checkRuns(first: ${ciGate ? 5 : 10}, filterBy: {checkName: $gate}) { pageInfo { hasNextPage } nodes { status conclusion completedAt } }${ciGate ? "\n  ciRuns: checkRuns(first: 3, filterBy: {checkName: $ciGate}) { pageInfo { hasNextPage } nodes { status conclusion } }" : ""}
} } } } }`;
export const openPullsQuery = (gate: boolean, ciGate = false, recordFiles = false) => `query($owner: String!, $name: String!, $base: String!, ${gate ? "$gate: String!, " : ""}${gate && ciGate ? "$ciGate: String!, " : ""}$first: Int!, $after: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(states: OPEN, baseRefName: $base, first: $first, after: $after, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number id isDraft baseRefName headRefName headRefOid mergeable updatedAt
        labels(first: ${ciGate ? 20 : 50}) { nodes { name } }${recordFiles ? "\n        changedFiles files(first: 5) { nodes { path changeType } }" : ""}
        mergeQueueEntry { state }
        timelineItems(last: ${ciGate ? 5 : 10}, itemTypes: [REMOVED_FROM_MERGE_QUEUE_EVENT]) { nodes { ... on RemovedFromMergeQueueEvent { createdAt reason } } }
        ${gate ? gateRunsFragment(ciGate) : ""}
      }
    }
  }
}`;

// The head of the merge queue with, per entry, whether the gate App has a gate run on the merge group commit.
export const QUEUE_GROUPS_QUERY = `query($owner: String!, $name: String!, $base: String!, $gate: String!, $first: Int!) {
  repository(owner: $owner, name: $name) {
    mergeQueue(branch: $base) {
      entries(first: $first) {
        totalCount
        nodes {
          pullRequest { number }
          baseCommit { oid }
          headCommit { oid checkSuites(first: 20) { pageInfo { hasNextPage } nodes {
            createdAt
            app { slug }
            checkRuns(first: 1, filterBy: {checkName: $gate}) { totalCount }
          } } }
        }
      }
    }
  }
}`;
interface QueueGroupNode {
  pullRequest: { number: number } | null;
  baseCommit: { oid: string } | null;
  headCommit: { oid: string; checkSuites: { pageInfo: { hasNextPage: boolean }; nodes: { createdAt: string; app: { slug: string } | null; checkRuns: { totalCount: number } | null }[] } | null } | null;
}

function gateRuns(n: OpenPullNode): OpenPull["gateRuns"] {
  const suites = n.commits?.nodes[0]?.commit.oid === n.headRefOid ? n.commits.nodes[0].commit.checkSuites : undefined;
  if (!suites || suites.pageInfo.hasNextPage || suites.nodes.some((s) => !s.checkRuns || s.checkRuns.pageInfo.hasNextPage)) return undefined;
  return suites.nodes.flatMap((s) => s.checkRuns!.nodes.map((r) => ({ status: r.status.toLowerCase(), conclusion: r.conclusion?.toLowerCase() ?? null, completed_at: r.completedAt })));
}

function ciMergeGroupRuns(n: OpenPullNode): OpenPull["ciMergeGroupRuns"] {
  const suites = n.commits?.nodes[0]?.commit.oid === n.headRefOid ? n.commits.nodes[0].commit.checkSuites : undefined;
  if (!suites || suites.pageInfo.hasNextPage || suites.nodes.some((s) => !s.ciRuns || s.ciRuns.pageInfo.hasNextPage)) return undefined;
  return suites.nodes.flatMap((s) => s.ciRuns!.nodes.map((r) => ({ status: r.status.toLowerCase(), conclusion: r.conclusion?.toLowerCase() ?? null })));
}

/** MergeQueueGithubPort over the shared GitHubClient. */
export function githubPort(
  gh: GitHubClient,
  repo: string,
  warn: (msg: string, data?: Record<string, unknown>) => void = () => {},
  sleep: (ms: number) => Promise<void> = (ms) => new Promise((r) => setTimeout(r, ms)),
): MergeQueueGithubPort {
  const [owner, name] = repo.split("/");
  // Reading checks through GraphQL may need a permission the token lacks. Without them the listing still names
  // every open PR, and the handler reads each gate over REST as before.
  let withGate = true;
  return {
    listOpenPulls: async (q) => {
      type Page = { repository: { pullRequests: { pageInfo: { hasNextPage: boolean; endCursor: string | null }; nodes: OpenPullNode[] } } | null };
      const ciGate = Boolean(q.ciMergeGroupCheck);
      const maxWithChecks = ciGate ? 20 : 50;
      const read = (gateEnabled = withGate) => gh.graphql<Page>(openPullsQuery(gateEnabled, ciGate, Boolean(q.recordFiles)), {
        owner, name, base: q.base, first: gateEnabled ? Math.min(q.first, maxWithChecks) : q.first, after: q.after ?? null,
        ...(gateEnabled ? { gate: q.gateCheckName, ...(ciGate ? { ciGate: q.ciMergeGroupCheck } : {}) } : {}),
      });
      const page = await read().catch((e: unknown) => {
        if (!withGate || !(e instanceof GitHubError) || e.status !== 200) throw e;
        // A transient GraphQL resource ceiling falls back for this page only; permission refusals latch `withGate = false`.
        const resourceLimit = typeof e.detail === "string" && e.detail.includes("RESOURCE_LIMITS_EXCEEDED");
        if (!resourceLimit) withGate = false;
        warn("merge-queue.listing-without-gate", { detail: e.detail });
        return read(false);
      });
      if (!page.repository) throw new Error(`merge-queue: repository ${repo} not found`);
      const { pageInfo, nodes } = page.repository.pullRequests;
      return {
        pulls: nodes.map((n) => ({
          number: n.number, node_id: n.id, draft: n.isDraft, head: { sha: n.headRefOid, ref: n.headRefName }, base: { ref: n.baseRefName },
          labels: (n.labels?.nodes ?? []).map((l) => ({ name: l.name })),
          mergeable: n.mergeable === "MERGEABLE" ? true : n.mergeable === "CONFLICTING" ? false : null,
          queued: !!n.mergeQueueEntry, removed: n.timelineItems.nodes.map((e) => ({ at: e.createdAt, reason: e.reason ?? null })), updated_at: n.updatedAt, gateRuns: gateRuns(n),
          ...(ciGate && withGate ? { ciMergeGroupRuns: ciMergeGroupRuns(n) } : {}),
          ...(n.files && n.changedFiles !== undefined && n.files.nodes.length === n.changedFiles
            ? { files: n.files.nodes.map((f) => ({ filename: f.path, status: f.changeType === "ADDED" ? "added" : f.changeType.toLowerCase() })) } : {}),
        })),
        next: pageInfo.hasNextPage && pageInfo.endCursor ? pageInfo.endCursor : undefined,
      };
    },
    listOpenPullNumbers: async (sha) => (await gh.listCommitPulls(sha)).filter((p) => p.state === "open").map((p) => p.number),
    getPull: async (n) => {
      const p = (await gh.getPr(n)) as unknown as RawPull;
      return { ...summary(p), state: p.state ?? "open", mergeable: p.mergeable ?? null, mergeable_state: p.mergeable_state ?? "unknown", changed_files: p.changed_files };
    },
    listPullFiles: async (n) => (await gh.listPrFiles(n)).map((f) => ({ filename: f.filename, previous_filename: f.previous_filename, status: f.status })),
    listCheckRunsForRef: async (ref, q) => {
      const runs: CheckRun[] = [];
      let total = 0;
      for (let page = 1; page <= 10; page++) {
        const res = await gh.request<{ total_count?: number; check_runs: CheckRun[] }>(
          "GET",
          `/repos/${repo}/commits/${ref}/check-runs`,
          { query: { check_name: q.check_name, per_page: 100, page } },
        );
        const batch = res.data.check_runs ?? [];
        total = Math.max(total, res.data.total_count ?? batch.length);
        runs.push(...batch);
        if (batch.length < 100 || runs.length >= total) break;
      }
      if (total > runs.length) throw new Error(`merge-queue: check-runs truncated (${runs.length}/${total})`);
      return runs;
    },
    getQueueHistory: async (id) => {
      const query = `query($id: ID!) { node(id: $id) { ... on PullRequest {
        mergeQueueEntry { state }
        timelineItems(last: 10, itemTypes: [REMOVED_FROM_MERGE_QUEUE_EVENT]) {
          nodes { ... on RemovedFromMergeQueueEvent { createdAt reason } }
        }
      } } }`;
      type History = { mergeQueueEntry: { state: string } | null; timelineItems: { nodes: { createdAt: string; reason?: string | null }[] } };
      const { node } = await gh.graphql<{ node: History | null }>(query, { id });
      return node && { queued: !!node.mergeQueueEntry, removed: node.timelineItems.nodes.map((e) => ({ at: e.createdAt, reason: e.reason ?? null })) };
    },
    listQueueGroups: async (q) => {
      type Page = { repository: { mergeQueue: { entries: { totalCount?: number; nodes: QueueGroupNode[] } } | null } | null };
      const page = await gh.graphql<Page>(QUEUE_GROUPS_QUERY, { owner, name, base: q.base, gate: q.gateCheckName, first: q.first });
      const groups: QueueGroup[] & { totalCount?: number } = [];
      const totalCount = page.repository?.mergeQueue?.entries.totalCount;
      if (typeof totalCount === "number" && Number.isInteger(totalCount) && totalCount >= 0) groups.totalCount = totalCount;
      for (const n of page.repository?.mergeQueue?.entries.nodes ?? []) {
        if (!n.pullRequest || !n.headCommit || !n.baseCommit) continue;
        const suites = n.headCommit.checkSuites;
        // More suites than one page, or unreadable runs: unknown, never "missing".
        const readable = !!suites && !suites.pageInfo.hasNextPage && suites.nodes.every((s) => !!s.checkRuns);
        const gate = readable ? suites.nodes.some((s) => s.app?.slug === q.gateAppSlug && s.checkRuns!.totalCount > 0) : undefined;
        // The commit's own date is the pull request's, not the group's. The first check suite on the group commit
        // appears when GitHub asks for checks, which is when hygiene was asked too. No suite yet: too new to judge.
        const first = (suites?.nodes ?? []).map((s) => s.createdAt).sort()[0];
        if (!first) continue;
        groups.push({ number: n.pullRequest.number, head_sha: n.headCommit.oid, base_sha: n.baseCommit.oid, created_at: first, gate });
      }
      return groups;
    },
    enqueuePullRequest: async (i) => {
      try {
        const entry = await gh.enqueuePullRequest(i.pullRequestId, i.expectedHeadOid);
        if (!entry.state) throw new Error("merge-queue: enqueuePullRequest returned no queue entry");
        return "enqueued";
      } catch (e) {
        if (e instanceof GitHubError && e.status === 200 && e.graphqlType === "UNPROCESSABLE") return "unprocessable";
        throw e;
      }
    },
    mergePullRequest: async (i) => {
      const delays = [250, 500, 900, 1500, 2200];
      for (let attempt = 0; ; attempt++) {
        const res = await gh.request<{ merged?: boolean; message?: string }>(
          "PUT",
          `/repos/${repo}/pulls/${i.pullNumber}/merge`,
          {
            body: { merge_method: "squash", sha: i.expectedHeadOid },
            allow: [405, 409, 422],
          },
        );
        if (res.status === 200 && res.data?.merged) return "merged";
        const msg = typeof res.data?.message === "string" ? res.data.message : "";
        const transientRace = (res.status === 405 || res.status === 409)
          && /base branch was modified|merge already in progress/i.test(msg);
        if (transientRace && attempt < delays.length) {
          await sleep(delays[attempt]! + Math.floor(Math.random() * 200));
          continue;
        }
        warn("merge-queue.direct-merge-rejected", { pr: i.pullNumber, status: res.status, message: msg.slice(0, 200) });
        if (res.status === 409 || transientRace) return "conflict";
        return "unprocessable";
      }
    },
  };
}

/**
 * The `merge_group.checks_requested` event GitHub sent for this group, rebuilt for hygiene. Hygiene takes the PRs of
 * the group from `head_ref` and from the commits between `base_sha` and `head_sha`, and reads everything else itself.
 */
export function groupGateEvent(g: QueueGroup, baseRef: string, repo: string): NormalizedEvent {
  return {
    kind: "merge_group.checks_requested", delivery: `merge-queue-gate-${g.head_sha}`, repo, sender: { id: null, login: null },
    merge_group: { head_sha: g.head_sha, head_ref: `refs/heads/gh-readonly-queue/${baseRef}/pr-${g.number}-${g.base_sha}`, base_sha: g.base_sha, base_ref: `refs/heads/${baseRef}` },
  };
}

/**
 * Rebuilt `pull_request.synchronize` event for an open PR whose initial hygiene webhook was missed.
 * Hygiene reads all authoritative PR details from GitHub.
 */
export function prGateEvent(p: OpenPull, repo: string): NormalizedEvent {
  return {
    kind: "pull_request.synchronize", delivery: `merge-queue-pr-gate-${p.head.sha}`, repo, sender: { id: null, login: null },
    pr: {
      number: p.number, head_sha: p.head.sha, base_ref: p.base.ref, head_ref: p.head.ref, head_repo: null,
      title: "", author_id: 0, author_login: "", state: "open", merged: false, merge_commit_sha: null,
    },
  };
}

export interface MergeQueuePorts {
  invoker: FunctionInvoker;
  store?: Pick<ObjectStore, "get" | "put">;
  tokens?: TokenSource;
  fetch?: FetchLike;
  sleep?: (ms: number) => Promise<void>;
  logger?: Logger;
}

export function makeMergeQueueHandler(env: Record<string, string | undefined>, ports: MergeQueuePorts) {
  const e = readEnv(REQUIRED_ENV, ["GITHUB_API_BASE"] as const, { ...env, CONTENT_REPO: env.CONTENT_REPO ?? DEFAULT_REPO });
  const config = configFromEnv({ ...env, CONTENT_REPO: e.CONTENT_REPO });
  const log = ports.logger ?? makeLogger({ fn: "merge-queue" });
  const tokens = ports.tokens ?? new BrokerTokenSource(ports.invoker, e.BROKER_FUNCTION_NAME);
  // Gate backstop (ADR 5034): only when the deployment names the hygiene function and lets this role invoke it.
  const hygiene = env.HYGIENE_FUNCTION_NAME;
  const requestGroupGate = hygiene ? (g: QueueGroup) => ports.invoker.invokeAsync(hygiene, groupGateEvent(g, config.baseRef, e.CONTENT_REPO)) : undefined;
  const requestPrGate = hygiene ? (p: OpenPull) => ports.invoker.invokeAsync(hygiene, prGateEvent(p, e.CONTENT_REPO)) : undefined;
  const cursorBucket = env.SCAN_CURSOR_BUCKET || env.QUEUE_CI_BUCKET;
  const cursorStore = cursorBucket ? (ports.store ?? new S3ObjectStore()) : undefined;
  let nextScanCursor: string | undefined;
  const scanCursor = {
    cycle: 0,
    get: () => nextScanCursor,
    set: (cursor: string | undefined) => {
      if (nextScanCursor !== undefined && cursor === undefined) scanCursor.cycle++;
      nextScanCursor = cursor;
    },
    ...(cursorBucket && cursorStore ? {
      load: async (): Promise<ScanCursorState | undefined> => {
        try {
          const raw = await cursorStore.get(cursorBucket, SCAN_CURSOR_KEY);
          if (!raw) return undefined;
          const parsed = JSON.parse(raw.toString("utf8")) as { cursor?: unknown; cycle?: unknown };
          const cursor = typeof parsed?.cursor === "string" && parsed.cursor.length > 0 ? parsed.cursor : undefined;
          const cycle = typeof parsed?.cycle === "number" && Number.isSafeInteger(parsed.cycle) && parsed.cycle >= 0 ? parsed.cycle : 0;
          nextScanCursor = cursor;
          scanCursor.cycle = cycle;
          return { ...(cursor !== undefined ? { cursor } : {}), cycle };
        } catch (err) {
          log.warn("merge-queue.scan-cursor-load-failed", { error: err instanceof Error ? err.message.slice(0, 200) : String(err) });
          return undefined;
        }
      },
      save: async (state: ScanCursorState): Promise<void> => {
        try {
          await cursorStore.put(cursorBucket, SCAN_CURSOR_KEY, JSON.stringify(state), { contentType: "application/json" });
        } catch (err) {
          log.warn("merge-queue.scan-cursor-save-failed", { error: err instanceof Error ? err.message.slice(0, 200) : String(err) });
        }
      },
    } : {}),
  };
  let cachedPolicy: { at: number; globs: string[] } | undefined;
  const POLICY_CACHE_MS = 5 * 60_000;
  const run = async (event: MergeQueueEvent, gh: GitHubClient) => {
    let globs: string[];
    const now = Date.now();
    if (cachedPolicy && now - cachedPolicy.at < POLICY_CACHE_MS) {
      globs = cachedPolicy.globs;
    } else {
      const text = await gh.getFileContent(config.baseRef, "policy/paths.yaml");
      // A missing policy file (or base) reads as undefined; one extra call tells "no main yet" apart (ADR 5062).
      if (text === undefined && !(await gh.branchExists(config.baseRef))) {
        log.warn("merge-queue.base-missing", { branch: config.baseRef, github_calls: gh.used });
        return { enqueued: [], skipped: {}, calls: gh.used, truncated: false, base_missing: true } satisfies MergeQueueResult;
      }
      const platform = (text ? (parseYaml(text) as { platform?: unknown }).platform : undefined);
      // Fail closed: without a readable platform list every path counts as platform, so nothing is enqueued.
      globs = Array.isArray(platform) && platform.every((g) => typeof g === "string") ? (platform as string[]) : ["**"];
      if (text !== undefined) cachedPolicy = { at: now, globs };
    }
    const policy = { paths: { platform: globs } } as unknown as Policy;
    return new MergeQueue({ config, github: githubPort(gh, e.CONTENT_REPO, (m, d) => log.warn(m, d), ports.sleep), isPlatformPath: (p) => isPlatformPath(p, policy), log: (m, d) => log.info(m, d), sleep: ports.sleep, requestGroupGate, requestPrGate, scanCursor }).run(event ?? {});
  };
  // Every admission needs REST reads. Coalesce webhook hints into the existing scheduled
  // scan only on confirmed core exhaustion. Never suppress the scan or its GraphQL gate backstop.
  let coreResetAt = 0;
  return async (event: MergeQueueEvent): Promise<MergeQueueResult> => {
    const failedOrForeignGate = event?.kind === "check_run.completed" &&
      (event.check?.conclusion !== "success" || event.check.app_slug !== config.gateAppSlug);
    if ((event?.repo && event.repo !== e.CONTENT_REPO) || event?.kind === "merge_group.destroyed" || failedOrForeignGate) {
      return { enqueued: [], skipped: {}, calls: 0, truncated: false };
    }
    if (event?.kind && Date.now() < coreResetAt) {
      log.info("merge-queue.deferred", { kind: event.kind, reset_at_ms: coreResetAt, github_calls: 0 });
      return { enqueued: [], skipped: {}, calls: 0, truncated: true };
    }
    // The policy read and slack for retries; the handler enforces maxApiCalls itself.
    const gh = new GitHubClient({ tokens, repo: e.CONTENT_REPO, baseUrl: e.GITHUB_API_BASE, fetch: ports.fetch, sleep: ports.sleep, budget: config.maxApiCalls + 10 });
    let r: MergeQueueResult;
    try {
      r = await run(event, gh);
    } catch (error) {
      if (error instanceof RateLimitedError && error.exhaustedResource === "core" && Number.isFinite(error.waitMs)) {
        coreResetAt = Date.now() + Math.min(error.waitMs, 3_600_000);
        log.warn("merge-queue.core-exhausted", { reset_at_ms: coreResetAt, github_calls: gh.used });
      }
      throw error;
    }
    log.info("merge-queue.done", { enqueued: r.enqueued, ...(r.merged?.length ? { merged: r.merged } : {}), skipped: r.skipped, calls: r.calls, truncated: r.truncated, github_calls: gh.used });
    return r;
  };
}

let cached: ReturnType<typeof makeMergeQueueHandler> | undefined;

export async function handler(event: MergeQueueEvent) {
  cached ??= makeMergeQueueHandler(process.env, { invoker: new LambdaInvoker() });
  return cached(event);
}
