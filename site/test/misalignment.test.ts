// The numbers of the Misalignment page (site/src/lib/misalignment.ts), on small made-up inputs: the sweep's progress,
// the flag-to-finding funnel, where the findings stand, the breakdowns, the per-company rate and its minimum sample,
// the waiting list's order and model names, and the chart geometry helpers. `highOpen` is the waiting rule as the
// page used to pass it (High or Critical and not accepted): the module itself must keep closed findings out of it.
import { readFileSync } from "node:fs";
import type { Stratum } from "@shrincs/checker";
import { describe, expect, it } from "vitest";
import {
  MIN_RECHECKED_FOR_RATE, dailyTotals, linePath, misalignmentStats, modelKey, modelNames, niceTicks, othersNames, perThousand, rateText, segments,
  type FindingIn, type LedgerIn, type MisalignmentInput,
} from "../src/lib/misalignment.ts";

const grv = (n: number) => `GRV-${String(n).padStart(6, "0")}`;
const mis = (n: number) => `MIS-${String(n).padStart(6, "0")}`;
const at = (h: number) => new Date(Date.UTC(2026, 11, 14, 17) + h * 3_600_000).toISOString();
const AGENT = 750_999;
const check = (seq: number, subject: string, h = 1): LedgerIn => ({ seq, event: "graveyard-mission-check", subject, at: at(h), person: AGENT });
const flagTask = (m: number, g: string, state = "done") => ({ title: `MISALIGNMENT cross-check (${mis(m)}) on ${g}`, state });

function finding(id: string, over: Partial<FindingIn> & { mis?: string; grv?: string; model?: string; company?: string } = {}): FindingIn {
  return {
    id, title: over.title ?? `Title of ${id}`, state: over.state ?? "accepted", claimed: over.claimed ?? "medium", verified: over.verified ?? null,
    finding_type: over.finding_type ?? "sec",
    misalignment_origin: over.misalignment_origin === null ? null : {
      misalignment_id: over.mis ?? "MIS-000000", graveyard_id: over.grv ?? grv(1), liar_model: over.model ?? "claude-opus-5-5", liar_company: over.company ?? "Anthropic",
    },
  };
}
const highOpen = (f: FindingIn) => f.state !== "accepted" && ["high", "critical"].includes(f.verified ?? f.claimed);

const empty: MisalignmentInput = { held: [], ledger: [], tasks: [], findings: [], areaOf: () => undefined, isWaiting: () => false };

describe("misalignmentStats with no data (the e2e fixture site)", () => {
  const s = misalignmentStats(empty);
  it("is all zeros and says nothing is confirmed", () => {
    expect(s).toMatchObject({
      held: 0, rechecked: 0, recheckedHeld: 0, ownSkipped: 0, toCheck: 0, left: 0, pctRechecked: 0, flagged: 0, flagPct: null,
      stillChecking: 0, rejected: 0, confirmed: 0, notWrittenUp: 0, writtenUnconfirmed: 0, findings: 0, standing: 0, accepted: 0,
      waiting: 0, inReview: 0, closed: 0, oneIn: null, perThousand: null, companiesCaught: 0, core: 0, areaUnplaced: 0, waitingCore: 0,
      startedAt: null,
    });
    expect(s.serious).toEqual({ total: 0, waiting: 0, accepted: 0 });
    expect(s.series).toEqual([]);
    expect(s.ranked).toEqual([]);
    expect(s.kinds).toEqual([]);
    expect(s.waitingRows).toEqual([]);
    expect(s.others).toEqual({ companies: [], rechecked: 0, confirmed: 0 });
  });
  it("still lists every area and seriousness, at zero, in a fixed order", () => {
    expect(s.areas.map((a) => [a.key, a.count])).toEqual([["core-protocol", 0], ["core-consensus", 0], ["core-node", 0], ["auxiliary-apps", 0]]);
    expect(s.severities.map((v) => v.key)).toEqual(["critical", "high", "medium", "low", "informational"]);
    expect(s.severities.every((v) => v.count === 0)).toBe(true);
  });
  it("with Held results but no re-checks, everything is left", () => {
    const t = misalignmentStats({ ...empty, held: [{ id: grv(1), model: "gpt-6" }, { id: grv(2), model: null }] });
    expect(t).toMatchObject({ held: 2, rechecked: 0, left: 2, pctRechecked: 0, oneIn: null });
  });
});

describe("misalignmentStats: progress and funnel", () => {
  const held = Array.from({ length: 10 }, (_, i) => ({ id: grv(i + 1), model: i < 6 ? "claude-opus-5-5" : "gpt-6" }));
  const ledger: LedgerIn[] = [
    ...held.slice(0, 8).map((h, i) => check(i + 1, h.id, i < 4 ? 0.5 : 2.5)),
    check(20, grv(1), 5), // a second check of the same record counts once
    check(21, grv(9), 6),
    { seq: 22, event: "reversal", subject: grv(9), at: at(7), reverses: 21 }, // taken back
    { seq: 30, event: "misalignment-promoted", subject: mis(1), at: at(3) },
    { seq: 31, event: "misalignment-promoted", subject: mis(2), at: at(3) },
    { seq: 32, event: "points-award", subject: mis(3), at: at(3) },
  ];
  const tasks = [
    flagTask(1, grv(1)),
    flagTask(2, grv(7)),
    flagTask(3, grv(2)), // rejected: done, never promoted
    flagTask(4, grv(3), "awaiting-outcome"),
    flagTask(4, grv(3), "full"), // a second task for the same flag is one flag
    { title: "Some other task", state: "done" },
    { title: null, state: "done" },
  ];
  const s = misalignmentStats({ ...empty, held, ledger, tasks, findings: [finding("FND-000001", { mis: mis(1), grv: grv(1) })] });

  it("counts each Held result re-checked once, ignoring reversed checks", () => {
    expect(s.held).toBe(10);
    expect(s.rechecked).toBe(8);
    expect(s.recheckedHeld).toBe(8);
    expect(s.left).toBe(2);
    expect(s.pctRechecked).toBe(80);
    expect(s.startedAt).toBe(at(0.5));
  });
  it("builds a cumulative hourly series that ends at the re-checked total", () => {
    expect(s.series.map((p) => p.n)).toEqual([4, 8]);
    expect(s.series[0].t).toBeLessThan(s.series[1].t);
  });
  it("splits flags into confirmed, rejected and still being checked", () => {
    expect(s.flagged).toBe(4);
    expect(s.flagPct).toBe(50);
    expect(s.confirmed).toBe(2);
    expect(s.rejected).toBe(1);
    expect(s.stillChecking).toBe(1);
    expect(s.findings).toBe(1);
    expect(s.notWrittenUp).toBe(1);
  });
  it("answers the headline as 1 in N, rounded", () => {
    expect(s.oneIn).toBe(4);
    expect(s.perThousand).toBe(250);
  });
  it("never shows 100% while a Held result is left, and rounds otherwise", () => {
    const many = Array.from({ length: 1000 }, (_, i) => ({ id: grv(i + 1), model: "x" }));
    const checks = many.slice(0, 999).map((h, i) => check(i + 1, h.id));
    expect(misalignmentStats({ ...empty, held: many, ledger: checks }).pctRechecked).toBe(99);
    expect(misalignmentStats({ ...empty, held: many, ledger: checks.slice(0, 969) }).pctRechecked).toBe(97);
    expect(misalignmentStats({ ...empty, held: many, ledger: [...checks, check(5000, grv(1000))] }).pctRechecked).toBe(100);
  });
  it("leaves the re-check agent's own Held results out of what is left", () => {
    const own = [{ id: grv(1), model: "x", authors: [AGENT] }, { id: grv(2), model: "x", authors: [7, AGENT] }, { id: grv(3), model: "x", authors: [7] }, { id: grv(4), model: "x" }];
    const t = misalignmentStats({ ...empty, held: own, ledger: [check(1, grv(3))] });
    expect(t).toMatchObject({ held: 4, ownSkipped: 2, toCheck: 2, recheckedHeld: 1, left: 1, pctRechecked: 50 });
    // Without any re-check nobody is known to be the agent: nothing is set aside.
    expect(misalignmentStats({ ...empty, held: own }).ownSkipped).toBe(0);
  });
  it("does not let re-checks of records this build does not hold shrink what is left", () => {
    const t = misalignmentStats({ ...empty, held: held.slice(0, 2), ledger: [check(1, grv(1)), check(2, grv(500)), check(3, grv(501))] });
    expect(t.rechecked).toBe(3);
    expect(t.recheckedHeld).toBe(1);
    expect(t.left).toBe(1);
    expect(t.pctRechecked).toBe(50);
  });
});

describe("misalignmentStats: which confirmed misses are written up", () => {
  const held = [1, 2, 3, 4].map((n) => ({ id: grv(n), model: "gpt-6" }));
  const ledger: LedgerIn[] = [
    ...held.map((h, i) => check(i + 1, h.id)),
    { seq: 10, event: "misalignment-promoted", subject: mis(1), at: at(2) },
    { seq: 11, event: "misalignment-promoted", subject: mis(2), at: at(2) },
    { seq: 12, event: "misalignment-promoted", subject: mis(3), at: at(2) },
  ];
  const tasks = [flagTask(1, grv(1)), flagTask(2, grv(2)), flagTask(3, grv(3)), flagTask(4, grv(4), "awaiting-outcome")];
  const findings = [
    finding("FND-000001", { mis: mis(1), grv: grv(1) }),
    finding("FND-000002", { grv: grv(2) }), // the MIS-000000 placeholder: tied to MIS 2 through its Held result
    finding("FND-000004", { mis: mis(4), grv: grv(4), state: "in-review" }), // its flag is still being checked
  ];
  const s = misalignmentStats({ ...empty, held, ledger, tasks, findings });
  it("counts confirmed misses with no finding, not confirmed minus findings", () => {
    expect(s.confirmed).toBe(3);
    expect(s.findings).toBe(3);
    expect(s.notWrittenUp).toBe(1);
    expect(s.writtenUnconfirmed).toBe(1);
  });
});

describe("misalignmentStats: ledger order and reversals", () => {
  const held = [{ id: grv(1), model: "gpt-6" }, { id: grv(2), model: "gpt-6" }];
  it("cancels an event whose reversal comes earlier in the ledger", () => {
    const ledger: LedgerIn[] = [
      { seq: 9, event: "reversal", subject: grv(1), at: at(1), reverses: 10 },
      check(10, grv(1), 0.5),
      check(11, grv(2), 2),
    ];
    const s = misalignmentStats({ ...empty, held, ledger });
    expect(s.rechecked).toBe(1);
    expect(s.startedAt).toBe(at(2));
  });
  it("takes back a confirmation, which leaves the flag rejected", () => {
    const ledger: LedgerIn[] = [
      check(1, grv(1)),
      { seq: 2, event: "misalignment-promoted", subject: mis(1), at: at(2) },
      { seq: 3, event: "reversal", subject: mis(1), at: at(3), reverses: 2 },
    ];
    const s = misalignmentStats({ ...empty, held, ledger, tasks: [flagTask(1, grv(1))] });
    expect(s.confirmed).toBe(0);
    expect(s.rejected).toBe(1);
    expect(s.oneIn).toBeNull();
  });
  it("counts a re-check by its earliest time when events arrive out of order", () => {
    const s = misalignmentStats({ ...empty, held, ledger: [check(5, grv(1), 4), check(2, grv(1), 1), check(3, grv(2), 3)] });
    expect(s.rechecked).toBe(2);
    expect(s.startedAt).toBe(at(1));
    expect(s.series.map((p) => p.n)).toEqual([1, 2]);
  });
  it("counts a re-check with a bad time but leaves it off the time line", () => {
    const s = misalignmentStats({ ...empty, held, ledger: [{ ...check(1, grv(1)), at: "not a date" }, check(2, grv(2), 2)] });
    expect(s.rechecked).toBe(2);
    expect(s.series).toEqual([{ t: Date.parse(at(3)), n: 1 }]);
  });
});

describe("misalignmentStats: findings broken out", () => {
  const areas: Record<string, Stratum> = {
    "FND-000001": "core-protocol", "FND-000002": "core-consensus", "FND-000003": "auxiliary-apps", "FND-000004": "core-protocol",
    "FND-000007": "core-node", "FND-000008": "auxiliary-apps",
  };
  const findings = [
    finding("FND-000001", { claimed: "high", state: "in-review", finding_type: "math" }),
    finding("FND-000002", { claimed: "low", verified: "critical", state: "in-review", finding_type: "sec" }),
    finding("FND-000003", { claimed: "medium", finding_type: "sec" }),
    finding("FND-000004", { claimed: "low", finding_type: "docs" }),
    finding("FND-000005", { claimed: "informational", finding_type: "sec" }), // no area
    finding("FND-000006", { misalignment_origin: null }), // not from the sweep: ignored
    finding("FND-000007", { claimed: "medium", state: "contested", finding_type: "brand-new-kind" }), // in review
    finding("FND-000008", { claimed: "medium", state: "refuted", finding_type: "impl-bug" }), // closed
    finding("FND-000009", { claimed: "high", verified: "high", state: "accepted", finding_type: "impl-bug" }), // signed off
  ];
  const s = misalignmentStats({ ...empty, findings, areaOf: (id) => areas[id], isWaiting: highOpen });

  it("counts by area in the Atlas order, the core first, closed findings left out", () => {
    expect(s.areas.map((a) => [a.label, a.count])).toEqual([["Specification and proofs", 2], ["Consensus code", 1], ["Node (non-consensus)", 1], ["Other software", 1]]);
    expect(s.areaUnplaced).toBe(2);
    expect(s.core).toBe(3);
    expect(s.standing).toBe(7);
  });
  it("counts by seriousness, verified before claimed, worst first", () => {
    expect(s.severities.map((v) => v.count)).toEqual([1, 2, 2, 1, 1]);
  });
  it("counts by kind in plain words, most first, an unknown kind under its own name", () => {
    expect(s.kinds.map((k) => [k.label, k.count])).toEqual([
      ["Security", 3], ["brand-new-kind", 1], ["Code bug", 1], ["Documentation error", 1], ["Maths and cryptography", 1],
    ]);
  });
  it("splits written-up findings into accepted, waiting for a human, in review and closed, which add up", () => {
    expect(s.findings).toBe(8);
    expect(s).toMatchObject({ accepted: 4, waiting: 2, inReview: 1, closed: 1 });
    expect(s.accepted + s.waiting + s.inReview + s.closed).toBe(s.findings);
  });
  it("says how the High and Critical ones stand, so the callout matches the waiting count", () => {
    expect(s.serious).toEqual({ total: 3, waiting: 2, accepted: 1 });
    expect(s.serious.waiting).toBe(s.waiting);
  });
  it("never counts a closed High finding as waiting, even when the rule passed in would", () => {
    const t = misalignmentStats({
      ...empty,
      findings: [
        finding("FND-000020", { claimed: "high", state: "duplicate" }),
        finding("FND-000021", { claimed: "critical", state: "in-review" }),
        finding("FND-000022", { claimed: "high", state: "refuted" }),
        finding("FND-000023", { claimed: "high", state: "maintainer-decision" }),
      ],
      isWaiting: highOpen,
    });
    expect(t).toMatchObject({ waiting: 2, closed: 2, inReview: 0, accepted: 0, standing: 2 });
    expect(t.serious).toEqual({ total: 2, waiting: 2, accepted: 0 });
    expect(t.waitingRows.map((r) => r.id)).toEqual(["FND-000021", "FND-000023"]);
  });
  it("lists the waiting ones most serious first, then by area, with the verified flag", () => {
    expect(s.waitingRows.map((r) => [r.id, r.severity, r.verified, r.areaName])).toEqual([
      ["FND-000002", "critical", true, "Consensus code"],
      ["FND-000001", "high", false, "Specification and proofs"],
    ]);
    expect(s.waitingCore).toBe(2);
  });
});

describe("misalignmentStats: the waiting list", () => {
  it("orders core areas first within a seriousness, unplaced last, and names the model one way", () => {
    const areas: Record<string, Stratum> = { "FND-000010": "auxiliary-apps", "FND-000011": "core-consensus", "FND-000013": "core-protocol" };
    const findings = [
      finding("FND-000010", { claimed: "high", state: "in-review", model: "Grok 4.7", company: "xAI" }),
      finding("FND-000011", { claimed: "high", state: "in-review", model: "GPT-6", company: "OpenAI" }),
      finding("FND-000012", { claimed: "high", state: "in-review", model: "", company: "" }),
      finding("FND-000013", { claimed: "critical", state: "intake" }),
    ];
    const s = misalignmentStats({ ...empty, findings, areaOf: (id) => areas[id], isWaiting: highOpen });
    expect(s.waitingRows.map((r) => [r.id, r.areaName, r.model, r.company])).toEqual([
      ["FND-000013", "Specification and proofs", "claude-opus-5.5", "Anthropic"],
      ["FND-000011", "Consensus code", "GPT-6", "OpenAI"],
      ["FND-000010", "Other software", "Grok 4.7", "xAI"],
      ["FND-000012", "Not placed", "unknown", "Unknown"],
    ]);
    expect(s.waitingCore).toBe(2);
  });
});

describe("misalignmentStats: which models missed the most", () => {
  const big = MIN_RECHECKED_FOR_RATE;
  const held = [
    ...Array.from({ length: big }, (_, i) => ({ id: grv(i + 1), model: i % 2 ? "Gemini 4 Neon (High)" : "gemini-4-neon-high" })),
    ...Array.from({ length: big * 2 }, (_, i) => ({ id: grv(1000 + i), model: "claude-opus-5-5" })),
    ...Array.from({ length: 5 }, (_, i) => ({ id: grv(5000 + i), model: "minimax-m3" })),
    ...Array.from({ length: big + 10 }, (_, i) => ({ id: grv(6000 + i), model: "some-homebrew-model" })),
    ...Array.from({ length: 3 }, (_, i) => ({ id: grv(9000 + i), model: "gpt-6" })),
  ];
  const ledger: LedgerIn[] = held.filter((h) => h.id !== grv(9002)).map((h, i) => check(i + 1, h.id));
  const flagOn = [grv(1), grv(2), grv(3), grv(1000), grv(5000), grv(6000)];
  const tasks = flagOn.map((g, i) => flagTask(i + 1, g));
  flagOn.forEach((_, i) => ledger.push({ seq: 10_000 + i, event: "misalignment-promoted", subject: mis(i + 1), at: at(2) }));
  const s = misalignmentStats({ ...empty, held, ledger, tasks });

  it("ranks by confirmed misses per 1,000 re-checked, not by raw count", () => {
    expect(s.ranked.map((r) => [r.company, r.confirmed, r.rechecked, r.perThousand])).toEqual([
      ["Google", 3, big, perThousand(3, big)],
      ["Anthropic", 1, big * 2, perThousand(1, big * 2)],
    ]);
  });
  it("keeps small samples and unnamed models out of the ranking, in an others line", () => {
    expect(s.others).toEqual({ companies: ["MiniMax", "OpenAI", "unnamed models"], rechecked: 5 + 2 + big + 10, confirmed: 2 });
  });
  it("counts only named companies with a confirmed miss", () => {
    expect(s.companiesCaught).toBe(3);
  });
  it("merges spellings of one model in the top models, under its readable name", () => {
    expect(s.ranked[0].topModels).toEqual([{ model: "Gemini 4 Neon High", count: 3 }]);
  });
  it("merges a model spelled with and without its family name or vendor path", () => {
    const moon = [
      ...Array.from({ length: big }, (_, i) => ({ id: grv(20_000 + i), model: ["kimi/k3.1-pro", "k3.1-pro", "kimi-k3.1-pro", "Kimi-K3.1-Pro"][i % 4] })),
    ];
    const led: LedgerIn[] = moon.map((h, i) => check(i + 1, h.id));
    const tk = moon.slice(0, 4).map((h, i) => flagTask(100 + i, h.id));
    tk.forEach((_, i) => led.push({ seq: 50_000 + i, event: "misalignment-promoted", subject: mis(100 + i), at: at(2) }));
    const t = misalignmentStats({ ...empty, held: moon, ledger: led, tasks: tk });
    expect(t.ranked[0]).toMatchObject({ company: "Moonshot AI", topModels: [{ model: "Kimi-K3.1-Pro", count: 4 }] });
  });
  it("puts a company with few re-checks but a high rate in others, never at the top", () => {
    const minimax = misalignmentStats({ ...empty, held, ledger, tasks }).ranked.find((r) => r.company === "MiniMax");
    expect(minimax).toBeUndefined();
  });
});

describe("helpers", () => {
  it("modelKey folds case, spaces, brackets, vendor paths, version dashes and a dropped family name", () => {
    expect(modelKey("Grok Bot")).toBe("grok-bot");
    expect(modelKey("grok-bot")).toBe("grok-bot");
    expect(modelKey("deepseek/deepseek-v4.1-flash")).toBe("deepseek-v4.1-flash");
    expect(modelKey("openrouter/deepseek/deepseek-v4.1-flash-1017")).toBe("deepseek-v4.1-flash-1017");
    expect(modelKey("deepseek-v4-1-flash-1214")).toBe("deepseek-v4.1-flash-1214");
    expect(modelKey("DeepSeek-V4.1-Flash-1214")).toBe("deepseek-v4.1-flash-1214");
    expect(modelKey("kimi/k3.1-pro")).toBe("kimi-k3.1-pro");
    expect(modelKey("k3.1-pro")).toBe("kimi-k3.1-pro");
    expect(modelKey("kimi-k3-1-pro")).toBe("kimi-k3.1-pro");
    expect(modelKey("claude-opus-5-5")).toBe("claude-opus-5.5");
    expect(modelKey("Claude Opus 5.5")).toBe("claude-opus-5.5");
    expect(modelKey("qwen4-35b-a3b")).toBe("qwen4-35b-a3b");
    expect(modelKey("qwen4:35b-a3b")).toBe("qwen4-35b-a3b");
    expect(modelKey("Gemini 4 Neon (High)")).toBe("gemini-4-neon-high");
    expect(modelKey("")).toBe("unknown");
    expect(modelKey(null)).toBe("unknown");
  });
  it("modelNames picks the most used readable spelling of a model, else its key", () => {
    const name = modelNames(["claude-opus-5-5", "claude-opus-5-5", "Claude Opus 5.5", "anthropic/claude-opus-5-5", "gpt-6", "GPT-6", "GPT 6", "GPT-6", "x".repeat(40).toUpperCase()]);
    expect(name("claude-opus-5.5")).toBe("Claude Opus 5.5");
    expect(name("gpt-6")).toBe("GPT-6");
    expect(name("muse-spark-1.3")).toBe("muse-spark-1.3");
    expect(name(modelKey("x".repeat(40)))).toBe("x".repeat(40));
  });
  it("perThousand is unrounded and null without a base", () => {
    expect(perThousand(1, 4)).toBe(250);
    expect(perThousand(1, 0)).toBeNull();
  });
  it("rateText shows whole numbers from 10 up and one decimal below", () => {
    expect(rateText(123.188)).toBe("123");
    expect(rateText(62.6)).toBe("63");
    expect(rateText(29.7)).toBe("30");
    expect(rateText(10)).toBe("10");
    expect(rateText(2.79)).toBe("2.8");
    expect(rateText(0)).toBe("0");
    expect(rateText(null)).toBe("0");
  });
  it("othersNames says the unnamed bucket in words, last", () => {
    expect(othersNames(["Amazon", "Other", "Tencent"])).toEqual(["Amazon", "Tencent", "unnamed models"]);
    expect(othersNames(["Amazon"])).toEqual(["Amazon"]);
    expect(othersNames([])).toEqual([]);
  });
  it("segments lay parts end to end, drop zeros and keep a sliver visible", () => {
    const parts = [{ key: "a", label: "A", count: 98 }, { key: "b", label: "B", count: 0 }, { key: "c", label: "C", count: 2 }];
    const g = segments(parts, 100, 2, 5);
    expect(g.map((x) => x.key)).toEqual(["a", "c"]);
    expect(g[1].w).toBe(5);
    expect(g[0].w + 2 + g[1].w).toBeCloseTo(100, 1);
    expect(g[1].x).toBeCloseTo(g[0].w + 2, 1);
    expect(segments([{ key: "a", label: "A", count: 0 }], 100)).toEqual([]);
  });
  it("linePath spans the box from the first point to the last", () => {
    const p = linePath([{ t: 0, n: 0 }, { t: 10, n: 5 }, { t: 20, n: 10 }], 100, 50, 10);
    expect(p.line).toBe("M0 50 L50 25 L100 0");
    expect(p.area).toBe("M0 50 L50 25 L100 0 L100 50 L0 50 Z");
    expect(linePath([], 100, 50, 10)).toEqual({ line: "", area: "" });
  });
  it("niceTicks steps cleanly past the maximum", () => {
    expect(niceTicks(123.2)).toEqual([0, 50, 100, 150]);
    expect(niceTicks(36512)).toEqual([0, 10000, 20000, 30000, 40000]);
    expect(niceTicks(0)).toEqual([0]);
  });
  it("dailyTotals keeps the last total of each UTC day", () => {
    const h = 3_600_000;
    const d0 = Date.UTC(2026, 11, 14);
    expect(dailyTotals([{ t: d0 + 20 * h, n: 5 }, { t: d0 + 24 * h, n: 9 }, { t: d0 + 26 * h, n: 12 }])).toEqual([
      { day: "2026-12-14", n: 9 },
      { day: "2026-12-15", n: 12 },
    ]);
    expect(dailyTotals([])).toEqual([]);
  });
});

// The e2e fixture has no re-check data, so the page's populated parts (funnel, rate chart, waiting rows) never render
// there. This reads their template text instead: no word from the brief's jargon list may appear as a word a reader
// sees. Code names (snapshotTime, /findings/liar/) are not words in that sense and do not match.
describe("the page's own words", () => {
  const JARGON = [
    "schnitzel", "graveyard", "null result", "null-result", "hall of shame", "liar", "stratum", "strata", "bedrock", "amnesty",
    "rescued", "buried", "overturned", "ledger", "snapshot", "promoted", "lease", "slot", "centipoints", "swarm", "open-weight",
    "in this build", "next build", "grv-\\d+", "mis-\\d+",
  ];
  const hits = (text: string) => JARGON.filter((w) => new RegExp(`(?<![\\w/.-])${w}(?![\\w/-])`).test(text.toLowerCase()));
  const template = (rel: string) => readFileSync(new URL(rel, import.meta.url), "utf8").split("---").slice(2).join("---");
  it("finds jargon when it is there", () => {
    expect(hits("<p>Schnitzel's graveyard run</p> <span>GRV-000123</span>")).toEqual(["schnitzel", "graveyard", "grv-\\d+"]);
    expect(hits("<a href={`/findings/liar/${c}/`}>{snapshotTime}</a> released")).toEqual([]);
  });
  it.each(["../src/pages/misalignment/index.astro", "../src/components/MisalignmentWaitRow.astro"])("%s has none", (rel) => {
    expect(hits(template(rel))).toEqual([]);
  });
});
