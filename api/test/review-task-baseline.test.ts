// A synthetic review task carries its subject's baseline and pins, and an open one follows the subject when a
// baseline-update moves it (issue 948: an object-review task leased at R0 while its subject was pinned at R1).
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { loadRepo, type CommonFrontMatter, type RecordFile, type RepoContent } from "@shrincs/checker";
import { allAudit } from "../src/audit.ts";
import { get, run } from "../src/db.ts";
import { ensureSynthetic, importRepo } from "../src/tasks.ts";
import { AGENT, REAL_ROOT, makeEnv } from "./helpers.ts";

const CONTENT = resolve(REAL_ROOT, "tests", "fixtures", "content");
const A = 7001;

const pin = (id: string) => ({ pin: id, path: "SHRINCS.md", blob: "1".repeat(40), lines: "1-2" });
const node = (baseline: string, pins: string[]): RecordFile<CommonFrontMatter> => ({
  path: "graph/spec/SPC-b948.md", body: "",
  data: { id: "SPC-b948", type: "spec-section", title: "t", summary: "s", authors: [A], agent: AGENT, created: "2026-12-10", updated: "2026-12-11", license: "MIT", links: [], baseline, pins: pins.map(pin) } as unknown as CommonFrontMatter,
});
const base = loadRepo(CONTENT);
const withNode = (n: RecordFile<CommonFrontMatter>): RepoContent => ({ ...base, nodes: [...base.nodes, n] });

type Row = { id: string; baseline: string; pins: string; base_state: string };
const taskOf = (env: ReturnType<typeof makeEnv>) => get<Row>(env.ctx.db, "SELECT id, baseline, pins, base_state FROM tasks WHERE synthetic = 1 AND kind = 'object-review' AND subject = 'SPC-b948'");

describe("review task baseline and pins", () => {
  it("are the subject's at synthesis", () => {
    const env = makeEnv({ root: CONTENT });
    importRepo(env.ctx, "r1", "system:import", withNode(node("R1", ["PIN-R1-bip"])));
    expect(taskOf(env)).toMatchObject({ baseline: "R1", pins: JSON.stringify(["PIN-R1-bip"]), base_state: "open" });
  });

  it("follow the subject when it moves to a new baseline, once, with an audit entry", async () => {
    const env = makeEnv({ root: CONTENT });
    importRepo(env.ctx, "r1", "system:import", withNode(node("R0", [])));
    const before = taskOf(env)!;
    expect(before).toMatchObject({ baseline: "R0", pins: "[]" });
    importRepo(env.ctx, "r2", "system:import", withNode(node("R1", ["PIN-R1-bip"])));
    expect(taskOf(env)).toMatchObject({ id: before.id, baseline: "R1", pins: JSON.stringify(["PIN-R1-bip"]), base_state: "open" });
    const pub = (await (await env.req("GET", `/api/v1/tasks/${before.id}`)).json()) as { baseline: string };
    expect(pub.baseline).toBe("R1");
    importRepo(env.ctx, "r3", "system:import", withNode(node("R1", ["PIN-R1-bip"])));
    const audits = allAudit(env.ctx.db).filter((a) => a.op === "task.rebaseline" && a.object === before.id);
    expect(audits).toHaveLength(1);
    expect(audits[0]?.data).toMatchObject({ baseline: "R1", pins: ["PIN-R1-bip"], prior: { baseline: "R0", pins: [] } });
  });

  it("a done task keeps the baseline it was reviewed at; a spec without pins leaves pins alone", () => {
    const env = makeEnv({ root: CONTENT });
    importRepo(env.ctx, "r1", "system:import", withNode(node("R1", ["PIN-R1-bip"])));
    const t = taskOf(env)!;
    const spec = { kind: "object-review", subject: "SPC-b948", round: 1, title: "x", slots: 3, badgeSlots: 0, minTier: "T1" as const, track: "general", authors: [A], severity: null, targets: ["SPC-b948"] };
    ensureSynthetic(env.ctx, { ...spec, baseline: "R2" }, "r2", "test");
    expect(taskOf(env)).toMatchObject({ baseline: "R2", pins: JSON.stringify(["PIN-R1-bip"]) });
    run(env.ctx.db, "UPDATE tasks SET base_state = 'done' WHERE id = ?", t.id);
    ensureSynthetic(env.ctx, { ...spec, baseline: "R3", pins: [] }, "r3", "test");
    expect(taskOf(env)).toMatchObject({ baseline: "R2", pins: JSON.stringify(["PIN-R1-bip"]), base_state: "done" });
  });

  it("keeps completed earlier-baseline file tasks done, marks tasks whose pin moved stale-baseline, and keeps unchanged-commit tasks open", () => {
    const env = makeEnv({ root: CONTENT });
    importRepo(env.ctx, "r0", "system:import", base);
    run(env.ctx.db, "UPDATE tasks SET base_state = 'done' WHERE id = 'TASK-000001'");
    // No R4 pins -> incompatible -> open R0 task becomes stale-baseline while done task stays done.
    importRepo(env.ctx, "r4-empty", "system:import", { ...base, baselineCurrent: "R4" });
    expect(get<{ base_state: string }>(env.ctx.db, "SELECT base_state FROM tasks WHERE id = 'TASK-000001'")?.base_state).toBe("done");
    expect(get<{ base_state: string }>(env.ctx.db, "SELECT base_state FROM tasks WHERE id = 'TASK-000002'")?.base_state).toBe("stale-baseline");

    // With a matching R4 successor pin at the exact same repo, commit and path blobs, TASK-000002 re-opens cleanly.
    const r4Pins = base.pins.map((p) => ({
      ...p,
      path: p.path.replace("R0", "R4").replace("PIN-R0-", "PIN-R4-"),
      data: { ...p.data, id: p.data.id.replace("PIN-R0-", "PIN-R4-"), baseline: "R4" },
    }));
    importRepo(env.ctx, "r4-carried", "system:import", { ...base, baselineCurrent: "R4", pins: [...base.pins, ...r4Pins] });
    expect(get<{ base_state: string }>(env.ctx.db, "SELECT base_state FROM tasks WHERE id = 'TASK-000001'")?.base_state).toBe("done");
    expect(get<{ base_state: string }>(env.ctx.db, "SELECT base_state FROM tasks WHERE id = 'TASK-000002'")?.base_state).toBe("open");
  });
});
