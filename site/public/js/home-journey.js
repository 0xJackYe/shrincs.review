// "How the swarm works" on the home page: on a wide screen the five stations light up in order once, when the reader
// has stopped on the list (at least half of it in view for 0.4 s), then rest lit; Replay plays it again. The list
// dims as it comes into view and goes back to lit if the reader scrolls past before it plays, so a reader who skims
// past never meets a half-lit list. Phones, reduced motion and no scripts: every station is lit, no motion.
(function () {
  function init() {
    var jr = document.querySelector("[data-journey]");
    var btn = document.querySelector("[data-journey-replay]");
    if (!jr || !window.matchMedia || !("IntersectionObserver" in window)) return;
    if (!window.matchMedia("(min-width: 900px)").matches || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var st = Array.prototype.slice.call(jr.querySelectorAll(".jr-st"));
    var STEP = 450, DWELL = 400, timers = [], wait = null, played = false;
    function play() {
      timers.forEach(clearTimeout);
      timers = [];
      st.forEach(function (s) { s.classList.remove("is-lit", "is-passed"); });
      jr.classList.add("jr--anim");
      jr.setAttribute("data-journey-state", "playing");
      if (btn) btn.disabled = true;
      st.forEach(function (s, i) {
        timers.push(setTimeout(function () { s.classList.add("is-lit"); }, 150 + i * STEP));
        if (i < st.length - 1) timers.push(setTimeout(function () { s.classList.add("is-passed"); }, 170 + i * STEP));
      });
      timers.push(setTimeout(function () {
        jr.setAttribute("data-journey-state", "done");
        if (btn) { btn.hidden = false; btn.disabled = false; }
      }, 150 + st.length * STEP));
    }
    var io = new IntersectionObserver(function (entries) {
      var e = entries[entries.length - 1];
      if (played) return;
      if (!e.isIntersecting) {
        // Scrolled past before it played: back to the lit resting state.
        clearTimeout(wait);
        wait = null;
        jr.classList.remove("jr--anim");
        return;
      }
      jr.classList.add("jr--anim");
      if (e.intersectionRatio >= 0.5) {
        if (!wait) wait = setTimeout(function () { played = true; io.disconnect(); play(); }, DWELL);
      } else {
        clearTimeout(wait);
        wait = null;
      }
    }, { threshold: [0, 0.5] });
    io.observe(jr);
    if (btn) btn.addEventListener("click", play);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
