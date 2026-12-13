// Lambda entrypoint for `merge-queue` (Node 22, ESM; reserved concurrency 1). GitHub calls use an installation
// token from `broker-merge` (contents:write, pull_requests:write). The platform path list is read from
// `policy/paths.yaml` at the base branch on every run, so a policy change needs no redeploy.
import { parse as parseYaml } from "yaml";
import { isPlatformPath } from "../../../checker/src/pr.ts";
import type { Policy } from "../../../checker/src/policy.ts";
import { LambdaInvoker } from "../lib/aws/lambda.ts";
import { BrokerTokenSource } from "../lib/broker-client.ts";
import { DEFAULT_REPO, makeLogger, readEnv, type Logger } from "../lib/env.ts";
import { GitHubClient, GitHubError } from "../lib/github.ts";
import type { FetchLike, FunctionInvoker, TokenSource } from "../lib/ports.ts";
import { MergeQueue, type MergeQueueEvent, type MergeQueueResult } from "./handler.ts";
import type { CheckRun, MergeQueueConfig, MergeQueueGithubPort, OpenPull, PullDetail, PullSummary } from "./ports.ts";

export const REQUIRED_ENV = ["AWS_REGION", "CONTENT_REPO", "BROKER_FUNCTION_NAME"] as const; // broker-merge

export function configFromEnv(env: Record<string, string | undefined>): MergeQueueConfig {
  const missing = REQUIRED_ENV.filter((k) => !env[k]);
  if (missing.length) throw new Error(`merge-queue: missing env ${missing.join(", ")}`);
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
    maxApiCalls: int("MAX_API_CALLS_PER_RUN", 120),
    pageSize: Math.min(100, int("PAGE_SIZE", 50)),
    ignoredChecks: (env.IGNORED_CHECKS ?? "").split(",").map((s) => s.trim()).filter(Boolean),
    waitForChecks: env.WAIT_FOR_CHECKS === "true",
  };
}

type RawPull = PullSummary & Partial<Pick<PullDetail, "state" | "mergeable" | "mergeable_state" | "changed_files">>;

const summary = (p: RawPull): PullSummary => ({
  number: p.number, node_id: p.node_id, draft: p.draft === true, head: { sha: p.head.sha, ref: p.head.ref }, base: { ref: p.base.ref },
  labels: (p.labels ?? []).map((l) => ({ name: l.name })),
});

interface OpenPullNode {
  number: number; id: string; isDraft: boolean; baseRefName: string; headRefName: string; headRefOid: string; mergeable: string;
  labels: { nodes: { name: string }[] } | null;
  mergeQueueEntry: { state: string } | null;
  timelineItems: { nodes: { createdAt: string; reason?: string | null }[] };
  commits?: { nodes: { commit: { oid: string; checkSuites: {
    pageInfo: { hasNextPage: boolean };
    nodes: { checkRuns: { pageInfo: { hasNextPage: boolean }; nodes: { status: string; conclusion: string | null; completedAt: string | null }[] } | null }[];
  } | null } }[] };
}

// The gate's runs on the head commit, whichever App posted them: the scan only uses them to leave out PRs with
// no passing run at all. Which App, which run is newest and whose `external_id` it carries is read over REST.
const GATE_RUNS = `commits(last: 1) { nodes { commit { oid checkSuites(first: 10) { pageInfo { hasNextPage } nodes {
  checkRuns(first: 10, filterBy: {checkName: $gate}) { pageInfo { hasNextPage } nodes { status conclusion completedAt } }
} } } } }`;
export const openPullsQuery = (gate: boolean) => `query($owner: String!, $name: String!, $base: String!, ${gate ? "$gate: String!, " : ""}$first: Int!, $after: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(states: OPEN, baseRefName: $base, first: $first, after: $after, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number id isDraft baseRefName headRefName headRefOid mergeable
        labels(first: 50) { nodes { name } }
        mergeQueueEntry { state }
        timelineItems(last: 2, itemTypes: [REMOVED_FROM_MERGE_QUEUE_EVENT]) { nodes { ... on RemovedFromMergeQueueEvent { createdAt reason } } }
        ${gate ? GATE_RUNS : ""}
      }
    }
  }
}`;

function gateRuns(n: OpenPullNode): OpenPull["gateRuns"] {
  const suites = n.commits?.nodes[0]?.commit.oid === n.headRefOid ? n.commits.nodes[0].commit.checkSuites : undefined;
  if (!suites || suites.pageInfo.hasNextPage || suites.nodes.some((s) => !s.checkRuns || s.checkRuns.pageInfo.hasNextPage)) return undefined;
  return suites.nodes.flatMap((s) => s.checkRuns!.nodes.map((r) => ({ status: r.status.toLowerCase(), conclusion: r.conclusion?.toLowerCase() ?? null, completed_at: r.completedAt })));
}

/** MergeQueueGithubPort over the shared GitHubClient. */
export function githubPort(gh: GitHubClient, repo: string, warn: (msg: string, data?: Record<string, unknown>) => void = () => {}): MergeQueueGithubPort {
  const [owner, name] = repo.split("/");
  // Reading checks through GraphQL may need a permission the token lacks. Without them the listing still names
  // every open PR, and the handler reads each gate over REST as before.
  let withGate = true;
  return {
    listOpenPulls: async (q) => {
      type Page = { repository: { pullRequests: { pageInfo: { hasNextPage: boolean; endCursor: string | null }; nodes: OpenPullNode[] } } | null };
      const read = () => gh.graphql<Page>(openPullsQuery(withGate), { owner, name, base: q.base, first: q.first, after: q.after ?? null, ...(withGate ? { gate: q.gateCheckName } : {}) });
      const page = await read().catch((e: unknown) => {
        if (!withGate || !(e instanceof GitHubError) || e.status !== 200) throw e;
        withGate = false;
        warn("merge-queue.listing-without-gate", { detail: e.detail });
        return read();
      });
      if (!page.repository) throw new Error(`merge-queue: repository ${repo} not found`);
      const { pageInfo, nodes } = page.repository.pullRequests;
      return {
        pulls: nodes.map((n) => ({
          number: n.number, node_id: n.id, draft: n.isDraft, head: { sha: n.headRefOid, ref: n.headRefName }, base: { ref: n.baseRefName },
          labels: (n.labels?.nodes ?? []).map((l) => ({ name: l.name })),
          mergeable: n.mergeable === "MERGEABLE" ? true : n.mergeable === "CONFLICTING" ? false : null,
          queued: !!n.mergeQueueEntry, removed: n.timelineItems.nodes.map((e) => ({ at: e.createdAt, reason: e.reason ?? null })), gateRuns: gateRuns(n),
        })),
        next: pageInfo.hasNextPage && pageInfo.endCursor ? pageInfo.endCursor : undefined,
      };
    },
    listOpenPullNumbers: async (sha) => (await gh.listCommitPulls(sha)).filter((p) => p.state === "open").map((p) => p.number),
    getPull: async (n) => {
      const p = (await gh.getPr(n)) as unknown as RawPull;
      return { ...summary(p), state: p.state ?? "open", mergeable: p.mergeable ?? null, mergeable_state: p.mergeable_state ?? "unknown", changed_files: p.changed_files };
    },
    listPullFiles: async (n) => (await gh.listPrFiles(n)).map((f) => ({ filename: f.filename, previous_filename: f.previous_filename })),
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
        timelineItems(last: 2, itemTypes: [REMOVED_FROM_MERGE_QUEUE_EVENT]) {
          nodes { ... on RemovedFromMergeQueueEvent { createdAt reason } }
        }
      } } }`;
      type History = { mergeQueueEntry: { state: string } | null; timelineItems: { nodes: { createdAt: string; reason?: string | null }[] } };
      const { node } = await gh.graphql<{ node: History | null }>(query, { id });
      return node && { queued: !!node.mergeQueueEntry, removed: node.timelineItems.nodes.map((e) => ({ at: e.createdAt, reason: e.reason ?? null })) };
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
  };
}

export interface MergeQueuePorts {
  invoker: FunctionInvoker;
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
  return async (event: MergeQueueEvent) => {
    const failedOrForeignGate = event?.kind === "check_run.completed" &&
      (event.check?.conclusion !== "success" || event.check.app_slug !== config.gateAppSlug);
    if ((event?.repo && event.repo !== e.CONTENT_REPO) || event?.kind === "merge_group.destroyed" || failedOrForeignGate) {
      return { enqueued: [], skipped: {}, calls: 0, truncated: false };
    }
    // The policy read and slack for retries; the handler enforces maxApiCalls itself.
    const gh = new GitHubClient({ tokens, repo: e.CONTENT_REPO, baseUrl: e.GITHUB_API_BASE, fetch: ports.fetch, sleep: ports.sleep, budget: config.maxApiCalls + 10 });
    const text = await gh.getFileContent(config.baseRef, "policy/paths.yaml");
    // A missing policy file (or base) reads as undefined; one extra call tells "no main yet" apart (ADR 5062).
    if (text === undefined && !(await gh.branchExists(config.baseRef))) {
      log.warn("merge-queue.base-missing", { branch: config.baseRef, github_calls: gh.used });
      return { enqueued: [], skipped: {}, calls: gh.used, truncated: false, base_missing: true } satisfies MergeQueueResult;
    }
    const platform = (text ? (parseYaml(text) as { platform?: unknown }).platform : undefined);
    // Fail closed: without a readable platform list every path counts as platform, so nothing is enqueued.
    const globs = Array.isArray(platform) && platform.every((g) => typeof g === "string") ? (platform as string[]) : ["**"];
    const policy = { paths: { platform: globs } } as unknown as Policy;
    const r = await new MergeQueue({ config, github: githubPort(gh, e.CONTENT_REPO, (m, d) => log.warn(m, d)), isPlatformPath: (p) => isPlatformPath(p, policy), log: (m, d) => log.info(m, d), sleep: ports.sleep }).run(event ?? {});
    log.info("merge-queue.done", { enqueued: r.enqueued, skipped: r.skipped, calls: r.calls, truncated: r.truncated, github_calls: gh.used });
    return r;
  };
}

let cached: ReturnType<typeof makeMergeQueueHandler> | undefined;

export async function handler(event: MergeQueueEvent) {
  cached ??= makeMergeQueueHandler(process.env, { invoker: new LambdaInvoker() });
  return cached(event);
}
