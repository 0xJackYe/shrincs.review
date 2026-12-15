// Multi-facet, multi-value client-side filter for the Graveyard (form[data-multi-filter]; the Atlas has its own, atlas.js).
// Semantics: OR within the same facet group (e.g. Kind = null-result OR refuted-finding; Source = submitted OR derived),
// AND across distinct facet groups and the search input. Syncs state to URL query parameters for shareable links.
// Strict CSP compliance: external script only, zero inline styles.
(() => {
  function splitTokens(raw) {
    return String(raw || "")
      .trim()
      .split(/\s+/)
      .filter(Boolean);
  }

  function initContainer(root) {
    const targetId = root.getAttribute("data-multi-filter");
    const scope = targetId ? document.getElementById(targetId) : root.parentElement;
    if (!scope) return;

    const urlSync = root.getAttribute("data-mf-url-sync") !== "false";
    const itemLabel = root.getAttribute("data-mf-noun") || "topic";
    const itemsLabel = root.getAttribute("data-mf-noun-plural") || `${itemLabel}s`;
    const rows = [...scope.querySelectorAll("[data-mf-item]")];
    if (!rows.length) return;

    const pills = [...root.querySelectorAll("button[data-mf-group][data-mf-value]")];
    const searchInput = root.querySelector("input[data-mf-search]");
    const clearBtn = root.querySelector("button[data-mf-clear]");
    const countOut = root.querySelector("output[data-mf-count]");
    const activeWrap = root.querySelector("[data-mf-active]");
    const activeList = root.querySelector("[data-mf-active-list]");
    const emptyMsg = scope.querySelector("[data-mf-empty]") || document.querySelector(`[data-mf-empty-for="${targetId}"]`);

    // Map<group, Set<value>>
    const selected = new Map();

    // Seed defaults declared on the container (e.g. fixed initial stratum if desired) or from URL query params
    function readFromUrl() {
      if (!urlSync) return;
      const params = new URLSearchParams(window.location.search);
      const knownGroups = new Set(pills.map((b) => b.getAttribute("data-mf-group")));
      for (const g of knownGroups) {
        if (!g) continue;
        const vals = params
          .getAll(g)
          .flatMap((v) => v.split(","))
          .map((v) => v.trim())
          .filter(Boolean);
        if (vals.length) selected.set(g, new Set(vals));
      }
      const q = params.get("q");
      if (q && searchInput) searchInput.value = q;
    }

    function writeToUrl() {
      if (!urlSync || !window.history?.replaceState) return;
      const params = new URLSearchParams();
      for (const [g, set] of selected.entries()) {
        if (set.size > 0) params.set(g, [...set].join(","));
      }
      const q = (searchInput?.value || "").trim();
      if (q) params.set("q", q);
      const qs = params.toString();
      const next = qs ? `${window.location.pathname}?${qs}${window.location.hash}` : `${window.location.pathname}${window.location.hash}`;
      window.history.replaceState(null, "", next);
    }

    function toggleValue(group, value, force) {
      if (!group || !value) return;
      let set = selected.get(group);
      if (!set) {
        set = new Set();
        selected.set(group, set);
      }
      const shouldHave = force !== undefined ? force : !set.has(value);
      if (shouldHave) set.add(value);
      else set.delete(value);
      if (set.size === 0) selected.delete(group);
    }

    function renderActiveSummary(totalActive) {
      for (const btn of pills) {
        const g = btn.getAttribute("data-mf-group");
        const v = btn.getAttribute("data-mf-value");
        const on = !!(g && v && selected.get(g)?.has(v));
        btn.setAttribute("aria-pressed", on ? "true" : "false");
      }
      if (clearBtn) clearBtn.hidden = totalActive === 0;
      if (!activeWrap || !activeList) return;
      activeList.replaceChildren();
      let count = 0;
      for (const [g, set] of selected.entries()) {
        for (const v of set) {
          count++;
          const matchingBtn = pills.find((b) => b.getAttribute("data-mf-group") === g && b.getAttribute("data-mf-value") === v);
          const labelText = matchingBtn ? (matchingBtn.getAttribute("data-mf-label") || matchingBtn.textContent || v).trim() : v;
          const b = document.createElement("button");
          b.type = "button";
          b.className = "mf-active-tag";
          b.setAttribute("aria-label", `Remove filter ${g}: ${labelText}`);
          b.textContent = `${g}: ${labelText} ×`;
          b.addEventListener("click", () => {
            toggleValue(g, v, false);
            apply();
          });
          activeList.appendChild(b);
        }
      }
      activeWrap.hidden = count === 0;
    }

    function apply() {
      const qTokens = (searchInput?.value || "")
        .toLowerCase()
        .trim()
        .split(/\s+/)
        .filter(Boolean);

      let shown = 0;
      for (const row of rows) {
        let ok = true;
        for (const [group, set] of selected.entries()) {
          if (set.size === 0) continue;
          const rowTokens = splitTokens(row.getAttribute(`data-${group}`));
          let groupMatch = false;
          for (const want of set) {
            if (rowTokens.includes(want)) {
              groupMatch = true;
              break;
            }
          }
          if (!groupMatch) {
            ok = false;
            break;
          }
        }
        if (ok && qTokens.length > 0) {
          const hay = (row.getAttribute("data-search") || row.textContent || "").toLowerCase();
          for (const tok of qTokens) {
            if (!hay.includes(tok)) {
              ok = false;
              break;
            }
          }
        }
        row.hidden = !ok;
        if (ok) shown++;
      }

      const activeGroupCount = [...selected.values()].reduce((s, set) => s + set.size, 0) + (qTokens.length > 0 ? 1 : 0);
      renderActiveSummary(activeGroupCount);

      if (countOut) {
        const word = rows.length === 1 ? itemLabel : itemsLabel;
        countOut.textContent = activeGroupCount > 0
          ? `${shown.toLocaleString("en-US")} of ${rows.length.toLocaleString("en-US")} ${word} shown`
          : `All ${rows.length.toLocaleString("en-US")} ${word} shown`;
      }
      if (emptyMsg) emptyMsg.hidden = shown > 0;
      writeToUrl();
    }

    for (const btn of pills) {
      btn.addEventListener("click", () => {
        toggleValue(btn.getAttribute("data-mf-group"), btn.getAttribute("data-mf-value"));
        apply();
      });
    }

    if (searchInput) {
      searchInput.addEventListener("input", apply);
    }
    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        selected.clear();
        if (searchInput) searchInput.value = "";
        apply();
      });
    }
    root.addEventListener("submit", (e) => {
      e.preventDefault();
      apply();
    });

    readFromUrl();
    apply();
  }

  function initAll() {
    document.querySelectorAll("form[data-multi-filter]").forEach(initContainer);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initAll);
  else initAll();
})();
