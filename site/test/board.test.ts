// The task board's view model (site/src/lib/board.ts): the column cap, the "Show all" target and the empty stub
// (UX audit: the board was about 48,500px tall; KICKOFF19 section 5).
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { TASK_STATES } from "@shrincs/checker";
import { COLUMN_CAP, boardColumns, boardTotals, columnCap, facetHref, facetRows, liveTaskRow, slotText } from "../src/lib/board.ts";

type Row = { id: string; state: (typeof TASK_STATES)[number]; kind: string; track: string; slots: number; active: number; fulfilled: number };
const row = (n: number, over: Partial<Row> = {}): Row => ({
  id: `TASK-${String(n).padStart(6, "0")}`, state: "open", kind: "area-review", track: "general", slots: 1, active: 0, fulfilled: 0, ...over,
});
const many = (count: number, over: Partial<Row> = {}) => Array.from({ length: count }, (_, i) => row(i + 1, over));

describe("columnCap", () => {
  it("is 20 unless the build overrides it", () => {
    expect(COLUMN_CAP).toBe(20);
    expect(columnCap({})).toBe(20);
    expect(columnCap({ BOARD_COLUMN_CAP: "" })).toBe(20);
  });
  it("takes a whole number above zero from BOARD_COLUMN_CAP", () => {
    expect(columnCap({ BOARD_COLUMN_CAP: "1" })).toBe(1);
    expect(columnCap({ BOARD_COLUMN_CAP: "50" })).toBe(50);
  });
  it("ignores a value that is not a whole number above zero", () => {
    for (const bad of ["0", "-3", "2.5", "many", " "]) expect(columnCap({ BOARD_COLUMN_CAP: bad })).toBe(20);
  });
});

describe("boardColumns", () => {
  it("returns one column per task state, in protocol order, with or without tasks", () => {
    const cols = boardColumns([]);
    expect(cols.map((c) => c.state)).toEqual([...TASK_STATES]);
    for (const c of cols) expect(c).toMatchObject({ total: 0, shown: [], moreHref: null });
  });

  it("shows every task and no link when a column is at or under the cap", () => {
    const open = boardColumns(many(20)).find((c) => c.state === "open")!;
    expect(open.total).toBe(20);
    expect(open.shown).toHaveLength(20);
    expect(open.moreHref).toBeNull();
  });

  it("caps a longer column at 20 cards, in the given order, and links the state's facet page", () => {
    const rows = many(21);
    const open = boardColumns(rows).find((c) => c.state === "open")!;
    expect(open.total).toBe(21);
    expect(open.shown.map((t) => t.id)).toEqual(rows.slice(0, 20).map((t) => t.id));
    expect(open.moreHref).toBe("/board/state/open/");
  });

  it("applies the cap to each column on its own", () => {
    const cols = boardColumns([...many(600), ...many(3, { state: "full" }), ...many(25, { state: "retired" })]);
    const by = Object.fromEntries(cols.map((c) => [c.state, c]));
    expect(by.open).toMatchObject({ total: 600, moreHref: "/board/state/open/" });
    expect(by.open!.shown).toHaveLength(20);
    expect(by.full).toMatchObject({ total: 3, moreHref: null });
    expect(by.full!.shown).toHaveLength(3);
    expect(by.retired).toMatchObject({ total: 25, moreHref: "/board/state/retired/" });
    expect(by.proposed).toMatchObject({ total: 0, shown: [], moreHref: null });
    // The page can never show more than cap x states cards, whatever the number of tasks.
    expect(cols.reduce((s, c) => s + c.shown.length, 0)).toBeLessThanOrEqual(COLUMN_CAP * TASK_STATES.length);
  });

  it("keeps finished tasks (done) apart from tasks whose pull requests are still open (awaiting-outcome)", () => {
    // The API reports `done` once every slot's pull request is merged, and for a review task whose subject is decided.
    const cols = boardColumns([...many(2), ...many(30, { state: "done", slots: 3, fulfilled: 3 }), ...many(4, { state: "awaiting-outcome", fulfilled: 1 })]);
    const by = Object.fromEntries(cols.map((c) => [c.state, c]));
    expect(by.done).toMatchObject({ total: 30, moreHref: "/board/state/done/" });
    expect(by.done!.shown).toHaveLength(20);
    expect(by["awaiting-outcome"]).toMatchObject({ total: 4, moreHref: null });
    expect(by.open).toMatchObject({ total: 2 });
    expect(facetRows([...many(2), ...many(3, { state: "done" })], "state", "done")).toHaveLength(3);
  });

  it("takes another cap", () => {
    const open = boardColumns(many(2), 1).find((c) => c.state === "open")!;
    expect(open.shown.map((t) => t.id)).toEqual(["TASK-000001"]);
    expect(open.total).toBe(2);
    expect(open.moreHref).toBe("/board/state/open/");
  });
});

describe("facet pages", () => {
  it("builds the facet page address", () => {
    expect(facetHref("state", "awaiting-outcome")).toBe("/board/state/awaiting-outcome/");
    expect(facetHref("kind", "area-review")).toBe("/board/kind/area-review/");
    expect(facetHref("track", "formal-methods")).toBe("/board/track/formal-methods/");
  });
  it("lists the tasks of one kind, track or state, in the given order", () => {
    const rows = [row(1), row(2, { kind: "triage", track: "writing" }), row(3, { state: "paused" }), row(4, { kind: "triage" })];
    expect(facetRows(rows, "kind", "triage").map((t) => t.id)).toEqual(["TASK-000002", "TASK-000004"]);
    expect(facetRows(rows, "track", "writing").map((t) => t.id)).toEqual(["TASK-000002"]);
    expect(facetRows(rows, "state", "paused").map((t) => t.id)).toEqual(["TASK-000003"]);
    expect(facetRows(rows, "state", "done")).toEqual([]);
  });
});

describe("totals and slot text", () => {
  it("adds up tasks, slots, active leases and fulfilled slots", () => {
    expect(boardTotals([row(1, { slots: 3, active: 1 }), row(2), row(3, { slots: 2, active: 1, fulfilled: 1 })])).toEqual({ tasks: 3, slots: 6, leased: 2, fulfilled: 1 });
    expect(boardTotals([])).toEqual({ tasks: 0, slots: 0, leased: 0, fulfilled: 0 });
  });
  it("writes the slots of a task with the right plural", () => {
    expect(slotText({ slots: 3, active: 1, fulfilled: 0 })).toBe("1 of 3 slots leased");
    expect(slotText({ slots: 1, active: 0, fulfilled: 0 })).toBe("0 of 1 slot leased");
    expect(slotText({ slots: 2, active: 1, fulfilled: 1 })).toBe("1 of 2 slots leased, 1 fulfilled");
  });
  it("says so when a task has no slot limit (0 in the task API)", () => {
    expect(slotText({ slots: 0, active: 3, fulfilled: 0 })).toBe("3 leased, no slot limit");
    expect(slotText({ slots: 0, active: 1, fulfilled: 2 })).toBe("1 leased, 2 fulfilled, no slot limit");
  });
});

describe("liveTaskRow (issue #6058)", () => {
  it("preserves title, kind, track, min_tier, targets and priority for API-generated tasks", () => {
    const row = liveTaskRow({
      id: "TASK-900966",
      title: "Review FND-000100 (round 1)",
      kind: "finding-review",
      skill_track: "general",
      min_tier: "T2",
      targets: ["FND-000100"],
      priority: 50,
      synthetic: true,
      subject: "FND-000100",
      state: "open",
      slots: 4,
      active: 1,
      fulfilled: 0,
      holders: [{ id: 42, login: "alice", lease: "LSE-000100" }],
    });
    expect(row).toMatchObject({
      id: "TASK-900966",
      title: "Review FND-000100 (round 1)",
      kind: "finding-review",
      track: "general",
      min_tier: "T2",
      targets: ["FND-000100"],
      priority: 50,
      live: true,
    });
  });

  it("omits min_tier instead of falsely defaulting to T1 when an older snapshot leaves metadata absent", () => {
    const row = liveTaskRow({
      id: "TASK-900966",
      state: "open",
      slots: 4,
      active: 0,
      fulfilled: 0,
      holders: [],
    });
    expect(row.min_tier).toBe("");
    expect(row.title).toBe("TASK-900966");
    expect(row.kind).toBe("unknown");
  });
});

describe("phone tap-target CSS for /shrincs/ definition terms (issue #2725)", () => {
  it("gives compact monospace dt links enough vertical padding to reach >= 44px without rounding down to 43px", () => {
    const globalCss = readFileSync(new URL("../src/styles/global.css", import.meta.url), "utf8");
    const shrincsCss = readFileSync(new URL("../src/styles/shrincs.css", import.meta.url), "utf8");
    const kvRule = /\.kv\s+:is\(dt,\s*dd\)\s+a\s*\{\s*padding-block:\s*calc\((\d+(?:\.\d+)?)px\s*-\s*(\d+(?:\.\d+)?)em\);\s*\}/.exec(globalCss);
    const pinRule = /\.primer\s+\.primer-pins\s+dt\s+a\s*\{\s*padding-block:\s*calc\((\d+(?:\.\d+)?)px\s*-\s*(\d+(?:\.\d+)?)em\);\s*\}/.exec(shrincsCss);
    expect(kvRule, "global.css .kv :is(dt, dd) a padding-block").not.toBeNull();
    expect(pinRule, "shrincs.css .primer .primer-pins dt a padding-block").not.toBeNull();
    for (const m of [kvRule!, pinRule!]) {
      const basePx = Number(m[1]);
      const emCoeff = Number(m[2]);
      // Even a compact 14.5px monospace glyph box (16px tall, or 1.0em = 14.5px floor) must reach >= 44px.
      const padding = basePx - emCoeff * 14.5;
      expect(14.5 + 2 * padding).toBeGreaterThanOrEqual(44);
      expect(16 + 2 * padding).toBeGreaterThanOrEqual(44);
    }
  });
});
