// Live client-side countdown, rolling Tuesday 9:00 AM ET timer, and 12s BTC/USD conversion updater.
// Strict CSP compliance: external script only, credentials: "omit", zero inline style attributes.
(() => {
  const root = document.querySelector("[data-prize-cycle]");
  const remEl = root && root.querySelector("[data-prize-remaining]");
  const barEl = root && root.querySelector("[data-prize-progress]");
  const stateEl = root && root.querySelector("[data-prize-cycle-label]");

  if (root && remEl) {
    const baseStart = Number(root.getAttribute("data-cycle-start"));
    const baseEnd = Number(root.getAttribute("data-cycle-end"));
    if (Number.isFinite(baseStart) && Number.isFinite(baseEnd) && baseEnd > baseStart) {
      const WEEK_MS = 7 * 24 * 3_600_000;

      const fmtDuration = (ms) => {
        const clamped = Math.max(0, ms);
        const totalMinutes = Math.floor(clamped / 60_000);
        const days = Math.floor(totalMinutes / (24 * 60));
        const hours = Math.floor((totalMinutes % (24 * 60)) / 60);
        const minutes = totalMinutes % 60;
        if (days > 0) return `${days}d ${hours}h`;
        if (hours > 0) return `${hours}h ${minutes}m`;
        return `${Math.max(1, minutes)}m`;
      };

      const tick = () => {
        const now = Date.now();
        if (now < baseStart) {
          remEl.textContent = `Starts in ${fmtDuration(baseStart - now)}`;
          if (barEl) barEl.setAttribute("width", "2");
          if (stateEl) stateEl.textContent = "Upcoming 7-day cycle:";
          return;
        }
        let start = baseStart;
        let end = baseEnd;
        if (now >= end) {
          const weeks = Math.floor((now - baseStart) / WEEK_MS);
          start = baseStart + weeks * WEEK_MS;
          end = start + WEEK_MS;
        }
        if (stateEl) stateEl.textContent = "Active 7-day cycle:";
        remEl.textContent = `${fmtDuration(end - now)} remaining`;
        if (barEl) {
          const pct = Math.max(0, Math.min(1, (now - start) / Math.max(1, end - start)));
          barEl.setAttribute("width", String(Math.max(2, Math.round(pct * 168))));
        }
      };

      tick();
      setInterval(tick, 30_000);
    }
  }

  const usdEls = Array.from(document.querySelectorAll("[data-prize-usd][data-sats]"));
  if (!usdEls.length) return;
  if (
    (window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost") &&
    !window.__SHRINCS_ENABLE_BTC_PRICE__
  ) {
    return;
  }

  const SATS_PER_BTC = 100_000_000;
  const PRICE_POLL_MS = 12_000;
  const CACHE_KEY = "shrincs-btc-usd-v1";
  const CACHE_MAX_AGE_MS = 5 * 60_000;
  const MAX_BTC_USD = 100_000_000;
  const USD_FMT = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });

  const SOURCES = [
    {
      url: "https://api.coinbase.com/v2/prices/BTC-USD/spot",
      parse: (body) => Number(body?.data?.amount),
    },
    {
      url: "https://mempool.space/api/v1/prices",
      parse: (body) => Number(body?.USD),
    },
  ];

  const isValidSpot = (usd) => Number.isFinite(usd) && usd > 0 && usd < MAX_BTC_USD;

  function applySpotPrice(btcUsd) {
    if (!isValidSpot(btcUsd)) return;
    const spotLabel = `Live BTC/USD spot: ${USD_FMT.format(btcUsd)}`;
    for (const el of usdEls) {
      const sats = Number(el.getAttribute("data-sats"));
      if (!Number.isFinite(sats) || sats < 0) continue;
      const nextText = ` · ${USD_FMT.format((sats / SATS_PER_BTC) * btcUsd)}`;
      if (el.textContent !== nextText) el.textContent = nextText;
      if (el.getAttribute("title") !== spotLabel) el.setAttribute("title", spotLabel);
      if (el.hidden) el.hidden = false;
    }
  }

  // Synchronous pre-paint cache hydration across reloads/navigations
  try {
    const raw = window.localStorage?.getItem(CACHE_KEY);
    if (raw) {
      const cached = JSON.parse(raw);
      if (
        cached &&
        isValidSpot(cached.usd) &&
        Number.isFinite(cached.savedAt) &&
        Date.now() - cached.savedAt < CACHE_MAX_AGE_MS
      ) {
        applySpotPrice(cached.usd);
      }
    }
  } catch {
    // Storage unavailable or disabled
  }

  async function fetchSpotUsd() {
    for (const src of SOURCES) {
      try {
        const res = await fetch(src.url, {
          credentials: "omit",
          cache: "no-store",
          signal: AbortSignal.timeout(5_000),
        });
        if (!res.ok) continue;
        const ctype = res.headers.get("content-type") || "";
        if (!ctype.includes("json")) continue;
        const body = await res.json();
        const usd = src.parse(body);
        if (isValidSpot(usd)) return usd;
      } catch {
        // Try fallback price source
      }
    }
    return null;
  }

  let inFlight = false;
  async function refreshPrice() {
    if (inFlight || document.hidden) return;
    inFlight = true;
    try {
      const usd = await fetchSpotUsd();
      if (usd !== null) {
        applySpotPrice(usd);
        try {
          window.localStorage?.setItem(CACHE_KEY, JSON.stringify({ usd, savedAt: Date.now() }));
        } catch {
          // Storage unavailable
        }
      }
    } finally {
      inFlight = false;
    }
  }

  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) refreshPrice();
  });
  setInterval(refreshPrice, PRICE_POLL_MS);
  refreshPrice();
})();
