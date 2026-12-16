// Small rules that the site, the gate and the API's task queue share.
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import {
  buildPinMap, checkNodePinCitations, escalationClosedFromSnapshot, GENERATED_TASK_ID_FLOOR, isProofRelated, loadPolicy, loadRepo, neutralizeForContext, pickPromotions, rankAreas, requireFinalAutoReviewFromSnapshot,
  validateCampaigns, validateContent, type RepoContent,
} from "../src/index.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const ROOT = resolve(import.meta.dirname, "..", "..");
const policy = loadPolicy(ROOT);
const base = loadRepo(resolve(ROOT, "tests", "fixtures", "content"));
/** A node of the graph that cites one pin. */
const node = (id: string, pin: string, path: string) => ({
  path: `graph/${id}.md`, body: "",
  data: { id, type: "code-location", title: `Area ${id}`, summary: "s", authors: [9001], created: "2026-12-15", updated: "2026-12-15", license: "MIT", baseline: "R0", pins: [{ pin, path, blob: "0".repeat(40), lines: "1-60" }], links: [] },
}) as any;

describe("snapshot fields that decide", () => {
  it("an escalation is closed for its finding and round only, and never by a malformed or missing field", () => {
    const F = "FND-000900";
    const closed = escalationClosedFromSnapshot({ escalations_closed: [{ finding: F, round: 2 }] });
    expect([closed(F, 2), closed(F, 1), closed("FND-000901", 2)]).toEqual([true, false, false]);
    for (const s of [{}, { escalations_closed: "x" }, { escalations_closed: [null, { finding: 3, round: 1 }, { finding: F }, { finding: F, round: "1" }] }]) expect(escalationClosedFromSnapshot(s)(F, 1)).toBe(false);
  });
  it("the final automatic review is required by its flag, and in older snapshots once there are designations", () => {
    const designations = [{ object: "FND-000001" }];
    expect(requireFinalAutoReviewFromSnapshot({ require_final_auto_review: false, designations })).toBe(false);
    expect(requireFinalAutoReviewFromSnapshot({ require_final_auto_review: true, designations: [] })).toBe(true);
    expect(requireFinalAutoReviewFromSnapshot({ designations })).toBe(true);
    for (const s of [{ designations: [] }, {}, { require_final_auto_review: "yes", designations: [null, {}] }]) expect(requireFinalAutoReviewFromSnapshot(s)).toBe(false);
  });
});

it("findings about proofs are found by target, link and pin", () => {
  for (const d of [
    { targets: ["SPC-budget", "PRF-wotsc-leaf"] }, { links: [{ type: "about", target: "PIN-R1-sa-lean-2" }] }, { pins: [{ pin: "PIN-R1-sa-lean-1", path: "Shrincs/Fors.lean" }] },
    { pins: [{ pin: "PIN-R1-libshrincs", path: "proof/theorem.v" }] },
  ]) expect(isProofRelated(d), JSON.stringify(d)).toBe(true);
  expect(isProofRelated({ pins: [{ pin: "PIN-R1-libshrincs", path: "src/wots.c" }] })).toBe(false);
  expect(isProofRelated({ targets: ["SPC-budget", "IMP-bip-impl"], pins: [{ pin: "PIN-R1-bip", path: "SHRINCS.md" }] })).toBe(false);
});

it("words that make a model refuse are replaced, with their capital letter", () => {
  const clean = neutralizeForContext("Vulnerability allows an attacker or adversary to exploit an attack vector, cause DoS, or steal funds.");
  expect(clean).not.toMatch(/\b(vulnerability|attacker|adversary|exploit|attack vector|DoS|steal funds)\b/i);
  for (const said of ["Specification discrepancy", "arbitrary-input caller", "input condition", "resource-bound", "cause an unauthorized spend"]) expect(clean).toContain(said);
});

it("a task file must not take an ID that the API gives to its own tasks", () => {
  const task = (n: number) => { const t = base.tasks[0]!; return { ...t, path: `tasks/TASK-${n}.md`, data: { ...t.data, id: `TASK-${n}`, kind: "lead-research", title: `Question ${n}` } } as RepoContent["tasks"][number]; };
  const refused = (n: number) => validateContent({ ...base, tasks: [...base.tasks, task(n)] }, policy).filter((i) => i.rule === "task.id-range").length;
  expect([refused(GENERATED_TASK_ID_FLOOR), refused(GENERATED_TASK_ID_FLOOR + 1)]).toEqual([0, 1]);
});

describe("external campaigns", () => {
  const pin = {
    id: "PIN-EXT-ext-demo", type: "baseline-pin", title: "Demo pin", summary: "s", key: "ext-demo", baseline: "EXT", role: "External campaign target", lane: "as-deployed", repo: "ExampleOrg/demo-repo", branch: "main",
    commit: "a".repeat(40), object_format: "sha1", paths: { "src/lib.rs": "b".repeat(40) }, license: "MIT", family: "A", bip_window: "external-campaign", constant_time_claim: false, date_pinned: "2026-12-15",
  } as any;
  const campaign = {
    path: "campaigns/demo/campaign.yaml",
    data: {
      id: "demo", title: "Demo external repo audit", status: "active", owner: 6456095, stratum: "auxiliary-apps", subject: "third-party",
      targets: [{ pin_key: "ext-demo", repo: "ExampleOrg/demo-repo", branch: "main", commit: "a".repeat(40), constant_time_claim: false }],
      seeding: { seed_count: 1, task_kind: "lead-research", min_tier: "T1", slots: 1, priority: 75, skill_tracks: ["engineering"], scope_author_maintainer: true },
      fan_out: {
        enabled: true, max_depth: 1, per_task_min: 2, per_task_max: 2, child_priority: 72, child_slots: 1, child_inline_prompt: true, terminal_follow_ups: "forbid", total_task_cap: 3, bypass_daily_asker_cap: true,
      },
      dispatch: { max_window_share_pct: 25, replenish_auto_source: false },
      safety: { zero_outside_writes: true, allow_local_execution: "sandbox-no-net" },
    },
  } as any;
  const file = { path: "baseline/external/PIN-EXT-ext-demo.md", data: pin, body: "" };
  it("may cite an external pin under any baseline, and need that pin", () => {
    expect(checkNodePinCitations("tasks/TASK-045901.md", "R4", [{ pin: "PIN-EXT-ext-demo", path: "src/lib.rs", blob: "b".repeat(40) }], buildPinMap([pin]))).toEqual([]);
    expect(validateCampaigns([campaign], [file])).toEqual([]);
    expect(validateCampaigns([campaign], []).map((i) => i.rule)).toContain("campaign.target-pin-missing");
  });
  it("are no area of the question pool unless they ask for it", () => {
    const repo = { ...base, pins: [...base.pins, file], nodes: [...base.nodes, node("COD-ext-demo-core", "PIN-EXT-ext-demo", "src/lib.rs")], campaigns: [campaign] };
    expect(rankAreas(repo, [], { policy }).map((a) => a.id)).not.toContain("COD-ext-demo-core");
  });
});

it("the question pool leaves out inventory, related work and the wallet of Core, and prefers the libraries of the ecosystem", () => {
  const nodes = [
    ["COD-libshrincs-verify", "libshrincs", "src/verify.c"], ["COD-net-node-p2mr-eval", "net-node", "src/script/p2mr.cpp"], ["COD-net-node-p2p-orphan", "net-node", "src/net_processing.cpp"],
    ["COD-net-wallet-bdk", "net-wallet", "crates/shrincs/src/lib.rs"], ["IMP-impl-rue", "impl-rue", "crates/rue/src/lib.rs"], ["COD-impl-chialisp-op", "impl-chialisp", "src/opcodes.py"],
    ["COD-net-explorer-ui", "net-explorer", "frontend/src/app.ts"], ["COD-net-node-qt-dlg", "net-node", "src/qt/psbtoperationsdialog.cpp"], ["COD-net-node-wallet-spend", "net-node", "src/wallet/spend.cpp"],
  ].map(([id, key, path]) => node(id!, `PIN-R0-${key}`, path!));
  const repo = { ...base, nodes, tasks: [], findings: [], graveyard: [], leads: [], coverage: [] };
  expect(rankAreas(repo, [], { kinds: ["SPC", "COD", "IMP", "CON"], minLines: 5, policy }).map((a) => a.id)).toEqual(["COD-libshrincs-verify", "COD-net-node-p2mr-eval", "COD-net-node-p2p-orphan", "COD-net-wallet-bdk"]);
  const open = (id: string, since: string, area: string) => ({ id, priority: 60, since: `2026-12-${since}T00:00:00Z`, area });
  expect(pickPromotions([
    open("TASK-rue", "01", "IMP-impl-rue"), open("TASK-chia", "01", "COD-impl-chialisp-op"), open("TASK-bdk", "02", "COD-net-wallet-bdk"), open("TASK-mini", "03", "COD-net-miniscript-mr"),
  ], 3, new Map(), { stratumWeights: { "auxiliary-apps": 10 }, strataPolicy: policy.strata })).toEqual(["TASK-bdk", "TASK-mini", "TASK-chia"]);
});
