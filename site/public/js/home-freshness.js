// Live freshness updater for the homepage Situation report and Work done counters.
// Applies any newer cached sitrep synchronously during DOMInteractive before first paint on reloads/navigations,
// diffs DOM updates in-place so unchanged counters/bars never thrash or shift layout, and polls every 30s.
// Strict CSP compliance: external script only, credentials: "omit", zero inline style attributes.
(() => {
  if (
    (window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost") &&
    !window.__SHRINCS_ENABLE_HOME_LIVE__
  ) {
    return;
  }
  const snapWrap = document.querySelector("section[aria-labelledby='counters'] [data-snapshot-time]");
  if (!snapWrap) return;

  const LIVE_URL = "/api/v1/status/live";
  const CACHE_KEY = "shrincs-home-sitrep-v2";
  const CACHE_MAX_AGE_MS = 15 * 60_000;
  const POLL_MS = 30_000;
  let inFlight = false;
  const buildSnapshotAt = Date.parse(snapWrap.getAttribute("data-snapshot-time") || "") || 0;
  let lastGeneratedAt = buildSnapshotAt;

  const fmt = (n) => Number(n).toLocaleString("en-US");
  const noun = (n, one, many) => (n === 1 ? one : many || `${one}s`);

  function setTextIfChanged(el, next) {
    if (el && el.textContent !== next) el.textContent = next;
  }

  function setCounter(attrName, value, one, many) {
    const cell = document.querySelector(`[data-counter-cell="${attrName}"], [data-done-cell="${attrName}"]`);
    if (!cell || !Number.isSafeInteger(value) || value < 0) return;
    setTextIfChanged(cell.querySelector(".sitrep-n"), fmt(value));
    setTextIfChanged(cell.querySelector(".sitrep-l"), noun(value, one, many));
  }

  function shareText(n, total) {
    if (total <= 0) return "0%";
    const share = n / total;
    return n > 0 && share < 0.01 ? "under 1%" : `${Math.round(share * 100)}%`;
  }

  function layoutBar(parts, width = 1000, gap = 2, min = 4) {
    if (!parts.length) return [];
    const room = width - gap * (parts.length - 1);
    const total = parts.reduce((s, p) => s + p.n, 0) || 1;
    let w = parts.map((p) => Math.max(min, (p.n / total) * room));
    const over = w.reduce((s, v) => s + v, 0) - room;
    if (over > 0) {
      const spare = w.reduce((s, v) => s + Math.max(0, v - min), 0) || 1;
      w = w.map((v) => v - (Math.max(0, v - min) / spare) * over);
    }
    let x = 0;
    return w.map((v) => {
      const seg = { x: Math.round(x * 10) / 10, w: Math.round(v * 10) / 10 };
      x += v + gap;
      return seg;
    });
  }

  function updateFunnelRow(rowKey, total, totalLabel, parts) {
    const row = document.querySelector(`[data-funnel-row="${rowKey}"]`);
    if (!row || total <= 0) return;

    const sig = `${total}|${totalLabel}|${parts.map((p) => `${p.key}:${p.n}:${p.text}:${p.tone}`).join(",")}`;
    if (row.getAttribute("data-sitrep-sig") === sig) return;
    row.setAttribute("data-sitrep-sig", sig);

    const head = row.querySelector(".funnel-head");
    if (head) {
      const strong = head.querySelector("strong");
      const nextHeadText = `${fmt(total)} ${totalLabel}`;
      if (head.textContent?.trim() !== nextHeadText) {
        if (strong && head.childNodes.length === 2 && head.childNodes[1].nodeType === Node.TEXT_NODE) {
          setTextIfChanged(strong, fmt(total));
          head.childNodes[1].nodeValue = ` ${totalLabel}`;
        } else {
          const st = document.createElement("strong");
          st.textContent = fmt(total);
          head.replaceChildren(st, ` ${totalLabel}`);
        }
      }
    }

    const keyList = row.querySelector(".work-key");
    if (keyList) {
      const existingItems = [...keyList.querySelectorAll(":scope > li[data-funnel-part]")];
      const sameKeys =
        existingItems.length === parts.length &&
        existingItems.every((li, idx) => li.getAttribute("data-funnel-part") === parts[idx].key);

      if (sameKeys) {
        for (let i = 0; i < parts.length; i++) {
          const p = parts[i];
          const li = existingItems[i];
          const share = shareText(p.n, total);
          const wantText = `${fmt(p.n)} ${p.text} ${share}`;
          if (li.textContent?.trim() !== wantText) {
            const sw = document.createElement("span");
            sw.className = `work-swatch work-seg--${p.tone}`;
            sw.setAttribute("aria-hidden", "true");
            const st = document.createElement("strong");
            st.textContent = fmt(p.n);
            const sh = document.createElement("span");
            sh.className = "work-share";
            sh.textContent = share;
            li.replaceChildren(sw, st, ` ${p.text} `, sh);
          }
        }
      } else {
        keyList.replaceChildren();
        for (const p of parts) {
          const share = shareText(p.n, total);
          const li = document.createElement("li");
          li.setAttribute("data-funnel-part", p.key);
          const sw = document.createElement("span");
          sw.className = `work-swatch work-seg--${p.tone}`;
          sw.setAttribute("aria-hidden", "true");
          const st = document.createElement("strong");
          st.textContent = fmt(p.n);
          const sh = document.createElement("span");
          sh.className = "work-share";
          sh.textContent = share;
          li.append(sw, st, ` ${p.text} `, sh);
          keyList.append(li);
        }
      }
    }

    const svg = row.querySelector("svg.work-bar");
    if (svg) {
      const drawn = parts.filter((p) => p.n > 0);
      const segs = layoutBar(drawn);
      const nextAria = `${fmt(total)} ${totalLabel}: ${parts.map((p) => `${fmt(p.n)} ${p.text}`).join("; ")}`;
      if (svg.getAttribute("aria-label") !== nextAria) svg.setAttribute("aria-label", nextAria);
      const rects = [...svg.querySelectorAll(":scope > rect")];
      if (rects.length === drawn.length) {
        for (let i = 0; i < drawn.length; i++) {
          const p = drawn[i];
          const seg = segs[i];
          const rect = rects[i];
          const cls = `work-seg work-seg--${p.tone}`;
          if (rect.getAttribute("class") !== cls) rect.setAttribute("class", cls);
          if (rect.getAttribute("x") !== String(seg.x)) rect.setAttribute("x", String(seg.x));
          if (rect.getAttribute("width") !== String(seg.w)) rect.setAttribute("width", String(seg.w));
          const title = rect.querySelector("title");
          setTextIfChanged(title, `${fmt(p.n)} ${p.text} (${shareText(p.n, total)})`);
        }
      } else {
        svg.replaceChildren();
        const NS = "http://www.w3.org/2000/svg";
        for (let i = 0; i < drawn.length; i++) {
          const p = drawn[i];
          const seg = segs[i];
          const rect = document.createElementNS(NS, "rect");
          rect.setAttribute("class", `work-seg work-seg--${p.tone}`);
          rect.setAttribute("x", String(seg.x));
          rect.setAttribute("y", "0");
          rect.setAttribute("width", String(seg.w));
          rect.setAttribute("height", "10");
          const title = document.createElementNS(NS, "title");
          title.textContent = `${fmt(p.n)} ${p.text} (${shareText(p.n, total)})`;
          rect.append(title);
          svg.append(rect);
        }
      }
    }
  }

  function applySitrep(generatedAt, s, queues) {
    setCounter("accepted findings", s.accepted_findings, "Accepted finding");
    setCounter("findings under review", s.findings_under_review, "Finding under review", "Findings under review");
    setCounter("free task slots", s.free_task_slots, "Free task slot");
    setCounter("active leases", s.active_leases, "Active lease");
    setCounter("contributors", s.contributors, "Contributor");

    if (Number.isSafeInteger(s.agent_tasks) && s.agent_tasks >= 0) {
      setCounter("agent tasks", s.agent_tasks, "Agent task", "Agent tasks");
    } else {
      const agCell = document.querySelector('[data-done-cell="agent tasks"]');
      const baseTot = agCell ? Number(agCell.getAttribute("data-base-total")) : NaN;
      const baseDyn = agCell ? Number(agCell.getAttribute("data-base-dynamic")) : NaN;
      if (Number.isFinite(baseTot) && Number.isFinite(baseDyn)) {
        const intakeQ = queues?.intake;
        const intakeTot = intakeQ
          ? (intakeQ.pending || 0) + (intakeQ.rejected || 0) + (intakeQ.withdrawn || 0)
          : 0;
        const autoDone = queues?.auto_review?.done || 0;
        const liveDyn =
          (s.active_leases || 0) +
          (s.findings_filed || 0) +
          (s.nothing_found || 0) +
          (s.reviews_written || 0) +
          (intakeQ ? intakeTot : 0) +
          (queues?.auto_review ? autoDone : 0);
        const est = queues ? Math.max(baseTot, Math.round(baseTot + (liveDyn - baseDyn))) : baseTot;
        setCounter("agent tasks", est, "Agent task", "Agent tasks");
      }
    }

    setCounter("questions asked", s.questions_asked, "Question asked", "Questions asked");
    setCounter("questions answered", s.questions_answered, "Question answered", "Questions answered");
    setCounter("findings filed", s.findings_filed, "Finding filed", "Findings filed");
    setCounter("nothing-found results", s.nothing_found, "Nothing-found result");
    setCounter("reviews written", s.reviews_written, "Review written", "Reviews written");

    const qParts = [
      { key: "answered", n: s.questions_answered, text: "answered", tone: "carry" },
      { key: "awaiting", n: s.questions_awaiting, text: "answered, waiting for the outcome", tone: "mid" },
      { key: "open", n: s.questions_open, text: "not answered yet", tone: "low" },
      { key: "set-aside", n: s.questions_set_aside, text: "set aside", tone: "hollow" },
    ].filter((p) => p.n > 0);
    updateFunnelRow("questions", s.questions_asked, noun(s.questions_asked, "question asked", "questions asked"), qParts);

    const recTotal = s.findings_filed + s.nothing_found;
    const rParts = [
      { key: "findings", n: s.findings_filed, text: noun(s.findings_filed, "finding: something is wrong", "findings: something is wrong"), tone: "carry" },
      { key: "nothing-found", n: s.nothing_found, text: "nothing found: looked, and it holds", tone: "mid" },
    ].filter((p) => p.n > 0);
    updateFunnelRow("records", recTotal, noun(recTotal, "record came back", "records came back"), rParts);

    const otherFnd = Math.max(0, s.findings_filed - s.accepted_findings - s.findings_under_review - s.findings_duplicate - s.findings_refuted);
    const fParts = [
      { key: "accepted", n: s.accepted_findings, text: "accepted", tone: "carry" },
      { key: "in-review", n: s.findings_under_review, text: "under review", tone: "mid" },
      { key: "duplicate", n: s.findings_duplicate, text: noun(s.findings_duplicate, "duplicate of an earlier finding", "duplicates of an earlier finding"), tone: "low" },
      { key: "refuted", n: s.findings_refuted, text: "refuted", tone: "hollow" },
      { key: "other", n: otherFnd, text: "withdrawn or other", tone: "hollow" },
    ].filter((p) => p.n > 0);
    updateFunnelRow("findings", s.findings_filed, noun(s.findings_filed, "finding filed", "findings filed"), fParts);

    const sev = s.accepted_severities || {};
    const aParts = [
      { key: "critical", n: sev.critical || 0, text: "critical", tone: "crit" },
      { key: "high", n: sev.high || 0, text: "high", tone: "carry" },
      { key: "medium", n: sev.medium || 0, text: "medium", tone: "mid" },
      { key: "low", n: sev.low || 0, text: "low", tone: "low" },
      { key: "informational", n: sev.informational || 0, text: "informational", tone: "hollow" },
    ];
    if ((sev.unrated || 0) > 0) aParts.push({ key: "unrated", n: sev.unrated, text: "severity not settled", tone: "hollow" });
    updateFunnelRow("accepted", s.accepted_findings, noun(s.accepted_findings, "accepted finding", "accepted findings"), aParts);

    const iso = new Date(generatedAt).toISOString();
    const shownTime = `${iso.slice(0, 10)} ${iso.slice(11, 16)} UTC`;
    const wantSnapText = `Live task API · ${shownTime}`;
    if (snapWrap.textContent?.trim() !== wantSnapText) {
      const tEl = document.createElement("time");
      tEl.className = "time";
      tEl.dateTime = iso;
      tEl.textContent = shownTime;
      snapWrap.replaceChildren("Live task API · ", tEl);
    }
    snapWrap.setAttribute("data-snapshot-time", iso);
  }

  // Synchronous pre-paint hydration from localStorage when newer than the static HTML snapshot
  try {
    const raw = window.localStorage?.getItem(CACHE_KEY);
    if (raw) {
      const cached = JSON.parse(raw);
      if (
        cached &&
        Number.isFinite(cached.at) &&
        cached.at > lastGeneratedAt &&
        Date.now() - (cached.savedAt || cached.at) < CACHE_MAX_AGE_MS &&
        cached.sitrep
      ) {
        lastGeneratedAt = cached.at;
        applySitrep(cached.at, cached.sitrep, cached.queues || null);
      }
    }
  } catch {
    // Storage unavailable or disabled
  }

  async function refresh() {
    if (inFlight || document.hidden) return;
    inFlight = true;
    try {
      const res = await fetch(LIVE_URL, { credentials: "omit", signal: AbortSignal.timeout(8_000) });
      if (!res.ok) return;
      const ctype = res.headers.get("content-type") || "";
      if (!ctype.includes("json")) return;
      const body = await res.json();
      const at = Date.parse(body?.generated_at || "");
      if (!Number.isFinite(at) || at < buildSnapshotAt || !body?.sitrep) return;
      lastGeneratedAt = at;
      applySitrep(at, body.sitrep, body.queues || null);
      try {
        window.localStorage?.setItem(CACHE_KEY, JSON.stringify({ at, savedAt: Date.now(), sitrep: body.sitrep, queues: body.queues || null }));
      } catch {
        // Storage unavailable
      }
    } catch {
      // Offline / static preview build: keep rendered snapshot figures intact.
    } finally {
      inFlight = false;
    }
  }

  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) refresh();
  });
  setInterval(refresh, POLL_MS);
  refresh();
})();
