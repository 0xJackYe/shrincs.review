// Operator-run post-deploy helper: re-trigger `shrincs-gate` on open PRs whose latest gate failure predates a
// `shrincs-review-hygiene` Lambda update.
//
// When a hygiene Lambda release relaxes a checker rule or fixes a false positive, previously-evaluated open PRs keep
// their stale `shrincs-gate: failure` status until edited or pushed. This script finds open PRs whose most recent
// `shrincs-gate` run concluded FAILURE strictly before the cutoff timestamp (default: the live Lambda's `LastModified`),
// and—only when `--apply` is passed—nudges each PR via a no-op trailing-space toggle on the PR body (`pull_request.edited`),
// which routes directly to `hygiene` and the merge train without triggering CI job re-runs.
//
// Usage:
//   bun run recheck-stale-gate [--head-prefix t/TASK-046] [--since <ISO>] [--apply]
//   bun scripts/ops/recheck-stale-gate.ts --help
import { spawnSync } from "node:child_process";

export const DEFAULT_REPO = "shrincsnet/shrincs.review";
export const DEFAULT_LAMBDA = "shrincs-review-hygiene";
export const DEFAULT_CHECK_NAME = "shrincs-gate";

export interface RecheckArgs {
  repo: string;
  lambdaName: string;
  since?: string;
  headPrefix?: string;
  limit: number;
  max: number;
  delayMs: number;
  apply: boolean;
  help: boolean;
}

export interface GateRollupEntry {
  name?: string | null;
  conclusion?: string | null;
  status?: string | null;
  completedAt?: string | null;
  startedAt?: string | null;
}

export interface OpenPrSummary {
  number: number;
  headRefName: string;
  body?: string | null;
  isDraft?: boolean;
  statusCheckRollup?: GateRollupEntry[] | null;
}

export interface StaleGateCandidate {
  number: number;
  headRefName: string;
  body: string;
  completedAt: string;
}

export type CmdRunner = (cmd: string, args: string[]) => string;

/** Enforces protocol F4: writes are permitted only inside `shrincsnet/*`. */
export function assertAllowedRepo(repo: string): void {
  if (!/^shrincsnet\/[A-Za-z0-9._-]+$/.test(repo)) {
    throw new Error(`refused repo "${repo}": writes are restricted to shrincsnet/*`);
  }
}

/** Parses an AWS Lambda `LastModified` string (e.g. `2026-12-16T01:21:21.000+0000`) or ISO-8601 timestamp into epoch ms. */
export function parseTimestampMs(raw: string): number {
  const normalized = raw.trim().replace(/([+-]\d{2})(\d{2})$/, "$1:$2");
  const ms = Date.parse(normalized);
  if (!Number.isFinite(ms)) throw new Error(`invalid timestamp: "${raw}"`);
  return ms;
}

export function parseArgs(argv: readonly string[]): RecheckArgs {
  const out: RecheckArgs = {
    repo: DEFAULT_REPO,
    lambdaName: DEFAULT_LAMBDA,
    limit: 200,
    max: 200,
    delayMs: 200,
    apply: false,
    help: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i] as string;
    const val = (): string => {
      const v = argv[++i];
      if (v === undefined || v.startsWith("--")) throw new Error(`${k} requires a value`);
      return v;
    };
    const posInt = (name: string, allowZero = false): number => {
      const n = Number(val());
      if (!Number.isInteger(n) || (allowZero ? n < 0 : n <= 0)) throw new Error(`${name} must be a ${allowZero ? "non-negative" : "positive"} integer`);
      return n;
    };
    switch (k) {
      case "--help": case "-h": out.help = true; break;
      case "--repo": out.repo = val(); break;
      case "--lambda": out.lambdaName = val(); break;
      case "--since": out.since = val(); break;
      case "--head-prefix": out.headPrefix = val(); break;
      case "--limit": out.limit = posInt("--limit"); break;
      case "--max": out.max = posInt("--max"); break;
      case "--delay-ms": out.delayMs = posInt("--delay-ms", true); break;
      case "--apply": out.apply = true; break;
      default: throw new Error(`unknown option: ${k}`);
    }
  }
  assertAllowedRepo(out.repo);
  if (out.since !== undefined) parseTimestampMs(out.since);
  return out;
}

/** Selects open non-draft PRs whose latest `shrincs-gate` run concluded FAILURE strictly before `cutoffMs`. */
export function selectStaleGatePrs(
  prs: readonly OpenPrSummary[],
  cutoffMs: number,
  opts: { headPrefix?: string; checkName?: string; max?: number } = {},
): StaleGateCandidate[] {
  const checkName = opts.checkName ?? DEFAULT_CHECK_NAME;
  const out: StaleGateCandidate[] = [];
  for (const pr of prs) {
    if (pr.isDraft) continue;
    if (opts.headPrefix && !pr.headRefName.startsWith(opts.headPrefix)) continue;
    const runs = (pr.statusCheckRollup ?? []).filter((c) => c.name === checkName);
    if (runs.length === 0) continue;
    const latest = [...runs].sort((a, b) => {
      const at = a.completedAt ?? a.startedAt ?? "";
      const bt = b.completedAt ?? b.startedAt ?? "";
      return at.localeCompare(bt);
    }).at(-1);
    if (!latest || (latest.conclusion ?? "").toUpperCase() !== "FAILURE") continue;
    if (!latest.completedAt) continue;
    const completedMs = parseTimestampMs(latest.completedAt);
    if (completedMs < cutoffMs) {
      out.push({
        number: pr.number,
        headRefName: pr.headRefName,
        body: pr.body ?? "",
        completedAt: latest.completedAt,
      });
    }
  }
  out.sort((a, b) => a.number - b.number);
  return opts.max !== undefined ? out.slice(0, opts.max) : out;
}

/** Produces a visually identical body string that guarantees GitHub emits `pull_request.edited`. */
export function toggleTrailingSpace(body: string): string {
  return body.endsWith(" ") ? body.slice(0, -1) : `${body} `;
}

export function defaultRunner(cmd: string, args: string[]): string {
  const res = spawnSync(cmd, args, { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
  if (res.status !== 0) {
    throw new Error(`${cmd} ${args.slice(0, 4).join(" ")} failed (exit ${res.status}): ${(res.stderr || res.stdout).trim()}`);
  }
  return res.stdout;
}

export async function runRecheck(
  args: RecheckArgs,
  deps: { run?: CmdRunner; sleep?: (ms: number) => Promise<void>; log?: (line: string) => void } = {},
): Promise<{ cutoffIso: string; candidates: StaleGateCandidate[]; triggered: number; failed: { number: number; error: string }[] }> {
  const run = deps.run ?? defaultRunner;
  const sleep = deps.sleep ?? ((ms: number) => new Promise((r) => setTimeout(r, ms)));
  const log = deps.log ?? ((line: string) => console.log(line));

  const cutoffRaw = args.since ?? run("aws", [
    "lambda", "get-function-configuration",
    "--function-name", args.lambdaName,
    "--query", "LastModified",
    "--output", "text",
  ]).trim();
  const cutoffMs = parseTimestampMs(cutoffRaw);
  const cutoffIso = new Date(cutoffMs).toISOString();

  const ghListArgs = [
    "pr", "list",
    "--repo", args.repo,
    "--state", "open",
    "--limit", String(args.limit),
    "--json", "number,headRefName,body,isDraft,statusCheckRollup",
  ];
  if (args.headPrefix) ghListArgs.push("--search", `head:${args.headPrefix}`);
  const prs = JSON.parse(run("gh", ghListArgs)) as OpenPrSummary[];
  const candidates = selectStaleGatePrs(prs, cutoffMs, { headPrefix: args.headPrefix, max: args.max });

  log(`cutoff=${cutoffIso} scanned=${prs.length} stale_gate_failures=${candidates.length} mode=${args.apply ? "apply" : "dry-run"}`);
  if (!args.apply) {
    for (const c of candidates) log(`  [dry-run] #${c.number} ${c.headRefName} (last failed ${c.completedAt})`);
    return { cutoffIso, candidates, triggered: 0, failed: [] };
  }

  let triggered = 0;
  const failed: { number: number; error: string }[] = [];
  for (let i = 0; i < candidates.length; i++) {
    const c = candidates[i] as StaleGateCandidate;
    try {
      run("gh", [
        "api", "--method", "PATCH",
        `repos/${args.repo}/pulls/${c.number}`,
        "-f", `body=${toggleTrailingSpace(c.body)}`,
      ]);
      triggered++;
      if ((i + 1) % 15 === 0 || i + 1 === candidates.length) {
        log(`  re-triggered ${i + 1}/${candidates.length} (last: #${c.number})`);
      }
    } catch (e) {
      failed.push({ number: c.number, error: e instanceof Error ? e.message : String(e) });
    }
    if (args.delayMs > 0 && i + 1 < candidates.length) await sleep(args.delayMs);
  }
  log(`done: triggered=${triggered} failed=${failed.length}`);
  return { cutoffIso, candidates, triggered, failed };
}

const USAGE = `Usage: bun scripts/ops/recheck-stale-gate.ts [options]

Re-trigger shrincs-gate on open PRs whose latest gate failure predates a hygiene Lambda deploy.
Defaults to dry-run; pass --apply to emit pull_request.edited nudges.

Options:
  --repo <owner/name>     Target repository (default: ${DEFAULT_REPO}; shrincsnet/* only)
  --lambda <name>         Hygiene Lambda name for automatic cutoff (default: ${DEFAULT_LAMBDA})
  --since <ISO>           Explicit cutoff timestamp instead of querying AWS Lambda LastModified
  --head-prefix <prefix>  Filter open PRs by head branch prefix (e.g. t/TASK-046 or t/)
  --limit <n>             Max open PRs to fetch from GitHub (default: 200)
  --max <n>               Max PRs to re-trigger in one run (default: 200)
  --delay-ms <ms>         Delay between PATCH calls in ms (default: 200)
  --apply                 Actually PATCH PR bodies to trigger pull_request.edited (default: dry-run)
  -h, --help              Show this help`;

if (import.meta.main) {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    console.log(USAGE);
    process.exit(0);
  }
  const result = await runRecheck(args);
  if (result.failed.length > 0) process.exit(1);
}
