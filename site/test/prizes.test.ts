import { describe, expect, it } from "vitest";
import {
  LEADERBOARD_POOL_USD,
  PROPOSAL_HIT_EACH_USD,
  PROPOSAL_HIT_SLOTS,
  PROPOSAL_POOL_USD,
  TOP_FIVE_PRIZES_USD,
  WEEKLY_PRIZE_POOL_USD,
  formatUsd,
  prizeCycleFor,
  rolloverProposalPool,
} from "../src/lib/prizes.ts";

describe("weekly $5,000 prize schedule & Monday 9:00 PM ET reset", () => {
  it("sums the fixed Top 5 ($3,500) and 5 x $300 BIP proposal picks ($1,500) to $5,000, rolling unused $300 picks to next week", () => {
    expect(TOP_FIVE_PRIZES_USD.reduce((s, v) => s + v, 0)).toBe(LEADERBOARD_POOL_USD);
    expect(PROPOSAL_HIT_SLOTS * PROPOSAL_HIT_EACH_USD).toBe(PROPOSAL_POOL_USD);
    expect(LEADERBOARD_POOL_USD + PROPOSAL_POOL_USD).toBe(WEEKLY_PRIZE_POOL_USD);

    // All 5 BIP picks awarded -> 0 carried over, next week resets to 5 x $300 = $1,500
    expect(rolloverProposalPool(5)).toEqual({
      carriedOutSlots: 0,
      carriedOutUsd: 0,
      nextWeekSlots: 5,
      nextWeekPoolUsd: 1500,
    });

    // Only 2 BIP picks awarded -> 3 x $300 ($900) carries forward so next week has 8 x $300 ($2,400)
    expect(rolloverProposalPool(2)).toEqual({
      carriedOutSlots: 3,
      carriedOutUsd: 900,
      nextWeekSlots: 8,
      nextWeekPoolUsd: 2400,
    });

    // Multi-week accumulation: 3 carried in (8 available), 4 awarded -> 4 carried out -> next week has 9 x $300 ($2,700)
    expect(rolloverProposalPool(4, 3)).toEqual({
      carriedOutSlots: 4,
      carriedOutUsd: 1200,
      nextWeekSlots: 9,
      nextWeekPoolUsd: 2700,
    });

    expect(formatUsd(1250)).toBe("$1,250");
  });

  it("anchors weekly cycles to Monday 9:00 PM America/New_York across EST (UTC-5) and EDT (UTC-4)", () => {
    // 1 minute before Monday Dec 14, 2026 9:00 PM EST (2026-12-15T01:59:00Z): still in Dec 7 9PM -> Dec 14 9PM cycle
    const beforeReset = prizeCycleFor(Date.parse("2026-12-15T01:59:00.000Z"));
    expect(beforeReset.startIso).toBe("2026-12-08T02:00:00.000Z");
    expect(beforeReset.endIso).toBe("2026-12-15T02:00:00.000Z");
    expect(beforeReset.remainingLabel).toBe("1m remaining");

    // Exact Monday Dec 14, 2026 9:00 PM EST (2026-12-15T02:00:00Z): rolls over to Dec 14 9PM -> Dec 21 9PM cycle
    const atReset = prizeCycleFor(Date.parse("2026-12-15T02:00:00.000Z"));
    expect(atReset.startIso).toBe("2026-12-15T02:00:00.000Z");
    expect(atReset.endIso).toBe("2026-12-22T02:00:00.000Z");
    expect(atReset.prevStartIso).toBe("2026-12-08T02:00:00.000Z");
    expect(atReset.prevEndIso).toBe("2026-12-15T02:00:00.000Z");

    // Summer EDT (UTC-4): Monday Jul 13, 2026 9:00 PM EDT = 2026-07-14T01:00:00Z
    const summerBefore = prizeCycleFor(Date.parse("2026-07-14T00:45:00.000Z"));
    expect(summerBefore.startIso).toBe("2026-07-07T01:00:00.000Z");
    expect(summerBefore.endIso).toBe("2026-07-14T01:00:00.000Z");

    const summerAfter = prizeCycleFor(Date.parse("2026-07-14T01:00:00.000Z"));
    expect(summerAfter.startIso).toBe("2026-07-14T01:00:00.000Z");
    expect(summerAfter.endIso).toBe("2026-07-21T01:00:00.000Z");
  });
});
