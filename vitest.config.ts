import { availableParallelism } from "node:os";
import { defineConfig } from "vitest/config";

const ALL_INCLUDES = [
  "checker/test/**/*.test.ts",
  "site/test/**/*.test.ts",
  "scripts/test/**/*.test.ts",
  "infra/lambdas/test/**/*.test.ts",
  "infra/tests/**/*.test.ts",
  "infra/train/test/**/*.test.ts",
  "infra/mirror-worker/test/**/*.test.ts",
  "infra/mirror-patcher/test/**/*.test.ts",
];

// Suites that mock modules, stub globals or mutate process.env run in their own isolated worker context, after `fast`.
const ISOLATED_SUITES = [
  "infra/lambdas/test/hygiene-file-reads.test.ts",
  "site/test/prizes.test.ts",
  "site/test/graph-data.test.ts",
  "site/test/results-txt.test.ts",
  "scripts/test/upstream-drift.test.ts",
];

function resolveMaxWorkers(): number {
  const override = Number(process.env.SHRINCS_VITEST_MAX_WORKERS);
  if (Number.isInteger(override) && override > 0) return override;
  return process.env.CI
    ? Math.min(8, Math.max(4, availableParallelism()))
    : 1;
}

const IS_BUN = Boolean(process.versions.bun);

// Keep forked worker heaps tightly bounded so V8 runs incremental GC instead of hoarding hundreds of MB
// of dead objects across `isolate: false` suites. Distinct `groupOrder` values prevent projects from overlapping.
const WORKER_EXEC_ARGV = IS_BUN
  ? ["--smol"]
  : ["--max-old-space-size=512", "--max-semi-space-size=8"];

export default defineConfig({
  test: {
    maxWorkers: resolveMaxWorkers(),
    testTimeout: 120_000,
    projects: [
      {
        extends: true,
        test: {
          name: "fast",
          pool: "forks",
          isolate: false,
          sequence: { groupOrder: 0 },
          execArgv: WORKER_EXEC_ARGV,
          include: ALL_INCLUDES,
          exclude: ISOLATED_SUITES,
        },
      },
      {
        extends: true,
        test: {
          name: "isolated",
          pool: "forks",
          isolate: true,
          sequence: { groupOrder: 1 },
          execArgv: WORKER_EXEC_ARGV,
          include: ISOLATED_SUITES,
        },
      },
    ],
  },
});
