// The homepage's status run (pages/index.astro, [data-status-run]): one request to the live status endpoint when the
// page loads, never a polling loop. If it answers with the live schema, the tasks in progress (the active leases, the
// same count as the build's and as /status/live/) are written into the run and "now" shows. Any failure (no answer,
// an error, a timeout, another shape) leaves the build's value and its time as they are, quietly.
// Same origin only (CSP connect-src 'self'); no cookies; external script, no inline style.
(() => {
  const run = document.querySelector("[data-status-run]");
  const n = run && run.querySelector("[data-run-live-n]");
  const word = run && run.querySelector("[data-run-live-noun]");
  if (!run || !n || typeof fetch !== "function") return;

  const ctl = typeof AbortController === "function" ? new AbortController() : null;
  const timer = ctl ? setTimeout(() => ctl.abort(), 8000) : null;

  fetch("/api/v1/status/live", { credentials: "omit", cache: "no-store", headers: { Accept: "application/json" }, signal: ctl ? ctl.signal : undefined })
    .then((res) => (res.ok ? res.json() : null))
    .then((data) => {
      const active = data && data.schema === "shrincs-live-status/1" && data.queues && data.queues.tasks ? data.queues.tasks.active_leases : null;
      if (!Number.isInteger(active) || active < 0) return;
      n.textContent = active.toLocaleString("en-US");
      if (word) word.textContent = active === 1 ? "task" : "tasks";
      run.setAttribute("data-run-state", "live");
    })
    .catch(() => {})
    .finally(() => {
      if (timer) clearTimeout(timer);
    });
})();
