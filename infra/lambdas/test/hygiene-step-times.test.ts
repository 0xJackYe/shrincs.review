// The gate's per-step clock: sums per step, counts, and a total, all in whole milliseconds.
import { describe, expect, it } from "vitest";
import { StepTimes } from "../hygiene/adapters.ts";

describe("StepTimes", () => {
  it("sums the time of each step, counts, and reports a total", async () => {
    let now = 1_000;
    const t = new StepTimes(() => now);
    await t.time("load", async () => void (now += 120.4));
    await t.time("load", async () => void (now += 30.2));
    expect(t.timeSync("validate", () => { now += 7.6; return "kept"; })).toBe("kept");
    t.count("archives");
    t.count("archives");
    now += 2;
    expect(t.report()).toEqual({ load: 151, validate: 8, archives: 2, total: 160 });
  });

  it("keeps the time of a step that throws, and lets the error through", async () => {
    let now = 0;
    const t = new StepTimes(() => now);
    await expect(t.time("extract", async () => { now += 40; throw new Error("bad archive"); })).rejects.toThrow("bad archive");
    expect(() => t.timeSync("load", () => { now += 5; throw new Error("bad record"); })).toThrow("bad record");
    expect(t.report()).toEqual({ extract: 40, load: 5, total: 45 });
  });
});
