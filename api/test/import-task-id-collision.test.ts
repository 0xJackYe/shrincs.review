// A repo task file can carry an ID the API already gave to a task it generated: proposals pick IDs ahead of the
// counter. On 2026-12-13 such files overwrote review tasks, and one import then failed on the tasks_subject index and
// stopped every later import. The repo file wins the ID and the generated task is made again under a fresh one.
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { GENERATED_TASK_ID_FLOOR, loadPolicy, loadRepo, validateContent, type CommonFrontMatter, type RecordFile, type RepoContent } from "@shrincs/checker";
import { allAudit } from "../src/audit.ts";
import { all, get } from "../src/db.ts";
import { importRepo } from "../src/tasks.ts";
import { AGENT, REAL_ROOT, makeEnv } from "./helpers.ts";

const CONTENT = resolve(REAL_ROOT, "tests", "fixtures", "content");
const base = loadRepo(CONTENT);
const node = (id: string): RecordFile<CommonFrontMatter> => ({
  path: `graph/spec/${id}.md`, body: "",
  data: { id, type: "spec-section", title: "t", summary: "s", authors: [7001], agent: AGENT, created: "2026-12-10", updated: "2026-12-11", license: "MIT", links: [], baseline: "R1", pins: [] } as unknown as CommonFrontMatter,
});
const repoTask = (id: string): RepoContent["tasks"][number] => {
  const t = base.tasks[0]!;
  return { ...t, path: `tasks/${id}.md`, data: { ...t.data, id, kind: "lead-research", title: `Question ${id}` } } as RepoContent["tasks"][number];
};
type Row = { id: string; kind: string; synthetic: number; subject: string | null; title: string; base_state: string };
const rows = (env: ReturnType<typeof makeEnv>, where: string, ...a: string[]) => all<Row>(env.ctx.db, `SELECT id, kind, synthetic, subject, title, base_state FROM tasks WHERE ${where} ORDER BY id`, ...a);

describe("repo task with the ID of a generated task", () => {
  it("takes the ID; the generated task is made again under a new ID; later imports keep working", () => {
    const env = makeEnv({ root: CONTENT });
    const r1: RepoContent = { ...base, nodes: [...base.nodes, node("SPC-c1"), node("SPC-c2")] };
    importRepo(env.ctx, "r1", "system:import", r1);
    const before = rows(env, "synthetic = 1 AND kind = 'object-review' AND subject IN ('SPC-c1','SPC-c2')");
    expect(before).toHaveLength(2);
    const [x, y] = before as [Row, Row];

    // First collision: the file overwrites x. Second collision, one import later: the file takes y's ID while x's
    // subject already has a new task. Before the fix the second import threw on tasks_subject.
    const r2: RepoContent = { ...r1, tasks: [...r1.tasks, repoTask(x.id)] };
    importRepo(env.ctx, "r2", "system:import", r2);
    const r3: RepoContent = { ...r2, tasks: [...r2.tasks, repoTask(y.id)] };
    expect(() => importRepo(env.ctx, "r3", "system:import", r3)).not.toThrow();

    for (const id of [x.id, y.id]) {
      expect(get<Row>(env.ctx.db, "SELECT id, kind, synthetic, subject, title, base_state FROM tasks WHERE id = ?", id))
        .toMatchObject({ kind: "lead-research", synthetic: 0, subject: null, title: `Question ${id}`, base_state: "open" });
    }
    const after = rows(env, "synthetic = 1 AND kind = 'object-review' AND subject IN ('SPC-c1','SPC-c2')");
    expect(after.map((t) => t.subject)).toEqual(["SPC-c1", "SPC-c2"].sort((a, b) => (after.find((t) => t.subject === a)!.id < after.find((t) => t.subject === b)!.id ? -1 : 1)));
    expect(after.every((t) => t.id !== x.id && t.id !== y.id && t.base_state === "open")).toBe(true);
    const audits = allAudit(env.ctx.db).filter((a) => a.op === "task.import" && a.reason === "task-id-collision");
    expect(audits.map((a) => a.object).sort()).toEqual([x.id, y.id].sort());
    expect(audits[0]?.data).toMatchObject({ replaced: { kind: "object-review", round: 1 } });
    // The re-made tasks sit in the generated range, where no repo file may be.
    expect(after.every((t) => Number(t.id.slice(5)) > GENERATED_TASK_ID_FLOOR)).toBe(true);
    // Stable from here on.
    const again = importRepo(env.ctx, "r4", "system:import", r3);
    expect(again).toMatchObject({ imported: 0, synthesized: 0 });
  });

  it("the validator rejects a repo task file in the generated range", () => {
    const policy = loadPolicy(REAL_ROOT);
    const at = (n: number) => validateContent({ ...base, tasks: [...base.tasks, repoTask(`TASK-${n}`)] }, policy).filter((i) => i.rule === "task.id-range");
    expect(at(GENERATED_TASK_ID_FLOOR)).toEqual([]);
    expect(at(GENERATED_TASK_ID_FLOOR + 1)).toHaveLength(1);
  });
});
