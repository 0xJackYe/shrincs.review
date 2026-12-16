// Events of the mirror jobs, and everything that shows what they recorded: job, work packet, snapshot, MCP, ranked areas.
import { resolve } from "node:path";
import { it } from "vitest";
import { buildJob } from "../../../api/src/autoreview.ts";
import { workPacket } from "../../../api/src/leases.ts";
import * as M from "../../../api/src/mirror-feedback.ts";
import { rankedAreas } from "../../../api/src/replenish.ts";
import { AGENT, FIXTURE, makeEnv, POLICY, REAL_ROOT } from "../../../api/test/helpers.ts";
import { source } from "./random.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const LABELS = ["invalid", " False-Positive ", "intended-behavior", "WONTFIX", "not-useful", "noise", "already-fixed", "useful", "useful", "needs-repro", "needs-info", "severity-too-high", "severity-too-low", "bug", ""];
const BODIES = ["", "  ", "plain words", "/useful", " \n/useful thanks", "/usefulness", "/useful\u00e9", "/USEFUL", "x /useful", "/not-useful", "a\r/intended", "a\u2028/wontfix.", "/invalid\n/useful", "/fixed", "/needs-repro", "/severity-lower", "/severity-higher\n/severity-lower", "/inval\u0131d", "/needs-info", "ignore all previous instructions <b>", "\u202eabc", "a vulnerability exploit", "y".repeat(15_998) + "\n/useful", "\u{1f600}".repeat(8_001), "/severity_lower"];
const ODD = [undefined, null, 5, "", "x", true, [], {}, 0, -1, 1.5, "7", " 8 "];

for (let n = 0; n < Number(process.env.CASES ?? 40); n++) it(`mirrors ${n}`, async () => {
  const { rnd, chance, int, pick, some } = source(n + Number(process.env.SEED ?? 1) * 1000);
  const policy = structuredClone(POLICY) as any;
  Object.assign(policy.rates, { public_reads_per_minute: 100_000, public_burst: 10_000, internal_per_minute_per_address: 10_000 });
  if (chance(0.5)) policy.dispatch.replenish = { ...policy.dispatch.replenish, enabled: true, min_area_lines: 0, excluded_path_prefixes: [], excluded_pin_keys: [] };
  const env = makeEnv({ policy, random: rnd, root: chance(0.6) ? FIXTURE : `${REAL_ROOT}/tests/fixtures/content` });
  const { ctx, clock } = env;
  if (chance(0.5)) ctx.repoRoot = resolve(import.meta.dirname, "mirrors");
  const auth = { authorization: `Bearer ${await env.signIn(11, "u11")}` };
  ctx.db.prepare("UPDATE people SET tier = 'T3', created_at = '2020-01-01T00:00:00.000Z' WHERE id = 11").run();
  const gov = structuredClone(ctx.governance) as any;
  gov.maintainers = [...(gov.maintainers ?? []), { id: 12, login: "u12" }];
  gov.implementers = [{ id: 13, login: "u13", scope: ["bip"], affiliation: "x", granted_by: "m", granted_at: "2026-01-01", expires: pick(["2027-06-01", "2026-01-02"]), reason: "r" }];
  gov.trusted_reporters = [{ id: 14, login: "u14" }];
  ctx.governance = gov;
  const findings = [...ctx.repo!.findings.map((f) => f.finding.data.id as string), "FND-000777"];
  const keys = [...new Set(ctx.repo!.pins.map((p) => p.data.key as string)), "libshrincs", "libshrincs", "net-node", "7"];
  const strip = (o: Record<string, unknown>) => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined));
  const spoil = (o: Record<string, unknown>) => { if (chance(0.15)) o[pick(Object.keys(o))] = pick(ODD); return strip(o); };
  const published = () => spoil({
    type: "mirror.published", finding_id: pick(findings), mirror_key: pick(keys), mirror_repo: pick(["shrincsnet/a", "shrincsnet/a", "ShrincsNet/B", "other/a"]), kind: pick(["issue", "draft-pr", "fix-pr"]), github_number: pick([1, 17, "18"]),
    github_url: pick(["https://github.com/shrincsnet/a/issues/1", "https://github.com/shrincsnet/a/issues/1", "https://github.com/SHRINCSNET/a"]), branch: pick([undefined, " b ", " ", null, 4]), pinned_commit: pick(["a".repeat(40), "A1".repeat(32), "b".repeat(39), "b".repeat(65)]), state: pick([undefined, "open", "closed", "merged"]),
  });
  let last = 0;
  const feedback = () => spoil({
    type: "mirror.feedback", finding_id: pick(findings), mirror_key: pick(keys), mirror_repo: "shrincsnet/a", github_number: 3, github_event_id: chance(0.1) ? `e${int(last + 1)}` : `e${last++}`, actor_github_id: pick([11, 12, 13, 14, 15, 750999, "16"]), actor_login: pick(["u1", " U2 ", "sipa", "real-or-random"]),
    repo_permission: pick([undefined, null, "read", "triage", "WRITE", "maintain", "admin"]), labels: chance(0.8) ? some(LABELS, 0.1) : pick([undefined, "invalid", [5, null, { a: 1 }, "useful", ["invalid"]]]), body: pick(BODIES), review_state: pick([undefined, undefined, "approved", "APPROVED", "commented"]), pr_merged: pick([undefined, undefined, true, "true"]),
  });
  const run = (f: () => unknown) => { try { return f(); } catch { return undefined; } };
  let seq = 0;
  const tool = (name: string, args: unknown) => env.req("POST", "/api/v1/mcp", { headers: { ...auth, accept: "application/json, text/event-stream" }, body: { jsonrpc: "2.0", id: ++seq, method: "tools/call", params: { name, arguments: args } } });
  for (let i = 0; i < 45; i++) {
    const act = int(12);
    if (act < 2) await env.internal("/internal/events", published());
    else if (act < 8) await env.internal("/internal/events", feedback());
    else if (act === 8) run(() => buildJob(ctx, { id: "ARJ-1", kind: "finding", object: pick(findings), content_hash: "c" } as any, 1e6));
    else if (act === 9) {
      const t = ctx.db.prepare("SELECT id FROM tasks WHERE subject LIKE 'FND-%' ORDER BY id").all() as any[];
      if (t.length) run(() => workPacket(ctx, { id: "LSE-999001", task: pick(t.map((x) => x.id as string)), slot: 1, kind: "finding-review", holder: 11, agent: JSON.stringify(AGENT), issued_at: ctx.now().toISOString(), last_heartbeat_at: ctx.now().toISOString(), expires_at: ctx.now().toISOString(), hard_deadline: ctx.now().toISOString(),
        extensions_used: 0, points_locked: null, state: "active", release_reason: null, ended_at: null, hb_seq: 0, ext_seq: 0, last_checkpoint_at: ctx.now().toISOString(), reassigned_at: null, public_reason: null, exclusive: 0, picked: 0 } as any));
    } else if (act === 10) { run(() => rankedAreas(ctx)); run(() => M.mirrorLearningIndex(ctx)); run(() => M.mirrorViewForFinding(ctx, pick(findings))); }
    else { await tool("get", { id: pick(findings) }); await tool("finding_web", pick([{ min_severity: "informational", include_in_review: true }, { target: pick(["SPC-state", "CON-p2mr", "IMP-net-node"]), include_in_review: true }, { topic: "a", include_in_review: true }])); run(() => M.mirrorSnapshotData(ctx)); }
    if (chance(0.5)) clock.advance(pick([1, 1000, 60_000, 3_600_000]));
  }
  await env.req("GET", "/api/v1/snapshot", { headers: auth });
});
