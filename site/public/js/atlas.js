// The Atlas pages (/atlas/, /atlas/<area>/, /atlas/topic/<slug>/): the topic list's filters and pager, and the pager of
// every other long list. Every row is in the page; this only hides rows. With scripts off the menus, chips and pagers
// are not drawn (a CSS rule inside @media (scripting: none)) and every row shows.
//
// Topic list filters: four menus (area, sub-area, severity, status), each a <details> button holding checkboxes, so
// several values can be ticked at once. Values in one menu combine with OR, menus with AND, and the search with AND.
// Severity and status work together: a topic matches when it has a finding of a ticked severity in a ticked status
// (the claimed severity while under review). Every choice is a removable chip; "Clear all" drops them all. The state
// is kept in the address (?area=a,b&sub=&sev=&status=&q=&page=), so a link opens the filtered list.
(function () {
  "use strict";
  var SEV = ["critical", "high", "medium", "low", "informational"];
  var KEYS = ["area", "sub", "sev", "status"];
  var PHONE = window.matchMedia ? window.matchMedia("(max-width: 699px)") : null;
  var slice = function (x) { return Array.prototype.slice.call(x); };
  var fmt = function (n) { return n.toLocaleString("en-US"); };

  function setDisabled(b, off) {
    if (!b) return;
    b.disabled = off;
    if (off) b.setAttribute("aria-disabled", "true");
    else b.removeAttribute("aria-disabled");
  }
  // "<strong>1 to 25</strong> of 293 topics", built as nodes.
  function setRange(el, from, to, total, noun) {
    if (!el) return;
    el.textContent = "";
    if (!total) { el.textContent = "No " + noun; return; }
    var b = document.createElement("strong");
    b.textContent = fmt(from) + " to " + fmt(to);
    el.appendChild(b);
    el.appendChild(document.createTextNode(" of " + fmt(total) + " " + noun));
  }
  function release(els) { els.forEach(function (e) { e.classList.remove("pg-later"); }); }
  // A button that turns disabled under the keyboard would drop the focus: hand it to its partner.
  function keepFocus(btn, other) { if (btn.disabled && document.activeElement !== other) other.focus(); }
  function onPhoneChange(fn) {
    if (!PHONE) return;
    if (PHONE.addEventListener) PHONE.addEventListener("change", fn);
    else if (PHONE.addListener) PHONE.addListener(fn);
  }

  // ---- Paged lists: nav[data-pager] pages the children of the element it names --------------------------------------
  function pager(nav) {
    var list = document.getElementById(nav.getAttribute("data-pager"));
    if (!list) return;
    var items = slice(list.children);
    var size = parseInt(nav.getAttribute("data-size"), 10) || 20;
    var sizePhone = parseInt(nav.getAttribute("data-size-phone"), 10) || size;
    var noun = nav.getAttribute("data-noun") || "rows";
    var scrollId = nav.getAttribute("data-scroll");
    var target = scrollId ? document.getElementById(scrollId) : list.closest("details, section");
    var range = nav.querySelector(".atlas-pager-range"), prev = nav.querySelector("[data-prev]"), next = nav.querySelector("[data-next]");
    var page = 0;
    function per() { return PHONE && PHONE.matches ? sizePhone : size; }
    function render(scroll) {
      var n = per(), pages = Math.max(1, Math.ceil(items.length / n));
      if (page >= pages) page = pages - 1;
      items.forEach(function (it, i) { it.hidden = i < page * n || i >= (page + 1) * n; });
      setRange(range, page * n + 1, Math.min(items.length, (page + 1) * n), items.length, noun);
      nav.hidden = items.length <= n;
      setDisabled(prev, page === 0);
      setDisabled(next, page >= pages - 1);
      if (scroll && target) target.scrollIntoView({ block: "start" });
    }
    prev.addEventListener("click", function () { if (page > 0) { page--; render(true); keepFocus(prev, next); } });
    next.addEventListener("click", function () { page++; render(true); keepFocus(next, prev); });
    onPhoneChange(function () { render(false); });
    render(false);
    release(items);
  }
  slice(document.querySelectorAll("nav[data-pager]")).forEach(pager);

  // ---- The topic list ------------------------------------------------------------------------------------------------
  var sec = document.querySelector("[data-topic-list]");
  var tbody = document.getElementById("topic-rows");
  var form = document.getElementById("tf");
  if (!sec || !tbody || !form) return;
  var el = function (id) { return document.getElementById(id); };
  var PAGE = parseInt(sec.getAttribute("data-page-size"), 10) || 25;
  var q = el("t-q"), top = el("atlas-q"), chips = el("tf-chips"), count = el("t-count"), empty = el("t-empty");
  var pagerNav = el("t-pager"), range = el("t-range"), prev = el("t-prev"), next = el("t-next");
  var table = tbody.closest("table");

  var data = slice(tbody.rows).map(function (tr) {
    var link = tr.querySelector("a");
    var where = tr.querySelector(".atlas-where");
    var slug = ((link && link.getAttribute("href")) || "").replace(/^\/atlas\/topic\//, "").replace(/\/$/, "");
    return {
      tr: tr,
      area: tr.getAttribute("data-area") || "",
      sub: tr.getAttribute("data-sub") || "",
      acc: (tr.getAttribute("data-acc") || "").split(",").map(Number),
      rev: (tr.getAttribute("data-rev") || "").split(",").map(Number),
      // The search sees the title, the area and own sub-area, the slug and the IDs of the topic's findings.
      text: [link ? link.textContent : "", where ? where.textContent : "", slug, tr.getAttribute("data-fnd") || ""].join(" ").toLowerCase(),
    };
  });

  // The menus, by key. Each holds an "Any" box (the cleared state) and one box per value.
  var menus = {};
  var NAMES = {};
  slice(form.querySelectorAll("details[data-menu]")).forEach(function (d) {
    var key = d.getAttribute("data-menu");
    var boxes = slice(d.querySelectorAll("input[type=checkbox]:not([data-any])"));
    boxes.forEach(function (b) { NAMES[key + ":" + b.value] = b.parentNode.textContent.trim(); });
    menus[key] = {
      el: d,
      summary: d.querySelector("summary"),
      pop: d.querySelector(".atlas-menu-pop"),
      any: d.querySelector("input[data-any]"),
      boxes: boxes,
      label: d.querySelector("[data-menu-label]"),
      none: d.getAttribute("data-none") || "Any",
      many: d.getAttribute("data-many") || "chosen",
      list: parseInt(d.getAttribute("data-list"), 10) || 1,
    };
  });

  var f = { q: "", area: [], sub: [], sev: [], status: [] };
  var page = 0;
  var filtered = function () { return KEYS.some(function (k) { return f[k].length > 0; }); };

  // Values a menu knows, in the menu's order; anything else in the address is dropped.
  function known(key, values) {
    var m = menus[key];
    if (!m) return [];
    return m.boxes.map(function (b) { return b.value; }).filter(function (v) { return values.indexOf(v) >= 0; });
  }
  function fromParams(search) {
    var p = new URLSearchParams(search);
    var read = function (k) {
      var out = [];
      p.getAll(k).forEach(function (v) { v.split(",").forEach(function (x) { x = x.trim(); if (x) out.push(x); }); });
      return out;
    };
    f = { q: (p.get("q") || "").trim(), area: known("area", read("area")), sub: known("sub", read("sub")), sev: known("sev", read("sev")), status: known("status", read("status")) };
    page = Math.max(0, (parseInt(p.get("page"), 10) || 1) - 1);
  }
  function writeUrl() {
    var p = new URLSearchParams();
    if (f.q) p.set("q", f.q);
    KEYS.forEach(function (k) { if (f[k].length) p.set(k, f[k].join(",")); });
    if (page) p.set("page", String(page + 1));
    // Plain commas, as the homepage's links and the Graph write them (URLSearchParams would write %2C).
    var s = p.toString().replace(/%2C/gi, ",");
    history.replaceState(null, "", location.pathname + (s ? "?" + s : "") + location.hash);
  }

  // Sub-areas follow the chosen areas: the groups of other areas are hidden and their choices dropped.
  function syncSubGroups() {
    var m = menus.sub;
    if (!m) return;
    slice(m.el.querySelectorAll("[data-area]")).forEach(function (g) {
      var on = !f.area.length || f.area.indexOf(g.getAttribute("data-area")) >= 0;
      g.hidden = !on;
      if (!on) slice(g.querySelectorAll("input")).forEach(function (b) { f.sub = f.sub.filter(function (v) { return v !== b.value; }); });
    });
  }
  function menuLabel(key) {
    var m = menus[key], vals = f[key];
    if (!vals.length) return m.none;
    if (vals.length <= m.list) return vals.map(function (v) { return NAMES[key + ":" + v]; }).join(", ");
    return vals.length + " " + m.many;
  }
  function syncMenus() {
    syncSubGroups();
    Object.keys(menus).forEach(function (key) {
      var m = menus[key];
      m.boxes.forEach(function (b) { b.checked = f[key].indexOf(b.value) >= 0; });
      if (m.any) m.any.checked = f[key].length === 0;
      if (m.label) m.label.textContent = menuLabel(key);
      m.el.classList.toggle("is-set", f[key].length > 0);
    });
  }

  function sum(a) { return a.reduce(function (x, y) { return x + y; }, 0); }
  function matches(d) {
    if (f.area.length && f.area.indexOf(d.area) < 0) return false;
    if (f.sub.length && f.sub.indexOf(d.sub) < 0) return false;
    if (f.sev.length || f.status.length) {
      var vecs = [];
      if (!f.status.length || f.status.indexOf("accepted") >= 0) vecs.push(d.acc);
      if (!f.status.length || f.status.indexOf("review") >= 0) vecs.push(d.rev);
      var sevs = f.sev.length ? f.sev.map(function (s) { return SEV.indexOf(s); }) : [0, 1, 2, 3, 4];
      var hit = vecs.some(function (v) { return sevs.some(function (i) { return (v[i] || 0) > 0; }); });
      if (!hit) return false;
    }
    if (f.q) {
      var words = f.q.toLowerCase().split(/\s+/).filter(Boolean);
      for (var w = 0; w < words.length; w++) if (d.text.indexOf(words[w]) < 0) return false;
    }
    return true;
  }
  // The findings of a topic that the severity and status menus pick out: what a link like "28 medium findings" counts.
  // Every finding belongs to one topic of its area (lib/atlas-pages.ts), so the sum over the matching topics is exact.
  function findingsIn(d) {
    var sevs = f.sev.length ? f.sev.map(function (s) { return SEV.indexOf(s); }) : [0, 1, 2, 3, 4];
    var n = 0;
    if (!f.status.length || f.status.indexOf("accepted") >= 0) sevs.forEach(function (i) { n += d.acc[i] || 0; });
    if (!f.status.length || f.status.indexOf("review") >= 0) sevs.forEach(function (i) { n += d.rev[i] || 0; });
    return n;
  }
  // "300 topics"; "2 topics match these filters"; with a severity or status chosen, the findings first, so the number
  // a visitor clicked is the number they see: "28 findings in 14 topics match these filters".
  function countText(n, hits) {
    var noun = n === 1 ? " topic" : " topics";
    var any = filtered();
    if (!f.q && !any) return fmt(n) + noun;
    var tail = (f.q ? " “" + f.q + "”" : "") + (any ? (f.q ? " with these filters" : " these filters") : "");
    if (n === 0) return "No topic matches" + tail;
    if (!f.q && (f.sev.length || f.status.length)) {
      var nf = hits.reduce(function (s, d) { return s + findingsIn(d); }, 0);
      return fmt(nf) + (nf === 1 ? " finding in " : " findings in ") + fmt(n) + noun + (nf === 1 ? " matches" : " match") + tail;
    }
    return fmt(n) + noun + (n === 1 ? " matches" : " match") + tail;
  }

  function chip(label, onRemove) {
    var li = document.createElement("li");
    var b = document.createElement("button");
    b.type = "button";
    b.className = "atlas-chip atlas-chip-x";
    b.setAttribute("aria-label", "Remove filter: " + label);
    b.appendChild(document.createTextNode(label + " "));
    var x = document.createElement("span");
    x.setAttribute("aria-hidden", "true");
    x.textContent = "×";
    b.appendChild(x);
    b.addEventListener("click", function () {
      var idx = slice(chips.querySelectorAll("button")).indexOf(b);
      onRemove();
      page = 0;
      render(true);
      var left = slice(chips.querySelectorAll("button"));
      if (left.length) left[Math.min(idx, left.length - 1)].focus();
      else q.focus();
    });
    li.appendChild(b);
    return li;
  }
  function drawChips() {
    chips.textContent = "";
    if (f.q) chips.appendChild(chip("“" + f.q + "”", function () { f.q = ""; }));
    KEYS.forEach(function (k) {
      f[k].forEach(function (v) {
        chips.appendChild(chip(NAMES[k + ":" + v] || v, function () { f[k] = f[k].filter(function (x) { return x !== v; }); }));
      });
    });
    if (f.q || filtered()) {
      var li = document.createElement("li");
      var b = document.createElement("button");
      b.type = "button";
      b.className = "atlas-chip-clear";
      b.textContent = "Clear all";
      b.addEventListener("click", function () { f = { q: "", area: [], sub: [], sev: [], status: [] }; page = 0; render(true); q.focus(); });
      li.appendChild(b);
      chips.appendChild(li);
    }
  }

  function render(changed) {
    syncMenus();
    if (document.activeElement !== q) q.value = f.q;
    if (top && document.activeElement !== top) top.value = f.q;
    var hits = data.filter(matches);
    var pages = Math.max(1, Math.ceil(hits.length / PAGE));
    if (page >= pages) page = pages - 1;
    var from = page * PAGE, to = Math.min(hits.length, from + PAGE);
    data.forEach(function (d) { d.tr.hidden = true; });
    for (var i = from; i < to; i++) hits[i].tr.hidden = false;
    count.textContent = countText(hits.length, hits);
    count.classList.toggle("is-filtered", !!(f.q || filtered()));
    empty.hidden = hits.length > 0;
    table.hidden = hits.length === 0;
    if (pagerNav) {
      setRange(range, from + 1, to, hits.length, hits.length === 1 ? "topic" : "topics");
      pagerNav.hidden = hits.length <= PAGE;
      setDisabled(prev, page === 0);
      setDisabled(next, page >= pages - 1);
    }
    drawChips();
    if (changed) writeUrl();
  }
  function toList() { sec.scrollIntoView({ block: "start" }); }
  // A menu's list opens under its button from the button's left edge. Where that would run past the right edge of the
  // window (a menu near the end of a row, a long sub-area name), it opens from the button's right edge instead. On a
  // phone the list spans the filter row and needs neither. Classes only: no inline style (CSP).
  function placePop(m) {
    if (!m.pop) return;
    m.pop.classList.remove("atlas-menu-pop-end");
    if (!m.el.open || (PHONE && PHONE.matches)) return;
    var room = document.documentElement.clientWidth - 20;
    var r = m.pop.getBoundingClientRect(), b = m.el.getBoundingClientRect();
    if (r.right > room && b.right - r.width >= 20) m.pop.classList.add("atlas-menu-pop-end");
  }
  function closeMenus(except) {
    Object.keys(menus).forEach(function (k) { if (menus[k].el !== except) menus[k].el.open = false; });
  }

  Object.keys(menus).forEach(function (key) {
    var m = menus[key];
    m.boxes.forEach(function (b) {
      b.addEventListener("change", function () {
        f[key] = m.boxes.filter(function (x) { return x.checked; }).map(function (x) { return x.value; });
        page = 0;
        render(true);
      });
    });
    if (m.any) {
      m.any.addEventListener("change", function () {
        // "Any" is the cleared state: ticking it drops this menu's choices; it cannot be unticked on its own.
        f[key] = [];
        page = 0;
        render(true);
      });
    }
    m.el.addEventListener("toggle", function () {
      if (m.el.open) closeMenus(m.el);
      placePop(m);
    });
    m.el.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && m.el.open) { ev.preventDefault(); m.el.open = false; m.summary.focus(); }
    });
    m.el.addEventListener("focusout", function (ev) {
      if (ev.relatedTarget && !m.el.contains(ev.relatedTarget)) m.el.open = false;
    });
  });
  document.addEventListener("click", function (ev) {
    Object.keys(menus).forEach(function (k) { if (menus[k].el.open && !menus[k].el.contains(ev.target)) menus[k].el.open = false; });
  });
  window.addEventListener("resize", function () {
    Object.keys(menus).forEach(function (k) { if (menus[k].el.open) placePop(menus[k]); });
  });

  q.addEventListener("input", function () { f.q = q.value.trim(); page = 0; render(true); });
  form.addEventListener("submit", function (ev) { ev.preventDefault(); });
  // The search box at the top of the Atlas is the same search: the first key typed there moves the reader to the
  // list, where the filter row's box has the text and the focus, and the count says what matched.
  if (top) {
    var handOff = function () {
      f.q = top.value.trim();
      page = 0;
      render(true);
      q.value = top.value;
      toList();
      q.focus({ preventScroll: true });
      try { q.setSelectionRange(q.value.length, q.value.length); } catch (e) { /* type=search may refuse */ }
    };
    top.addEventListener("input", handOff);
    var topForm = top.closest("form");
    if (topForm) topForm.addEventListener("submit", function (ev) { ev.preventDefault(); handOff(); });
  }
  if (pagerNav) {
    prev.addEventListener("click", function () { if (page > 0) { page--; render(true); toList(); keepFocus(prev, next); } });
    next.addEventListener("click", function () { page++; render(true); toList(); keepFocus(next, prev); });
  }
  // Links that open the list with filters set: the area numbers, "N under review", "All N topics with findings". Each
  // names its filters in data-filter and filters the list on this page; its href is the page that lists the same
  // topics without scripts (the area's own page), so a click that opens a new tab or window goes there.
  slice(document.querySelectorAll("a[data-filter]")).forEach(function (a) {
    a.addEventListener("click", function (ev) {
      if (ev.button !== 0 || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault();
      fromParams(a.getAttribute("data-filter") || new URL(a.href, location.href).search);
      render(true);
      toList();
    });
  });

  fromParams(location.search);
  render(false);
  release(data.map(function (d) { return d.tr; }));
})();
