import { availableParallelism } from "node:os";
import { defineConfig } from "vitest/config";

const ALL_INCLUDES = [
  "checker/test/**/*.test.ts",
  "api/test/**/*.test.ts",
  "site/test/**/*.test.ts",
  "scripts/test/**/*.test.ts",
  "infra/lambdas/test/**/*.test.ts",
  "infra/tests/**/*.test.ts",
  "infra/train/test/**/*.test.ts",
];

// Suites that mock modules, stub globals, or mutate process.env run in their own isolated worker context.
const ISOLATED_SUITES = [
  "api/test/hono-golden.test.ts",
  "api/test/http-diagnostics.test.ts",
  "api/test/github.test.ts",
  "infra/lambdas/test/hygiene-file-reads.test.ts",
  "site/test/prizes.test.ts",
  "scripts/test/upstream-drift.test.ts",
];

export default defineConfig({
  test: {
    globalSetup: ["scripts/test/vitest-global-setup.ts"],
    maxWorkers: process.env.CI ? Math.min(8, Math.max(4, availableParallelism())) : 8,
    testTimeout: 120_000,
    projects: [
      {
        extends: true,
        test: {
          name: "fast",
          pool: "forks",
          isolate: false,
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
          include: ISOLATED_SUITES,
        },
      },
    ],
  },
});
