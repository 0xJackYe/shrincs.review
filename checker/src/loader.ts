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
let sink: Issue[] | undefined;

function tryReadWith<F>(root: string, abs: string, issues?: Issue[]): RecordFile<F>[] {
  if (!issues) return [readRecord<F>(root, abs)];
  try {
    return [readRecord<F>(root, abs)];
  } catch (e) {
    const rel = repoPath(root, abs);
    issues.push(err(rel, "schema.front-matter", (e as Error).message.replace(`${rel}: `, "")));
    return [];
  }
}

function tryRead<F>(root: string, abs: string): RecordFile<F>[] {
  return tryReadWith<F>(root, abs, sink);
}

const yieldTick = (): Promise<void> => new Promise((r) => setImmediate(r));

function walkFast(dir: string, pred: (p: string) => boolean, out: string[] = []): string[] {
  if (!existsSync(dir)) return out;
  const entries = readdirSync(dir, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
  for (const ent of entries) {
    const p = join(dir, ent.name);
    if (ent.isDirectory()) walkFast(p, pred, out);
    else if (ent.isFile() && pred(p)) out.push(p);
    else if (ent.isSymbolicLink()) {
      if (statSync(p).isDirectory()) walkFast(p, pred, out);
      else if (pred(p)) out.push(p);
    }
  }
  return out;
}

async function recordsAsync<F>(root: string, dir: string, re: RegExp, issues: Issue[] | undefined, yieldEvery: number): Promise<RecordFile<F>[]> {
  const files = walkFast(join(root, dir), nameMatches(re));
  const out: RecordFile<F>[] = [];
  for (let i = 0; i < files.length; i++) {
    for (const rec of tryReadWith<F>(root, files[i] as string, issues)) out.push(rec);
    if ((i + 1) % yieldEvery === 0) await yieldTick();
  }
  return out;
}

async function loadFindingsAsync(root: string, issues: Issue[] | undefined, yieldEvery: number): Promise<FindingBundle[]> {
  const base = join(root, "findings");
  if (!existsSync(base)) return [];
  const out: FindingBundle[] = [];
  const names = readdirSync(base).sort();
  let count = 0;
  for (const name of names) {
    if (!/^FND-\d{6,}$/.test(name)) continue;
    const dir = join(base, name);
    const findingPath = join(dir, "finding.md");
    if (!existsSync(findingPath)) continue;
    const withdrawalPath = join(dir, "withdrawal.md");
    const findingRec = tryReadWith<FindingFrontMatter>(root, findingPath, issues)[0];
    if (!findingRec) continue;
    out.push({
      dir: repoPath(root, dir),
      finding: findingRec,
      reviews: await recordsAsync<ReviewFrontMatter>(root, relative(root, join(dir, "reviews")), /^REV-\d+\.md$/, issues, yieldEvery),
      decisions: await recordsAsync<DecisionFrontMatter>(root, relative(root, join(dir, "decisions")), /^DEC-\d+\.md$/, issues, yieldEvery),
      withdrawal: existsSync(withdrawalPath) ? tryReadWith<WithdrawalFrontMatter>(root, withdrawalPath, issues)[0] : undefined,
      evidence: walkFast(join(dir, "evidence"), () => true).map((p) => repoPath(root, p)),
    });
    if (++count % yieldEvery === 0) await yieldTick();
  }
  return out;
}

function loadGovernanceWith(root: string, issues?: Issue[]): GovernanceRoster {
  const prev = sink;
  sink = issues;
  try {
    return loadGovernance(root);
  } finally {
    sink = prev;
  }
}

/**
 * Cooperative async variant of `loadRepo` that yields to the event loop every `yieldEvery` files so large repos
 * do not stall HTTP request handling on a single-threaded server.
 */
export async function loadRepoAsync(root: string, issues?: Issue[], yieldEvery = 25): Promise<RepoContent> {
  const currentPath = join(root, "baseline", "CURRENT");
  const baselineCurrent = existsSync(currentPath) ? readFileSync(currentPath, "utf8").trim() : "R0";
  const adapterFiles = walkFast(join(root, "crosstest/adapters"), isAdapterRecord);
  const adapters: RecordFile<CommonFrontMatter>[] = [];
  for (let i = 0; i < adapterFiles.length; i++) {
    adapters.push(readRecord<CommonFrontMatter>(root, adapterFiles[i] as string));
    if ((i + 1) % yieldEvery === 0) await yieldTick();
  }
  const nodes = [
    ...(await recordsAsync<CommonFrontMatter>(root, "graph", /^(CON|SPC|COD|IMP|QST)-.+\.md$/, issues, yieldEvery)),
    ...(await recordsAsync<CommonFrontMatter>(root, "explainer/modules", /^EXP-.+\.md$/, issues, yieldEvery)),
    ...(await recordsAsync<CommonFrontMatter>(root, "proofs/registry", /^PRF-.+\.md$/, issues, yieldEvery)),
    ...(await recordsAsync<CommonFrontMatter>(root, "crosstest/vectors", /^TVS-.+\.md$/, issues, yieldEvery)),
    ...adapters,
  ];
  return {
    root,
    baselineCurrent,
    pins: await recordsAsync<PinFrontMatter>(root, "baseline", /^PIN-R\d+-.+\.md$/, issues, yieldEvery),
    tasks: await recordsAsync<TaskFrontMatter>(root, "tasks", /^TASK-\d+\.md$/, issues, yieldEvery),
    findings: await loadFindingsAsync(root, issues, yieldEvery),
    reviews: await recordsAsync<ReviewFrontMatter>(root, "reviews", /^REV-\d+\.md$/, issues, yieldEvery),
    decisions: await recordsAsync<DecisionFrontMatter>(root, "decisions", /^DEC-\d+\.md$/, issues, yieldEvery),
    leads: await recordsAsync<LeadFrontMatter>(root, "leads", /^LEAD-\d+\.md$/, issues, yieldEvery),
    graveyard: await recordsAsync<GraveyardFrontMatter>(root, "graveyard", /^GRV-\d+\.md$/, issues, yieldEvery),
    nodes,
    coverage: await recordsAsync<Record<string, unknown>>(root, "findings/coverage", /^COV-.+\.md$/, issues, yieldEvery),
    people: await recordsAsync<PersonFile>(root, "people", /^u\d+\.md$/, issues, yieldEvery),
    governance: loadGovernanceWith(root, issues),
  };
}

function records<F>(root: string, dir: string, re: RegExp): RecordFile<F>[] {
  return walk(join(root, dir), nameMatches(re)).flatMap((p) => tryRead<F>(root, p));
}

function readYaml<T>(path: string, fallback: T): T {
  if (!existsSync(path)) return fallback;
  try {
    return (parseYaml(readFileSync(path, "utf8"), { schema: "core", uniqueKeys: true }) as T) ?? fallback;
  } catch (e) {
    if (!sink) throw e;
    sink.push(err(path, "schema.yaml", (e as Error).message));
    return fallback;
  }
}

export function loadGovernance(root: string): GovernanceRoster {
  const g = join(root, "governance");
  return {
    maintainers: readYaml(join(g, "maintainers.yaml"), { maintainers: [] as GovernanceRoster["maintainers"] }).maintainers ?? [],
    badges: readYaml(join(g, "badges.yaml"), { badges: [] as GovernanceRoster["badges"] }).badges ?? [],
    exceptions: readYaml(join(g, "exceptions.yaml"), { exceptions: [] as GovernanceRoster["exceptions"] }).exceptions ?? [],
    conflicts: readYaml(join(g, "conflicts.yaml"), { conflicts: [] as GovernanceRoster["conflicts"] }).conflicts ?? [],
    throughput: readYaml(join(g, "throughput.yaml"), { throughput: [] as NonNullable<GovernanceRoster["throughput"]> }).throughput ?? [],
    implementers: readYaml(join(g, "implementers.yaml"), { implementers: [] as NonNullable<GovernanceRoster["implementers"]> }).implementers ?? [],
    org_admins: readYaml(join(g, "org-admins.yaml"), { org_admins: [] as NonNullable<GovernanceRoster["org_admins"]> }).org_admins ?? [],
  };
}

export function loadFindings(root: string): FindingBundle[] {
  const base = join(root, "findings");
  if (!existsSync(base)) return [];
  const out: FindingBundle[] = [];
  for (const name of readdirSync(base).sort()) {
    if (!/^FND-\d{6,}$/.test(name)) continue;
    const dir = join(base, name);
    const findingPath = join(dir, "finding.md");
    if (!existsSync(findingPath)) continue;
    const withdrawalPath = join(dir, "withdrawal.md");
    const findingRec = tryRead<FindingFrontMatter>(root, findingPath)[0];
    if (!findingRec) continue;
    out.push({
      dir: repoPath(root, dir),
      finding: findingRec,
      reviews: records<ReviewFrontMatter>(root, relative(root, join(dir, "reviews")), /^REV-\d+\.md$/),
      decisions: records<DecisionFrontMatter>(root, relative(root, join(dir, "decisions")), /^DEC-\d+\.md$/),
      withdrawal: existsSync(withdrawalPath) ? tryRead<WithdrawalFrontMatter>(root, withdrawalPath)[0] : undefined,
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
  sink = issues;
  try {
    return loadRepoInner(root);
  } finally {
    sink = undefined;
  }
}

function loadRepoInner(root: string): RepoContent {
  const currentPath = join(root, "baseline", "CURRENT");
  const baselineCurrent = existsSync(currentPath) ? readFileSync(currentPath, "utf8").trim() : "R0";
  const nodes = [
    ...records<CommonFrontMatter>(root, "graph", /^(CON|SPC|COD|IMP|QST)-.+\.md$/),
    ...records<CommonFrontMatter>(root, "explainer/modules", /^EXP-.+\.md$/),
    ...records<CommonFrontMatter>(root, "proofs/registry", /^PRF-.+\.md$/),
    ...records<CommonFrontMatter>(root, "crosstest/vectors", /^TVS-.+\.md$/),
    ...walk(join(root, "crosstest/adapters"), isAdapterRecord).map((p) => readRecord<CommonFrontMatter>(root, p)),
  ];
  return {
    root,
    baselineCurrent,
    pins: records<PinFrontMatter>(root, "baseline", /^PIN-R\d+-.+\.md$/),
    tasks: records<TaskFrontMatter>(root, "tasks", /^TASK-\d+\.md$/),
    findings: loadFindings(root),
    reviews: records<ReviewFrontMatter>(root, "reviews", /^REV-\d+\.md$/),
    decisions: records<DecisionFrontMatter>(root, "decisions", /^DEC-\d+\.md$/),
    leads: records<LeadFrontMatter>(root, "leads", /^LEAD-\d+\.md$/),
    graveyard: records<GraveyardFrontMatter>(root, "graveyard", /^GRV-\d+\.md$/),
    nodes,
    coverage: records<Record<string, unknown>>(root, "findings/coverage", /^COV-.+\.md$/),
    people: records<PersonFile>(root, "people", /^u\d+\.md$/),
    governance: loadGovernance(root),
  };
}
