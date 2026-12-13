#!/usr/bin/env bun
// Local checker (REQ-565). Same rules CI uses.
// Usage: bun checker/src/cli.ts validate [repoRoot] [--json] [--quiet-flags] [--implementer-context=<file>]
//        (<file>: the JSON of GET /api/v1/implementer/context-index; ADR 0025)
//        bun checker/src/cli.ts derive [repoRoot]      (prints derived outcomes as JSON, REQ-5101)
//        bun checker/src/cli.ts lint-pr-body <file> [repoRoot] [--json]
//        (runs the gate's notification lint, REQ-1218, on a PR body file BEFORE the PR is opened: once a PR exists,
//        GitHub has already created the backlink or sent the notification, protocol F5. Exit 0 clean, 1 errors.)
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import type { ImplementerContextIndex } from "./implementer-context.ts";
import type { Tier } from "./model.ts";
import { deriveAll, defaultContext } from "./derive.ts";
import { lintNotifications } from "./lint-notify.ts";
import { loadRepo } from "./loader.ts";
import { loadPolicy } from "./policy.ts";
import { validateRepo } from "./validate.ts";

const args = process.argv.slice(2);
const flags = new Set(args.filter((a) => a.startsWith("--")));
const positional = args.filter((a) => !a.startsWith("--"));
const cmd = positional[0] ?? "validate";
// lint-pr-body takes the body file first, then the optional repo root.
const root = resolve((cmd === "lint-pr-body" ? positional[2] : positional[1]) ?? ".");

if (cmd === "validate") {
  const started = performance.now();
  const icArg = args.find((a) => a.startsWith("--implementer-context="));
  const implementerContext = icArg
    ? ((JSON.parse(readFileSync(icArg.slice("--implementer-context=".length), "utf8")) as { context?: ImplementerContextIndex }).context ?? {})
    : undefined;
  const snapArg = args.find((a) => a.startsWith("--snapshot="));
  let tiers: Map<number, Tier> | undefined;
  if (snapArg) {
    const people = (JSON.parse(readFileSync(snapArg.slice("--snapshot=".length), "utf8")) as { people?: { id: number; tier: Tier }[] }).people ?? [];
    tiers = new Map(people.map((p) => [p.id, p.tier]));
  }
  const { repo, issues } = validateRepo(root, { implementerContext, tiers });
  const errors = issues.filter((i) => i.level === "error");
  const warnings = issues.filter((i) => i.level === "flag");
  if (flags.has("--json")) {
    console.log(JSON.stringify({ errors, flags: warnings }, null, 2));
  } else {
    for (const i of errors) console.error(`error ${i.path}: [${i.rule}] ${i.message}`);
    if (!flags.has("--quiet-flags")) for (const i of warnings) console.warn(`flag  ${i.path}: [${i.rule}] ${i.message}`);
    const ms = Math.round(performance.now() - started);
    console.log(
      `${errors.length ? "FAIL" : "ok"}: ${errors.length} error(s), ${warnings.length} flag(s); ` +
        `${repo.tasks.length} tasks, ${repo.findings.length} findings, ${repo.pins.length} pins, ${repo.nodes.length} nodes (${ms} ms)`,
    );
  }
  process.exit(errors.length ? 1 : 0);
} else if (cmd === "derive") {
  const policy = loadPolicy(root);
  const repo = loadRepo(root);
  console.log(JSON.stringify(deriveAll(repo, defaultContext(policy, repo)), null, 2));
} else if (cmd === "lint-pr-body") {
  const file = positional[1];
  if (!file) {
    console.error("usage: bun checker/src/cli.ts lint-pr-body <file> [repoRoot] [--json]");
    process.exit(2);
  }
  let body: string;
  try {
    body = readFileSync(file, "utf8");
  } catch (e) {
    console.error(`cannot read ${file}: ${(e as Error).message}`);
    process.exit(2);
  }
  const errors = lintNotifications(body, "PR body", loadPolicy(root).contentLint.upstream_orgs);
  if (flags.has("--json")) {
    console.log(JSON.stringify({ errors }, null, 2));
  } else {
    for (const i of errors) console.error(`error ${i.path}: [${i.rule}] ${i.message}`);
    console.log(
      errors.length
        ? `FAIL: ${errors.length} error(s) in ${file}; fix them before opening the PR (protocol F5)`
        : `ok: ${file} creates no mention, cross-reference or upstream backlink`,
    );
  }
  process.exit(errors.length ? 1 : 0);
} else {
  console.error(`unknown command: ${cmd} (expected validate, derive or lint-pr-body)`);
  process.exit(2);
}
