import { existsSync, readdirSync, statSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import * as Context from "effect/Context";
import * as Effect from "effect/Effect";
import * as Layer from "effect/Layer";
import * as Result from "effect/Result";
import { parseFrontMatter } from "./frontmatter.ts";
import { err, type Issue } from "./issues.ts";
import { isAdapterRecord, loadGovernance, nameMatches, repoPath } from "./loader.ts";
import type {
  CommonFrontMatter,
  DecisionFrontMatter,
  FindingBundle,
  FindingFrontMatter,
  GraveyardFrontMatter,
  LeadFrontMatter,
  PersonFile,
  PinFrontMatter,
  RecordFile,
  RepoContent,
  ReviewFrontMatter,
  TaskFrontMatter,
  WithdrawalFrontMatter,
} from "./model.ts";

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

/** File reads are interruptible; parsing and issue reporting stay in checkout order. */
export class CheckoutFiles extends Context.Service<
  CheckoutFiles,
  {
    read: (path: string) => Effect.Effect<string, Error>;
  }
>()("@checker/CheckoutFiles") {}

/** One filesystem implementation for the checker commands and content importer. */
export const checkoutLayer = Layer.succeed(CheckoutFiles, {
  read: (path) =>
    Effect.tryPromise({
      try: (signal) => readFile(path, { encoding: "utf8", signal }),
      catch: (cause) => cause as Error,
    }),
});

/** Bound both pending I/O and retained text, even if the caller disables cooperative yields. */
export const loadCheckout = Effect.fn("Checker.loadCheckout")(function* (
  root: string, { issues, yieldEvery = 25, order = "import" }: { issues?: Issue[]; yieldEvery?: number; order?: "import" | "cli" } = {},
) {
  const files = yield* CheckoutFiles;
  const width = Number.isSafeInteger(yieldEvery) && yieldEvery > 0 ? Math.min(yieldEvery, 64) : 64;
  function* batch<F>(paths: string[], strict = false) {
    const out: RecordFile<F>[] = [];
    for (let i = 0; i < paths.length; i += width) {
      const chunk = paths.slice(i, i + width);
      // Capture failures as values so a later I/O error cannot win a race with an earlier parse error.
      const reads = yield* Effect.forEach(chunk, (path) => Effect.result(files.read(path)), { concurrency: 8 });
      for (const [index, read] of reads.entries()) {
        const path = repoPath(root, chunk[index]!);
        try {
          if (Result.isFailure(read)) throw read.failure;
          const { data, body } = parseFrontMatter(read.success, path);
          out.push({ path, data: data as F, body });
        } catch (cause) {
          const error = cause as Error;
          if (strict || !issues) return yield* Effect.fail(error);
          issues.push(err(path, "schema.front-matter", error.message.replace(`${path}: `, "")));
        }
      }
      if (chunk.length === width) yield* Effect.promise(() => new Promise<void>((resolve) => setImmediate(resolve)));
    }
    return out;
  }
  function* records<F>(dir: string, re: RegExp) {
    return yield* batch<F>(walkFast(join(root, dir), nameMatches(re)));
  }
  function* findings() {
    const base = join(root, "findings");
    const out: FindingBundle[] = [];
    if (!existsSync(base)) return out;
    for (const name of readdirSync(base).sort()) {
      if (!/^FND-\d{6,}$/.test(name)) continue;
      const dir = join(base, name);
      const path = join(dir, "finding.md");
      if (!existsSync(path)) continue;
      const [finding] = yield* batch<FindingFrontMatter>([path]);
      if (!finding) continue;
      const withdrawal = join(dir, "withdrawal.md");
      out.push({
        dir: repoPath(root, dir),
        finding,
        reviews: yield* records<ReviewFrontMatter>(join("findings", name, "reviews"), /^REV-\d+\.md$/),
        decisions: yield* records<DecisionFrontMatter>(join("findings", name, "decisions"), /^DEC-\d+\.md$/),
        withdrawal: existsSync(withdrawal) ? (yield* batch<WithdrawalFrontMatter>([withdrawal]))[0] : undefined,
        evidence: walkFast(join(dir, "evidence"), () => true).map((p) => repoPath(root, p)),
      });
    }
    return out;
  }
  const current = join(root, "baseline", "CURRENT");
  const baselineCurrent = existsSync(current) ? (yield* files.read(current)).trim() : "R0";
  // The importer historically checks strict adapters first. CLI errors follow loadRepo's graph-first order.
  const readAdapters = () => batch<CommonFrontMatter>(walkFast(join(root, "crosstest/adapters"), isAdapterRecord), true);
  const adapters = order === "import" ? yield* readAdapters() : undefined;
  const nodes = [
    ...(yield* records<CommonFrontMatter>("graph", /^(CON|SPC|COD|IMP|QST)-.+\.md$/)),
    ...(yield* records<CommonFrontMatter>("explainer/modules", /^EXP-.+\.md$/)),
    ...(yield* records<CommonFrontMatter>("proofs/registry", /^PRF-.+\.md$/)),
    ...(yield* records<CommonFrontMatter>("crosstest/vectors", /^TVS-.+\.md$/)),
    ...(adapters ?? (yield* readAdapters())),
  ];
  return {
    root,
    baselineCurrent,
    pins: yield* records<PinFrontMatter>("baseline", /^PIN-R\d+-.+\.md$/),
    tasks: yield* records<TaskFrontMatter>("tasks", /^TASK-\d+\.md$/),
    findings: yield* findings(),
    reviews: yield* records<ReviewFrontMatter>("reviews", /^REV-\d+\.md$/),
    decisions: yield* records<DecisionFrontMatter>("decisions", /^DEC-\d+\.md$/),
    leads: yield* records<LeadFrontMatter>("leads", /^LEAD-\d+\.md$/),
    graveyard: yield* records<GraveyardFrontMatter>("graveyard", /^GRV-\d+\.md$/),
    nodes,
    coverage: yield* records<Record<string, unknown>>("findings/coverage", /^COV-.+\.md$/),
    people: yield* records<PersonFile>("people", /^u\d+\.md$/),
    governance: yield* Effect.try({ try: () => loadGovernance(root, issues), catch: (cause) => cause as Error }),
  } satisfies RepoContent;
});

/** Promise boundary for loadRepoAsync; callers rely on the original FrontMatterError and filesystem errors. */
export function runRepoLoad(root: string, issues?: Issue[], yieldEvery?: number): Promise<RepoContent> {
  return Effect.runPromise(loadCheckout(root, { issues, yieldEvery }).pipe(Effect.provide(checkoutLayer)));
}
