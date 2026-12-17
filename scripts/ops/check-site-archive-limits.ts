// Post-pack guard for `.github/workflows/site.yml` (#64150): fail the `build` job loudly before
// `site-publish` runs if `site.tgz` or `site/dist` would be rejected by `site-deployer`'s unpack limits.
import { lstatSync, readdirSync, statSync } from "node:fs";
import { join, relative, resolve } from "node:path";
import { DEFAULT_LIMITS, safePath, type UntarLimits } from "../../infra/lambdas/site-deployer/untar.ts";

export interface ArchiveStats {
  compressedBytes: number;
  totalBytes: number;
  fileCount: number;
  maxFileBytes: number;
  largestFile: string;
  maxPathLength: number;
  longestPath: string;
}

export function measureSiteOutput(distDir: string, archivePath: string, limits: UntarLimits = DEFAULT_LIMITS): { stats: ArchiveStats; violations: string[] } {
  const root = resolve(distDir);
  const compressedBytes = statSync(archivePath).size;
  const stats: ArchiveStats = {
    compressedBytes,
    totalBytes: 0,
    fileCount: 0,
    maxFileBytes: 0,
    largestFile: "",
    maxPathLength: 0,
    longestPath: "",
  };
  const violations: string[] = [];

  const walk = (dir: string) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const full = join(dir, entry.name);
      const rel = relative(root, full).split("\\").join("/");
      const st = lstatSync(full);
      if (st.isSymbolicLink()) {
        violations.push(`symlink not allowed in site archive: ${rel}`);
        continue;
      }
      try {
        safePath(rel, limits.maxPathLength);
      } catch (err) {
        violations.push((err as Error).message);
      }
      if (rel.length > stats.maxPathLength) {
        stats.maxPathLength = rel.length;
        stats.longestPath = rel;
      }
      if (st.isDirectory()) {
        walk(full);
      } else if (st.isFile()) {
        stats.fileCount++;
        stats.totalBytes += st.size;
        if (st.size > stats.maxFileBytes) {
          stats.maxFileBytes = st.size;
          stats.largestFile = rel;
        }
      } else {
        violations.push(`non-regular entry not allowed in site archive: ${rel}`);
      }
    }
  };
  walk(root);

  if (stats.fileCount === 0) violations.push("site/dist contains no regular files");
  if (stats.compressedBytes > limits.maxCompressedBytes) {
    violations.push(`site.tgz compressed size ${stats.compressedBytes} exceeds site-deployer cap ${limits.maxCompressedBytes}`);
  }
  if (stats.totalBytes > limits.maxTotalBytes) {
    violations.push(`site/dist uncompressed bytes ${stats.totalBytes} exceeds site-deployer cap ${limits.maxTotalBytes}`);
  }
  if (stats.fileCount > limits.maxFiles) {
    violations.push(`site/dist file count ${stats.fileCount} exceeds site-deployer cap ${limits.maxFiles}`);
  }
  if (stats.maxFileBytes > limits.maxFileBytes) {
    violations.push(`largest file ${stats.largestFile} (${stats.maxFileBytes} B) exceeds site-deployer cap ${limits.maxFileBytes}`);
  }
  return { stats, violations };
}

function arg(name: string): string | undefined {
  const i = process.argv.indexOf(name);
  return i === -1 ? undefined : process.argv[i + 1];
}

function main(): number {
  const distDir = arg("--dist") ?? "site/dist";
  const archivePath = arg("--archive") ?? "site.tgz";
  const { stats, violations } = measureSiteOutput(distDir, archivePath);
  const MiB = 1024 * 1024;
  console.log(
    `site.tgz limits check: compressed=${(stats.compressedBytes / MiB).toFixed(1)}/${(DEFAULT_LIMITS.maxCompressedBytes / MiB).toFixed(0)} MiB, `
    + `uncompressed=${(stats.totalBytes / MiB).toFixed(1)}/${(DEFAULT_LIMITS.maxTotalBytes / MiB).toFixed(0)} MiB, `
    + `files=${stats.fileCount}/${DEFAULT_LIMITS.maxFiles}, `
    + `maxFile=${(stats.maxFileBytes / MiB).toFixed(1)}/${(DEFAULT_LIMITS.maxFileBytes / MiB).toFixed(0)} MiB`,
  );
  for (const v of violations) console.log(`::error title=site.tgz exceeds site-deployer limits::${v}`);
  return violations.length ? 1 : 0;
}

if (process.argv[1] && resolve(process.argv[1]) === resolve(import.meta.filename)) {
  process.exitCode = main();
}
