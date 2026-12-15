import { describe, expect, it } from "vitest";
import {
  BTC_PRICE_POLL_MS,
  INAUGURAL_CYCLE_START_MS,
  LEADERBOARD_POOL_SATS,
  PROPOSAL_POOL_SATS,
  SATS_PER_BTC,
  TOP_FIVE_PRIZES_SATS,
  WEEKLY_PRIZE_POOL_SATS,
  fetchBuildTimeBtcUsd,
  formatBtc,
  formatSats,
  formatUsdFromSats,
  prizeCycleFor,
  rolloverProposalPool,
} from "../src/lib/prizes.ts";

describe("weekly 0.10 BTC (10M sats) prize schedule & rolling Tuesday 9:00 AM ET reset", () => {
  it("sums the fixed Top 5 (5M sats / 0.05 BTC) and 5M sats (0.05 BTC) proposal pool to 10M sats (0.10 BTC), rolling unused sats to next week", () => {
    expect(TOP_FIVE_PRIZES_SATS).toEqual([2_500_000, 1_250_000, 750_000, 300_000, 200_000]);
    expect(TOP_FIVE_PRIZES_SATS.reduce((s, v) => s + v, 0)).toBe(LEADERBOARD_POOL_SATS);
    expect(LEADERBOARD_POOL_SATS).toBe(5_000_000);
    expect(PROPOSAL_POOL_SATS).toBe(5_000_000);
    expect(LEADERBOARD_POOL_SATS + PROPOSAL_POOL_SATS).toBe(WEEKLY_PRIZE_POOL_SATS);
    expect(WEEKLY_PRIZE_POOL_SATS / SATS_PER_BTC).toBe(0.1);

    expect(TOP_FIVE_PRIZES_SATS.map(formatSats)).toEqual(["2.5M sats", "1.25M sats", "750k sats", "300k sats", "200k sats"]);
    expect(formatBtc(WEEKLY_PRIZE_POOL_SATS)).toBe("0.10 BTC");
    expect(formatBtc(LEADERBOARD_POOL_SATS)).toBe("0.05 BTC");
    expect(formatBtc(2_500_000)).toBe("0.025 BTC");
    expect(formatBtc(1_250_000)).toBe("0.0125 BTC");

    // Full 5M sats discretionary proposal pool awarded -> 0 carried over, next week resets to 5M sats
    expect(rolloverProposalPool(5_000_000)).toEqual({
      availablePoolSats: 5_000_000,
      awardedSats: 5_000_000,
      carriedOutSats: 0,
      nextWeekPoolSats: 5_000_000,
    });

    // 1.8M sats awarded -> 3.2M sats carries forward so next week has 8.2M sats (0.082 BTC)
    expect(rolloverProposalPool(1_800_000)).toEqual({
      availablePoolSats: 5_000_000,
      awardedSats: 1_800_000,
      carriedOutSats: 3_200_000,
      nextWeekPoolSats: 8_200_000,
    });

    // Multi-week accumulation: 3.2M carried in (8.2M available), 4.2M awarded -> 4M carried out -> next week has 9M sats
    expect(rolloverProposalPool(4_200_000, 3_200_000)).toEqual({
      availablePoolSats: 8_200_000,
      awardedSats: 4_200_000,
      carriedOutSats: 4_000_000,
      nextWeekPoolSats: 9_000_000,
    });
  });

  it("opens Week 1 on Tue Dec 15, 2026 at 9:00 AM ET -> Tue Dec 22, 2026 at 9:00 AM ET and rolls every Tuesday at 9:00 AM ET across EST and EDT", () => {
    expect(new Date(INAUGURAL_CYCLE_START_MS).toISOString()).toBe("2026-12-15T14:00:00.000Z");

    // Before Tue Dec 15, 2026 9:00 AM EST (e.g. Mon Dec 14, 2026 10:00 PM EST = 2026-12-15T03:00:00Z): upcoming Week 1
    const preLaunch = prizeCycleFor(Date.parse("2026-12-15T03:00:00.000Z"));
    expect(preLaunch.upcoming).toBe(true);
    expect(preLaunch.startIso).toBe("2026-12-15T14:00:00.000Z");
    expect(preLaunch.endIso).toBe("2026-12-22T14:00:00.000Z");
    expect(preLaunch.remainingLabel).toBe("Starts in 11h 0m");

    // Exact Tue Dec 15, 2026 9:00 AM EST (2026-12-15T14:00:00Z): Week 1 is live for 7 days until Tue Dec 22 9:00 AM EST
    const week1Start = prizeCycleFor(Date.parse("2026-12-15T14:00:00.000Z"));
    expect(week1Start.upcoming).toBe(false);
    expect(week1Start.startIso).toBe("2026-12-15T14:00:00.000Z");
    expect(week1Start.endIso).toBe("2026-12-22T14:00:00.000Z");
    expect(week1Start.remainingLabel).toBe("7d 0h remaining");

    // 1 minute before Tue Dec 22, 2026 9:00 AM EST (2026-12-22T13:59:00Z)
    const beforeWeek2 = prizeCycleFor(Date.parse("2026-12-22T13:59:00.000Z"));
    expect(beforeWeek2.startIso).toBe("2026-12-15T14:00:00.000Z");
    expect(beforeWeek2.endIso).toBe("2026-12-22T14:00:00.000Z");
    expect(beforeWeek2.remainingLabel).toBe("1m remaining");

    // Exact Tue Dec 22, 2026 9:00 AM EST (2026-12-22T14:00:00Z): rolls cleanly to Dec 22 -> Dec 29
    const week2Start = prizeCycleFor(Date.parse("2026-12-22T14:00:00.000Z"));
    expect(week2Start.startIso).toBe("2026-12-22T14:00:00.000Z");
    expect(week2Start.endIso).toBe("2026-12-29T14:00:00.000Z");
    expect(week2Start.prevStartIso).toBe("2026-12-15T14:00:00.000Z");
    expect(week2Start.prevEndIso).toBe("2026-12-22T14:00:00.000Z");

    // Summer EDT (UTC-4): Tuesday Jul 13, 2027 9:00 AM EDT = 2027-07-13T13:00:00Z
    const summerBefore = prizeCycleFor(Date.parse("2027-07-13T12:45:00.000Z"));
    expect(summerBefore.startIso).toBe("2027-07-06T13:00:00.000Z");
    expect(summerBefore.endIso).toBe("2027-07-13T13:00:00.000Z");

    const summerAfter = prizeCycleFor(Date.parse("2027-07-13T13:00:00.000Z"));
    expect(summerAfter.startIso).toBe("2027-07-13T13:00:00.000Z");
    expect(summerAfter.endIso).toBe("2027-07-20T13:00:00.000Z");
  });

  it("formats live BTC/USD prize conversions accurately and rejects invalid spot quotes", () => {
    expect(BTC_PRICE_POLL_MS).toBeGreaterThanOrEqual(10_000);
    expect(BTC_PRICE_POLL_MS).toBeLessThanOrEqual(15_000);

    expect(formatUsdFromSats(WEEKLY_PRIZE_POOL_SATS, 95_432.1)).toBe("$9,543.21");
    expect(formatUsdFromSats(WEEKLY_PRIZE_POOL_SATS, 45_435.87)).toBe("$4,543.59");
    expect(formatUsdFromSats(LEADERBOARD_POOL_SATS, 100_000)).toBe("$5,000.00");
    expect(formatUsdFromSats(0, 100_000)).toBe("$0.00");

    expect(formatUsdFromSats(WEEKLY_PRIZE_POOL_SATS, 0)).toBeNull();
    expect(formatUsdFromSats(WEEKLY_PRIZE_POOL_SATS, -50_000)).toBeNull();
    expect(formatUsdFromSats(WEEKLY_PRIZE_POOL_SATS, Number.NaN)).toBeNull();
    expect(formatUsdFromSats(WEEKLY_PRIZE_POOL_SATS, Number.POSITIVE_INFINITY)).toBeNull();
    expect(formatUsdFromSats(-1, 50_000)).toBeNull();
  });

  it("skips external spot fetches during deterministic fixture E2E builds", async () => {
    const prev = process.env.SITE_OUT_DIR;
    process.env.SITE_OUT_DIR = "dist-e2e";
    try {
      expect(await fetchBuildTimeBtcUsd()).toBeNull();
    } finally {
      if (prev === undefined) delete process.env.SITE_OUT_DIR;
      else process.env.SITE_OUT_DIR = prev;
    }
  });
});
