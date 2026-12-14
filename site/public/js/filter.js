// Progressive enhancement: combine multiple table filters client-side (OR within a facet, AND across facets + search).
// Preserves single-<select> compatibility while supporting multi-value selections per facet and URL query sync.
// Without JavaScript the pre-built facet pages are used.
(function () {
  function splitWords(s) {
    return String(s || "").trim().split(/\s+/).filter(Boolean);
  }

  function init() {
    var forms = document.querySelectorAll("form[data-filter-for]");
    Array.prototype.forEach.call(forms, function (form) {
      var targetId = form.getAttribute("data-filter-for");
      var table = document.getElementById(targetId);
      if (!table) return;
      form.hidden = false;
      var rows = table.querySelectorAll("tbody tr[data-row]");
      var out = form.querySelector("output");
      var searchInput = form.querySelector("input[data-filter-search]");
      var clearBtn = form.querySelector("button[data-filter-clear]");
      var activeWrap = form.querySelector("[data-filter-active]");
      var activeList = form.querySelector("[data-filter-active-list]");
      var pills = form.querySelectorAll("button[data-multi-facet][data-multi-val]");
      var selects = form.querySelectorAll("select");

      // Map<facetName, Set<value>> for multi-selected values beyond or alongside <select>
      var multi = {};

      function getSet(name) {
        if (!multi[name]) multi[name] = new Set();
        return multi[name];
      }

      function activeValuesFor(name, selectEl) {
        var vals = new Set();
        if (multi[name]) {
          multi[name].forEach(function (v) { vals.add(v); });
        }
        if (selectEl && selectEl.value) {
          vals.add(selectEl.value);
        }
        return vals;
      }

      function syncPillsAndTags() {
        var totalTags = 0;
        Array.prototype.forEach.call(pills, function (btn) {
          var f = btn.getAttribute("data-multi-facet");
          var v = btn.getAttribute("data-multi-val");
          var sel = form.querySelector('select[name="' + f + '"]');
          var on = (multi[f] && multi[f].has(v)) || (sel && sel.value === v);
          btn.setAttribute("aria-pressed", on ? "true" : "false");
        });
        if (activeList) {
          activeList.replaceChildren();
          Array.prototype.forEach.call(selects, function (sel) {
            var vals = activeValuesFor(sel.name, sel);
            vals.forEach(function (v) {
              totalTags++;
              var opt = sel.querySelector('option[value="' + CSS.escape(v) + '"]');
              var shownVal = opt ? opt.textContent : v;
              var tag = document.createElement("button");
              tag.type = "button";
              tag.className = "mf-active-tag";
              tag.setAttribute("aria-label", "Remove filter " + sel.name + ": " + shownVal);
              tag.textContent = sel.name + ": " + shownVal + " ×";
              tag.addEventListener("click", function () {
                if (multi[sel.name]) multi[sel.name].delete(v);
                if (sel.value === v) sel.value = "";
                apply();
              });
              activeList.appendChild(tag);
            });
          });
        }
        var hasSearch = !!(searchInput && searchInput.value.trim());
        if (activeWrap) activeWrap.hidden = totalTags === 0;
        if (clearBtn) clearBtn.hidden = totalTags === 0 && !hasSearch;
      }

      function syncUrl() {
        if (!window.history || !window.history.replaceState) return;
        var params = new URLSearchParams();
        Array.prototype.forEach.call(selects, function (sel) {
          var vals = Array.from(activeValuesFor(sel.name, sel));
          if (vals.length > 0) params.set(sel.name, vals.join(","));
        });
        if (searchInput && searchInput.value.trim()) {
          params.set("q", searchInput.value.trim());
        }
        var qs = params.toString();
        var next = qs ? window.location.pathname + "?" + qs + window.location.hash : window.location.pathname + window.location.hash;
        window.history.replaceState(null, "", next);
      }

      function readUrl() {
        var params = new URLSearchParams(window.location.search);
        var opened = false;
        Array.prototype.forEach.call(selects, function (sel) {
          var raw = params.getAll(sel.name);
          if (!raw.length) return;
          var vals = [];
          raw.forEach(function (r) {
            r.split(",").forEach(function (part) {
              var t = part.trim();
              if (t) vals.push(t);
            });
          });
          if (vals.length === 1) {
            sel.value = vals[0];
            opened = true;
          } else if (vals.length > 1) {
            var set = getSet(sel.name);
            vals.forEach(function (v) { set.add(v); });
            opened = true;
          }
        });
        var q = params.get("q");
        if (q && searchInput) {
          searchInput.value = q;
          opened = true;
        }
        if (opened) {
          var details = form.closest("details");
          if (details) details.open = true;
        }
      }

      function apply() {
        var qTokens = searchInput && searchInput.value.trim()
          ? searchInput.value.toLowerCase().trim().split(/\s+/).filter(Boolean)
          : [];
        var shown = 0;
        Array.prototype.forEach.call(rows, function (row) {
          var ok = true;
          Array.prototype.forEach.call(selects, function (sel) {
            if (!ok) return;
            var wanted = activeValuesFor(sel.name, sel);
            if (wanted.size === 0) return;
            var have = splitWords(row.getAttribute("data-" + sel.name));
            var matched = false;
            wanted.forEach(function (w) {
              if (have.indexOf(w) >= 0) matched = true;
            });
            if (!matched) ok = false;
          });
          if (ok && qTokens.length > 0) {
            var hay = (row.textContent || "").toLowerCase();
            for (var i = 0; i < qTokens.length; i++) {
              if (hay.indexOf(qTokens[i]) < 0) {
                ok = false;
                break;
              }
            }
          }
          row.hidden = !ok;
          if (ok) shown++;
        });
        if (out) out.textContent = shown + " of " + rows.length + " shown";
        syncPillsAndTags();
        syncUrl();
      }

      // Add "+" multi-add button handling when user picks multiple values via pills or "+ stack" button
      Array.prototype.forEach.call(pills, function (btn) {
        btn.addEventListener("click", function () {
          var f = btn.getAttribute("data-multi-facet");
          var v = btn.getAttribute("data-multi-val");
          var sel = form.querySelector('select[name="' + f + '"]');
          var set = getSet(f);
          if (set.has(v)) {
            set.delete(v);
            if (sel && sel.value === v) sel.value = "";
          } else if (sel && sel.value === v) {
            sel.value = "";
          } else {
            // Move any existing single select value into the multi set so both stay active!
            if (sel && sel.value) {
              set.add(sel.value);
              sel.value = "";
            }
            set.add(v);
          }
          apply();
        });
      });

      Array.prototype.forEach.call(form.querySelectorAll("button[data-add-select]"), function (addBtn) {
        addBtn.addEventListener("click", function () {
          var name = addBtn.getAttribute("data-add-select");
          var sel = form.querySelector('select[name="' + name + '"]');
          if (!sel || !sel.value) return;
          getSet(name).add(sel.value);
          sel.value = "";
          apply();
        });
      });

      form.addEventListener("change", apply);
      if (searchInput) searchInput.addEventListener("input", apply);
      if (clearBtn) {
        clearBtn.addEventListener("click", function () {
          multi = {};
          Array.prototype.forEach.call(selects, function (sel) { sel.value = ""; });
          if (searchInput) searchInput.value = "";
          apply();
        });
      }
      form.addEventListener("submit", function (e) { e.preventDefault(); apply(); });

      var openBtns = document.querySelectorAll("button[data-open-multi-filter]");
      Array.prototype.forEach.call(openBtns, function (openBtn) {
        openBtn.hidden = false;
        openBtn.addEventListener("click", function () {
          var details = form.closest("details");
          if (details) details.open = true;
          form.scrollIntoView({ behavior: "smooth", block: "nearest" });
          if (searchInput) searchInput.focus();
        });
      });

      readUrl();
      if (window.location.search) apply();
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
