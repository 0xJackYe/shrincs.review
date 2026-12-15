import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    globalSetup: ["scripts/test/vitest-global-setup.ts"],
    include: ["checker/test/**/*.test.ts", "api/test/**/*.test.ts", "site/test/**/*.test.ts", "scripts/test/**/*.test.ts", "infra/lambdas/test/**/*.test.ts", "infra/tests/**/*.test.ts", "infra/train/test/**/*.test.ts"],
    // Several tests load the repository's own content, so they slow down as it grows: on CI the slowest took 22.7 s
    // on 2026-12-13 (2,300 tasks), and the whole unit step went from 57 s to 128 s in eight hours. A test that hits
    // the limit fails every PR and merge group it runs in, whatever they change. 120 s still catches a hang.
    testTimeout: 120_000,
  },
});
