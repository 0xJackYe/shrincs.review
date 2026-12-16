// Client-side filter controls for /errata/[pin]/ (strict CSP external script, works progressively).
(function () {
  var root = document.querySelector("[data-errata-root]");
  if (!root) return;

  var SEV_RANK = { informational: 0, low: 1, medium: 2, high: 3, critical: 4 };
  var fixSel = root.querySelector("[data-errata-filter='fix_status']");
  var sevSel = root.querySelector("[data-errata-filter='min_severity']");
  var commitSel = root.querySelector("[data-errata-filter='commit_match']");
  var fileSel = root.querySelector("[data-errata-filter='file_path']");
  var reviewCb = root.querySelector("[data-errata-filter='include_in_review']");
  var resetBtn = root.querySelector("[data-errata-reset]");
  var statusEl = root.querySelector("[data-errata-visible-count]");
  var emptyEl = root.querySelector("[data-errata-empty-filter]");
  var fileGroups = Array.prototype.slice.call(root.querySelectorAll("[data-errata-file]"));

  function apply() {
    var fix = fixSel ? fixSel.value : "all";
    var minSev = sevSel ? sevSel.value : "all";
    var minRank = minSev === "all" ? -1 : (SEV_RANK[minSev] !== undefined ? SEV_RANK[minSev] : -1);
    var commit = commitSel ? commitSel.value : "all";
    var fileFilter = fileSel ? fileSel.value : "all";
    var includeInReview = reviewCb ? Boolean(reviewCb.checked) : false;

    var shownEntries = 0;
    var shownFiles = 0;

    fileGroups.forEach(function (group) {
      var groupPath = group.getAttribute("data-errata-file") || "";
      var fileMatches = fileFilter === "all" || groupPath === fileFilter;
      var rows = Array.prototype.slice.call(group.querySelectorAll("[data-errata-entry]"));
      var groupVisible = 0;

      rows.forEach(function (row) {
        var accepted = row.getAttribute("data-accepted") === "true";
        var rowFix = row.getAttribute("data-fix-status") || "reported";
        var rowSev = row.getAttribute("data-severity") || "informational";
        var rowRank = SEV_RANK[rowSev] !== undefined ? SEV_RANK[rowSev] : 0;
        var rowCommit = row.getAttribute("data-commit-match") || "exact-commit";

        var ok =
          fileMatches &&
          (accepted || includeInReview) &&
          (fix === "all" || rowFix === fix) &&
          rowRank >= minRank &&
          (commit === "all" || rowCommit === commit);

        row.hidden = !ok;
        if (ok) {
          groupVisible += 1;
          shownEntries += 1;
        }
      });

      group.hidden = groupVisible === 0;
      if (groupVisible > 0) {
        shownFiles += 1;
        var badge = group.querySelector("[data-file-visible-count]");
        if (badge) {
          badge.textContent = groupVisible + (groupVisible === 1 ? " finding" : " findings");
        }
      }
    });

    if (statusEl) {
      statusEl.textContent =
        "Showing " +
        shownEntries +
        (shownEntries === 1 ? " entry" : " entries") +
        " across " +
        shownFiles +
        (shownFiles === 1 ? " file" : " files") +
        (includeInReview ? " (including in-review)" : " (accepted only)");
    }
    if (emptyEl) {
      emptyEl.hidden = shownEntries > 0;
    }
  }

  [fixSel, sevSel, commitSel, fileSel, reviewCb].forEach(function (el) {
    if (el) el.addEventListener("change", apply);
  });

  if (resetBtn) {
    resetBtn.addEventListener("click", function () {
      if (fixSel) fixSel.value = "all";
      if (sevSel) sevSel.value = "all";
      if (commitSel) commitSel.value = "all";
      if (fileSel) fileSel.value = "all";
      if (reviewCb) reviewCb.checked = false;
      apply();
    });
  }

  apply();
})();
