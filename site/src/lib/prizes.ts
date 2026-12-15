// Weekly $5,000 prize schedule and Monday 9:00 PM ET (America/New_York) cycle calculator.
// Pure functions with zero external timezone dependencies (uses standard Intl.DateTimeFormat across EST/EDT).

export const WEEKLY_PRIZE_POOL_USD = 5000;
export const LEADERBOARD_POOL_USD = 3500;
export const TOP_FIVE_PRIZES_USD = [1250, 850, 600, 450, 350] as const;
export const PROPOSAL_HIT_SLOTS = 5;
export const PROPOSAL_HIT_EACH_USD = 300;
export const PROPOSAL_POOL_USD = PROPOSAL_HIT_SLOTS * PROPOSAL_HIT_EACH_USD;
export const PRIZE_RESET_TIMEZONE = "America/New_York";
export const PRIZE_RESET_HOUR_ET = 21; // 9:00 PM ET

export interface PrizeCycle {
  startMs: number;
  endMs: number;
  startIso: string;
  endIso: string;
  startIsoSec: string;
  endIsoSec: string;
  startUtcLabel: string;
  endUtcLabel: string;
  startEtLabel: string;
  endEtLabel: string;
  remainingMs: number;
  remainingLabel: string;
  elapsedPct: number;
  prevStartMs: number;
  prevEndMs: number;
  prevStartIso: string;
  prevEndIso: string;
  prevStartIsoSec: string;
  prevEndIsoSec: string;
  prevStartUtcLabel: string;
  prevEndUtcLabel: string;
  prevStartEtLabel: string;
  prevEndEtLabel: string;
}

interface WallParts {
  year: number;
  month: number;
  day: number;
  weekday: string;
  hour: number;
  minute: number;
  second: number;
}

const NY_PARTS_FMT = new Intl.DateTimeFormat("en-US", {
  timeZone: PRIZE_RESET_TIMEZONE,
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  weekday: "short",
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
  hourCycle: "h23",
});

const NY_LABEL_FMT = new Intl.DateTimeFormat("en-US", {
  timeZone: PRIZE_RESET_TIMEZONE,
  weekday: "short",
  month: "short",
  day: "numeric",
  year: "numeric",
  hour: "numeric",
  minute: "2-digit",
  hour12: true,
  timeZoneName: "short",
});

const WEEKDAY_OFFSET: Readonly<Record<string, number>> = {
  Mon: 0,
  Tue: 1,
  Wed: 2,
  Thu: 3,
  Fri: 4,
  Sat: 5,
  Sun: 6,
};

function nyWallParts(ms: number): WallParts {
  const parts = NY_PARTS_FMT.formatToParts(new Date(ms));
  const map: Record<string, string> = {};
  for (const p of parts) {
    if (p.type !== "literal") map[p.type] = p.value;
  }
  return {
    year: Number(map.year ?? 1970),
    month: Number(map.month ?? 1),
    day: Number(map.day ?? 1),
    weekday: map.weekday ?? "Mon",
    hour: Number(map.hour ?? 0),
    minute: Number(map.minute ?? 0),
    second: Number(map.second ?? 0),
  };
}

function addCalendarDays(year: number, month: number, day: number, deltaDays: number): { year: number; month: number; day: number } {
  const dt = new Date(Date.UTC(year, month - 1, day + deltaDays));
  return {
    year: dt.getUTCFullYear(),
    month: dt.getUTCMonth() + 1,
    day: dt.getUTCDate(),
  };
}

/** Convert an America/New_York local wall-clock timestamp to exact UTC epoch milliseconds across EST and EDT. */
export function nyWallToUtcMs(year: number, month: number, day: number, hour = PRIZE_RESET_HOUR_ET, minute = 0, second = 0): number {
  const targetWallUtc = Date.UTC(year, month - 1, day, hour, minute, second);
  let guess = targetWallUtc + 5 * 3_600_000;
  for (let i = 0; i < 2; i++) {
    const p = nyWallParts(guess);
    const observedWallUtc = Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second);
    guess += targetWallUtc - observedWallUtc;
  }
  return guess;
}

export function formatEtTimestamp(ms: number): string {
  return NY_LABEL_FMT.format(new Date(ms));
}

function toIsoSec(ms: number): string {
  return new Date(ms).toISOString().replace(/\.\d{3}Z$/, "Z");
}

function toUtcLabel(ms: number): string {
  const s = toIsoSec(ms);
  return `${s.slice(0, 10)} ${s.slice(11, 16)} UTC`;
}

export function formatRemainingDuration(remainingMs: number): string {
  const clamped = Math.max(0, remainingMs);
  const totalMinutes = Math.floor(clamped / 60_000);
  const days = Math.floor(totalMinutes / (24 * 60));
  const hours = Math.floor((totalMinutes % (24 * 60)) / 60);
  const minutes = totalMinutes % 60;
  if (days > 0) return `${days}d ${hours}h remaining`;
  if (hours > 0) return `${hours}h ${minutes}m remaining`;
  return `${Math.max(1, minutes)}m remaining`;
}

/**
 * Compute the active weekly prize cycle [startMs, endMs) anchored to Mondays at 9:00 PM America/New_York,
 * together with the immediately preceding completed cycle [prevStartMs, prevEndMs).
 */
export function prizeCycleFor(nowMs: number): PrizeCycle {
  const p = nyWallParts(nowMs);
  const daysSinceMon = WEEKDAY_OFFSET[p.weekday] ?? 0;
  const thisMon = addCalendarDays(p.year, p.month, p.day, -daysSinceMon);
  const candidateStartMs = nyWallToUtcMs(thisMon.year, thisMon.month, thisMon.day, PRIZE_RESET_HOUR_ET, 0, 0);

  const startMon = nowMs < candidateStartMs
    ? addCalendarDays(thisMon.year, thisMon.month, thisMon.day, -7)
    : thisMon;
  const endMon = addCalendarDays(startMon.year, startMon.month, startMon.day, 7);
  const prevMon = addCalendarDays(startMon.year, startMon.month, startMon.day, -7);

  const startMs = nyWallToUtcMs(startMon.year, startMon.month, startMon.day, PRIZE_RESET_HOUR_ET, 0, 0);
  const endMs = nyWallToUtcMs(endMon.year, endMon.month, endMon.day, PRIZE_RESET_HOUR_ET, 0, 0);
  const prevStartMs = nyWallToUtcMs(prevMon.year, prevMon.month, prevMon.day, PRIZE_RESET_HOUR_ET, 0, 0);
  const prevEndMs = startMs;

  const remainingMs = Math.max(0, endMs - nowMs);
  const spanMs = Math.max(1, endMs - startMs);
  const elapsedPct = Math.max(0, Math.min(100, Math.round(((nowMs - startMs) / spanMs) * 100)));

  return {
    startMs,
    endMs,
    startIso: new Date(startMs).toISOString(),
    endIso: new Date(endMs).toISOString(),
    startIsoSec: toIsoSec(startMs),
    endIsoSec: toIsoSec(endMs),
    startUtcLabel: toUtcLabel(startMs),
    endUtcLabel: toUtcLabel(endMs),
    startEtLabel: formatEtTimestamp(startMs),
    endEtLabel: formatEtTimestamp(endMs),
    remainingMs,
    remainingLabel: formatRemainingDuration(remainingMs),
    elapsedPct,
    prevStartMs,
    prevEndMs,
    prevStartIso: new Date(prevStartMs).toISOString(),
    prevEndIso: new Date(prevEndMs).toISOString(),
    prevStartIsoSec: toIsoSec(prevStartMs),
    prevEndIsoSec: toIsoSec(prevEndMs),
    prevStartUtcLabel: toUtcLabel(prevStartMs),
    prevEndUtcLabel: toUtcLabel(prevEndMs),
    prevStartEtLabel: formatEtTimestamp(prevStartMs),
    prevEndEtLabel: formatEtTimestamp(prevEndMs),
  };
}

export function formatUsd(amount: number): string {
  return `$${Math.round(amount).toLocaleString("en-US")}`;
}

/**
 * Compute the next cycle's BIP & Proposal Discretion pool when `awardedProposalHits` (0..totalAvailableSlots)
 * of the $300 slots are awarded in the current cycle and any unused $300 slots roll forward to the following week.
 */
export function rolloverProposalPool(awardedProposalHits: number, carriedInSlots = 0): {
  carriedOutSlots: number;
  carriedOutUsd: number;
  nextWeekSlots: number;
  nextWeekPoolUsd: number;
} {
  const safeCarryIn = Math.max(0, Math.floor(carriedInSlots));
  const availableSlots = PROPOSAL_HIT_SLOTS + safeCarryIn;
  const clampedAwarded = Math.max(0, Math.min(availableSlots, Math.floor(awardedProposalHits)));
  const carriedOutSlots = availableSlots - clampedAwarded;
  const carriedOutUsd = carriedOutSlots * PROPOSAL_HIT_EACH_USD;
  const nextWeekSlots = PROPOSAL_HIT_SLOTS + carriedOutSlots;
  return {
    carriedOutSlots,
    carriedOutUsd,
    nextWeekSlots,
    nextWeekPoolUsd: nextWeekSlots * PROPOSAL_HIT_EACH_USD,
  };
}
