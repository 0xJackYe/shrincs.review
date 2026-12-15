// Pre-loads REAL_ROOT under Bun (using native Bun.YAML.parse) and seeds a template SQLite database once per Vitest run
// so isolated Node worker processes can load RepoContent via JSON.parse and copy the seeded DB instead of re-parsing
// and re-importing 50k+ Markdown records in every worker.
import { renameSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { loadRepoAsync } from "../../checker/src/loader.ts";
import { createApp } from "../../api/src/app.ts";
import { defaultConfig } from "../../api/src/context.ts";
import { openDb } from "../../api/src/db.ts";
import { FakeClock, FakeGitHub, POLICY, REAL_ROOT } from "../../api/test/helpers.ts";

const cacheDir = process.argv[2];
if (!cacheDir) {
  console.error("usage: bun scripts/test/build-real-repo-cache.ts <cacheDir>");
  process.exit(2);
}

const repo = await loadRepoAsync(REAL_ROOT, undefined, 64);

const jsonTmp = join(cacheDir, "real-repo.json.tmp");
writeFileSync(jsonTmp, JSON.stringify(repo));
renameSync(jsonTmp, join(cacheDir, "real-repo.json"));

const sqliteTmp = join(cacheDir, "real-repo.sqlite.tmp");
const db = openDb(sqliteTmp);
const app = createApp({
  db,
  clock: new FakeClock(),
  github: new FakeGitHub(),
  repoRoot: REAL_ROOT,
  config: defaultConfig({ adminHttpControls: true }),
  secrets: { internalHmacKey: "0".repeat(64), addressHashKey: "0".repeat(32), botRequestKey: "0".repeat(32) },
  random: () => 0,
  policy: POLICY,
  repo,
});
await app.app.dispose();
db.exec("PRAGMA wal_checkpoint(TRUNCATE); PRAGMA journal_mode = DELETE;");
db.close();
renameSync(sqliteTmp, join(cacheDir, "real-repo.sqlite"));
