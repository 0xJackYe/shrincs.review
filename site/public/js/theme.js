// The header's behaviour.
// 1. Theme: dark unless the reader chose light. One button in the header switches and stores the choice.
//    Loaded synchronously from <head>, so the stored theme is applied before the first paint (the CSP allows no
//    inline script). Without JavaScript the page stays dark and the button stays hidden.
// 2. Under 1040px the header links are one row that scrolls sideways: the current link is scrolled into view, when the
//    page is ready and again once its stylesheets have loaded.
(function () {
  var KEY = "shrincs-theme";
  var root = document.documentElement;

  // "dark" or "light". The old three-way control could store "system": that now means dark, unless the
  // operating system asks for light.
  function readTheme() {
    var v = null;
    try {
      v = window.localStorage.getItem(KEY);
    } catch {
      // Storage unavailable (for example private browsing restrictions): fall through to the default.
    }
    if (v === "light") return "light";
    if (v === "system" && window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches) return "light";
    return "dark";
  }

  function apply(theme) {
    root.setAttribute("data-theme", theme);
  }

  function save(theme) {
    try {
      window.localStorage.setItem(KEY, theme);
    } catch {
      // Storage unavailable: the choice holds for this page only.
    }
  }

  // Apply before first paint.
  var current = readTheme();
  apply(current);

  function init() {
    var btn = document.querySelector("[data-theme-toggle]");
    if (!btn) return;

    var word = btn.querySelector("[data-theme-word]");
    // The button names what it does: "Light theme" while the page is dark, "Dark theme" while it is light. The
    // first word is its own span, so the smallest screens can show "Light" alone (the name stays whole).
    function label() {
      var next = current === "dark" ? "Light" : "Dark";
      if (word) word.textContent = next;
      else btn.textContent = next + " theme";
      btn.setAttribute("aria-label", next + " theme");
    }

    label();
    btn.hidden = false;

    btn.addEventListener("click", function () {
      current = current === "dark" ? "light" : "dark";
      apply(current);
      save(current);
      label();
    });

    // Another tab changed the theme: follow it.
    window.addEventListener("storage", function (e) {
      if (e.key !== null && e.key !== KEY) return;
      current = readTheme();
      apply(current);
      label();
    });
  }

  // The scrolling link row: bring the current link into view without moving the page.
  function showCurrent() {
    var link = document.querySelector(".site-nav a[aria-current]");
    var row = link ? link.closest("ul") : null;
    if (!row || row.scrollWidth <= row.clientWidth) return;
    var pad = parseFloat(getComputedStyle(row).paddingLeft) || 0;
    var box = row.getBoundingClientRect();
    var at = link.getBoundingClientRect();
    var over = at.right - (box.right - pad);
    if (over > 0) row.scrollLeft += Math.min(over, at.left - box.left - pad);
  }

  function start() {
    init();
    showCurrent();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
  // The stylesheets can arrive after DOMContentLoaded: until then the row does not scroll, and showCurrent above found
  // nothing to do. Once everything has loaded, try again (it moves the row only when the current link is out of view).
  if (document.readyState !== "complete") window.addEventListener("load", showCurrent);
})();
