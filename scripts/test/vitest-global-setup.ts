import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

export default function setup(): () => void {
  const dir = mkdtempSync(join(tmpdir(), "shrincs-vitest-cache-"));
  process.env.SHRINCS_VITEST_CACHE_DIR = dir;
  return () => {
    rmSync(dir, { recursive: true, force: true });
  };
}
