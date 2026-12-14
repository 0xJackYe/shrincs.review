// ADR 0014: the seed generators are bootstrap tools. Re-running one must never revert a file that a
// graph-curation, triage or baseline-update PR has changed since the R0 seed.
import { createHash } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join, relative, resolve } from "node:path";

const MANIFEST = join(import.meta.dirname, "SEED-R0.sha256");
const seed = new Map(readFileSync(MANIFEST, "utf8").trim().split("\n").map((l) => [l.slice(66), l.slice(0, 64)] as const));
const sha = (b: string | Buffer) => createHash("sha256").update(b).digest("hex");

/** Keep the ordinary default directory. An overwrite must name its destination before the final flag. */
export function seedTarget(args: readonly string[]): { root: string; force: boolean } {
  const [dir = ".", flag] = args;
  if (!dir || dir.startsWith("-") || args.length > 2 || (flag !== undefined && flag !== "--force")) {
    throw new Error("Expected [repoRoot [--force]]. Give an output directory before --force.");
  }
  return { root: resolve(dir), force: flag === "--force" };
}

/** True when `file` may be (re)written: missing, or still byte-identical to the frozen seed. `--force` overrides. */
export function mayWrite(root: string, file: string, force = false): boolean {
  if (force || !existsSync(file)) return true;
  const rel = relative(root, file).split("\\").join("/");
  const frozen = seed.get(rel);
  if (frozen && frozen === sha(readFileSync(file))) return true;
  const reason = frozen ? "changed since the R0 seed" : "no frozen R0 digest";
  console.warn(`skip ${rel}: ${reason}`);
  return false;
}

/** Apply the same rule to every output, including files outside the frozen manifest. */
export function writeSeedFile(root: string, file: string, text: string, force: boolean): boolean {
  if (!mayWrite(root, file, force)) return false;
  writeFileSync(file, text);
  return true;
}
