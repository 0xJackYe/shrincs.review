import { describe, expect, it } from "vitest";
import { agentTasksAggregate, funnel, isQuestionTask, layoutBar, shareText, workDone } from "../src/lib/work-done.ts";

const t = (kind: string, state: string) => ({ kind, state });

describe("work done on the home page", () => {
  it("counts every investigation task as a question and sorts it by state", () => {
    const w = workDone([
      t("lead-research", "done"), t("lead-research", "done"), t("area-review", "done"),
      t("lead-research", "awaiting-outcome"),
      t("lead-research", "open"), t("lead-research", "full"), t("crosstest-vectors", "proposed"),
      t("graph-curation", "stale-baseline"), t("reproduce", "paused"), t("lead-research", "retired"),
    ]);
    expect(w).toEqual({ asked: 10, answered: 3, awaiting: 1, open: 3, setAside: 3, checksDone: 0 });
    expect(w.answered + w.awaiting + w.open + w.setAside).toBe(w.asked);
  });

  it("does not count checks of other records, or tasks of unknown kind, as questions", () => {
    const w = workDone([
      t("finding-review", "done"), t("object-review", "done"), t("finding-review", "open"), t("refute-attempt", "done"),
      t("unknown", "retired"), t("", "done"), t("lead-research", "done"),
    ]);
    expect(w).toEqual({ asked: 1, answered: 1, awaiting: 0, open: 0, setAside: 0, checksDone: 3 });
    expect(isQuestionTask(t("unknown", "retired"))).toBe(false);
  });

  const input = {
    work: { asked: 20, answered: 10, awaiting: 3, open: 6, setAside: 1, checksDone: 0 },
    nothingFound: 9,
    findingStates: ["accepted", "accepted", "accepted", "in-review", "contested", "duplicate", "refuted", "withdrawn"],
    acceptedSeverities: ["high", "medium", null],
    inReviewStates: ["in-review", "contested"],
  };

  it("builds four funnel rows whose parts add up to each row's total, and each row breaks down the accent part above", () => {
    const rows = funnel(input);
    expect(rows.map((r) => [r.key, r.total])).toEqual([["questions", 20], ["records", 17], ["findings", 8], ["accepted", 3]]);
    for (const r of rows) expect(r.parts.reduce((s, p) => s + p.n, 0)).toBe(r.total);
    for (let k = 1; k < rows.length; k++) {
      const carried = rows[k - 1]!.parts.find((p) => p.tone === "carry" && p.key !== "answered");
      if (carried) expect(rows[k]!.total).toBe(carried.n);
    }
    expect(rows[2]!.parts.map((p) => [p.key, p.n])).toEqual([["accepted", 3], ["in-review", 2], ["duplicate", 1], ["refuted", 1], ["other", 1]]);
    // The five severity levels are always listed, zero or not; "severity not settled" only when there is one.
    expect(rows[3]!.parts.map((p) => [p.key, p.n])).toEqual([["critical", 0], ["high", 1], ["medium", 1], ["low", 0], ["informational", 0], ["unrated", 1]]);
  });

  it("stops the funnel at the first empty row", () => {
    expect(funnel({ ...input, work: workDone([]) })).toEqual([]);
    expect(funnel({ ...input, findingStates: [], acceptedSeverities: [] }).map((r) => r.key)).toEqual(["questions", "records"]);
    expect(funnel({ ...input, findingStates: ["in-review"], acceptedSeverities: [] }).map((r) => r.key)).toEqual(["questions", "records", "findings"]);
  });

  it("lays bar segments out in proportion, keeps a small part visible and fills the box exactly", () => {
    const segs = layoutBar([{ n: 7727 }, { n: 1544 }, { n: 4334 }, { n: 63 }]);
    expect(segs[0]!.x).toBe(0);
    for (const s of segs) expect(s.w).toBeGreaterThanOrEqual(4);
    const last = segs[segs.length - 1]!;
    expect(last.x + last.w).toBeCloseTo(1000, 0);
    for (let k = 1; k < segs.length; k++) expect(segs[k]!.x - (segs[k - 1]!.x + segs[k - 1]!.w)).toBeCloseTo(2, 0);
    expect(segs[0]!.w / segs[2]!.w).toBeCloseTo(7727 / 4334, 1);
    expect(layoutBar([])).toEqual([]);
    expect(() => layoutBar([{ n: 3 }, { n: 0 }])).toThrow();
    expect(layoutBar([{ n: 5 }])).toEqual([{ x: 0, w: 1000 }]);
  });

  it("writes a share as a whole percentage and never shows a small part as 0%", () => {
    expect(shareText(7727, 13668)).toBe("57%");
    expect(shareText(63, 13668)).toBe("under 1%");
    expect(shareText(0, 10)).toBe("0%");
    expect(shareText(3, 0)).toBe("0%");
  });

  it("sums all distinct agent repository and task-API interaction categories into total agent tasks", () => {
    const total = agentTasksAggregate({
      leasesClaimed: 36926,
      repoTasks: 13847,
      questionsSubmitted: 4063,
      findingsMerged: 1673,
      findingsIntake: 238,
      reviewsWritten: 4242,
      decisionsAndWithdrawals: 4,
      graveyardRecords: 17683,
      coverageNotes: 387,
      leadsRecorded: 12,
      graphAndProofNodes: 380,
      implementerEntries: 1,
      autoReviewDesignations: 1940,
    });
    expect(total).toBe(81396);
  });
});
