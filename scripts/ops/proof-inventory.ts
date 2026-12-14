// bun scripts/ops/proof-inventory.ts <local-git-repository> <full-commit> [path]
// Select a commit and path from a baseline pin. Output contains locations, never proof bodies.
// This is a lexical index for #305. Compilation and assumption reports belong to independent prover runs.
import { execFileSync } from "node:child_process";
import { devNull } from "node:os";
import { resolve } from "node:path";
import { indexSource } from "./proof-declarations.ts";

const utf8 = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true });

export function inventory(repository: string, commit: string, path?: string) {
  if (!/^(?:[0-9a-f]{40}|[0-9a-f]{64})$/.test(commit)) throw new Error("Expected a full lowercase Git commit ID");
  if (path !== undefined && (!path || path.startsWith("/") || path.split("/").some(v => v === ".." || v === "."))) {
    throw new Error("Expected a repository-relative file or directory");
  }
  // Read only local objects. No checkout, filters, lazy fetch, replacement refs or project commands.
  function git(args: string[], input?: string): Buffer {
    return execFileSync("git", ["--no-replace-objects", "--literal-pathspecs", "-C", resolve(repository), ...args], {
      env: { PATH: process.env.PATH, GIT_CONFIG_GLOBAL: devNull, GIT_CONFIG_NOSYSTEM: "1",
        GIT_NO_LAZY_FETCH: "1", GIT_ALLOW_PROTOCOL: "", GIT_OPTIONAL_LOCKS: "0" },
      input, maxBuffer: 64 * 1024 * 1024, stdio: "pipe",
    });
  }
  if (git(["rev-parse", "--verify", commit + "^{commit}"]).toString().trim() !== commit) {
    throw new Error("Expected a commit, not an abbreviated ID or tag");
  }
  const tree = git(["ls-tree", "-r", "-z", "--full-tree", commit, "--", ...(path ? [path] : [])]);
  const files = utf8.decode(tree).split("\0").filter(s => /\.(lean|v)$/.test(s)).map(entry => {
    const m = /^100(?:644|755) blob ([0-9a-f]+)\t(.+)$/s.exec(entry);
    if (!m) throw new Error("Only regular source files are supported");
    return { path: m[2]!, blob: m[1]! };
  });
  if (!files.length) throw new Error("No .lean or .v files at this commit and path");

  // Batch requests use object IDs only. A source path may itself contain spaces or newlines.
  const batch = git(["cat-file", "--batch"], files.map(f => f.blob + "\n").join(""));
  let offset = 0;
  const sources = files.map(file => {
    const newline = batch.indexOf(10, offset);
    const header = batch.toString("ascii", offset, newline).split(" ");
    const size = Number(header[2]);
    if (newline < 0 || header[0] !== file.blob || header[1] !== "blob" || !Number.isSafeInteger(size) || size < 0) {
      throw new Error("Unexpected Git object header for " + file.path);
    }
    const end = newline + 1 + size;
    if (batch[end] !== 10) throw new Error("Truncated Git object for " + file.path);
    offset = end + 1;
    const language = file.path.endsWith(".lean") ? "lean" : "rocq";
    try {
      const text = utf8.decode(batch.subarray(newline + 1, end));
      if (text.includes("\0")) throw new Error("Binary input");
      return { ...file, language, ...indexSource(language, text) };
    } catch (error) {
      throw new Error(file.path + ": " + (error as Error).message);
    }
  });
  if (offset !== batch.length) throw new Error("Unexpected trailing Git data");
  return { format: "proof-inventory-v1", commit, sources };
}

if (process.argv[1] && resolve(process.argv[1]) === resolve(import.meta.filename)) {
  const [repo, commit, path, extra] = process.argv.slice(2);
  try {
    if (!repo || !commit || extra !== undefined) {
      throw new Error("Usage: bun scripts/ops/proof-inventory.ts <local-git-repository> <full-commit> [path]");
    }
    console.log(JSON.stringify(inventory(repo, commit, path), null, 2));
  } catch (error) {
    console.error("proof-inventory: " + (error as Error).message);
    process.exitCode = 1;
  }
}
