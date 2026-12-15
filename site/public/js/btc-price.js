// Dedicated 12-second live BTC/USD prize conversion updater (/js/btc-price.js).
// Separate filename avoids stale browser disk caches of /js/prize-timer.js (max-age=300),
// and pure CORS simple-GET requests avoid Cache-Control/Pragma preflight rejections across all browsers.
(() => {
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
