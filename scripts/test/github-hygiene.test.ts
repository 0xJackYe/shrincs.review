// .github hygiene files (01 REQ-701, REQ-721, §7.3, §7.4).
import { readFileSync, readdirSync } from "node:fs";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { parse } from "yaml";

const ROOT = resolve(import.meta.dirname, "..", "..");
const GH = join(ROOT, ".github");

const REQ_701 = [
  "/*", "/.github/**", "/infra/**", "/rust-api/**", "/site/**", "/orchestrator/**", "/checker/**", "/scripts/**", "/tests/**",
  "/crosstest/harness/**",
  "/proofs/**/lakefile*", "/proofs/**/lake-manifest.json", "/proofs/**/lean-toolchain", "/proofs/**/flake.*",
  "/proofs/**/_CoqProject", "/proofs/**/dune*", "/proofs/**/Makefile*", "/proofs/**/*.opam",
  "/protocol/**", "/policy/**", "/governance/**", "/baseline/**", "/ops/**",
  "/config/**", "/notices/**", "/docs/**", "/.agents/**", "/decisions/**", "/findings/*/decisions/**", "/campaigns/**",
];

/** Logins of the maintainer roster (governance/maintainers.yaml), in file order. */
const ROSTER = (parse(readFileSync(join(ROOT, "governance", "maintainers.yaml"), "utf8")) as { maintainers: { id: number; login: string }[] }).maintainers.map((m) => m.login);

function codeowners(): Map<string, string[]> {
  const out = new Map<string, string[]>();
  for (const line of readFileSync(join(GH, "CODEOWNERS"), "utf8").split("\n")) {
    const t = line.trim();
    if (!t || t.startsWith("#")) continue;
    const [pattern, ...owners] = t.split(/\s+/);
    out.set(pattern as string, owners);
  }
  return out;
}

describe("CODEOWNERS (REQ-701)", () => {
  const co = codeowners();
  it("assigns every platform path, root files and baseline/ to maintainers", () => {
    for (const p of REQ_701) {
      expect(co.get(p), p).toBeDefined();
      expect(co.get(p)!.length, p).toBeGreaterThan(0);
      // ADR 0010 (update 2026-12-12): roster maintainers by login, or the shrincsnet maintainers team.
      for (const o of co.get(p)!) expect([...ROSTER.map((l) => `@${l}`), "@shrincsnet/maintainers"], p).toContain(o);
    }
  });
  it("names every roster maintainer on every rule, so any maintainer but the author can give the code-owner review", () => {
    expect(ROSTER).toEqual(["Rob1Ham", "portlandhodl", "nhamilton1"]);
    for (const [p, owners] of co) {
      if (owners.includes("@shrincsnet/maintainers")) continue;
      expect([...owners].sort(), p).toEqual(ROSTER.map((l) => `@${l}`).sort());
    }
  });
  it("leaves tasks/, leads/ and content paths to shrincs-gate and the merge queue", () => {
    for (const p of co.keys()) expect(REQ_701, `unexpected CODEOWNERS rule ${p}`).toContain(p);
  });
  it("covers every platform path declared in policy/paths.yaml", () => {
    const paths = parse(readFileSync(join(ROOT, "policy", "paths.yaml"), "utf8")) as { platform: string[] };
    for (const p of paths.platform) expect(co.has(`/${p}`), `CODEOWNERS missing /${p}`).toBe(true);
  });
});

describe("issue and discussion forms (REQ-721, §7.3)", () => {
  const labels = parse(readFileSync(join(ROOT, "policy", "labels.yaml"), "utf8")) as { namespaces: Record<string, { labels: string[] }>; plain?: Record<string, unknown> };
  const known = new Set([...Object.entries(labels.namespaces).flatMap(([ns, v]) => v.labels.map((l) => `${ns}:${l}`)), ...Object.keys(labels.plain ?? {})]);
  it("disables blank issues", () => {
    expect(parse(readFileSync(join(GH, "ISSUE_TEMPLATE", "config.yml"), "utf8")).blank_issues_enabled).toBe(false);
  });
  it("has the appeal, conflict, exception and platform-bug forms with their §7.3 fields, using only manifest labels", () => {
    const want: Record<string, string[]> = { "appeal.yml": ["decision", "grounds", "evidence"], "conflict.yml": ["person", "relationship", "source"], "bug.yml": ["component", "steps", "expected", "actual"], "feature.yml": ["component", "problem", "suggestion"], "eligibility-exception.yml": ["username", "what", "why"] };
    for (const [file, ids] of Object.entries(want)) {
      const form = parse(readFileSync(join(GH, "ISSUE_TEMPLATE", file), "utf8")) as { labels?: string[]; body: { id?: string }[] };
      const got = form.body.map((b) => b.id).filter(Boolean);
      for (const id of ids) expect(got, `${file}:${id}`).toContain(id);
      for (const l of form.labels ?? []) expect(known.has(l), `${file} label ${l}`).toBe(true);
    }
    expect(readdirSync(join(GH, "ISSUE_TEMPLATE")).sort()).toEqual(["appeal.yml", "bug.yml", "config.yml", "conflict.yml", "eligibility-exception.yml", "feature.yml"]);
  });
  it("config names the sign-in App and the exception form that exist here (ADR 0019)", () => {
    const project = JSON.parse(readFileSync(join(ROOT, "config", "project.json"), "utf8")) as { githubAppName: string; exceptionTemplate: string };
    const manifest = JSON.parse(readFileSync(join(GH, "apps", "shrincs-review-login.json"), "utf8")) as { name: string };
    expect(project.githubAppName).toBe(manifest.name);
    expect(readdirSync(join(GH, "ISSUE_TEMPLATE"))).toContain(project.exceptionTemplate);
    expect((parse(readFileSync(join(GH, "ISSUE_TEMPLATE", project.exceptionTemplate), "utf8")) as { name: string }).name).toBe("Eligibility exception request");
  });
  it("governance/exceptions.yaml is maintainer-owned and the PR template asks for no self-declarations (ADR 0019)", () => {
    expect(codeowners().get("/governance/**")?.length).toBeGreaterThan(0);
    const paths = readFileSync(join(ROOT, "policy", "paths.yaml"), "utf8");
    expect(paths).toMatch(/governance\/\*\*/);
    const tpl = readFileSync(join(GH, "pull_request_template.md"), "utf8");
    expect(tpl).not.toMatch(/employer|funder|author.ties|^## Conflicts/im);
  });
  it("has the questions discussion form", () => {
    const form = parse(readFileSync(join(GH, "DISCUSSION_TEMPLATE", "questions.yml"), "utf8")) as { body: { id?: string }[] };
    expect(form.body.map((b) => b.id)).toEqual(["question", "context", "related", "expertise", "agent"]);
  });
});

// ------------------------------------------------------------------ Ruleset M, merge queue, squash message (ADR 5092)

describe("Ruleset M and the merge queue agree with the checklist and the workflows (ADR 5091, 5092)", () => {
  const tf = readFileSync(join(ROOT, "infra", "modules", "github", "main.tf"), "utf8");
  const vars = readFileSync(join(ROOT, "infra", "modules", "github", "variables.tf"), "utf8");
  const readme = readFileSync(join(ROOT, "infra", "modules", "github", "README.md"), "utf8");
  const ci = parse(readFileSync(join(GH, "workflows", "ci.yml"), "utf8")) as { jobs: Record<string, { if?: string }> };
  const block = (name: string) => {
    const i = tf.indexOf(`resource "github_repository_ruleset" "${name}"`);
    expect(i, name).toBeGreaterThanOrEqual(0);
    const next = tf.indexOf("\nresource ", i + 1);
    return tf.slice(i, next === -1 ? undefined : next);
  };

  it("M: default branch, repo-admin bypass only, shrincs-gate from the bot only, squash merge queue", () => {
    const m = block("main");
    expect(m).toMatch(/include = \["~DEFAULT_BRANCH"\]/);
    // Owner decision 2026-12-10 (ADR 0010, 5092): exactly one bypass, the repository Admin role, always.
    const bypass = [...m.matchAll(/bypass_actors \{([^}]*)\}/g)].map((x) => x[1]!);
    expect(bypass).toHaveLength(1);
    expect(bypass[0]).toMatch(/actor_id\s+= 5\b/);
    expect(bypass[0]).toMatch(/actor_type\s+= "RepositoryRole"/);
    expect(bypass[0]).toMatch(/bypass_mode = "always"/);
    expect(m).not.toMatch(/"Integration"|"Team"|OrganizationAdmin|DeployKey/);
    expect(readme).toMatch(/\| `M-main` \| default branch \(`main`\) \| repository role \*\*Admin\*\* \(always\) \|/);
    expect(readme).toMatch(/Bypass list: \*\*Repository admin\*\* role, mode \*\*Always allow\*\*/);
    expect(m).toMatch(/allowed_merge_methods\s+= \["squash"\]/);
    expect(m).toMatch(/require_code_owner_review\s+= true/);
    expect(m).toMatch(/merge_method\s+= "SQUASH"/);
    expect(m).toMatch(/grouping_strategy\s+= "ALLGREEN"/);
    expect(m).toMatch(/min_entries_to_merge\s+= 1\b/);
    const checks = [...m.matchAll(/required_check \{([^}]*)\}/g)].map((x) => x[1]!);
    expect(checks).toHaveLength(1);
    expect(checks[0]).toMatch(/context\s+= var\.required_check/);
    expect(checks[0]).toMatch(/integration_id = var\.bot_app_id/);
    expect(vars).toMatch(/variable "required_check"[\s\S]*?default\s+= "shrincs-gate"/);
  });

  it("no ruleset lets GitHub Actions bypass; the T1 site-current bypass is maintainers only", () => {
    expect(tf).not.toMatch(/github_actions_app_id/);
    expect(vars).not.toMatch(/github_actions_app_id/);
    const site = block("site_current_tag");
    expect(site.match(/bypass_actors \{/g)).toHaveLength(1);
    expect(site).toMatch(/actor_id\s+= data\.github_team\.maintainers\.id/);
  });

  it("the checklist names the same settings, in order, and requires no ci.yml job", () => {
    const steps = ["Repo → Settings → General", "Ruleset `M-main`", "Ruleset `B1-orchestrator-branches`", "Ruleset `B2-other-branches`", "Ruleset `T1-protected-tags-protocol`", "Ruleset `T1-protected-tags-site-current`"];
    const at = steps.map((s) => readme.indexOf(`**${s}`));
    for (const [i, s] of steps.entries()) expect(at[i], s).toBeGreaterThan(0);
    expect([...at].sort((a, b) => a - b)).toEqual(at);
    expect(readme).toContain('"Pull request title and commit details"');
    expect(readme).toContain("**`shrincs-gate`**");
    expect(readme).toContain("**`shrincs-review-bot`**");
    // Every ci.yml job is named in the checklist as not required, so a rename shows up here.
    for (const job of Object.keys(ci.jobs)) expect(readme, job).toContain(`\`${job}\``);
    expect(ci.jobs["ci-merge-group"]!.if).toContain("merge_group");
    // Merge queue numbers in the checklist match the variable defaults.
    for (const [k, v] of [["max_entries_to_build", 50], ["max_entries_to_merge", 50], ["min_entries_to_merge_wait_minutes", 15], ["check_response_timeout_minutes", 20]] as const) {
      expect(vars).toMatch(new RegExp(`${k}\\s+= ${v}\\b`));
    }
    expect(readme).toMatch(/build concurrency \*\*50\*\*; minimum group size\s+\*\*1\*\*; maximum group size \*\*50\*\*; wait time to meet minimum group size \*\*15\*\* minutes/);
    expect(readme).toMatch(/status check timeout \*\*20\*\* minutes/);
  });
});

describe("squash commit on main keeps the REQ-541 trailers (ADR 1005, 5092)", () => {
  const commit = ["t/TASK-000123/42/FND-000007: Sign flip in the verifier", "", "Body of the one commit.", "", "Agent: claude-code/claude-opus-5-5", "Task: TASK-000123", "Signed-off-by: A Contributor <a@example.org>"].join("\n");
  const prBody = readFileSync(join(GH, "pull_request_template.md"), "utf8");

  it("'Pull request title and commit details' (PR_TITLE + COMMIT_MESSAGES) keeps the trailer block last", async () => {
    const { checkCommits, parseTrailers } = await import("../../checker/src/pr.ts");
    // What the merge queue squash writes: "<PR title> (#n)", a blank line, then the commit message (UNVERIFIED shape).
    const squash = `t/TASK-000123/42/FND-000007: Sign flip in the verifier (#58)\n\n${commit}\n`;
    expect(checkCommits([{ message: squash }])).toEqual([]);
    expect(parseTrailers(squash)?.get("task")).toEqual(["TASK-000123"]);
    // The bullet-list variant GitHub uses for several commits also keeps the block last.
    expect(checkCommits([{ message: `Title (#58)\n\n* ${commit}\n` }])).toEqual([]);
    // hygiene's merge-group lookup reads the PR number from the " (#n)" suffix of the first line.
    expect(/\(#(\d+)\)\s*$/.exec(squash.split("\n")[0]!)?.[1]).toBe("58");
  });

  it("'Pull request title and description' (PR_BODY) would lose the trailers, so the checklist forbids it", async () => {
    const { checkCommits } = await import("../../checker/src/pr.ts");
    const issues = checkCommits([{ message: `Title (#58)\n\n${prBody}` }]);
    expect(issues.map((i) => i.rule)).toContain("pr.trailers");
  });

  // The shape GitHub actually writes on `main` (PR #6, #14, #43-#45; ADR 5093): `Agent:`/`Task:`, a blank line, then
  // GitHub's own `Signed-off-by:`/`Co-authored-by:` paragraph. Accepted on `main` only; PR commits stay strict.
  const split = (title: string, body = "") => [
    `${title} (#45)`, "", ...(body ? [body, "", ""] : []), "Agent: claude-code/claude-opus-5-5", "Task: TASK-000052", "",
    "Signed-off-by: contributor <1001+contributor@users.noreply.github.com>", "Co-authored-by: contributor <1001+contributor@users.noreply.github.com>",
  ].join("\n");

  it("the observed split squash shape on main passes the post-main audit (ADR 5093)", async () => {
    const { checkMainCommits, parseMainTrailers } = await import("../../checker/src/pr.ts");
    const { audit, parseGitLog } = await import("../audit-main-trailers.ts");
    // #45-style (title only) and #14-style (body, then two blank lines before the trailers).
    for (const m of [split("TASK-000052 area-review: ctx binding second pass"), split("api: rate-limit OAuth routes", "api: rate-limit OAuth routes\n\n- one\n- two")]) {
      expect(checkMainCommits([{ message: m }]), m).toEqual([]);
      expect(parseMainTrailers(m)?.get("task")).toEqual(["TASK-000052"]);
    }
    // The one-paragraph shape is still fine on main.
    expect(checkMainCommits([{ message: `Title (#58)\n\n${commit}\n` }])).toEqual([]);
    // Through the script's parser, as `git log -z --format=%H%x1f%B` prints it.
    const log = `${"a".repeat(40)}\x1f${split("T")}\n\0\n${"b".repeat(40)}\x1fsubject only (#1)\n\0`;
    expect(audit(parseGitLog(log)).map((r) => [r.sha[0], r.ok])).toEqual([["a", true], ["b", false]]);
  });

  it("the post-main audit still rejects commits without the trailers, and PR commits stay strict", async () => {
    const { checkCommits, checkMainCommits } = await import("../../checker/src/pr.ts");
    const rules = (m: string) => checkMainCommits([{ message: m }]).map((i) => i.rule);
    expect(rules("subject only (#1)")).toEqual(["main.trailers"]);
    expect(rules("T (#1)\n\nSigned-off-by: a <1+a@users.noreply.github.com>")).toEqual(["main.trailers"]); // no Agent/Task anywhere
    expect(rules("T (#1)\n\nAgent: x/y\nTask: none\n\nbody text\n\nSigned-off-by: a <a@b>")).toEqual(["main.trailers"]); // not the paragraph just before
    expect(rules("T (#1)\n\nAgent: x/y\nTask: none\n\nReviewed-by: a <a@b>")).toEqual(["main.trailers"]); // last paragraph must be GitHub's sign-off block
    expect(rules("Agent: x/y\nTask: none\n\nSigned-off-by: a <a@b>")).toEqual(["main.trailers"]); // no subject
    expect(rules("T (#1)\n\nAgent: x/y\n\nSigned-off-by: a <a@b>")).toEqual(["main.trailer-task"]);
    expect(rules("T (#1)\n\nAgent: x/y\nTask: none\n\nSigned-off-by: nobody")).toEqual(["main.trailer-dco"]);
    // The PR rule is unchanged: a PR commit in the split shape fails shrincs-gate.
    expect(checkCommits([{ message: split("T") }]).map((i) => i.rule)).toEqual(["pr.trailer-agent", "pr.trailer-task"]);
  });

  it("an accepted exemption lets one named commit through the post-main audit and nothing else", async () => {
    const { audit, EXEMPTIONS } = await import("../audit-main-trailers.ts");
    const sha = "c".repeat(40);
    const ex = [{ sha, pr: 9, reason: "admin-bypass merge without trailers", accepted_by: "Rob1Ham", accepted_at: "2026-12-12" }];
    const bad = { sha, message: "subject only (#9)" };
    expect(audit([bad], [])[0]).toMatchObject({ ok: false, rules: ["main.trailers"] });
    expect(audit([bad], ex)[0]).toMatchObject({ ok: true, rules: ["main.trailers"], exempt: "#9: admin-bypass merge without trailers" });
    // Another commit, or a short hash prefix, is not covered.
    expect(audit([{ sha: "d".repeat(40), message: "subject only (#9)" }], ex)[0]?.ok).toBe(false);
    expect(audit([bad], [{ ...ex[0]!, sha: sha.slice(0, 12) }])[0]?.ok).toBe(false);
    // The committed list: full hashes, a pull request, a reason and who accepted it, with no duplicates.
    for (const e of EXEMPTIONS) {
      expect(e.sha).toMatch(/^[0-9a-f]{40}$/);
      expect(e.pr).toBeGreaterThan(0);
      expect(e.reason.length).toBeGreaterThan(10);
      expect(e.accepted_by).toMatch(/^[A-Za-z0-9-]+$/);
      expect(e.accepted_at).toMatch(/^\d{4}-\d{2}-\d{2}$/);
    }
    expect(new Set(EXEMPTIONS.map((e) => e.sha)).size).toBe(EXEMPTIONS.length);
  });
});
