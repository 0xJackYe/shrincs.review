// Local dry run of the merge train (ADR 5098): real candidates and real batches against the live repository,
// read-only, with a personal token (GH_TOKEN) and no AWS. Nothing is pushed. Each cycle appends a line to
// <WORK_DIR>/report.jsonl. Usage:
//   GH_TOKEN=$(gh auth token) bun infra/train/src/dry-run.ts --repo <owner/name> --work /tmp/train --cycles 1 --max-batch 100 [--ignore-hold]
import { appendFileSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { runRecordGroupChecks } from "./checks.ts";
import { EnvToken, GitHub } from "./github.ts";
import { Train, type CycleReport } from "./train.ts";
import { ensureDeps, manifestPaths, materialize } from "./workspace.ts";

const arg = (name: string, d: string) => {
  const i = process.argv.indexOf(`--${name}`);
  return i > 0 ? process.argv[i + 1]! : d;
};
const work = arg("work", "/tmp/merge-train-dry-run");
const cycles = Number(arg("cycles", "1"));
// The repository is configuration (ADR 0001): pass it, as CONTENT_REPO is passed to the host.
const repo = arg("repo", process.env.CONTENT_REPO ?? "");
if (!/^[A-Za-z0-9-]+\/[A-Za-z0-9._-]+$/.test(repo)) throw new Error("--repo owner/name (or CONTENT_REPO) is required");
const [owner, name] = repo.split("/") as [string, string];
const token = process.env.GH_TOKEN;
if (!token) throw new Error("GH_TOKEN is required (gh auth token)");
mkdirSync(work, { recursive: true });

const gh = new GitHub(new EnvToken(token));
const contextFile = join(work, "implementer-context.json");
let train: Train;
const reportFile = join(work, "report.jsonl");

train = new Train(
  { mode: "dry-run", owner, name, base: "main", mirrorDir: join(work, "mirror.git"), workDir: join(work, "work"), maxBatch: Number(arg("max-batch", "100")),
    identity: { name: "shrincs-review-train[bot]", email: "shrincs-review-train[bot]@users.noreply.github.com" },
    ignoreHoldInDryRun: process.argv.includes("--ignore-hold") },
  gh,
  async (batch) => {
    const deps = await ensureDeps(train.git, batch.tip, join(work, "deps"), process.env);
    const tree = join(work, "work", "batch");
    await materialize(join(work, "mirror.git"), batch.tip, tree, deps, await manifestPaths(train.git, batch.tip), process.env);
    // ci.yml: the public index, else shape-only checks.
    let ctx: string | null = contextFile;
    try {
      const r = await fetch("https://shrincs.review/api/v1/implementer/context-index", { signal: AbortSignal.timeout(20_000) });
      if (!r.ok) throw new Error(String(r.status));
      writeFileSync(contextFile, await r.text());
    } catch {
      ctx = null;
    }
    return runRecordGroupChecks(tree, process.env as Record<string, string>, ctx);
  },
  {
    report: async (r: CycleReport) => void appendFileSync(reportFile, JSON.stringify(r) + "\n"),
    prState: async () => {},
  },
);

await train.ensureMirror();
for (let i = 0; i < cycles; i++) {
  const r = await train.cycle();
  const b = r.batch;
  console.log(JSON.stringify({
    cycle: i + 1, candidates: r.candidates, held: r.held, eligible_open: train.eligibleCount, skips: train.skipCounts(),
    would_push: r.pushed?.prs.length ?? 0, dropped: b?.dropped.map((d) => `${d.number}:${d.reason}`), checks: b?.checks, rebuilds: b?.rebuilds,
    ms: r.ms, graphql_points: r.graphqlPoints, rate_remaining: gh.lastRate?.remaining,
  }));
}
