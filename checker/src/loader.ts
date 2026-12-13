import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { basename, join, relative } from "node:path";
import { parse as parseYaml } from "yaml";
import { parseFrontMatter } from "./frontmatter.ts";
import { err, type Issue } from "./issues.ts";
import type {
  CommonFrontMatter, DecisionFrontMatter, FindingBundle, FindingFrontMatter, GovernanceRoster, GraveyardFrontMatter,
  LeadFrontMatter, PersonFile, PinFrontMatter, RecordFile, RepoContent, ReviewFrontMatter, TaskFrontMatter,
  WithdrawalFrontMatter,
} from "./model.ts";

function walk(dir: string, pred: (p: string) => boolean, out: string[] = []): string[] {
  if (!existsSync(dir)) return out;
  for (const name of readdirSync(dir).sort()) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) walk(p, pred, out);
    else if (pred(p)) out.push(p);
  }
  return out;
}

/** Repo paths in records and issues always use "/", whatever the platform's separator is (Windows: "\\"). */
export function toPosix(p: string): string {
  return p.split("\\").join("/");
}

/** Path of `abs` below `root` with "/" separators. `rel` is injectable so tests can pass `path.win32.relative`. */
export function repoPath(root: string, abs: string, rel: (from: string, to: string) => string = relative): string {
  return toPosix(rel(root, abs));
}

/** Predicate for `walk`: does the file name (not the whole native path) match `re`? `base` is injectable for tests. */
export function nameMatches(re: RegExp, base: (p: string) => string = basename): (p: string) => boolean {
  return (p) => re.test(base(p));
}

/** Adapter records live at crosstest/adapters/ADP-<x>/ADP-<x>.md; `p` may be a native path. */
export function isAdapterRecord(p: string): boolean {
  return /\/ADP-[^/]+\/ADP-[^/]+\.md$/.test(toPosix(p));
}

export function readRecord<F>(root: string, abs: string): RecordFile<F> {
  const rel = repoPath(root, abs);
  const { data, body } = parseFrontMatter(readFileSync(abs, "utf8"), rel);
  return { path: rel, data: data as F, body };
}

/**
 * Optional sink: when the caller passes an issue list, malformed files are reported there (rule `schema.front-matter`)
 * and skipped instead of aborting the whole load. Without a sink the loader throws, as before.
 */
function tryRead<F>(root: string, abs: string, issues?: Issue[]): RecordFile<F>[] {
  if (!issues) return [readRecord<F>(root, abs)];
  try {
    return [readRecord<F>(root, abs)];
  } catch (e) {
    const rel = repoPath(root, abs);
    issues.push(err(rel, "schema.front-matter", (e as Error).message.replace(`${rel}: `, "")));
    return [];
  }
}

/**
 * Cooperative async variant of `loadRepo` that yields to the event loop every `yieldEvery` files so large repos
 * do not stall HTTP request handling on a single-threaded server.
 */
export async function loadRepoAsync(root: string, issues?: Issue[], yieldEvery = 25): Promise<RepoContent> {
  // Keep the Effect runtime off the synchronous checker and Lambda import path.
  const { runRepoLoad } = await import("./repo-load.ts");
  return runRepoLoad(root, issues, yieldEvery);
}

function recordReader(root: string, issues?: Issue[]) {
  return <F>(dir: string, re: RegExp): RecordFile<F>[] =>
    walk(join(root, dir), nameMatches(re)).flatMap((p) => tryRead<F>(root, p, issues));
}

function readYaml<T>(path: string, fallback: T, issues?: Issue[]): T {
  if (!existsSync(path)) return fallback;
  try {
    return (parseYaml(readFileSync(path, "utf8"), { schema: "core", uniqueKeys: true }) as T) ?? fallback;
  } catch (e) {
    if (!issues) throw e;
    issues.push(err(path, "schema.yaml", (e as Error).message));
    return fallback;
  }
}

export function loadGovernance(root: string, issues?: Issue[]): GovernanceRoster {
  const g = join(root, "governance");
  const read = <T>(name: string, fallback: T) => readYaml(join(g, name), fallback, issues);
  return {
    maintainers: read("maintainers.yaml", { maintainers: [] as GovernanceRoster["maintainers"] }).maintainers ?? [],
    badges: read("badges.yaml", { badges: [] as GovernanceRoster["badges"] }).badges ?? [],
    exceptions: read("exceptions.yaml", { exceptions: [] as GovernanceRoster["exceptions"] }).exceptions ?? [],
    conflicts: read("conflicts.yaml", { conflicts: [] as GovernanceRoster["conflicts"] }).conflicts ?? [],
    throughput: read("throughput.yaml", { throughput: [] as NonNullable<GovernanceRoster["throughput"]> }).throughput ?? [],
    implementers: read("implementers.yaml", { implementers: [] as NonNullable<GovernanceRoster["implementers"]> }).implementers ?? [],
    org_admins: read("org-admins.yaml", { org_admins: [] as NonNullable<GovernanceRoster["org_admins"]> }).org_admins ?? [],
  };
}

export function loadFindings(root: string, issues?: Issue[]): FindingBundle[] {
  const records = recordReader(root, issues);
  const base = join(root, "findings");
  if (!existsSync(base)) return [];
  const out: FindingBundle[] = [];
  for (const name of readdirSync(base).sort()) {
    if (!/^FND-\d{6,}$/.test(name)) continue;
    const dir = join(base, name);
    const findingPath = join(dir, "finding.md");
    if (!existsSync(findingPath)) continue;
    const withdrawalPath = join(dir, "withdrawal.md");
    const findingRec = tryRead<FindingFrontMatter>(root, findingPath, issues)[0];
    if (!findingRec) continue;
    out.push({
      dir: repoPath(root, dir),
      finding: findingRec,
      reviews: records<ReviewFrontMatter>(relative(root, join(dir, "reviews")), /^REV-\d+\.md$/),
      decisions: records<DecisionFrontMatter>(relative(root, join(dir, "decisions")), /^DEC-\d+\.md$/),
      withdrawal: existsSync(withdrawalPath) ? tryRead<WithdrawalFrontMatter>(root, withdrawalPath, issues)[0] : undefined,
      evidence: walk(join(dir, "evidence"), () => true).map((p) => repoPath(root, p)),
    });
  }
  return out;
}

/**
 * Load every record in a repo checkout. Throws on malformed front matter (CI rejects those, REQ-1101),
 * unless `issues` is given, in which case malformed files are reported there and skipped.
 */
export function loadRepo(root: string, issues?: Issue[]): RepoContent {
  const records = recordReader(root, issues);
  const currentPath = join(root, "baseline", "CURRENT");
  const baselineCurrent = existsSync(currentPath) ? readFileSync(currentPath, "utf8").trim() : "R0";
  const nodes = [
    ...records<CommonFrontMatter>("graph", /^(CON|SPC|COD|IMP|QST)-.+\.md$/),
    ...records<CommonFrontMatter>("explainer/modules", /^EXP-.+\.md$/),
    ...records<CommonFrontMatter>("proofs/registry", /^PRF-.+\.md$/),
    ...records<CommonFrontMatter>("crosstest/vectors", /^TVS-.+\.md$/),
    ...walk(join(root, "crosstest/adapters"), isAdapterRecord).map((p) => readRecord<CommonFrontMatter>(root, p)),
  ];
  return {
    root,
    baselineCurrent,
    pins: records<PinFrontMatter>("baseline", /^PIN-R\d+-.+\.md$/),
    tasks: records<TaskFrontMatter>("tasks", /^TASK-\d+\.md$/),
    findings: loadFindings(root, issues),
    reviews: records<ReviewFrontMatter>("reviews", /^REV-\d+\.md$/),
    decisions: records<DecisionFrontMatter>("decisions", /^DEC-\d+\.md$/),
    leads: records<LeadFrontMatter>("leads", /^LEAD-\d+\.md$/),
    graveyard: records<GraveyardFrontMatter>("graveyard", /^GRV-\d+\.md$/),
    nodes,
    coverage: records<Record<string, unknown>>("findings/coverage", /^COV-.+\.md$/),
    people: records<PersonFile>("people", /^u\d+\.md$/),
    governance: loadGovernance(root, issues),
  };
}
