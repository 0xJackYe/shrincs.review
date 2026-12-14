// Interactive Full-Screen Force-Directed Swarm Knowledge Network & 40k Topological Constellation (Canvas 2D, 60fps).
// - All nodes rendered strictly as circles (ctx.arc) — differentiated by color, radius, soft glow aura, and concentric/dashed rings
// - 4 clearly separated 2D Topological Territory Rooms (1. Spec & Formal Proofs, 2. Core Consensus, 3. Core Node Impl, 4. Auxiliary Apps)
// - Wide node dispersion with live Spread -/+ spacing control & strict per-zone room confinement
// - Hover: Summary, status, confidence & associated agents
// - Single-click: Expand detailed Supporting Evidence Sidebar
// - Double-click: Expand (or collapse) a node's underlying relationships
// - Deep-linking via ?zone=<stratum>, ?sublayer=<id>, ?node=<ID>, and ?q=<term>
// Strict CSP compliance (script-src 'self'; style-src 'self'): external script only, zero .style.* mutations.
(() => {
  const sections = document.querySelectorAll("[data-atlas-constellation]");
  if (!sections.length) return;

  const ZONE_IDS = ["core-protocol", "core-consensus", "core-node", "auxiliary-apps"];

  const CAT_LABELS = [
    "Proof / Research Paper",
    "Implementation",
    "Question · Open",
    "Question · Answered",
    "Finding · Accepted",
    "Finding · Under Review",
    "Finding · Closed",
    "Tested Hold",
    "Review / Decision",
    "Follow-Up Lead",
    "Swarm Agent",
  ];

  const AGENT_ROLE_LABELS = ["", "Finder Agent", "Verifier Agent", "Implementer / Maintainer", "Auto-Reviewer AI"];
  const SEV_NAMES = ["", "informational", "low", "medium", "high", "critical"];
  const EDGE_GROUP_NAMES = ["Dependencies & Targets", "Reviews & Agent Provenance", "Confirmations", "Contradictions & Refutations"];

  const STAGE_FRAC_HEADERS = [
    { frac: 0.095, label: "1 · PROOFS & IMPLS" },
    { frac: 0.28, label: "2 · ANSWERED Qs" },
    { frac: 0.45, label: "3 · OPEN FRONTIER" },
    { frac: 0.65, label: "4 · FINDINGS & HOLDS" },
    { frac: 0.86, label: "5 · REVIEWS & AGENTS" },
    { frac: 0.955, label: "6 · LEADS" },
  ];

  const GOLDEN_ANGLE = 2.399963229728653;

  function decodeHref(id, code) {
    if (code === "f") return `/findings/${id}/`;
    if (code === "F") return "/findings/";
    if (code === "g") return `/graveyard/#${id}`;
    if (code === "n") return `/node/${id}/`;
    if (code === "l") return `/leads/${id}/`;
    if (code === "q") return `/questions/${id}/`;
    if (code === "a") return `/questions/#${id}`;
    if (code === "b") return "/board/";
    return code || "/findings/";
  }

  function readPalette() {
    const root = document.documentElement;
    const cs = getComputedStyle(root);
    const isLight = root.getAttribute("data-theme") === "light";
    const tok = (name, fallback) => (cs.getPropertyValue(name) || "").trim() || fallback;
    return {
      isLight,
      paper: tok("--color-paper", isLight ? "#F5F4F0" : "#0E1013"),
      panel: tok("--color-panel", isLight ? "#ECEAE4" : "#151920"),
      line: tok("--color-line", isLight ? "#D6D3CA" : "#252B35"),
      lineStrong: tok("--color-line-strong", isLight ? "#B5B1A6" : "#3A4250"),
      ink: tok("--color-ink", isLight ? "#16181C" : "#EAECEF"),
      muted: tok("--color-muted", isLight ? "#5B616B" : "#9AA3B0"),
      accent: tok("--color-accent", isLight ? "#B87714" : "#E0A33A"),
      bad: tok("--color-bad", isLight ? "#C6362E" : "#E5574F"),
      good: tok("--color-good", isLight ? "#1F7A4C" : "#3FB27A"),
      graphic: tok("--color-graphic", isLight ? "#7A828E" : "#6D7787"),
      // Distinct colorblind-safe entity & role hues
      proof: isLight ? "#0F766E" : "#2EC4B6",
      impl: isLight ? "#0072B2" : "#56B4E9",
      qOpen: isLight ? "#1D4ED8" : "#60A5FA",
      qAns: isLight ? "#446899" : "#6A8FBF",
      agentFinder: isLight ? "#C25E00" : "#F4A261",
      agentVerifier: isLight ? "#0E7490" : "#5CE1E6",
      agentImpl: isLight ? "#9A6700" : "#F3C969",
      perimSpec: isLight ? "#0F766E" : "#2EC4B6",
      perimCons: isLight ? "#C6362E" : "#E5574F",
      perimNode: isLight ? "#0072B2" : "#56B4E9",
      perimAux: isLight ? "#B87714" : "#E0A33A",
      roomCoreBg: isLight ? "rgba(22, 24, 28, 0.026)" : "rgba(234, 236, 239, 0.024)",
      roomAuxBg: isLight ? "rgba(184, 119, 20, 0.036)" : "rgba(224, 163, 58, 0.028)",
      roomHeaderBg: isLight ? "rgba(236, 234, 228, 0.92)" : "rgba(21, 25, 32, 0.92)",
      edgeDep: isLight ? "rgba(95, 108, 126, 0.23)" : "rgba(145, 162, 188, 0.21)",
      edgeRev: isLight ? "rgba(184, 119, 20, 0.29)" : "rgba(224, 163, 58, 0.26)",
      edgeConf: isLight ? "rgba(31, 122, 76, 0.34)" : "rgba(63, 178, 122, 0.30)",
      edgeContra: isLight ? "rgba(198, 54, 46, 0.56)" : "rgba(229, 87, 79, 0.56)",
      galaxyDep: isLight ? "rgba(95, 108, 126, 0.08)" : "rgba(145, 162, 188, 0.07)",
      galaxyConf: isLight ? "rgba(31, 122, 76, 0.09)" : "rgba(63, 178, 122, 0.08)",
      galaxyContra: isLight ? "rgba(198, 54, 46, 0.24)" : "rgba(229, 87, 79, 0.24)",
      dimAlpha: isLight ? 0.13 : 0.11,
      pillBg: isLight ? "rgba(245, 244, 240, 0.93)" : "rgba(14, 16, 19, 0.92)",
    };
  }

  for (const section of sections) {
    initGraph(section);
  }

  function initGraph(section) {
    const cfgEl = section.querySelector("script[data-constellation-config]");
    const prevEl = section.querySelector("script[data-constellation-preview]");
    const controlsEl = section.querySelector("[data-ac-controls]");
    const workbenchEl = section.querySelector("[data-ac-workbench]");
    const fallbackEl = section.querySelector("[data-ac-fallback]");
    const canvas = section.querySelector("canvas[data-constellation-canvas]");
    const viewportEl = section.querySelector("[data-ac-viewport]");
    const statusEl = section.querySelector("[data-ac-status]");
    const badgeEl = section.querySelector("[data-ac-badge]");
    const hudEl = section.querySelector("[data-constellation-hud]");
    const sidebarEl = section.querySelector("[data-constellation-sidebar]");
    const collapseBtn = section.querySelector("[data-ac-collapse]");
    if (!cfgEl || !prevEl || !canvas || !controlsEl || !workbenchEl || !hudEl || !sidebarEl) return;

    let cfg;
    let initialPayload;
    try {
      cfg = JSON.parse(cfgEl.textContent || "{}");
      initialPayload = JSON.parse(prevEl.textContent || "{}");
    } catch {
      return;
    }

    controlsEl.hidden = false;
    workbenchEl.hidden = false;
    if (fallbackEl) fallbackEl.hidden = true;

    const ctx = canvas.getContext("2d", { alpha: false });
    if (!ctx) return;

    let palette = readPalette();
    const fmt = (n) => Number(n).toLocaleString("en-US");

    // Parse URL deep-link query parameters (?zone=, ?sublayer=, ?node=, ?q=, ?mode=)
    const urlParams = new URLSearchParams(window.location.search);
    const paramZoneSlug = (urlParams.get("zone") || "").trim();
    const paramSublayerId = (urlParams.get("sublayer") || "").trim();
    let pendingDeepNodeId = (urlParams.get("node") || "").trim();
    let pendingDeepQuery = (urlParams.get("q") || "").trim();
    const paramMode = (urlParams.get("mode") || "").trim();

    // Hover HUD DOM refs
    const hudZoneEl = hudEl.querySelector("[data-ac-hud-zone]");
    const hudCatEl = hudEl.querySelector("[data-ac-hud-cat]");
    const hudConfEl = hudEl.querySelector("[data-ac-hud-conf]");
    const hudIdEl = hudEl.querySelector("[data-ac-hud-id]");
    const hudPinEl = hudEl.querySelector("[data-ac-hud-pin]");
    const hudTitleEl = hudEl.querySelector("[data-ac-hud-title]");
    const hudSummaryEl = hudEl.querySelector("[data-ac-hud-summary]");
    const hudAgentsEl = hudEl.querySelector("[data-ac-hud-agents]");
    const hudHintEl = hudEl.querySelector("[data-ac-hud-hint]");

    // Supporting Evidence Sidebar DOM refs
    const sbZoneEl = sidebarEl.querySelector("[data-sb-zone]");
    const sbIdEl = sidebarEl.querySelector("[data-sb-id]");
    const sbCloseBtn = sidebarEl.querySelector("[data-sb-close]");
    const sbStatusEl = sidebarEl.querySelector("[data-sb-status]");
    const sbConfEl = sidebarEl.querySelector("[data-sb-conf]");
    const sbDegreeEl = sidebarEl.querySelector("[data-sb-degree]");
    const sbTitleEl = sidebarEl.querySelector("[data-sb-title]");
    const sbPinEl = sidebarEl.querySelector("[data-sb-pin]");
    const sbEvidenceEl = sidebarEl.querySelector("[data-sb-evidence]");
    const sbAgentsBlock = sidebarEl.querySelector("[data-sb-agents-block]");
    const sbAgentsEl = sidebarEl.querySelector("[data-sb-agents]");
    const sbOpenEl = sidebarEl.querySelector("[data-sb-open]");
    const sbExpandBtn = sidebarEl.querySelector("[data-sb-expand]");
    const sbCenterBtn = sidebarEl.querySelector("[data-sb-center]");
    const sbRelsEl = sidebarEl.querySelector("[data-sb-rels]");

    // Modes, Spread Spacing & Filters
    let layoutMode = paramMode === "galaxy" ? "galaxy" : "force"; // "force" | "galaxy"
    let colorMode = "role"; // "role" | "perimeter"
    let spreadMult = 1.35; // Wide default spacing between circular nodes (adjustable 0.75 .. 2.40)
    const paramZoneIdx = paramZoneSlug ? ZONE_IDS.indexOf(paramZoneSlug) : -1;
    let activeZone = paramZoneIdx >= 0 ? paramZoneIdx : typeof cfg.focusZoneIdx === "number" ? cfg.focusZoneIdx : -1;
    const enabledCats = new Uint8Array(11).fill(1);
    const enabledEdges = new Uint8Array([1, 1, 1, 1]);

    // Sync initial UI button pressed states & Back-to-Atlas contextual link if deep-linked via ?zone= or ?mode=
    const modeBtns = section.querySelectorAll("[data-ac-mode]");
    if (layoutMode === "galaxy") {
      for (const b of modeBtns) {
        b.setAttribute("aria-pressed", b.getAttribute("data-ac-mode") === "galaxy" ? "true" : "false");
      }
    }
    const zoneBtns = section.querySelectorAll("[data-ac-zone]");
    if (paramZoneIdx >= 0) {
      for (const b of zoneBtns) {
        b.setAttribute("aria-pressed", Number(b.getAttribute("data-ac-zone")) === paramZoneIdx ? "true" : "false");
      }
    }

    function syncBackAtlasLinks() {
      const backLinks = document.querySelectorAll("[data-ac-back-atlas]");
      if (!backLinks.length) return;
      if (activeZone >= 0 && data && data.zones && data.zones[activeZone]) {
        const z = data.zones[activeZone];
        for (const el of backLinks) {
          el.setAttribute("href", `/atlas/${z.id}/`);
          el.textContent = `← Back to ${z.short_title} Atlas`;
        }
      } else {
        for (const el of backLinks) {
          el.setAttribute("href", "/atlas/");
          el.textContent = "← Back to Knowledge Atlas";
        }
      }
    }

    // Camera state
    let cssW = 1360;
    let cssH = 720;
    let dpr = 1;
    let camX = 11000;
    let camY = 7200;
    let camScale = 0.06;
    let minScale = 0.03;
    const maxScale = 5.5;
    let cameraInitialized = false;

    // Graph arrays (all loaded nodes)
    let data = null;
    let dotCount = 0;
    let topoX = new Float32Array(0);
    let topoY = new Float32Array(0);
    let forceX = new Float32Array(0);
    let forceY = new Float32Array(0);
    let velX = new Float32Array(0);
    let velY = new Float32Array(0);
    let cats = new Uint8Array(0);
    let zones = new Uint8Array(0);
    let subs = new Uint8Array(0);
    let sevs = new Uint8Array(0);
    let importances = new Uint8Array(0);
    let confidences = new Int8Array(0);
    let isSeed = new Uint8Array(0);
    let inForceSet = new Uint8Array(0);
    let idToIdx = new Map();

    // CSR adjacency across all loaded nodes
    let adjStart = new Int32Array(0);
    let adjCount = new Int32Array(0);
    let adjPeer = new Int32Array(0);
    let adjRel = new Uint8Array(0);

    // Active Force Simulation structures
    let forceNodes = [];
    let forceEdges = []; // triples [u, v, rel]
    let expandedByParent = new Map(); // parentIdx -> number[] of child indices spawned by double-click
    let simAlpha = 0;
    let simLoopId = 0;
    let draggedNodeIdx = -1;

    // Galaxy mode uniform spatial grid
    const GRID_COLS = 110;
    const GRID_ROWS = 72;
    let galaxyGrid = [];
    let galaxyDrawOrder = new Int32Array(0);

    // Selection & Hover state
    let hoveredIdx = -1;
    let selectedIdx = -1;
    let neighborMask = new Uint8Array(0);
    let activeFocusIdx = -1;
    let activeFocusNeighbors = [];

    let rafPending = false;
    let camAnimId = 0;

    function curX(i) {
      return layoutMode === "force" ? forceX[i] : topoX[i];
    }
    function curY(i) {
      return layoutMode === "force" ? forceY[i] : topoY[i];
    }

    function zoneAccentColor(zIdx) {
      if (zIdx === 0) return palette.perimSpec;
      if (zIdx === 1) return palette.perimCons;
      if (zIdx === 2) return palette.perimNode;
      return palette.perimAux;
    }

    // Strict inner bounds for a node's assigned Topological Room so nodes never cross into another group
    function roomBoundsForZone(zIdx) {
      if (data && data.zones && data.zones[zIdx]) {
        const z = data.zones[zIdx];
        return {
          minX: z.x0 + 280,
          maxX: z.x1 - 280,
          minY: z.y0 + 420,
          maxY: z.y1 - 240,
        };
      }
      const w = (data && data.width) || 22000;
      const h = (data && data.height) || 14400;
      return { minX: 360, maxX: w - 360, minY: 420, maxY: h - 300 };
    }

    function clampToZoneRoom(idx, x, y) {
      const b = roomBoundsForZone(zones[idx]);
      return [Math.max(b.minX, Math.min(b.maxX, x)), Math.max(b.minY, Math.min(b.maxY, y))];
    }

    function ingestPayload(payload, preserveSelectedId, expandedIdsSnapshot) {
      const prevPosById = new Map();
      if (data && dotCount > 0) {
        for (let i = 0; i < dotCount; i++) {
          if (inForceSet[i]) prevPosById.set(data.dots[i][0], [forceX[i], forceY[i]]);
        }
      }

      data = payload;
      dotCount = payload.dots.length;
      topoX = new Float32Array(dotCount);
      topoY = new Float32Array(dotCount);
      forceX = new Float32Array(dotCount);
      forceY = new Float32Array(dotCount);
      velX = new Float32Array(dotCount);
      velY = new Float32Array(dotCount);
      cats = new Uint8Array(dotCount);
      zones = new Uint8Array(dotCount);
      subs = new Uint8Array(dotCount);
      sevs = new Uint8Array(dotCount);
      importances = new Uint8Array(dotCount);
      confidences = new Int8Array(dotCount);
      isSeed = new Uint8Array(dotCount);
      inForceSet = new Uint8Array(dotCount);
      neighborMask = new Uint8Array(dotCount);
      idToIdx = new Map();

      galaxyGrid = Array.from({ length: GRID_COLS * GRID_ROWS }, () => []);
      const w = payload.width || 22000;
      const h = payload.height || 14400;

      // Count seeds per zone so initial force coordinates disperse widely across the entire 2D room
      const zoneSeedTotals = [0, 0, 0, 0];
      for (let i = 0; i < dotCount; i++) {
        const d = payload.dots[i];
        if (d[15] || dotCount <= 220) {
          zoneSeedTotals[d[2]] = (zoneSeedTotals[d[2]] || 0) + 1;
        }
      }
      const zoneSeedSeen = [0, 0, 0, 0];

      for (let i = 0; i < dotCount; i++) {
        const d = payload.dots[i];
        const id = d[0];
        idToIdx.set(id, i);
        cats[i] = d[1];
        zones[i] = d[2];
        subs[i] = d[3];
        topoX[i] = d[4];
        topoY[i] = d[5];
        sevs[i] = d[6];
        importances[i] = d[11] || 4;
        confidences[i] = typeof d[12] === "number" ? d[12] : -1;
        isSeed[i] = d[15] ? 1 : 0;

        if (isSeed[i] || dotCount <= 220 || (expandedIdsSnapshot && expandedIdsSnapshot.has(id))) {
          inForceSet[i] = 1;
        }

        const saved = prevPosById.get(id);
        if (saved) {
          const [cx, cy] = clampToZoneRoom(i, saved[0], saved[1]);
          forceX[i] = cx;
          forceY[i] = cy;
        } else {
          const zIdx = zones[i];
          const b = roomBoundsForZone(zIdx);
          const rcx = (b.minX + b.maxX) * 0.5;
          const rcy = (b.minY + b.maxY) * 0.5;
          const rx = (b.maxX - b.minX) * 0.46;
          const ry = (b.maxY - b.minY) * 0.46;
          if (inForceSet[i]) {
            const k = zoneSeedSeen[zIdx]++;
            const tot = Math.max(1, zoneSeedTotals[zIdx]);
            const frac = tot === 1 ? 0 : Math.sqrt((k + 0.5) / tot);
            const theta = k * GOLDEN_ANGLE + zIdx * 1.1;
            const spiralX = rcx + Math.cos(theta) * rx * frac;
            const spiralY = rcy + Math.sin(theta) * ry * frac;
            // Blend wide 2D room-filling spiral (58%) with topological sub-layer position (42%) for wide, uncluttered start
            const [cx, cy] = clampToZoneRoom(i, spiralX * 0.58 + d[4] * 0.42, spiralY * 0.58 + d[5] * 0.42);
            forceX[i] = cx;
            forceY[i] = cy;
          } else {
            const [cx, cy] = clampToZoneRoom(i, d[4], d[5]);
            forceX[i] = cx;
            forceY[i] = cy;
          }
        }

        const gx = Math.max(0, Math.min(GRID_COLS - 1, Math.floor((d[4] / w) * GRID_COLS)));
        const gy = Math.max(0, Math.min(GRID_ROWS - 1, Math.floor((d[5] / h) * GRID_ROWS)));
        galaxyGrid[gy * GRID_COLS + gx].push(i);
      }

      // Build CSR adjacency
      const eArr = payload.edges || [];
      const deg = new Int32Array(dotCount);
      for (let e = 0; e < eArr.length; e += 3) {
        const u = eArr[e];
        const v = eArr[e + 1];
        if (u < dotCount && v < dotCount) {
          deg[u]++;
          deg[v]++;
        }
      }
      adjStart = new Int32Array(dotCount);
      adjCount = new Int32Array(dotCount);
      let totalAdj = 0;
      for (let i = 0; i < dotCount; i++) {
        adjStart[i] = totalAdj;
        totalAdj += deg[i];
      }
      adjPeer = new Int32Array(totalAdj);
      adjRel = new Uint8Array(totalAdj);
      for (let e = 0; e < eArr.length; e += 3) {
        const u = eArr[e];
        const v = eArr[e + 1];
        const rc = eArr[e + 2];
        if (u < dotCount && v < dotCount) {
          const pu = adjStart[u] + adjCount[u]++;
          adjPeer[pu] = v;
          adjRel[pu] = rc;
          const pv = adjStart[v] + adjCount[v]++;
          adjPeer[pv] = u;
          adjRel[pv] = rc;
        }
      }

      // Z-order for Galaxy mode
      const zPrio = [7, 6, 3, 2, 10, 8, 1, 0, 0, 4, 9];
      const buckets = Array.from({ length: 11 }, () => []);
      for (let i = 0; i < dotCount; i++) buckets[zPrio[cats[i]] || 0].push(i);
      galaxyDrawOrder = new Int32Array(dotCount);
      let cur = 0;
      for (const b of buckets) for (let k = 0; k < b.length; k++) galaxyDrawOrder[cur++] = b[k];

      syncBackAtlasLinks();
      rebuildForceGraph(prevPosById.size === 0 ? 0.9 : 0.16);

      if (statusEl && payload.is_full) {
        statusEl.textContent = `${fmt(dotCount)} circular nodes · ${fmt(Math.round(eArr.length / 3))} relationships · 4 isolated rooms`;
      }

      if (preserveSelectedId && idToIdx.has(preserveSelectedId)) {
        selectedIdx = idToIdx.get(preserveSelectedId);
        inForceSet[selectedIdx] = 1;
        rebuildForceGraph(0.12);
        openEvidenceSidebar(selectedIdx);
        updateHighlightFocus(selectedIdx);
      } else {
        updateBadgeText();
      }
    }

    function dotVisible(idx) {
      const cat = cats[idx];
      if (!enabledCats[cat]) return false;
      if (activeZone >= 0 && zones[idx] !== activeZone) return false;
      if (layoutMode === "force" && !inForceSet[idx]) return false;
      return true;
    }

    function rebuildForceGraph(reheatAlpha) {
      forceNodes = [];
      for (let i = 0; i < dotCount; i++) {
        if (dotVisible(i)) forceNodes.push(i);
      }
      forceNodes.sort((a, b) => importances[a] - importances[b]);

      forceEdges = [];
      if (data && data.edges) {
        const eArr = data.edges;
        for (let e = 0; e < eArr.length; e += 3) {
          const rc = eArr[e + 2];
          if (!enabledEdges[rc]) continue;
          const u = eArr[e];
          const v = eArr[e + 1];
          if (inForceSet[u] && inForceSet[v] && dotVisible(u) && dotVisible(v)) {
            forceEdges.push(u, v, rc);
          }
        }
      }

      if (collapseBtn) collapseBtn.hidden = expandedByParent.size === 0;
      updateBadgeText();

      if (layoutMode === "force" && reheatAlpha > 0) {
        startSimulation(reheatAlpha);
      } else {
        scheduleDraw();
      }
    }

    function updateBadgeText() {
      if (!badgeEl || !data) return;
      if (layoutMode === "force") {
        const expCount = expandedByParent.size;
        badgeEl.textContent = `${fmt(forceNodes.length)} active circles${expCount > 0 ? ` (+${expCount} expanded)` : ""} · ${fmt(Math.round(forceEdges.length / 3))} edges · spread ${spreadMult.toFixed(2)}×${data.is_full ? "" : " (streaming 40k…)"}`;
      } else {
        badgeEl.textContent = `All ${fmt(dotCount)} circular tickets · ${fmt(Math.round((data.edges || []).length / 3))} topological edges`;
      }
    }

    // ---- Wide-Spread 4-Room Velocity-Verlet Force Physics Engine ----
    function forceRadiusWorld(idx) {
      const imp = importances[idx] || 4;
      const deg = adjCount[idx] || 0;
      return 22 + Math.min(58, Math.sqrt(deg) * 2.6 + imp * 1.15);
    }

    function stepForcePhysics() {
      const n = forceNodes.length;
      if (n === 0) return;

      // 1. Spatial-grid accelerated Coulomb Many-Body Repulsion + Wide Circle Separation strictly per Topological Room
      const CELL = 760;
      const COLS = 30;
      const ROWS = 20;
      const buckets = new Map();
      const cellMass = new Map();

      for (let k = 0; k < n; k++) {
        const i = forceNodes[k];
        const gx = Math.max(0, Math.min(COLS - 1, Math.floor(forceX[i] / CELL)));
        const gy = Math.max(0, Math.min(ROWS - 1, Math.floor(forceY[i] / CELL)));
        const key = gy * COLS + gx;
        let b = buckets.get(key);
        if (!b) {
          b = [];
          buckets.set(key, b);
        }
        b.push(i);

        const zIdx = zones[i];
        const massKey = zIdx * 10000 + key;
        let cm = cellMass.get(massKey);
        const m = 1 + (importances[i] || 4) * 0.16;
        if (!cm) cellMass.set(massKey, { wx: forceX[i] * m, wy: forceY[i] * m, m, gx, gy, zIdx });
        else {
          cm.wx += forceX[i] * m;
          cm.wy += forceY[i] * m;
          cm.m += m;
        }
      }

      const massCellsByZone = [[], [], [], []];
      for (const cm of cellMass.values()) {
        cm.cx = cm.wx / cm.m;
        cm.cy = cm.wy / cm.m;
        if (massCellsByZone[cm.zIdx]) massCellsByZone[cm.zIdx].push(cm);
      }

      const repulseStrength = 34000 * spreadMult * spreadMult * simAlpha;
      const minGapPad = 125 * spreadMult;

      for (let k = 0; k < n; k++) {
        const i = forceNodes[k];
        if (i === draggedNodeIdx) continue;
        const xi = forceX[i];
        const yi = forceY[i];
        const ri = forceRadiusWorld(i);
        const zi = zones[i];
        const gx = Math.max(0, Math.min(COLS - 1, Math.floor(xi / CELL)));
        const gy = Math.max(0, Math.min(ROWS - 1, Math.floor(yi / CELL)));

        let fxAcc = 0;
        let fyAcc = 0;

        // Exact pairwise Coulomb repulsion + generous circle separation in 3x3 local cells (2,280 x 2,280 world units)
        for (let dyCell = -1; dyCell <= 1; dyCell++) {
          const ny = gy + dyCell;
          if (ny < 0 || ny >= ROWS) continue;
          for (let dxCell = -1; dxCell <= 1; dxCell++) {
            const nx = gx + dxCell;
            if (nx < 0 || nx >= COLS) continue;
            const b = buckets.get(ny * COLS + nx);
            if (!b) continue;
            for (let m = 0; m < b.length; m++) {
              const j = b[m];
              if (i === j || zones[j] !== zi) continue;
              let dx = xi - forceX[j];
              let dy = yi - forceY[j];
              let d2 = dx * dx + dy * dy;
              if (d2 < 1) {
                dx = ((i * 73) % 13) - 6 || 1;
                dy = ((j * 37) % 13) - 6 || 1;
                d2 = dx * dx + dy * dy;
              }
              const rj = forceRadiusWorld(j);
              const minSep = ri + rj + minGapPad;
              if (d2 < minSep * minSep) {
                const dist = Math.sqrt(d2);
                const push = ((minSep - dist) / dist) * 0.42;
                fxAcc += dx * push;
                fyAcc += dy * push;
              }
              const charge = repulseStrength * (1 + (importances[j] || 4) * 0.08);
              const inv = charge / (d2 + 2400);
              fxAcc += dx * inv;
              fyAcc += dy * inv;
            }
          }
        }

        // Far-field monopole repulsion inside the same Topological Room so circles disperse wall-to-wall
        const zMassCells = massCellsByZone[zi] || [];
        for (let c = 0; c < zMassCells.length; c++) {
          const cm = zMassCells[c];
          if (Math.abs(cm.gx - gx) <= 1 && Math.abs(cm.gy - gy) <= 1) continue;
          const dx = xi - cm.cx;
          const dy = yi - cm.cy;
          const d2 = dx * dx + dy * dy + 6400;
          const inv = (repulseStrength * cm.m * 0.85) / d2;
          fxAcc += dx * inv;
          fyAcc += dy * inv;
        }

        // Gentle inward wall cushion inside the Zone Room so circles don't flatten along room borders
        const rb = roomBoundsForZone(zi);
        const cushion = 420;
        if (xi < rb.minX + cushion) fxAcc += ((rb.minX + cushion - xi) / cushion) * 28 * simAlpha;
        else if (xi > rb.maxX - cushion) fxAcc -= ((xi - (rb.maxX - cushion)) / cushion) * 28 * simAlpha;
        if (yi < rb.minY + cushion) fyAcc += ((rb.minY + cushion - yi) / cushion) * 28 * simAlpha;
        else if (yi > rb.maxY - cushion) fyAcc -= ((yi - (rb.maxY - cushion)) / cushion) * 28 * simAlpha;

        // Subtle topological sub-layer anchor so architectural ordering stays coherent without clumping
        fxAcc += (topoX[i] - xi) * 0.0085 * simAlpha;
        fyAcc += (topoY[i] - yi) * 0.011 * simAlpha;

        velX[i] = (velX[i] + fxAcc) * 0.6;
        velY[i] = (velY[i] + fyAcc) * 0.6;
      }

      // 2. Hooke Spring Link Tension along active edges (long rest distance; cross-room links gently tensioned)
      const baseLinkK = 0.075 * Math.max(0.24, simAlpha);
      for (let e = 0; e < forceEdges.length; e += 3) {
        const u = forceEdges[e];
        const v = forceEdges[e + 1];
        const rc = forceEdges[e + 2];
        const sameZone = zones[u] === zones[v];
        const linkK = sameZone ? baseLinkK : baseLinkK * 0.07;
        const dx = forceX[v] - forceX[u];
        const dy = forceY[v] - forceY[u];
        const dist = Math.sqrt(dx * dx + dy * dy) || 1;
        const ideal =
          forceRadiusWorld(u) +
          forceRadiusWorld(v) +
          (rc === 3 ? 490 : rc === 1 ? 420 : 360) * spreadMult;
        const delta = ((dist - ideal) / dist) * linkK;
        const degU = Math.max(1, adjCount[u]);
        const degV = Math.max(1, adjCount[v]);
        const biasU = degV / (degU + degV);
        const biasV = 1 - biasU;

        if (u !== draggedNodeIdx) {
          velX[u] += dx * delta * biasU;
          velY[u] += dy * delta * biasU;
        }
        if (v !== draggedNodeIdx) {
          velX[v] -= dx * delta * biasV;
          velY[v] -= dy * delta * biasV;
        }
      }

      // 3. Integrate & strictly confine every circle within its own Topological Group Room
      for (let k = 0; k < n; k++) {
        const i = forceNodes[k];
        if (i === draggedNodeIdx) continue;
        const vx = Math.max(-145, Math.min(145, velX[i]));
        const vy = Math.max(-145, Math.min(145, velY[i]));
        const [cx, cy] = clampToZoneRoom(i, forceX[i] + vx, forceY[i] + vy);
        forceX[i] = cx;
        forceY[i] = cy;
      }
    }

    function startSimulation(initialAlpha) {
      simAlpha = Math.max(simAlpha, initialAlpha);
      if (simLoopId) return;
      const tick = () => {
        if (layoutMode !== "force") {
          simLoopId = 0;
          return;
        }
        stepForcePhysics();
        draw();
        if (draggedNodeIdx < 0) {
          simAlpha *= 0.966;
        }
        if (simAlpha > 0.008 || draggedNodeIdx >= 0) {
          simLoopId = requestAnimationFrame(tick);
        } else {
          simLoopId = 0;
          simAlpha = 0;
        }
      };
      simLoopId = requestAnimationFrame(tick);
    }

    // ---- Double-Click Underlying Relationship Expansion ----
    function countHiddenNeighbors(idx) {
      if (idx < 0 || !data) return 0;
      const start = adjStart[idx];
      const cnt = adjCount[idx];
      let hidden = 0;
      for (let k = 0; k < cnt; k++) {
        const peer = adjPeer[start + k];
        if (!inForceSet[peer] && enabledCats[cats[peer]] && (activeZone < 0 || zones[peer] === activeZone)) {
          hidden++;
        }
      }
      return hidden;
    }

    function toggleExpandNode(idx) {
      if (idx < 0 || !data) return false;
      if (layoutMode !== "force") {
        frameNeighborhood(idx);
        return true;
      }

      const start = adjStart[idx];
      const cnt = adjCount[idx];
      const unexpanded = [];
      for (let k = 0; k < cnt; k++) {
        const peer = adjPeer[start + k];
        if (!inForceSet[peer] && enabledCats[cats[peer]]) {
          unexpanded.push(peer);
        }
      }

      if (unexpanded.length > 0) {
        unexpanded.sort((a, b) => importances[b] - importances[a] || cats[a] - cats[b]);
        const batch = unexpanded.slice(0, 28);
        const existing = expandedByParent.get(idx) || [];
        const px = forceX[idx];
        const py = forceY[idx];

        for (let k = 0; k < batch.length; k++) {
          const child = batch[k];
          inForceSet[child] = 1;
          const angle = (k / batch.length) * Math.PI * 2 + (idx % 7) * 0.4;
          const rad = (240 + (k % 3) * 95) * spreadMult;
          const baseX = zones[child] === zones[idx] ? px + Math.cos(angle) * rad : topoX[child];
          const baseY = zones[child] === zones[idx] ? py + Math.sin(angle) * rad : topoY[child];
          const [cx, cy] = clampToZoneRoom(child, baseX, baseY);
          forceX[child] = cx;
          forceY[child] = cy;
          velX[child] = Math.cos(angle) * 20;
          velY[child] = Math.sin(angle) * 20;
          existing.push(child);
        }
        expandedByParent.set(idx, existing);
        rebuildForceGraph(0.65);
        if (selectedIdx === idx) openEvidenceSidebar(idx);
        updateHighlightFocus(idx);
        return true;
      }

      const spawned = expandedByParent.get(idx);
      if (spawned && spawned.length > 0) {
        for (const child of spawned) {
          if (!isSeed[child] && child !== selectedIdx) {
            inForceSet[child] = 0;
          }
        }
        expandedByParent.delete(idx);
        rebuildForceGraph(0.45);
        if (selectedIdx === idx) openEvidenceSidebar(idx);
        updateHighlightFocus(idx);
        return true;
      }

      return false;
    }

    function collapseAllExpansions() {
      for (const spawned of expandedByParent.values()) {
        for (const child of spawned) {
          if (!isSeed[child] && child !== selectedIdx) inForceSet[child] = 0;
        }
      }
      expandedByParent.clear();
      rebuildForceGraph(0.5);
      if (selectedIdx >= 0) openEvidenceSidebar(selectedIdx);
    }

    // ---- Camera Sizing & Coordinate Projections ----
    function measureAndFit(resetCam) {
      const vpRect = (viewportEl || canvas).getBoundingClientRect();
      const canvasRect = canvas.getBoundingClientRect();
      const nextW = Math.max(280, Math.round(vpRect.width || 1120));
      const nextH = Math.max(420, Math.round(canvasRect.height || (nextW < 640 ? 480 : 680)));
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      cssW = nextW;
      cssH = nextH;
      const bw = Math.round(cssW * dpr);
      const bh = Math.round(cssH * dpr);
      if (canvas.width !== bw) canvas.width = bw;
      if (canvas.height !== bh) canvas.height = bh;

      const worldW = (data && data.width) || 22000;
      const worldH = (data && data.height) || 14400;
      minScale = Math.min(cssW / (worldW * 1.03), cssH / (worldH * 1.04));

      if (resetCam || !cameraInitialized) {
        cameraInitialized = true;
        fitZoneCamera(activeZone, false);
      } else {
        scheduleDraw();
      }
    }

    function fitBoxCamera(x0, x1, y0, y1, animate) {
      const tx = (x0 + x1) * 0.5;
      const ty = (y0 + y1) * 0.5;
      const spanW = Math.max(1400, x1 - x0);
      const spanH = Math.max(900, y1 - y0);
      const ts = Math.max(minScale * 0.96, Math.min(maxScale, Math.min((cssW * 0.94) / spanW, (cssH * 0.92) / spanH)));
      if (animate) animateCameraTo(tx, ty, ts);
      else {
        camX = tx;
        camY = ty;
        camScale = ts;
        scheduleDraw();
      }
    }

    function fitZoneCamera(zoneIdx, animate) {
      const worldW = (data && data.width) || 22000;
      const worldH = (data && data.height) || 14400;
      let x0 = 140;
      let x1 = worldW - 140;
      let y0 = 140;
      let y1 = worldH - 140;

      if (zoneIdx >= 0 && data && data.zones && data.zones[zoneIdx]) {
        const z = data.zones[zoneIdx];
        x0 = Math.max(0, z.x0 - 220);
        x1 = Math.min(worldW, z.x1 + 220);
        y0 = Math.max(0, z.y0 - 220);
        y1 = Math.min(worldH, z.y1 + 220);
      }
      fitBoxCamera(x0, x1, y0, y1, animate);
    }

    function animateCameraTo(tx, ty, ts) {
      if (camAnimId) cancelAnimationFrame(camAnimId);
      const sx = camX;
      const sy = camY;
      const ss = camScale;
      const t0 = performance.now();
      const dur = 320;
      const step = (now) => {
        const p = Math.min(1, (now - t0) / dur);
        const ease = 1 - Math.pow(1 - p, 3);
        camX = sx + (tx - sx) * ease;
        camY = sy + (ty - sy) * ease;
        camScale = ss + (ts - ss) * ease;
        draw();
        if (p < 1) camAnimId = requestAnimationFrame(step);
        else camAnimId = 0;
      };
      camAnimId = requestAnimationFrame(step);
    }

    function frameNeighborhood(idx) {
      if (idx < 0 || !data) return;
      const cx = curX(idx);
      const cy = curY(idx);
      const zi = zones[idx];
      let maxDx = 580;
      let maxDy = 400;
      const start = adjStart[idx];
      const cnt = adjCount[idx];
      for (let k = 0; k < cnt; k++) {
        const p = adjPeer[start + k];
        if (!dotVisible(p) || zones[p] !== zi) continue;
        const dx = Math.abs(curX(p) - cx);
        const dy = Math.abs(curY(p) - cy);
        if (dx > maxDx) maxDx = dx;
        if (dy > maxDy) maxDy = dy;
      }
      const spanX = Math.max(1200, Math.min(9200, maxDx * 2 + 800));
      const spanY = Math.max(820, Math.min(5800, maxDy * 2 + 620));
      const ts = Math.max(minScale * 1.8, Math.min(maxScale * 0.72, Math.min((cssW * 0.82) / spanX, (cssH * 0.82) / spanY)));
      animateCameraTo(cx, cy, ts);
    }

    function worldToScreenX(wx) {
      return (wx - camX) * camScale + cssW * 0.5;
    }
    function worldToScreenY(wy) {
      return (wy - camY) * camScale + cssH * 0.5;
    }
    function screenToWorldX(sx) {
      return (sx - cssW * 0.5) / camScale + camX;
    }
    function screenToWorldY(sy) {
      return (sy - cssH * 0.5) / camScale + camY;
    }

    function colorForNode(idx) {
      if (colorMode === "perimeter") {
        return zoneAccentColor(zones[idx]);
      }
      const cat = cats[idx];
      if (cat === 0) return palette.proof;
      if (cat === 1) return palette.impl;
      if (cat === 2) return palette.qOpen;
      if (cat === 3) return palette.qAns;
      if (cat === 4) return palette.bad;
      if (cat === 5) return palette.accent;
      if (cat === 6) return palette.muted;
      if (cat === 7) return palette.good;
      if (cat === 8) return palette.graphic;
      if (cat === 9) return palette.accent;
      if (cat === 10) {
        const role = sevs[idx];
        if (role === 1) return palette.agentFinder;
        if (role === 3) return palette.agentImpl;
        return palette.agentVerifier;
      }
      return palette.ink;
    }

    function screenRadiusForNode(idx, isHighlighted) {
      if (layoutMode === "force") {
        const rPx = Math.max(4.4, Math.min(23, forceRadiusWorld(idx) * camScale * 1.65));
        return isHighlighted ? rPx * 1.2 : rPx;
      }
      const zoomBoost = Math.min(2.6, Math.max(0.86, Math.sqrt(camScale / Math.max(0.02, minScale)) * 0.92));
      const cat = cats[idx];
      const base =
        cat === 10
          ? 3.9
          : cat === 0 || cat === 1
            ? 3.8
            : cat === 4
              ? sevs[idx] >= 3
                ? 4.4
                : 3.6
              : cat === 5
                ? 3.0
                : cat === 9 || cat === 2
                  ? 2.4
                  : 1.85;
      return base * zoomBoost * (isHighlighted ? 1.35 : 1);
    }

    function scheduleDraw() {
      if (rafPending || simLoopId) return;
      rafPending = true;
      requestAnimationFrame(() => {
        rafPending = false;
        draw();
      });
    }

    // ---- Hover Tooltip & Highlight Focus ----
    function updateHighlightFocus(idx) {
      if (activeFocusIdx >= 0 && activeFocusIdx < dotCount) {
        neighborMask[activeFocusIdx] = 0;
        for (let k = 0; k < activeFocusNeighbors.length; k++) {
          neighborMask[activeFocusNeighbors[k].peer] = 0;
        }
      }
      activeFocusIdx = idx;
      activeFocusNeighbors = [];

      if (idx >= 0 && data) {
        neighborMask[idx] = 2;
        const start = adjStart[idx];
        const cnt = adjCount[idx];
        for (let k = 0; k < cnt; k++) {
          const peer = adjPeer[start + k];
          const rel = adjRel[start + k];
          if (!enabledEdges[rel]) continue;
          neighborMask[peer] = 1;
          activeFocusNeighbors.push({ peer, rel });
        }
      }
      scheduleDraw();
    }

    function describeCategoryAndRole(d) {
      const cat = d[1];
      const sevOrRole = d[6];
      if (cat === 10) return AGENT_ROLE_LABELS[sevOrRole] || "Swarm Agent";
      const base = CAT_LABELS[cat] || "Record";
      const sev = cat >= 4 && cat <= 6 && sevOrRole > 0 ? ` · ${SEV_NAMES[sevOrRole]}` : "";
      return `${base}${sev}`;
    }

    function showHoverHud(idx) {
      if (!data || idx < 0) {
        hudEl.hidden = true;
        return;
      }
      const d = data.dots[idx];
      const id = d[0];
      const cat = d[1];
      const zInfo = data.zones[d[2]];
      const subInfo = data.sublayers[d[3]];
      const conf = confidences[idx];
      const agentsStr = d[13] || "";
      const summaryStr = d[14] || "";
      const totalDeg = adjCount[idx] || 0;
      const hiddenCnt = layoutMode === "force" ? countHiddenNeighbors(idx) : 0;

      if (hudZoneEl) {
        hudZoneEl.textContent = `${zInfo ? `Zone ${zInfo.order}: ${zInfo.short_title}` : ""}${subInfo ? ` · ${subInfo.short_title}` : ""}`;
      }
      if (hudCatEl) {
        hudCatEl.textContent = describeCategoryAndRole(d);
        hudCatEl.className = `tag ac-hud-cat${cat === 4 ? " tag-bad" : cat === 7 ? " tag-good" : cat === 5 || cat === 10 ? " tag-state" : ""}`;
      }
      if (hudConfEl) {
        if (conf >= 0) {
          hudConfEl.hidden = false;
          hudConfEl.textContent = `${conf}% confidence`;
        } else {
          hudConfEl.hidden = true;
        }
      }
      if (hudIdEl) hudIdEl.textContent = id;
      if (hudPinEl) hudPinEl.textContent = d[10] ? `· ${d[10]}` : "";
      if (hudTitleEl) hudTitleEl.textContent = d[8] || id;

      if (hudSummaryEl) {
        if (summaryStr) {
          hudSummaryEl.hidden = false;
          hudSummaryEl.textContent = summaryStr;
        } else {
          hudSummaryEl.hidden = true;
        }
      }
      if (hudAgentsEl) {
        if (agentsStr) {
          hudAgentsEl.hidden = false;
          hudAgentsEl.textContent = `Agents: ${agentsStr}`;
        } else {
          hudAgentsEl.hidden = true;
        }
      }
      if (hudHintEl) {
        const expText = hiddenCnt > 0 ? ` (+${fmt(hiddenCnt)} expandable on double-click)` : "";
        hudHintEl.textContent = `${fmt(totalDeg)} relationships${expText} · Click for evidence sidebar`;
      }
      hudEl.hidden = false;
    }

    // ---- Detailed Supporting Evidence Sidebar (Single-Click) ----
    function openEvidenceSidebar(idx) {
      if (!data || idx < 0) {
        closeEvidenceSidebar();
        return;
      }
      selectedIdx = idx;
      const d = data.dots[idx];
      const id = d[0];
      const cat = d[1];
      const zInfo = data.zones[d[2]];
      const subInfo = data.sublayers[d[3]];
      const stName = (data.states && data.states[d[7]]) || "";
      const href = decodeHref(id, d[9]);
      const pin = d[10] || "";
      const conf = confidences[idx];
      const agentsStr = d[13] || "";
      const evidenceStr = d[14] || d[8] || "";
      const totalDeg = adjCount[idx] || 0;
      const hiddenCnt = layoutMode === "force" ? countHiddenNeighbors(idx) : 0;

      workbenchEl.classList.add("has-sidebar");
      sidebarEl.hidden = false;

      if (sbZoneEl) {
        sbZoneEl.textContent = `${zInfo ? `${zInfo.perimeter === "core" ? "Core" : "Auxiliary"} · ${zInfo.short_title}` : ""}${subInfo ? ` · ${subInfo.short_title}` : ""}`;
      }
      if (sbIdEl) sbIdEl.textContent = id;
      if (sbStatusEl) {
        sbStatusEl.textContent = `${describeCategoryAndRole(d)}${stName && cat !== 10 ? ` (${stName})` : ""}`;
        sbStatusEl.className = `tag${cat === 4 ? " tag-bad" : cat === 7 ? " tag-good" : " tag-state"}`;
      }
      if (sbConfEl) {
        if (conf >= 0) {
          sbConfEl.hidden = false;
          sbConfEl.textContent = `${conf}% confidence`;
        } else {
          sbConfEl.hidden = true;
        }
      }
      if (sbDegreeEl) sbDegreeEl.textContent = `${fmt(totalDeg)} links`;
      if (sbTitleEl) sbTitleEl.textContent = d[8] || id;

      if (sbPinEl) {
        if (pin) {
          sbPinEl.hidden = false;
          sbPinEl.textContent = pin;
        } else {
          sbPinEl.hidden = true;
        }
      }
      if (sbEvidenceEl) sbEvidenceEl.textContent = evidenceStr;

      if (sbAgentsBlock && sbAgentsEl) {
        if (agentsStr) {
          sbAgentsBlock.hidden = false;
          sbAgentsEl.textContent = agentsStr;
        } else {
          sbAgentsBlock.hidden = true;
        }
      }

      if (sbOpenEl) {
        sbOpenEl.setAttribute("href", href);
        sbOpenEl.textContent = `Open ${id} →`;
      }

      if (sbExpandBtn) {
        if (layoutMode !== "force") {
          sbExpandBtn.hidden = true;
        } else if (hiddenCnt > 0) {
          sbExpandBtn.hidden = false;
          sbExpandBtn.textContent = `Expand +${fmt(hiddenCnt)} underlying`;
        } else if (expandedByParent.has(idx)) {
          sbExpandBtn.hidden = false;
          sbExpandBtn.textContent = "Collapse expanded";
        } else {
          sbExpandBtn.hidden = true;
        }
      }

      if (sbRelsEl) {
        sbRelsEl.replaceChildren();
        const groups = [[], [], [], []];
        const start = adjStart[idx];
        const cnt = adjCount[idx];
        for (let k = 0; k < cnt; k++) {
          const peer = adjPeer[start + k];
          const rel = adjRel[start + k];
          groups[rel].push(peer);
        }

        for (const relOrder of [3, 2, 1, 0]) {
          const list = groups[relOrder];
          if (!list.length) continue;
          list.sort((a, b) => importances[b] - importances[a] || a - b);

          const wrap = document.createElement("div");
          wrap.className = "ag-rel-group";
          const h4 = document.createElement("h4");
          h4.className = "ag-rel-heading";
          h4.textContent = `${EDGE_GROUP_NAMES[relOrder]} (${fmt(list.length)})`;
          wrap.append(h4);

          const ul = document.createElement("ul");
          ul.className = "ag-rel-list";
          for (const peer of list.slice(0, 14)) {
            const pd = data.dots[peer];
            const li = document.createElement("li");
            li.className = "ag-rel-item";

            const focusBtn = document.createElement("button");
            focusBtn.type = "button";
            focusBtn.className = "ag-rel-focus";
            const idSpan = document.createElement("span");
            idSpan.className = "ag-rel-id mono";
            idSpan.textContent = pd[0];
            const badgeSpan = document.createElement("span");
            badgeSpan.className = "ag-rel-badge mono";
            badgeSpan.textContent = CAT_LABELS[pd[1]] || "";
            const titleSpan = document.createElement("span");
            titleSpan.className = "ag-rel-title";
            titleSpan.textContent = pd[8];
            focusBtn.append(idSpan, badgeSpan, titleSpan);

            focusBtn.addEventListener("click", () => {
              if (activeZone >= 0 && activeZone !== pd[2]) {
                activeZone = -1;
                for (const zb of zoneBtns) {
                  zb.setAttribute("aria-pressed", zb.getAttribute("data-ac-zone") === "-1" ? "true" : "false");
                }
                syncBackAtlasLinks();
              }
              if (layoutMode === "force" && !inForceSet[peer]) {
                inForceSet[peer] = 1;
                const rawX = zones[peer] === zones[idx] ? forceX[idx] + 240 : topoX[peer];
                const rawY = zones[peer] === zones[idx] ? forceY[idx] + 80 : topoY[peer];
                const [cx, cy] = clampToZoneRoom(peer, rawX, rawY);
                forceX[peer] = cx;
                forceY[peer] = cy;
                rebuildForceGraph(0.35);
              }
              openEvidenceSidebar(peer);
              updateHighlightFocus(peer);
              animateCameraTo(curX(peer), curY(peer), Math.max(camScale, minScale * 3.0));
            });

            const openLink = document.createElement("a");
            openLink.className = "ag-rel-open mono";
            openLink.href = decodeHref(pd[0], pd[9]);
            openLink.textContent = "→";
            openLink.setAttribute("aria-label", `Open ${pd[0]}`);

            li.append(focusBtn, openLink);
            ul.append(li);
          }
          wrap.append(ul);
          sbRelsEl.append(wrap);
        }
      }

      requestAnimationFrame(() => measureAndFit(false));
    }

    function closeEvidenceSidebar() {
      selectedIdx = -1;
      sidebarEl.hidden = true;
      workbenchEl.classList.remove("has-sidebar");
      updateHighlightFocus(hoveredIdx);
      requestAnimationFrame(() => measureAndFit(false));
    }

    // ---- Hit-Testing ----
    function findNearestNode(sx, sy) {
      if (!data || !dotCount) return -1;
      if (layoutMode === "force") {
        let best = -1;
        let bestD2 = Infinity;
        for (let k = forceNodes.length - 1; k >= 0; k--) {
          const i = forceNodes[k];
          const dx = worldToScreenX(forceX[i]) - sx;
          const dy = worldToScreenY(forceY[i]) - sy;
          const hitR = Math.max(12, screenRadiusForNode(i, false) + 5);
          const d2 = dx * dx + dy * dy;
          if (d2 <= hitR * hitR && d2 < bestD2) {
            bestD2 = d2;
            best = i;
          }
        }
        return best;
      }

      const wx = screenToWorldX(sx);
      const wy = screenToWorldY(sy);
      const w = data.width || 22000;
      const h = data.height || 14400;
      const hitPx = 15;
      const wr = hitPx / camScale;
      const cw = w / GRID_COLS;
      const ch = h / GRID_ROWS;
      const gx0 = Math.max(0, Math.floor((wx - wr) / cw));
      const gx1 = Math.min(GRID_COLS - 1, Math.floor((wx + wr) / cw));
      const gy0 = Math.max(0, Math.floor((wy - wr) / ch));
      const gy1 = Math.min(GRID_ROWS - 1, Math.floor((wy + wr) / ch));

      let bestIdx = -1;
      let bestScore = hitPx * hitPx;
      for (let gy = gy0; gy <= gy1; gy++) {
        const ro = gy * GRID_COLS;
        for (let gx = gx0; gx <= gx1; gx++) {
          const b = galaxyGrid[ro + gx];
          for (let k = 0; k < b.length; k++) {
            const idx = b[k];
            if (!dotVisible(idx)) continue;
            const dx = (topoX[idx] - wx) * camScale;
            const dy = (topoY[idx] - wy) * camScale;
            const d2 = dx * dx + dy * dy;
            if (d2 > hitPx * hitPx) continue;
            const cat = cats[idx];
            const bonus = cat === 4 || cat === 10 ? 0.6 : cat === 0 || cat === 1 || cat === 5 ? 0.76 : 1;
            const score = d2 * bonus;
            if (score < bestScore) {
              bestScore = score;
              bestIdx = idx;
            }
          }
        }
      }
      return bestIdx;
    }

    // ---- Canvas Rendering (All Nodes Strictly Circles, 4 Distinct Topological Rooms) ----
    function drawPillLabel(text, sx, sy, borderCol) {
      ctx.font = '600 11px "IBM Plex Mono", ui-monospace, monospace';
      const padX = 5;
      const tw = ctx.measureText(text).width;
      const bx = Math.round(sx + 8);
      const by = Math.round(sy - 9);
      const bw = Math.round(tw + padX * 2);
      const bh = 17;
      ctx.fillStyle = palette.pillBg;
      ctx.fillRect(bx, by, bw, bh);
      ctx.strokeStyle = borderCol || palette.lineStrong;
      ctx.lineWidth = 1;
      ctx.strokeRect(bx + 0.5, by + 0.5, bw - 1, bh - 1);
      ctx.fillStyle = palette.ink;
      ctx.textBaseline = "middle";
      ctx.textAlign = "left";
      ctx.fillText(text, bx + padX, by + bh * 0.5 + 0.5);
    }

    function drawTerritoryBackdrop() {
      if (!data || !data.zones) return;

      // 1. Draw the 4 Main Topological Rooms (2x2 Distinct Quadrants)
      for (const z of data.zones) {
        if (activeZone >= 0 && z.idx !== activeZone) continue;
        const zx0 = typeof z.x0 === "number" ? z.x0 : 200;
        const zx1 = typeof z.x1 === "number" ? z.x1 : (data.width || 22000) - 200;
        const sx0 = worldToScreenX(zx0);
        const sx1 = worldToScreenX(zx1);
        const sy0 = worldToScreenY(z.y0);
        const sy1 = worldToScreenY(z.y1);
        if (sx1 < -20 || sx0 > cssW + 20 || sy1 < -20 || sy0 > cssH + 20) continue;

        const sw = sx1 - sx0;
        const sh = sy1 - sy0;
        const zCol = zoneAccentColor(z.idx);
        const isCore = z.perimeter === "core";

        // Room interior surface
        ctx.fillStyle = isCore ? palette.roomCoreBg : palette.roomAuxBg;
        ctx.fillRect(sx0, sy0, sw, sh);

        // Outer Isolation Boundary moat around Zone 4 (Auxiliary Applications)
        if (!isCore && activeZone === -1) {
          const moatPad = Math.max(8, 260 * camScale);
          ctx.save();
          ctx.strokeStyle = palette.accent;
          ctx.lineWidth = 1.8;
          ctx.setLineDash([9, 6]);
          ctx.strokeRect(sx0 - moatPad, sy0 - moatPad, sw + moatPad * 2, sh + moatPad * 2);
          ctx.setLineDash([]);

          if (sw > 220 && sy0 - moatPad > 12 && sy0 - moatPad < cssH - 18) {
            const isoTag = "ISOLATION BOUNDARY · OUTSIDE CORE SECURITY PERIMETER";
            ctx.font = '600 10.5px "IBM Plex Mono", ui-monospace, monospace';
            const tw = Math.min(sw - 16, ctx.measureText(isoTag).width + 18);
            const bx = sx0 + (sw - tw) * 0.5;
            const by = sy0 - moatPad - 9;
            ctx.fillStyle = palette.panel;
            ctx.fillRect(bx, by, tw, 18);
            ctx.strokeStyle = palette.accent;
            ctx.lineWidth = 1;
            ctx.strokeRect(bx + 0.5, by + 0.5, tw - 1, 17);
            ctx.fillStyle = palette.accent;
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(isoTag, bx + tw * 0.5, by + 9.5);
          }
          ctx.restore();
        }

        // Crisp 2D Room Border + Colored Top Architectural Accent Bar
        ctx.save();
        ctx.strokeStyle = zCol;
        ctx.globalAlpha = isCore ? 0.62 : 0.72;
        ctx.lineWidth = 1.75;
        ctx.strokeRect(Math.round(sx0) + 0.5, Math.round(sy0) + 0.5, Math.round(sw) - 1, Math.round(sh) - 1);
        ctx.globalAlpha = 0.88;
        ctx.fillStyle = zCol;
        ctx.fillRect(sx0, sy0, sw, Math.min(5, Math.max(3, sh * 0.015)));
        ctx.restore();

        // Sub-layer Architectural Tiles inside the Room
        if (data.sublayers && sh > 130 && sw > 180) {
          for (const sb of data.sublayers) {
            if (sb.zone_idx !== z.idx) continue;
            const sbx0 = worldToScreenX(typeof sb.x0 === "number" ? sb.x0 : zx0 + 180);
            const sbx1 = worldToScreenX(typeof sb.x1 === "number" ? sb.x1 : zx1 - 180);
            const sby0 = worldToScreenY(sb.y0);
            const sby1 = worldToScreenY(sb.y1);
            if (sby1 < 0 || sby0 > cssH || sbx1 < 0 || sbx0 > cssW) continue;
            const sbH = sby1 - sby0;
            const sbW = sbx1 - sbx0;
            if (sbH < 32) continue;

            ctx.save();
            ctx.strokeStyle = palette.line;
            ctx.lineWidth = 1;
            ctx.setLineDash([4, 4]);
            ctx.strokeRect(Math.round(sbx0) + 0.5, Math.round(sby0) + 0.5, Math.round(sbW) - 1, Math.round(sbH) - 1);
            ctx.setLineDash([]);

            const lx = Math.max(10, sbx0 + 8);
            const ly = Math.max(34, sby0 + 12);
            if (ly < sby1 - 12 && lx < sbx1 - 110) {
              ctx.font = '500 10.5px "IBM Plex Mono", ui-monospace, monospace';
              ctx.fillStyle = palette.muted;
              ctx.textAlign = "left";
              ctx.textBaseline = "middle";
              ctx.fillText(`↳ ${sb.short_title.toUpperCase()} (${fmt(sb.dot_count)})`, lx, ly);
            }
            ctx.restore();
          }
        }

        // Bold Room Header Banner (sticks cleanly inside visible top of the room when zoomed in!)
        if (sh > 36 && sw > 120) {
          const visLeft = Math.max(6, sx0 + 6);
          const visRight = Math.min(cssW - 6, sx1 - 6);
          const visW = visRight - visLeft;
          const bannerY = Math.max(8, Math.min(sy1 - 30, sy0 + 8));

          if (visW > 110 && bannerY >= sy0 + 4 && bannerY <= cssH - 26) {
            ctx.save();
            ctx.fillStyle = palette.roomHeaderBg;
            ctx.fillRect(visLeft, bannerY, visW, 24);
            ctx.strokeStyle = zCol;
            ctx.lineWidth = 1.2;
            ctx.strokeRect(visLeft + 0.5, bannerY + 0.5, visW - 1, 23);

            // Colored circular zone badge dot inside header
            ctx.fillStyle = zCol;
            ctx.beginPath();
            ctx.arc(visLeft + 13, bannerY + 12, 4.5, 0, Math.PI * 2);
            ctx.fill();

            ctx.font = '600 11.5px "IBM Plex Mono", ui-monospace, monospace';
            ctx.fillStyle = palette.ink;
            ctx.textAlign = "left";
            ctx.textBaseline = "middle";
            const perimTag = isCore ? "CORE PERIMETER" : "AUXILIARY · ISOLATED";
            const fullHeader = `GROUP ${z.order} · ${z.title.toUpperCase()}`;
            const shortHeader = `${z.order}. ${z.short_title.toUpperCase()}`;
            const titleText = visW > 460 ? fullHeader : shortHeader;
            ctx.fillText(titleText, visLeft + 24, bannerY + 12.5);

            if (visW > 330) {
              ctx.font = '600 10.5px "IBM Plex Mono", ui-monospace, monospace';
              ctx.fillStyle = zCol;
              ctx.textAlign = "right";
              ctx.fillText(`${perimTag} · ${fmt(z.dot_count)} NODES`, visRight - 10, bannerY + 12.5);
            }
            ctx.restore();
          }
        }

        // Topological left-to-right stage markers inside each room in Galaxy 40k view
        if (layoutMode === "galaxy" && sw > 420 && sy0 + 42 > 8 && sy0 + 42 < cssH - 16) {
          ctx.save();
          ctx.font = '600 9.5px "IBM Plex Mono", ui-monospace, monospace';
          ctx.fillStyle = palette.muted;
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          const innerX0 = zx0 + 180;
          const innerW = zx1 - zx0 - 360;
          for (const stg of STAGE_FRAC_HEADERS) {
            const stgSx = worldToScreenX(innerX0 + innerW * stg.frac);
            if (stgSx > sx0 + 45 && stgSx < sx1 - 45 && stgSx > 30 && stgSx < cssW - 30) {
              ctx.fillText(stg.label, stgSx, sy0 + 40);
            }
          }
          ctx.restore();
        }
      }
    }

    function drawForceNetwork() {
      const hasFocus = activeFocusIdx >= 0;

      // 1. Draw Semantic Spring Edges (Dependencies, Reviews/Agents, Confirmations, Contradictions)
      for (const rcPass of [0, 1, 2, 3]) {
        if (!enabledEdges[rcPass]) continue;
        ctx.save();
        ctx.strokeStyle =
          rcPass === 3
            ? palette.edgeContra
            : rcPass === 2
              ? palette.edgeConf
              : rcPass === 1
                ? palette.edgeRev
                : palette.edgeDep;
        ctx.lineWidth = rcPass === 3 ? 1.7 : rcPass === 2 ? 1.35 : 1.05;
        if (rcPass === 3) ctx.setLineDash([6, 4]);
        if (hasFocus) ctx.globalAlpha = 0.2;

        ctx.beginPath();
        for (let e = 0; e < forceEdges.length; e += 3) {
          if (forceEdges[e + 2] !== rcPass) continue;
          const u = forceEdges[e];
          const v = forceEdges[e + 1];
          const x1 = worldToScreenX(forceX[u]);
          const y1 = worldToScreenY(forceY[u]);
          const x2 = worldToScreenX(forceX[v]);
          const y2 = worldToScreenY(forceY[v]);
          if ((x1 < -60 && x2 < -60) || (x1 > cssW + 60 && x2 > cssW + 60)) continue;
          if ((y1 < -60 && y2 < -60) || (y1 > cssH + 60 && y2 > cssH + 60)) continue;
          ctx.moveTo(x1, y1);
          ctx.lineTo(x2, y2);
        }
        ctx.stroke();
        ctx.restore();
      }

      // 2. Draw ALL Force Nodes Strictly as Circles (ctx.arc only — zero squares, hexagons, or diamonds)
      const labelCandidates = [];
      for (let k = 0; k < forceNodes.length; k++) {
        const i = forceNodes[k];
        const sx = worldToScreenX(forceX[i]);
        const sy = worldToScreenY(forceY[i]);
        if (sx < -32 || sx > cssW + 32 || sy < -32 || sy > cssH + 32) continue;

        const mask = neighborMask[i];
        ctx.globalAlpha = hasFocus && mask === 0 ? palette.dimAlpha : 1;

        const cat = cats[i];
        const col = colorForNode(i);
        const r = screenRadiusForNode(i, mask > 0);
        const hiddenCnt = countHiddenNeighbors(i);

        // Soft circular glow halo on hubs, agents, proofs, implementations & accepted findings
        if (r >= 6.8 && (!hasFocus || mask > 0)) {
          ctx.save();
          ctx.fillStyle = col;
          ctx.globalAlpha = mask > 0 ? 0.25 : 0.14;
          ctx.beginPath();
          ctx.arc(sx, sy, r + 5, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        }

        // Circular dashed orbit ring when node holds unexpanded underlying relationships (+N on double-click)
        if (hiddenCnt > 0 && r >= 5.2 && (!hasFocus || mask > 0)) {
          ctx.save();
          ctx.strokeStyle = col;
          ctx.lineWidth = 1.15;
          ctx.globalAlpha = mask > 0 ? 0.92 : 0.58;
          ctx.setLineDash([3, 2.5]);
          ctx.beginPath();
          ctx.arc(sx, sy, r + 2.8, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }

        if (cat === 5 || cat === 6) {
          // Under-review / Closed finding: High-contrast circular ring with circular bullseye dot
          ctx.fillStyle = palette.paper;
          ctx.beginPath();
          ctx.arc(sx, sy, r, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = col;
          ctx.lineWidth = cat === 5 ? 2.2 : 1.45;
          ctx.stroke();
          if (cat === 5) {
            ctx.fillStyle = col;
            ctx.beginPath();
            ctx.arc(sx, sy, r * 0.46, 0, Math.PI * 2);
            ctx.fill();
          }
        } else {
          // Pure circular node for Swarm Agents, Proofs & Papers, Implementations, Findings, Questions, Holds, Reviews & Leads
          ctx.fillStyle = col;
          ctx.beginPath();
          ctx.arc(sx, sy, r, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = palette.paper;
          ctx.lineWidth = r >= 6 ? 1.45 : 1.0;
          ctx.stroke();

          // Subtle inner concentric circle ring on primary structural hubs (Agents, Proofs, Implementations)
          if ((cat === 10 || cat === 0 || cat === 1) && r >= 7.2) {
            ctx.save();
            ctx.strokeStyle = palette.paper;
            ctx.globalAlpha *= 0.48;
            ctx.lineWidth = 1.05;
            ctx.beginPath();
            ctx.arc(sx, sy, r * 0.58, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();
          }
        }

        if (!hasFocus && (r >= 9.0 || (camScale >= minScale * 1.9 && r >= 6.2))) {
          labelCandidates.push({ i, sx, sy, r, imp: importances[i] });
        }
      }
      ctx.globalAlpha = 1;

      // 3. Collision-free Hub Labels in Force Mode
      if (!hasFocus && labelCandidates.length > 0) {
        labelCandidates.sort((a, b) => b.imp - a.imp);
        const placedBoxes = [];
        for (let k = 0; k < labelCandidates.length && placedBoxes.length < 40; k++) {
          const cand = labelCandidates[k];
          const rawLabel = data.dots[cand.i][0].replace(/^AGT-/, "@");
          const lx = cand.sx + cand.r + 5;
          const ly = cand.sy;
          if (lx < 14 || lx > cssW - 115 || ly < 36 || ly > cssH - 18) continue;
          const approxW = rawLabel.length * 7 + 14;
          let collides = false;
          for (let b = 0; b < placedBoxes.length; b++) {
            const box = placedBoxes[b];
            if (Math.abs(lx - box.x) < (approxW + box.w) * 0.58 && Math.abs(ly - box.y) < 21) {
              collides = true;
              break;
            }
          }
          if (!collides) {
            placedBoxes.push({ x: lx, y: ly, w: approxW });
            drawPillLabel(rawLabel, cand.sx + cand.r - 3, cand.sy, colorForNode(cand.i));
          }
        }
      }
    }

    function drawGalaxy40k() {
      const hasFocus = activeFocusIdx >= 0;

      // Batched 100k semantic edges
      if (data.edges && data.edges.length > 0) {
        const eArr = data.edges;
        const stride = camScale < minScale * 1.4 && eArr.length / 3 > 28000 ? 2 : 1;
        ctx.lineWidth = Math.min(1.2, Math.max(0.55, camScale * 4.2));
        if (hasFocus) ctx.globalAlpha = 0.2;

        for (const [rcSet, strokeCol] of [
          [[0, 1], palette.galaxyDep],
          [[2], palette.galaxyConf],
          [[3], palette.galaxyContra],
        ]) {
          const allowed = rcSet.filter((r) => enabledEdges[r]);
          if (!allowed.length) continue;
          ctx.strokeStyle = strokeCol;
          ctx.beginPath();
          let segs = 0;
          for (let e = 0; e < eArr.length; e += 3 * stride) {
            const rc = eArr[e + 2];
            if (!allowed.includes(rc)) continue;
            const u = eArr[e];
            const v = eArr[e + 1];
            if (!dotVisible(u) || !dotVisible(v)) continue;
            const x1 = worldToScreenX(topoX[u]);
            const y1 = worldToScreenY(topoY[u]);
            const x2 = worldToScreenX(topoX[v]);
            const y2 = worldToScreenY(topoY[v]);
            if ((x1 < -40 && x2 < -40) || (x1 > cssW + 40 && x2 > cssW + 40)) continue;
            if ((y1 < -40 && y2 < -40) || (y1 > cssH + 40 && y2 > cssH + 40)) continue;
            ctx.moveTo(x1, y1);
            ctx.lineTo(x2, y2);
            segs++;
            if (segs >= 5500) {
              ctx.stroke();
              ctx.beginPath();
              segs = 0;
            }
          }
          if (segs > 0) ctx.stroke();
        }
        ctx.globalAlpha = 1;
      }

      // All ~39,800 tickets rendered strictly as circles (ctx.arc only — zero squares!)
      const TWO_PI = Math.PI * 2;
      for (let ord = 0; ord < dotCount; ord++) {
        const i = galaxyDrawOrder[ord];
        if (!dotVisible(i)) continue;
        const sx = worldToScreenX(topoX[i]);
        const sy = worldToScreenY(topoY[i]);
        if (sx < -12 || sx > cssW + 12 || sy < -12 || sy > cssH + 12) continue;

        const mask = neighborMask[i];
        ctx.globalAlpha = hasFocus && mask === 0 ? palette.dimAlpha : 1;
        const cat = cats[i];
        const col = colorForNode(i);
        const r = Math.max(1.45, screenRadiusForNode(i, mask > 0));

        if (cat === 5 || cat === 6) {
          ctx.strokeStyle = col;
          ctx.lineWidth = 1.35;
          ctx.beginPath();
          ctx.arc(sx, sy, r, 0, TWO_PI);
          ctx.stroke();
        } else {
          ctx.fillStyle = col;
          ctx.beginPath();
          ctx.arc(sx, sy, r, 0, TWO_PI);
          ctx.fill();
        }
      }
      ctx.globalAlpha = 1;
    }

    function drawHighlightedNeighborhood() {
      if (activeFocusIdx < 0 || activeFocusIdx >= dotCount) return;
      const cx = worldToScreenX(curX(activeFocusIdx));
      const cy = worldToScreenY(curY(activeFocusIdx));

      let labeled = 0;
      for (let k = 0; k < activeFocusNeighbors.length; k++) {
        const { peer, rel } = activeFocusNeighbors[k];
        if (!dotVisible(peer)) continue;
        const px = worldToScreenX(curX(peer));
        const py = worldToScreenY(curY(peer));
        const mx = (cx + px) * 0.5;
        const arcLift = rel === 3 ? -Math.min(50, Math.max(15, Math.abs(px - cx) * 0.13)) : 0;

        ctx.save();
        ctx.strokeStyle =
          rel === 3 ? palette.bad : rel === 2 ? palette.good : rel === 1 ? palette.accent : palette.ink;
        ctx.lineWidth = rel === 3 ? 2.1 : 1.75;
        if (rel === 3) ctx.setLineDash([6, 4]);
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.quadraticCurveTo(mx, (cy + py) * 0.5 + arcLift, px, py);
        ctx.stroke();
        ctx.restore();

        const pCol = colorForNode(peer);
        const pr = Math.max(4.6, screenRadiusForNode(peer, true));
        ctx.fillStyle = pCol;
        ctx.beginPath();
        ctx.arc(px, py, pr, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = palette.paper;
        ctx.lineWidth = 1.4;
        ctx.stroke();

        if (labeled < 14 && px >= 8 && px <= cssW - 110 && py >= 20 && py <= cssH - 14) {
          drawPillLabel(data.dots[peer][0].replace(/^AGT-/, "@"), px + pr - 3, py, pCol);
          labeled++;
        }
      }

      const focusR = Math.max(6.2, screenRadiusForNode(activeFocusIdx, true));
      ctx.strokeStyle = palette.ink;
      ctx.lineWidth = 2.3;
      ctx.beginPath();
      ctx.arc(cx, cy, focusR + 4.5, 0, Math.PI * 2);
      ctx.stroke();

      ctx.fillStyle = colorForNode(activeFocusIdx);
      ctx.beginPath();
      ctx.arc(cx, cy, focusR, 0, Math.PI * 2);
      ctx.fill();

      if (cx >= 8 && cx <= cssW - 125 && cy >= 18 && cy <= cssH - 14) {
        drawPillLabel(data.dots[activeFocusIdx][0].replace(/^AGT-/, "@"), cx + focusR - 2, cy, palette.accent);
      }
    }

    function draw() {
      if (!data) return;
      ctx.save();
      ctx.scale(dpr, dpr);
      ctx.fillStyle = palette.paper;
      ctx.fillRect(0, 0, cssW, cssH);

      drawTerritoryBackdrop();

      if (layoutMode === "force") drawForceNetwork();
      else drawGalaxy40k();

      drawHighlightedNeighborhood();
      ctx.restore();
    }

    // ---- Deep-Link Resolution (?sublayer=, ?node=, ?q=) ----
    let appliedSublayerCamera = false;
    function applyUrlDeepLinks() {
      if (!data) return;

      if (paramSublayerId && !appliedSublayerCamera && data.sublayers) {
        const sb = data.sublayers.find((s) => s.id === paramSublayerId);
        if (sb) {
          appliedSublayerCamera = true;
          fitBoxCamera(sb.x0 - 240, sb.x1 + 240, sb.y0 - 200, sb.y1 + 200, false);
        }
      }

      if (pendingDeepNodeId) {
        let targetIdx = idToIdx.has(pendingDeepNodeId) ? idToIdx.get(pendingDeepNodeId) : -1;
        if (targetIdx < 0) {
          const low = pendingDeepNodeId.toLowerCase();
          for (let i = 0; i < dotCount; i++) {
            if (data.dots[i][0].toLowerCase() === low) {
              targetIdx = i;
              break;
            }
          }
        }
        if (targetIdx >= 0) {
          pendingDeepNodeId = "";
          enabledCats[cats[targetIdx]] = 1;
          if (layoutMode === "force" && !inForceSet[targetIdx]) {
            inForceSet[targetIdx] = 1;
            rebuildForceGraph(0.25);
          }
          openEvidenceSidebar(targetIdx);
          updateHighlightFocus(targetIdx);
          frameNeighborhood(targetIdx);
          return;
        }
      }

      if (pendingDeepQuery) {
        const searchEl = section.querySelector("input[data-ac-search]");
        if (searchEl) {
          searchEl.value = pendingDeepQuery;
        }
        const low = pendingDeepQuery.toLowerCase().replace(/^@/, "");
        let best = -1;
        for (let i = 0; i < dotCount; i++) {
          if (data.dots[i][0].toLowerCase().includes(low) || data.dots[i][8].toLowerCase().includes(low)) {
            best = i;
            break;
          }
        }
        if (best >= 0) {
          pendingDeepQuery = "";
          if (layoutMode === "force" && !inForceSet[best]) {
            inForceSet[best] = 1;
            rebuildForceGraph(0.25);
          }
          openEvidenceSidebar(best);
          updateHighlightFocus(best);
          frameNeighborhood(best);
        }
      }
    }

    // ---- Pointer Dragging (Constrained to Node's Topological Room) & Click / Double-Click ----
    let pointerDown = false;
    let pointerMoved = false;
    let downX = 0;
    let downY = 0;
    let panStartCamX = 0;
    let panStartCamY = 0;

    canvas.addEventListener("pointerdown", (ev) => {
      if (ev.button !== 0) return;
      const rect = canvas.getBoundingClientRect();
      const sx = ev.clientX - rect.left;
      const sy = ev.clientY - rect.top;

      pointerDown = true;
      pointerMoved = false;
      downX = ev.clientX;
      downY = ev.clientY;
      panStartCamX = camX;
      panStartCamY = camY;

      const hit = findNearestNode(sx, sy);
      draggedNodeIdx = layoutMode === "force" && hit >= 0 ? hit : -1;

      try {
        canvas.setPointerCapture(ev.pointerId);
      } catch {
        // Synthetic test pointer events
      }
    });

    canvas.addEventListener("pointermove", (ev) => {
      const rect = canvas.getBoundingClientRect();
      const sx = ev.clientX - rect.left;
      const sy = ev.clientY - rect.top;

      if (pointerDown) {
        const dx = ev.clientX - downX;
        const dy = ev.clientY - downY;
        if (Math.abs(dx) > 3 || Math.abs(dy) > 3) pointerMoved = true;

        if (pointerMoved) {
          if (draggedNodeIdx >= 0) {
            const [cx, cy] = clampToZoneRoom(draggedNodeIdx, screenToWorldX(sx), screenToWorldY(sy));
            forceX[draggedNodeIdx] = cx;
            forceY[draggedNodeIdx] = cy;
            velX[draggedNodeIdx] = 0;
            velY[draggedNodeIdx] = 0;
            startSimulation(0.28);
          } else {
            camX = panStartCamX - dx / camScale;
            camY = panStartCamY - dy / camScale;
            scheduleDraw();
          }
          return;
        }
      }

      hudEl.classList.toggle("ac-hud--left", sx > cssW * 0.54);
      const near = findNearestNode(sx, sy);
      canvas.classList.toggle("is-hovering-dot", near >= 0);

      if (near !== hoveredIdx) {
        hoveredIdx = near;
        if (hoveredIdx >= 0) {
          showHoverHud(hoveredIdx);
          updateHighlightFocus(hoveredIdx);
        } else {
          hudEl.hidden = true;
          updateHighlightFocus(selectedIdx);
        }
      }
    });

    canvas.addEventListener("pointerup", (ev) => {
      if (!pointerDown) return;
      pointerDown = false;
      const wasMoved = pointerMoved;
      pointerMoved = false;
      draggedNodeIdx = -1;
      if (wasMoved) return;

      const rect = canvas.getBoundingClientRect();
      const hit = findNearestNode(ev.clientX - rect.left, ev.clientY - rect.top);
      if (hit >= 0) {
        if (ev.metaKey || ev.ctrlKey) {
          const d = data.dots[hit];
          window.location.assign(decodeHref(d[0], d[9]));
          return;
        }
        openEvidenceSidebar(hit);
        updateHighlightFocus(hit);
      } else if (selectedIdx >= 0) {
        closeEvidenceSidebar();
      }
    });

    canvas.addEventListener("pointercancel", () => {
      pointerDown = false;
      pointerMoved = false;
      draggedNodeIdx = -1;
    });

    canvas.addEventListener("pointerleave", () => {
      if (!pointerDown) {
        hoveredIdx = -1;
        hudEl.hidden = true;
        updateHighlightFocus(selectedIdx);
      }
    });

    canvas.addEventListener("dblclick", (ev) => {
      const rect = canvas.getBoundingClientRect();
      const hit = findNearestNode(ev.clientX - rect.left, ev.clientY - rect.top);
      const target = hit >= 0 ? hit : selectedIdx;
      if (target < 0 || !data) return;
      const expanded = toggleExpandNode(target);
      if (!expanded) {
        const d = data.dots[target];
        window.location.assign(decodeHref(d[0], d[9]));
      }
    });

    canvas.addEventListener(
      "wheel",
      (ev) => {
        ev.preventDefault();
        const rect = canvas.getBoundingClientRect();
        const sx = ev.clientX - rect.left;
        const sy = ev.clientY - rect.top;
        const wx0 = screenToWorldX(sx);
        const wy0 = screenToWorldY(sy);
        const factor = ev.deltaY < 0 ? 1.22 : 1 / 1.22;
        camScale = Math.max(minScale * 0.85, Math.min(maxScale, camScale * factor));
        camX = wx0 - (sx - cssW * 0.5) / camScale;
        camY = wy0 - (sy - cssH * 0.5) / camScale;
        scheduleDraw();
      },
      { passive: false },
    );

    canvas.addEventListener("keydown", (ev) => {
      const panStep = 110 / camScale;
      if (ev.key === "Escape" && selectedIdx >= 0) closeEvidenceSidebar();
      else if (ev.key === "+" || ev.key === "=") {
        ev.preventDefault();
        camScale = Math.min(maxScale, camScale * 1.3);
        scheduleDraw();
      } else if (ev.key === "-") {
        ev.preventDefault();
        camScale = Math.max(minScale * 0.85, camScale / 1.3);
        scheduleDraw();
      } else if (ev.key === "ArrowLeft") {
        ev.preventDefault();
        camX -= panStep;
        scheduleDraw();
      } else if (ev.key === "ArrowRight") {
        ev.preventDefault();
        camX += panStep;
        scheduleDraw();
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        camY -= panStep;
        scheduleDraw();
      } else if (ev.key === "ArrowDown") {
        ev.preventDefault();
        camY += panStep;
        scheduleDraw();
      }
    });

    // ---- Sidebar & Toolbar Controls ----
    if (sbCloseBtn) sbCloseBtn.addEventListener("click", closeEvidenceSidebar);
    if (sbExpandBtn) {
      sbExpandBtn.addEventListener("click", () => {
        if (selectedIdx >= 0) toggleExpandNode(selectedIdx);
      });
    }
    if (sbCenterBtn) {
      sbCenterBtn.addEventListener("click", () => {
        if (selectedIdx >= 0) frameNeighborhood(selectedIdx);
      });
    }

    for (const btn of modeBtns) {
      btn.addEventListener("click", () => {
        const nextMode = btn.getAttribute("data-ac-mode") === "galaxy" ? "galaxy" : "force";
        if (nextMode === layoutMode) return;
        layoutMode = nextMode;
        for (const b of modeBtns) b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        updateBadgeText();
        if (selectedIdx >= 0) openEvidenceSidebar(selectedIdx);
        fitZoneCamera(activeZone, true);
        if (layoutMode === "force") startSimulation(0.35);
      });
    }

    const colorBtns = section.querySelectorAll("[data-ac-color]");
    for (const btn of colorBtns) {
      btn.addEventListener("click", () => {
        colorMode = btn.getAttribute("data-ac-color") === "perimeter" ? "perimeter" : "role";
        for (const b of colorBtns) b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        scheduleDraw();
      });
    }

    for (const btn of section.querySelectorAll("[data-ac-spread]")) {
      btn.addEventListener("click", () => {
        const dir = btn.getAttribute("data-ac-spread");
        spreadMult =
          dir === "wider"
            ? Math.min(2.4, Math.round((spreadMult + 0.25) * 100) / 100)
            : Math.max(0.75, Math.round((spreadMult - 0.25) * 100) / 100);
        if (layoutMode !== "force") {
          layoutMode = "force";
          for (const b of modeBtns) {
            b.setAttribute("aria-pressed", b.getAttribute("data-ac-mode") === "force" ? "true" : "false");
          }
        }
        updateBadgeText();
        startSimulation(0.68);
      });
    }

    const reheatBtn = section.querySelector("[data-ac-reheat]");
    if (reheatBtn) {
      reheatBtn.addEventListener("click", () => {
        if (layoutMode !== "force") {
          layoutMode = "force";
          for (const b of modeBtns) {
            b.setAttribute("aria-pressed", b.getAttribute("data-ac-mode") === "force" ? "true" : "false");
          }
        }
        startSimulation(0.78);
      });
    }
    if (collapseBtn) collapseBtn.addEventListener("click", collapseAllExpansions);

    for (const btn of zoneBtns) {
      btn.addEventListener("click", () => {
        const z = Number(btn.getAttribute("data-ac-zone"));
        activeZone = Number.isFinite(z) ? z : -1;
        for (const b of zoneBtns) b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        syncBackAtlasLinks();
        rebuildForceGraph(0.38);
        fitZoneCamera(activeZone, true);
      });
    }

    for (const btn of section.querySelectorAll("[data-ac-cat]")) {
      btn.addEventListener("click", () => {
        const c = Number(btn.getAttribute("data-ac-cat"));
        if (!Number.isFinite(c) || c < 0 || c > 10) return;
        const next = enabledCats[c] ? 0 : 1;
        enabledCats[c] = next;
        if (c === 5) enabledCats[6] = next;
        if (c === 8) enabledCats[9] = next;
        btn.setAttribute("aria-pressed", next ? "true" : "false");
        rebuildForceGraph(0.28);
      });
    }

    for (const btn of section.querySelectorAll("[data-ac-edge]")) {
      btn.addEventListener("click", () => {
        const r = Number(btn.getAttribute("data-ac-edge"));
        if (!Number.isFinite(r) || r < 0 || r > 3) return;
        const next = enabledEdges[r] ? 0 : 1;
        enabledEdges[r] = next;
        btn.setAttribute("aria-pressed", next ? "true" : "false");
        rebuildForceGraph(0.22);
      });
    }

    for (const btn of section.querySelectorAll("[data-ac-zoom]")) {
      btn.addEventListener("click", () => {
        const mode = btn.getAttribute("data-ac-zoom");
        if (mode === "in") animateCameraTo(camX, camY, Math.min(maxScale, camScale * 1.45));
        else if (mode === "out") animateCameraTo(camX, camY, Math.max(minScale * 0.85, camScale / 1.45));
        else fitZoneCamera(activeZone, true);
      });
    }

    // Instant Search across Agents, Findings, Proofs, Implementations, Questions & Holds
    const searchInput = section.querySelector("input[data-ac-search]");
    const searchResults = section.querySelector("[data-ac-search-results]");
    if (searchInput && searchResults) {
      const runSearch = () => {
        const q = (searchInput.value || "").trim().toLowerCase().replace(/^@/, "");
        if (!q || !data) {
          searchResults.hidden = true;
          searchResults.replaceChildren();
          return;
        }
        const hits = [];
        for (let i = 0; i < dotCount && hits.length < 14; i++) {
          if (data.dots[i][0].toLowerCase().includes(q)) hits.push(i);
        }
        if (hits.length < 14) {
          for (let i = 0; i < dotCount && hits.length < 14; i++) {
            const d = data.dots[i];
            if (!d[0].toLowerCase().includes(q) && (d[8].toLowerCase().includes(q) || (d[13] && d[13].toLowerCase().includes(q)))) {
              hits.push(i);
            }
          }
        }
        searchResults.replaceChildren();
        if (!hits.length) {
          const empty = document.createElement("p");
          empty.className = "ag-search-empty";
          empty.textContent = "No matching agents, findings, proofs, implementations, or tickets.";
          searchResults.append(empty);
        } else {
          for (const idx of hits) {
            const d = data.dots[idx];
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "ag-search-hit";
            const idSpan = document.createElement("span");
            idSpan.className = "ag-hit-id mono";
            idSpan.textContent = d[0].replace(/^AGT-/, "@");
            const catSpan = document.createElement("span");
            catSpan.className = "tag";
            catSpan.textContent = describeCategoryAndRole(d);
            const titleSpan = document.createElement("span");
            titleSpan.className = "ag-hit-title";
            titleSpan.textContent = d[8];
            btn.append(idSpan, catSpan, titleSpan);
            btn.addEventListener("click", () => {
              searchResults.hidden = true;
              enabledCats[d[1]] = 1;
              if (activeZone >= 0 && activeZone !== d[2]) {
                activeZone = -1;
                for (const zb of zoneBtns) {
                  zb.setAttribute("aria-pressed", zb.getAttribute("data-ac-zone") === "-1" ? "true" : "false");
                }
                syncBackAtlasLinks();
              }
              if (layoutMode === "force" && !inForceSet[idx]) {
                inForceSet[idx] = 1;
                rebuildForceGraph(0.28);
              }
              openEvidenceSidebar(idx);
              updateHighlightFocus(idx);
              animateCameraTo(curX(idx), curY(idx), Math.max(camScale, minScale * 3.8));
            });
            searchResults.append(btn);
          }
        }
        searchResults.hidden = false;
      };

      searchInput.addEventListener("input", runSearch);
      searchInput.addEventListener("focus", runSearch);
      document.addEventListener("click", (ev) => {
        if (!searchResults.hidden && !searchResults.contains(ev.target) && ev.target !== searchInput) {
          searchResults.hidden = true;
        }
      });
    }

    const themeObs = new MutationObserver(() => {
      palette = readPalette();
      scheduleDraw();
    });
    themeObs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

    let resizeTimer = 0;
    window.addEventListener("resize", () => {
      clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(() => measureAndFit(false), 90);
    });

    // 1. Ingest embedded initial network, fit camera, and apply URL deep links immediately
    ingestPayload(initialPayload, null, null);
    measureAndFit(true);
    applyUrlDeepLinks();

    // 2. Stream full ~39,800-node / ~100,000-edge shard in background for unlimited double-click expansion & 40k Galaxy mode
    if (!initialPayload.is_full && cfg.shardUrl) {
      fetch(cfg.shardUrl, { credentials: "omit" })
        .then((res) => (res.ok ? res.json() : null))
        .then((fullData) => {
          if (!fullData || !Array.isArray(fullData.dots)) return;
          const prevSelId = selectedIdx >= 0 && data ? data.dots[selectedIdx][0] : null;
          const expandedIds = new Set();
          if (data) {
            for (const children of expandedByParent.values()) {
              for (const cIdx of children) expandedIds.add(data.dots[cIdx][0]);
            }
          }
          ingestPayload(fullData, prevSelId, expandedIds);
          applyUrlDeepLinks();
        })
        .catch(() => {
          updateBadgeText();
        });
    }
  }
})();
