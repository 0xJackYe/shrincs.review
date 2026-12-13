import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import * as Effect from "effect/Effect";
import { afterEach, expect, it } from "vitest";
import { FrontMatterError } from "../src/frontmatter.ts";
import type { Issue } from "../src/issues.ts";
import { loadRepo, loadRepoAsync } from "../src/loader.ts";
import { CheckoutFiles, loadCheckout } from "../src/repo-load.ts";

const roots: string[] = [];
function checkout(paths: string[]) {
  const root = mkdtempSync(join(tmpdir(), "checkout-"));
  roots.push(root);
  for (const path of paths) {
    mkdirSync(join(root, path, ".."), { recursive: true });
    writeFileSync(join(root, path), `---\nid: ${path}\n---\nbody`);
  }
  return root;
}
afterEach(() => {
  for (const root of roots.splice(0)) rmSync(root, { recursive: true, force: true });
});

it("matches sync order, missing data and skipped malformed bundles with independent issue lists", async () => {
  const root = checkout([
    "tasks/TASK-2.md",
    "tasks/TASK-1.md",
    "graph/spec/SPC-root.md",
    "crosstest/adapters/ADP-a/ADP-a.md",
    "findings/FND-000001/finding.md",
    "findings/FND-000001/reviews/REV-1.md",
    "findings/FND-000001/evidence/a",
    "findings/FND-000002/finding.md",
    "findings/FND-000002/reviews/REV-2.md",
    "governance/badges.yaml",
  ]);
  for (const path of ["tasks/TASK-2.md", "findings/FND-000002/finding.md", "findings/FND-000002/reviews/REV-2.md", "governance/badges.yaml"]) {
    writeFileSync(join(root, path), "[");
  }
  const issues: Issue[] = [];
  const expected: Issue[] = [];
  const [repo, empty] = await Promise.all([loadRepoAsync(root, issues, 1), loadRepoAsync(checkout([]))]);
  expect(empty.baselineCurrent).toBe("R0");
  expect(repo).toStrictEqual(loadRepo(root, expected));
  expect(issues).toEqual(expected);
  expect(issues).toHaveLength(3);
  await expect(loadRepoAsync(root)).rejects.toBeInstanceOf(FrontMatterError);
  writeFileSync(join(root, "crosstest/adapters/ADP-a/ADP-a.md"), "bad");
  writeFileSync(join(root, "graph/spec/SPC-root.md"), "bad");
  await expect(loadRepoAsync(root)).rejects.toThrow("ADP-a.md: missing front matter");
  await expect(loadRepoAsync(root, [])).rejects.toThrow("ADP-a.md: missing front matter");
});

it("bounds concurrent reads and reports the first file even if a later read fails first", async () => {
  const root = checkout(Array.from({ length: 24 }, (_, i) => `tasks/TASK-${i}.md`));
  let active = 0;
  let peak = 0;
  const load = loadCheckout(root).pipe(
    Effect.provideService(CheckoutFiles, {
      read: (path) =>
        Effect.gen(function* () {
          peak = Math.max(peak, ++active);
          yield* Effect.promise(() => new Promise<void>((resolve) => setImmediate(resolve)));
          if (path.endsWith("TASK-0.md")) yield* Effect.yieldNow;
          active--;
          return yield* Effect.fail(new Error(path));
        }),
    }),
  );
  await expect(Effect.runPromise(load)).rejects.toThrow("TASK-0.md");
  expect(peak).toBeGreaterThan(1);
  expect(peak).toBeLessThanOrEqual(8);
});
