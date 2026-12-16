// `bunx vitest run -c rust-api/oracle/vitest.config.ts` from the repository root, with ORACLE_OUT set: runs the API's tests and
// records them. See recorder.ts.
import { defineConfig } from "vitest/config";

export default defineConfig({
  root: new URL("../..", import.meta.url).pathname,
  plugins: [{
    name: "oracle-record",
    enforce: "pre",
    transform(code, id) {
      if (!id.endsWith("/api/src/app.ts")) return;
      const head = "export function createApp(deps: Deps): App {";
      if (!code.includes(head)) throw new Error("createApp has changed: update rust-api/oracle/vitest.config.ts");
      return code.replace(head, `export function createApp(deps: Deps): App {
  return (globalThis as any).__oracleRecord(deps, createRecordedApp);
}
function createRecordedApp(deps: Deps): App {`);
    },
  }],
  test: {
    include: ["api/test/**/*.test.ts"],
    pool: "forks",
    isolate: true,
    maxWorkers: 6,
    testTimeout: 300_000,
    setupFiles: ["rust-api/oracle/recorder.ts"],
    globalSetup: ["scripts/test/vitest-real-repo-setup.ts"],
  },
});
