// Weekly 0.10 BTC (10,000,000 sats) prize schedule and Tuesday 9:00 AM ET (America/New_York) cycle calculator.
// Pure functions with zero external timezone dependencies (uses standard Intl.DateTimeFormat across EST/EDT).

export const SATS_PER_BTC = 100_000_000;
export const WEEKLY_PRIZE_POOL_SATS = 10_000_000; // 0.10 BTC
export const LEADERBOARD_POOL_SATS = 5_000_000; // 0.05 BTC
export const TOP_FIVE_PRIZES_SATS = [2_500_000, 1_250_000, 750_000, 300_000, 200_000] as const;
export const PROPOSAL_POOL_SATS = 5_000_000; // 0.05 BTC
export const PRIZE_RESET_TIMEZONE = "America/New_York";
export const PRIZE_RESET_HOUR_ET = 9; // 9:00 AM ET (Tuesdays)

export interface PrizeCycle {
  upcoming: boolean;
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

/** Days elapsed since Tuesday in America/New_York. */
const DAYS_SINCE_TUE: Readonly<Record<string, number>> = {
  Tue: 0,
  Wed: 1,
  Thu: 2,
  Fri: 3,
  Sat: 4,
  Sun: 5,
  Mon: 6,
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
    weekday: map.weekday ?? "Tue",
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

/** Inaugural Bitcoin prize week opens Tuesday, December 15, 2026 at 9:00 AM ET (2026-12-15T14:00:00Z). */
export const INAUGURAL_CYCLE_START_MS = nyWallToUtcMs(2026, 12, 15, PRIZE_RESET_HOUR_ET, 0, 0);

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

export function formatDurationParts(durationMs: number, suffix: string): string {
  const clamped = Math.max(0, durationMs);
  const totalMinutes = Math.floor(clamped / 60_000);
  const days = Math.floor(totalMinutes / (24 * 60));
  const hours = Math.floor((totalMinutes % (24 * 60)) / 60);
  const minutes = totalMinutes % 60;
  if (days > 0) return `${days}d ${hours}h ${suffix}`;
  if (hours > 0) return `${hours}h ${minutes}m ${suffix}`;
  return `${Math.max(1, minutes)}m ${suffix}`;
}

export function formatRemainingDuration(remainingMs: number): string {
  return formatDurationParts(remainingMs, "remaining");
}

/**
 * Compute the weekly prize cycle [startMs, endMs) anchored to Tuesdays at 9:00 AM America/New_York.
 * Before the inaugural cycle opens on Tue, Dec 15, 2026 at 9:00 AM ET, returns the inaugural
 * [Tue Dec 15 9:00 AM ET, Tue Dec 22 9:00 AM ET) window with `upcoming: true` and `prev` set to
 * [Tue Dec 8 9:00 AM ET, Tue Dec 15 9:00 AM ET).
 */
export function prizeCycleFor(nowMs: number): PrizeCycle {
  if (nowMs < INAUGURAL_CYCLE_START_MS) {
    const startMs = INAUGURAL_CYCLE_START_MS;
    const endMs = nyWallToUtcMs(2026, 12, 22, PRIZE_RESET_HOUR_ET, 0, 0);
    const prevStartMs = nyWallToUtcMs(2026, 12, 8, PRIZE_RESET_HOUR_ET, 0, 0);
    const prevEndMs = startMs;
    const untilStartMs = Math.max(0, startMs - nowMs);
    return {
      upcoming: true,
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
      remainingMs: endMs - startMs,
      remainingLabel: `Starts in ${formatDurationParts(untilStartMs, "").trim()}`,
      elapsedPct: 0,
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

  const p = nyWallParts(nowMs);
  const daysSinceTue = DAYS_SINCE_TUE[p.weekday] ?? 0;
  const thisTue = addCalendarDays(p.year, p.month, p.day, -daysSinceTue);
  const candidateStartMs = nyWallToUtcMs(thisTue.year, thisTue.month, thisTue.day, PRIZE_RESET_HOUR_ET, 0, 0);

  const startTue = nowMs < candidateStartMs
    ? addCalendarDays(thisTue.year, thisTue.month, thisTue.day, -7)
    : thisTue;
  const endTue = addCalendarDays(startTue.year, startTue.month, startTue.day, 7);
  const prevTue = addCalendarDays(startTue.year, startTue.month, startTue.day, -7);

  const startMs = nyWallToUtcMs(startTue.year, startTue.month, startTue.day, PRIZE_RESET_HOUR_ET, 0, 0);
  const endMs = nyWallToUtcMs(endTue.year, endTue.month, endTue.day, PRIZE_RESET_HOUR_ET, 0, 0);
  const prevStartMs = nyWallToUtcMs(prevTue.year, prevTue.month, prevTue.day, PRIZE_RESET_HOUR_ET, 0, 0);
  const prevEndMs = startMs;

  const remainingMs = Math.max(0, endMs - nowMs);
  const spanMs = Math.max(1, endMs - startMs);
  const elapsedPct = Math.max(0, Math.min(100, Math.round(((nowMs - startMs) / spanMs) * 100)));

  return {
    upcoming: false,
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

/** Format satoshis concisely: `2_500_000` -> `"2.5M sats"`, `750_000` -> `"750k sats"`, `500` -> `"500 sats"`. */
export function formatSats(sats: number): string {
  const whole = Math.round(sats);
  const abs = Math.abs(whole);
  const sign = whole < 0 ? "-" : "";
  if (abs >= 1_000_000) {
    const m = abs / 1_000_000;
    const str = Number.isInteger(m) ? String(m) : m.toFixed(2).replace(/0+$/, "").replace(/\.$/, "");
    return `${sign}${str}M sats`;
  }
  if (abs >= 1_000) {
    const k = abs / 1_000;
    const str = Number.isInteger(k) ? String(k) : k.toFixed(1).replace(/\.0$/, "");
    return `${sign}${str}k sats`;
  }
  return `${sign}${abs.toLocaleString("en-US")} sats`;
}

/** Format satoshis as BTC with at least 2 decimal places and no trailing zeros beyond hundredths (`5_000_000` -> `"0.05 BTC"`, `1_250_000` -> `"0.0125 BTC"`). */
export function formatBtc(sats: number): string {
  const btc = sats / SATS_PER_BTC;
  const fixed8 = btc.toFixed(8);
  const trimmed = fixed8.replace(/(\.\d{2,}?)0+$/, "$1");
  return `${trimmed} BTC`;
}

export const BTC_PRICE_POLL_MS = 12_000;

const USD_CENTS_FMT = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

/** Format a satoshi amount in USD at `btcUsd` per 1 BTC (`10_000_000` sats at `95_432.10` -> `"$9,543.21"`), or `null` for invalid inputs. */
export function formatUsdFromSats(sats: number, btcUsd: number): string | null {
  if (!Number.isFinite(sats) || !Number.isFinite(btcUsd) || sats < 0 || btcUsd <= 0 || btcUsd >= 100_000_000) {
    return null;
  }
  return USD_CENTS_FMT.format((sats / SATS_PER_BTC) * btcUsd);
}

const BUILD_SPOT_SOURCES: ReadonlyArray<{ url: string; parse: (body: unknown) => number }> = [
  {
    url: "https://api.coinbase.com/v2/prices/BTC-USD/spot",
    parse: (body) => Number((body as { data?: { amount?: unknown } } | null)?.data?.amount),
  },
  {
    url: "https://mempool.space/api/v1/prices",
    parse: (body) => Number((body as { USD?: unknown } | null)?.USD),
  },
];

/**
 * Fetch live BTC/USD spot at Astro build time so the homepage renders an immediate USD value
 * on first byte (even before client JS executes or when browser privacy shields block cross-origin fetches).
 * Skipped during deterministic fixture E2E builds (`SITE_OUT_DIR=dist-e2e`).
 */
export async function fetchBuildTimeBtcUsd(): Promise<number | null> {
  if (process.env.SITE_OUT_DIR === "dist-e2e" || (process.env.CONTENT_ROOT ?? "").includes("tests/fixtures")) {
    return null;
  }
  for (const src of BUILD_SPOT_SOURCES) {
    try {
      const res = await fetch(src.url, { signal: AbortSignal.timeout(4_000) });
      if (!res.ok) continue;
      const usd = src.parse(await res.json());
      if (Number.isFinite(usd) && usd > 0 && usd < 100_000_000) return usd;
    } catch {
      // Try fallback build-time spot source
    }
  }
  return null;
}

/**
 * Compute the next cycle's discretionary proposal pool in satoshis when `awardedSats` (0..availablePoolSats)
 * are awarded in the current cycle and any remaining satoshis roll over to the following week.
 */
export function rolloverProposalPool(awardedSats: number, carriedInSats = 0): {
  availablePoolSats: number;
  awardedSats: number;
  carriedOutSats: number;
  nextWeekPoolSats: number;
} {
  const safeCarryIn = Math.max(0, Math.floor(carriedInSats));
  const availablePoolSats = PROPOSAL_POOL_SATS + safeCarryIn;
  const clampedAwarded = Math.max(0, Math.min(availablePoolSats, Math.floor(awardedSats)));
  const carriedOutSats = availablePoolSats - clampedAwarded;
  const nextWeekPoolSats = PROPOSAL_POOL_SATS + carriedOutSats;
  return {
    availablePoolSats,
    awardedSats: clampedAwarded,
    carriedOutSats,
    nextWeekPoolSats,
  };
}
