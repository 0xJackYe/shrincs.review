// Interactive Topographical Q&A and Related-Ticket Connectivity Graph + Inline Issue Inspector (/atlas/*).
// External script (CSP script-src 'self'), zero inline JS, safe DOM textContent rendering for all contributor fields.
(() => {
  const SVG_NS = "http://www.w3.org/2000/svg";

  const FLOW_RELATIONS = new Set([
    "anchored-at",
    "opened-task",
    "spawned-finding",
    "spawned-null-result",
    "spawned-coverage",
    "reviewed-by",
    "decided-by",
    "follow-up",
    "promoted-lead",
    "lead-task",
    "parent-task",
  ]);

  const CITATION_RELATIONS = new Set([
    "cites-ticket",
    "duplicate-of",
    "supersedes",
    "amnesty-upgraded-to",
    "refines",
    "depends-on",
    "contradicts",
    "refutes",
    "related-ticket",
  ]);

  const RELATION_LABELS = {
    "anchored-at": "targets anchor",
    "opened-task": "opened task",
    "spawned-finding": "answered by break",
    "spawned-null-result": "answered by hold",
    "spawned-coverage": "answered by coverage",
    "reviewed-by": "reviewed by",
    "decided-by": "decided by",
    "follow-up": "raised follow-up",
    "promoted-lead": "promoted to lead",
    "lead-task": "opened child task",
    "parent-task": "child task",
    "amnesty-upgraded-to": "amnesty upgraded to",
    "duplicate-of": "duplicate of",
    supersedes: "supersedes",
    "cites-ticket": "cites ticket",
    refines: "refines",
    "depends-on": "depends on",
    contradicts: "contradicts",
    refutes: "refutes",
    "related-ticket": "related ticket",
  };

  const SEV_RANK = { critical: 5, high: 4, medium: 3, low: 2, informational: 1 };

  function svgEl(tag, attrs = {}) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v !== null && v !== undefined) el.setAttribute(k, String(v));
    }
    return el;
  }

  function htmlEl(tag, cls, text) {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function clipText(str, max) {
    if (!str) return "";
    const s = String(str).replace(/\s+/g, " ").trim();
    return s.length <= max ? s : `${s.slice(0, max - 1)}…`;
  }

  function initWorkbench(section) {
    const metaScript = section.querySelector("script[data-atlas-meta]");
    const initScript = section.querySelector("script[data-atlas-initial]");
    if (!metaScript || !initScript) return;

    let meta;
    let initialPayload;
    try {
      meta = JSON.parse(metaScript.textContent || "{}");
      initialPayload = JSON.parse(initScript.textContent || "{}");
    } catch {
      return;
    }

    const controlsEl = section.querySelector("[data-graph-controls]");
    const stageEl = section.querySelector("[data-graph-stage]");
    const fallbackEl = section.querySelector("[data-graph-fallback]");
    const svg = section.querySelector("[data-graph-svg]");
    const scrollBox = section.querySelector("[data-graph-scroll]");
    const emptyEl = section.querySelector("[data-graph-empty]");
    const loadingEl = section.querySelector("[data-graph-loading]");
    const viewTitleEl = section.querySelector("[data-graph-view-title]");
    const summaryStatEl = section.querySelector("[data-graph-summary-stat]");
    const sublayersWrap = section.querySelector("[data-graph-sublayers]");
    const topicSelect = section.querySelector("[data-graph-topic-select]");
    const searchInput = section.querySelector("[data-graph-search]");
    const searchResults = section.querySelector("[data-graph-search-results]");
    const exitEgoBtn = section.querySelector("[data-graph-exit-ego]");

    // Inspector elements
    const inspPlaceholder = section.querySelector("[data-inspector-placeholder]");
    const inspContent = section.querySelector("[data-inspector-content]");
    const inspZone = section.querySelector("[data-insp-zone]");
    const inspBadges = section.querySelector("[data-insp-badges]");
    const inspId = section.querySelector("[data-insp-id]");
    const inspTitle = section.querySelector("[data-insp-title]");
    const inspSummary = section.querySelector("[data-insp-summary]");
    const inspPin = section.querySelector("[data-insp-pin]");
    const inspOpen = section.querySelector("[data-insp-open]");
    const inspEgo = section.querySelector("[data-insp-ego]");
    const inspRelations = section.querySelector("[data-insp-relations]");

    if (!svg || !controlsEl || !stageEl) return;

    // Progressive enhancement swap
    if (fallbackEl) fallbackEl.hidden = true;
    controlsEl.hidden = false;
    stageEl.hidden = false;

    const stratumInfoById = new Map((meta.strata || []).map((s) => [s.id, s]));
    const sublayerTitleById = new Map();
    for (const list of Object.values(meta.sublayers || {})) {
      for (const s of list) sublayerTitleById.set(s.id, s);
    }

    // Corpus store (starts with initialPayload; merges full per-stratum shards as they load)
    const shardLoaded = new Set();
    const shardPromises = new Map();
    const nodesById = new Map();
    const edgesOut = new Map();
    const edgesIn = new Map();
    const edgeSeen = new Set();
    const topicsById = new Map();
    const topicsByStratum = new Map();

    function ingestPayload(payload) {
      if (!payload) return;
      for (const t of payload.topics || []) {
        topicsById.set(t.id, t);
        const list = topicsByStratum.get(t.stratum) || [];
        if (!list.some((x) => x.id === t.id)) list.push(t);
        topicsByStratum.set(t.stratum, list);
      }
      for (const n of payload.nodes || []) {
        nodesById.set(n.id, n);
      }
      for (const e of payload.edges || []) {
        const key = `${e.from}|${e.to}|${e.rel}`;
        if (edgeSeen.has(key)) continue;
        edgeSeen.add(key);
        const o = edgesOut.get(e.from) || [];
        o.push(e);
        edgesOut.set(e.from, o);
        const i = edgesIn.get(e.to) || [];
        i.push(e);
        edgesIn.set(e.to, i);
      }
    }

    ingestPayload(initialPayload);
    if (meta.mode === "topic") {
      shardLoaded.add(meta.activeStratum);
    }

    async function ensureShard(stratum) {
      if (!stratum || shardLoaded.has(stratum) || meta.mode === "topic") return;
      if (shardPromises.has(stratum)) return shardPromises.get(stratum);
      if (loadingEl) loadingEl.hidden = false;
      const p = fetch(`/atlas/graph/${encodeURIComponent(stratum)}.json`)
        .then((r) => (r.ok ? r.json() : null))
        .then((data) => {
          if (data) {
            ingestPayload(data);
            shardLoaded.add(stratum);
          }
        })
        .catch(() => {})
        .finally(() => {
          if (loadingEl) loadingEl.hidden = true;
          shardPromises.delete(stratum);
        });
      shardPromises.set(stratum, p);
      return p;
    }

    // Interactive state
    const state = {
      stratum: meta.fixedStratum || meta.activeStratum || "core-consensus",
      sublayer: "",
      topicId: initialPayload.default_topic || "",
      egoNodeId: null,
      selectedId: null,
      zoom: 1,
      expandedBundles: new Set(),
      toggles: {
        findings: true,
        holds: true,
        bundleHolds: true,
        citations: true,
        reviews: false,
        followups: true,
      },
    };

    // Ensure initial topic belongs to active stratum if available
    function syncTopicOptions() {
      const allForStratum = (topicsByStratum.get(state.stratum) || []).filter(
        (t) => !state.sublayer || t.sublayer === state.sublayer,
      );
      allForStratum.sort((a, b) => b.risk - a.risk || b.invariant - a.invariant || a.id.localeCompare(b.id));

      if (topicSelect) {
        topicSelect.textContent = "";
        if (allForStratum.length > 1) {
          const overviewOpt = htmlEl(
            "option",
            "",
            state.sublayer
              ? `Sub-layer overview: top Q&A chains (${allForStratum.length} topics)`
              : `Zone overview: top Q&A chains (${allForStratum.length} topics)`,
          );
          overviewOpt.value = "__overview__";
          topicSelect.appendChild(overviewOpt);
        }
        for (const t of allForStratum) {
          const opt = htmlEl(
            "option",
            "",
            `${clipText(t.title, 66)} (${t.breaks} breaks / ${t.holds} holds)`,
          );
          opt.value = t.id;
          topicSelect.appendChild(opt);
        }

        const validValues = new Set(Array.from(topicSelect.options).map((o) => o.value));
        if (!validValues.has(state.topicId)) {
          state.topicId = allForStratum.length > 1 ? "__overview__" : (allForStratum[0]?.id || "");
        }
        topicSelect.value = state.topicId;
      }
    }

    function syncSublayerPills() {
      if (!sublayersWrap) return;
      sublayersWrap.textContent = "";
      const allBtn = htmlEl("button", "mf-pill");
      allBtn.type = "button";
      allBtn.setAttribute("aria-pressed", state.sublayer === "" ? "true" : "false");
      allBtn.dataset.graphSublayer = "";
      allBtn.appendChild(htmlEl("span", "", "All sub-layers"));
      sublayersWrap.appendChild(allBtn);

      const defs = (meta.sublayers && meta.sublayers[state.stratum]) || [];
      for (const sub of defs) {
        const btn = htmlEl("button", "mf-pill");
        btn.type = "button";
        btn.setAttribute("aria-pressed", state.sublayer === sub.id ? "true" : "false");
        btn.dataset.graphSublayer = sub.id;
        btn.appendChild(htmlEl("span", "", sub.short_title));
        sublayersWrap.appendChild(btn);
      }
    }

    function syncStratumPills() {
      for (const btn of section.querySelectorAll("[data-graph-stratum]")) {
        const active = btn.getAttribute("data-graph-stratum") === state.stratum;
        btn.setAttribute("aria-pressed", active ? "true" : "false");
      }
    }

    // Build visible subgraph nodes & edges for current state
    function selectActiveSubgraph() {
      const candidateIds = new Set();

      if (state.egoNodeId && nodesById.has(state.egoNodeId)) {
        // 2-hop neighborhood around egoNodeId + shared-anchor unsolicited findings
        const center = nodesById.get(state.egoNodeId);
        candidateIds.add(center.id);
        const frontier1 = new Set([center.id]);
        for (const t of center.targets || []) {
          if (nodesById.has(t)) {
            candidateIds.add(t);
            frontier1.add(t);
          }
        }
        if (center.parent_task && nodesById.has(center.parent_task)) {
          candidateIds.add(center.parent_task);
          frontier1.add(center.parent_task);
        }

        // Hop 1
        const hop2Seeds = new Set();
        for (const id of frontier1) {
          for (const e of edgesOut.get(id) || []) {
            if (nodesById.has(e.to) && candidateIds.size < 130) {
              candidateIds.add(e.to);
              if (nodesById.get(e.to)?.lane !== "anchor") hop2Seeds.add(e.to);
            }
          }
          for (const e of edgesIn.get(id) || []) {
            if (nodesById.has(e.from) && candidateIds.size < 130) {
              candidateIds.add(e.from);
              hop2Seeds.add(e.from);
            }
          }
        }

        // Hop 2 (tasks, findings, follow-ups, citations)
        for (const id of hop2Seeds) {
          const n = nodesById.get(id);
          if (!n || n.lane === "anchor") continue;
          for (const t of (n.targets || []).slice(0, 2)) {
            if (nodesById.has(t)) candidateIds.add(t);
          }
          for (const e of (edgesOut.get(id) || []).slice(0, 12)) {
            if (nodesById.has(e.to) && candidateIds.size < 160) candidateIds.add(e.to);
          }
          for (const e of (edgesIn.get(id) || []).slice(0, 12)) {
            if (nodesById.has(e.from) && candidateIds.size < 160) candidateIds.add(e.from);
          }
        }
      } else if (meta.mode === "topic") {
        for (const n of nodesById.values()) candidateIds.add(n.id);
      } else {
        // Topic or Zone/Sub-layer overview mode
        const isOverview = !state.topicId || state.topicId === "__overview__";
        for (const n of nodesById.values()) {
          if (n.stratum !== state.stratum) continue;
          if (state.sublayer && n.sublayer !== state.sublayer) continue;
          if (!isOverview) {
            const matchesTopic =
              n.topic === state.topicId ||
              (topicsById.get(state.topicId)?.anchors || []).includes(n.id) ||
              (n.targets || []).some((t) => (topicsById.get(state.topicId)?.anchors || []).includes(t));
            if (!matchesTopic) continue;
          }
          candidateIds.add(n.id);
        }

        // In overview mode on large zones, prioritize high-signal chains (findings, open tasks, follow-ups, cited holds, and top holds)
        if (isOverview && candidateIds.size > 140) {
          const prioritized = new Set();
          const allInScope = [...candidateIds].map((id) => nodesById.get(id)).filter(Boolean);

          // 1. Findings (breaks) first
          const fnds = allInScope
            .filter((n) => n.lane === "finding")
            .sort((a, b) => (SEV_RANK[b.severity] || 0) - (SEV_RANK[a.severity] || 0) || a.id.localeCompare(b.id));
          for (const f of fnds.slice(0, 26)) prioritized.add(f.id);

          // 2. Follow-ups and open tasks
          for (const fu of allInScope.filter((n) => n.lane === "followup").slice(0, 16)) prioritized.add(fu.id);
          for (const q of allInScope.filter((n) => n.lane === "question" && n.state === "open").slice(0, 14)) {
            prioritized.add(q.id);
          }

          // 3. Representative holds (preferring amnesty-upgraded or cited holds)
          const holds = allInScope
            .filter((n) => n.lane === "hold")
            .sort((a, b) => (b.amnesty ? 1 : 0) - (a.amnesty ? 1 : 0) || (edgesOut.get(b.id)?.length || 0) - (edgesOut.get(a.id)?.length || 0));
          for (const h of holds.slice(0, 48)) prioritized.add(h.id);

          // Pull in parent tasks, target anchors, reviews, and cited peers for prioritized records
          for (const id of [...prioritized]) {
            const r = nodesById.get(id);
            if (!r) continue;
            if (r.parent_task && nodesById.has(r.parent_task)) prioritized.add(r.parent_task);
            for (const t of (r.targets || []).slice(0, 2)) {
              if (nodesById.has(t)) prioritized.add(t);
            }
            for (const e of (edgesOut.get(id) || []).slice(0, 6)) {
              if (nodesById.has(e.to)) prioritized.add(e.to);
            }
            for (const e of (edgesIn.get(id) || []).slice(0, 6)) {
              if (nodesById.has(e.from) && nodesById.get(e.from)?.lane !== "hold") prioritized.add(e.from);
            }
          }
          candidateIds.clear();
          for (const id of prioritized) candidateIds.add(id);
        } else {
          // Ensure parent tasks and anchors of included findings/holds are pulled in
          for (const id of [...candidateIds]) {
            const r = nodesById.get(id);
            if (!r) continue;
            if (r.parent_task && nodesById.has(r.parent_task)) candidateIds.add(r.parent_task);
            for (const t of (r.targets || []).slice(0, 2)) {
              if (nodesById.has(t)) candidateIds.add(t);
            }
            if (state.toggles.citations && (r.lane === "finding" || id === state.selectedId)) {
              for (const e of (edgesOut.get(id) || []).slice(0, 6)) {
                if (CITATION_RELATIONS.has(e.rel) && nodesById.has(e.to)) candidateIds.add(e.to);
              }
              for (const e of (edgesIn.get(id) || []).slice(0, 6)) {
                if (CITATION_RELATIONS.has(e.rel) && nodesById.has(e.from)) candidateIds.add(e.from);
              }
            }
          }
        }
      }

      // Filter by active layer toggles
      const filteredNodes = [];
      for (const id of candidateIds) {
        const n = nodesById.get(id);
        if (!n) continue;
        const keepPinned = id === state.selectedId || id === state.egoNodeId;
        if (!keepPinned) {
          if (n.lane === "finding" && !state.toggles.findings) continue;
          if (n.lane === "hold" && !state.toggles.holds) continue;
          if (n.lane === "followup" && !state.toggles.followups) continue;
          if (n.lane === "review" && !state.toggles.reviews) {
            // Show reviews attached directly to selectedId when a finding is selected
            const reviewsSelected =
              state.selectedId && (edgesIn.get(id) || []).some((e) => e.from === state.selectedId);
            if (!reviewsSelected) continue;
          }
        }
        filteredNodes.push(n);
      }

      // Auto-bundle routine null-result holds so the topological DAG stays clean and structured
      const activeIdSet = new Set(filteredNodes.map((n) => n.id));
      const bundledHoldIds = new Set();
      const hiddenRoutineTaskIds = new Set();
      const syntheticBundles = [];

      if (state.toggles.bundleHolds && state.toggles.holds) {
        const routineByAnchor = new Map();
        for (const n of filteredNodes) {
          if (n.lane !== "hold") continue;
          if (n.id === state.selectedId || n.id === state.egoNodeId) continue;
          if (n.amnesty || n.state === "superseded-by-finding") continue;
          // Check if this hold spawned a visible follow-up or review or is cited by a visible finding
          const hasDownstream = (edgesOut.get(n.id) || []).some(
            (e) => activeIdSet.has(e.to) && (e.rel === "follow-up" || e.rel === "amnesty-upgraded-to" || e.rel === "reviewed-by"),
          );
          const citedByFinding = (edgesIn.get(n.id) || []).some(
            (e) => activeIdSet.has(e.from) && nodesById.get(e.from)?.lane === "finding",
          );
          if (hasDownstream || citedByFinding) continue;

          const anchorKey =
            (n.targets || []).find((t) => activeIdSet.has(t)) ||
            n.targets?.[0] ||
            `zone-${n.stratum}`;
          const list = routineByAnchor.get(anchorKey) || [];
          list.push(n);
          routineByAnchor.set(anchorKey, list);
        }

        for (const [anchorKey, list] of routineByAnchor.entries()) {
          const bundleId = `BUNDLE:${anchorKey}`;
          if (list.length <= 3 || state.expandedBundles.has(bundleId)) continue;
          // Keep the first 2 individual Q&A holds visible as examples, bundle the remaining N-2 holds
          const toBundle = list.slice(2);
          if (toBundle.length < 2) continue;

          const bundleTasks = [];
          for (const h of toBundle) {
            bundledHoldIds.add(h.id);
            if (h.parent_task && activeIdSet.has(h.parent_task)) {
              const pt = h.parent_task;
              // Hide parent task only if it has no other unbundled answers
              const otherVisibleAnswer = (edgesOut.get(pt) || []).some(
                (e) => activeIdSet.has(e.to) && !bundledHoldIds.has(e.to) && !toBundle.some((x) => x.id === e.to),
              );
              if (!otherVisibleAnswer && pt !== state.selectedId && pt !== state.egoNodeId) {
                hiddenRoutineTaskIds.add(pt);
                bundleTasks.push(pt);
              }
            }
          }

          const sample = toBundle[0];
          syntheticBundles.push({
            id: bundleId,
            isBundle: true,
            lane: "hold",
            kind: "hold-bundle",
            stratum: sample.stratum,
            sublayer: sample.sublayer,
            state: "tested-holds",
            severity: null,
            amnesty: null,
            parent_task: null,
            pin: null,
            href: "/graveyard/",
            targets: activeIdSet.has(anchorKey) ? [anchorKey] : [],
            topic: sample.topic,
            memberIds: toBundle.map((x) => x.id),
            taskIds: bundleTasks,
            anchorKey,
            title: `+${toBundle.length} tested null-result holds`,
            summary: `Routine Q&A checks on ${anchorKey} where the target property held. Click to expand individual tasks and null-result records.`,
          });
        }
      }

      let displayNodes = filteredNodes
        .filter((n) => !bundledHoldIds.has(n.id) && !hiddenRoutineTaskIds.has(n.id))
        .concat(syntheticBundles);

      // Cap per-lane density to keep SVG razor-sharp and readable
      const LANE_CAPS = { anchor: 14, question: 22, finding: 24, hold: 20, review: 16, followup: 16 };
      const byLane = { anchor: [], question: [], finding: [], hold: [], review: [], followup: [] };
      for (const n of displayNodes) {
        (byLane[n.lane] || byLane.anchor).push(n);
      }

      // Prioritize selected/ego nodes and higher-severity/connected nodes within each lane
      const scoreNode = (n) => {
        if (n.id === state.selectedId || n.id === state.egoNodeId) return 1_000_000;
        if (n.isBundle) return 5000 + (n.memberIds?.length || 0);
        let sc = ((edgesOut.get(n.id)?.length || 0) + (edgesIn.get(n.id)?.length || 0)) * 5;
        if (n.lane === "finding") {
          sc += (n.state === "accepted" ? 2000 : 1000) + (SEV_RANK[n.severity] || 0) * 150;
        } else if (n.lane === "question" && n.state === "open") {
          sc += 400;
        }
        return sc;
      };

      const cappedNodes = [];
      for (const [lane, arr] of Object.entries(byLane)) {
        arr.sort((a, b) => scoreNode(b) - scoreNode(a) || a.id.localeCompare(b.id));
        cappedNodes.push(...arr.slice(0, LANE_CAPS[lane] || 20));
      }
      displayNodes = cappedNodes;

      const finalIds = new Set(displayNodes.map((n) => n.id));
      const displayEdges = [];
      const dispEdgeSeen = new Set();
      const addDispEdge = (from, to, rel) => {
        if (!finalIds.has(from) || !finalIds.has(to) || from === to) return;
        const k = `${from}|${to}|${rel}`;
        if (dispEdgeSeen.has(k)) return;
        dispEdgeSeen.add(k);
        displayEdges.push({ from, to, rel });
      };

      for (const n of displayNodes) {
        if (n.isBundle) {
          if (n.anchorKey && finalIds.has(n.anchorKey)) {
            addDispEdge(n.anchorKey, n.id, "spawned-null-result");
          }
          continue;
        }
        for (const e of edgesOut.get(n.id) || []) {
          if (CITATION_RELATIONS.has(e.rel) && !state.toggles.citations) continue;
          addDispEdge(e.from, e.to, e.rel);
        }
        // If a finding or hold's parent_task was capped out, connect directly from its visible target anchor so no answer floats disconnected
        if ((n.lane === "finding" || n.lane === "hold") && (!n.parent_task || !finalIds.has(n.parent_task))) {
          for (const t of (n.targets || []).slice(0, 2)) {
            if (finalIds.has(t)) addDispEdge(t, n.id, "anchored-at");
          }
        }
      }

      return { nodes: displayNodes, edges: displayEdges };
    }

    // Compute deterministic left-to-right layered topological coordinates and render SVG
    function renderGraph() {
      const { nodes, edges } = selectActiveSubgraph();

      // Update header title & summary counts
      if (viewTitleEl) {
        const stInfo = stratumInfoById.get(state.stratum);
        if (state.egoNodeId && nodesById.has(state.egoNodeId)) {
          const c = nodesById.get(state.egoNodeId);
          viewTitleEl.textContent = `Neighborhood of ${c.id}: ${clipText(c.title, 58)}`;
        } else if (meta.mode === "topic" && initialPayload.topics?.[0]) {
          viewTitleEl.textContent = `Topic Connectivity: ${clipText(initialPayload.topics[0].title, 64)}`;
        } else if (state.topicId && state.topicId !== "__overview__" && topicsById.has(state.topicId)) {
          viewTitleEl.textContent = `${stInfo?.short_title || state.stratum} · ${clipText(topicsById.get(state.topicId).title, 56)}`;
        } else {
          const subObj = state.sublayer ? sublayerTitleById.get(state.sublayer) : null;
          viewTitleEl.textContent = `${stInfo?.title || state.stratum}${subObj ? ` · ${subObj.short_title}` : ""}`;
        }
      }
      if (exitEgoBtn) {
        exitEgoBtn.hidden = !state.egoNodeId;
      }

      const totalLoadedForStratum = [...nodesById.values()].filter(
        (n) => meta.mode === "topic" || n.stratum === state.stratum,
      ).length;
      if (summaryStatEl) {
        summaryStatEl.textContent = `Showing ${nodes.length} nodes · ${edges.length} edges (${totalLoadedForStratum.toLocaleString("en-US")} records indexed in view)`;
      }

      svg.textContent = "";
      if (nodes.length === 0) {
        svg.setAttribute("hidden", "");
        if (emptyEl) emptyEl.hidden = false;
        return;
      }
      svg.removeAttribute("hidden");
      if (emptyEl) emptyEl.hidden = true;

      const hasReviews = nodes.some((n) => n.lane === "review");
      const columns = [
        { key: "anchor", label: "1 · CODE / SPEC ANCHOR", match: (n) => n.lane === "anchor" },
        { key: "question", label: "2 · TASK / QUESTION", match: (n) => n.lane === "question" },
        { key: "answer", label: "3 · ANSWER (BREAKS & HOLDS)", match: (n) => n.lane === "finding" || n.lane === "hold" },
        ...(hasReviews ? [{ key: "review", label: "4 · VERIFICATION (REV)", match: (n) => n.lane === "review" }] : []),
        {
          key: "followup",
          label: `${hasReviews ? "5" : "4"} · FOLLOW-UPS & NEXT`,
          match: (n) => n.lane === "followup",
        },
      ];

      const colNodes = columns.map((c) => nodes.filter(c.match));

      // Build incoming adjacency within displayed subgraph for barycenter vertical alignment
      const inPeers = new Map();
      const outPeers = new Map();
      for (const e of edges) {
        const il = inPeers.get(e.to) || [];
        il.push(e.from);
        inPeers.set(e.to, il);
        const ol = outPeers.get(e.from) || [];
        ol.push(e.to);
        outPeers.set(e.from, ol);
      }

      const yOrder = new Map();

      // Column 0 (Anchors): sort by sublayer, then degree
      colNodes[0].sort(
        (a, b) =>
          (a.sublayer || "").localeCompare(b.sublayer || "") ||
          (outPeers.get(b.id)?.length || 0) - (outPeers.get(a.id)?.length || 0) ||
          a.id.localeCompare(b.id),
      );
      colNodes[0].forEach((n, idx) => yOrder.set(n.id, idx));

      // Subsequent columns: barycenter alignment to upstream column positions, breaking ties by finding severity & kind
      for (let c = 1; c < colNodes.length; c++) {
        const arr = colNodes[c];
        arr.sort((a, b) => {
          const parentsA = (inPeers.get(a.id) || []).filter((pid) => yOrder.has(pid));
          const parentsB = (inPeers.get(b.id) || []).filter((pid) => yOrder.has(pid));
          const baryA = parentsA.length
            ? parentsA.reduce((s, pid) => s + yOrder.get(pid), 0) / parentsA.length
            : 999;
          const baryB = parentsB.length
            ? parentsB.reduce((s, pid) => s + yOrder.get(pid), 0) / parentsB.length
            : 999;
          if (Math.abs(baryA - baryB) > 0.25) return baryA - baryB;
          const rankKind = (x) => (x.lane === "finding" ? (x.state === "accepted" ? 0 : 1) : x.isBundle ? 3 : 2);
          const rk = rankKind(a) - rankKind(b);
          if (rk !== 0) return rk;
          const sv = (SEV_RANK[b.severity] || 0) - (SEV_RANK[a.severity] || 0);
          if (sv !== 0) return sv;
          return a.id.localeCompare(b.id);
        });
        arr.forEach((n, idx) => yOrder.set(n.id, idx));
      }

      // Layout geometry
      const NODE_W = hasReviews ? 206 : 226;
      const NODE_H = 60;
      const ROW_GAP = 14;
      const COL_GAP = hasReviews ? 42 : 58;
      const PAD_X = 24;
      const HEADER_H = 44;
      const PAD_BOTTOM = 28;

      const maxRows = Math.max(1, ...colNodes.map((arr) => arr.length));
      const width = PAD_X * 2 + columns.length * NODE_W + (columns.length - 1) * COL_GAP;
      const height = Math.max(320, HEADER_H + maxRows * NODE_H + Math.max(0, maxRows - 1) * ROW_GAP + PAD_BOTTOM);

      svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
      svg.setAttribute("width", String(Math.round(width * state.zoom)));
      svg.setAttribute("height", String(Math.round(height * state.zoom)));

      // Defs: arrowheads
      const defs = svgEl("defs");
      const mkMarker = (id, cls) => {
        const m = svgEl("marker", {
          id,
          viewBox: "0 0 10 10",
          refX: "9",
          refY: "5",
          markerWidth: "6",
          markerHeight: "6",
          orient: "auto-start-reverse",
        });
        m.appendChild(svgEl("path", { d: "M 0 1.5 L 10 5 L 0 8.5 z", class: cls }));
        return m;
      };
      defs.appendChild(mkMarker("ag-arrow-flow", "ag-arrow-fill"));
      defs.appendChild(mkMarker("ag-arrow-accent", "ag-arrow-fill--accent"));
      defs.appendChild(mkMarker("ag-arrow-cite", "ag-arrow-fill--cite"));
      svg.appendChild(defs);

      // Column swimlane headers & vertical guide lines
      const bgLayer = svgEl("g", { class: "ag-bg-layer" });
      const posById = new Map();

      columns.forEach((col, colIdx) => {
        const x = PAD_X + colIdx * (NODE_W + COL_GAP);
        bgLayer.appendChild(
          svgEl("rect", {
            x: x - 8,
            y: 6,
            width: NODE_W + 16,
            height: height - 14,
            rx: 3,
            class: "ag-lane-bg",
          }),
        );
        const hdr = svgEl("text", {
          x: x + 4,
          y: 26,
          class: "ag-lane-label",
        });
        hdr.textContent = `${col.label} (${colNodes[colIdx].length})`;
        bgLayer.appendChild(hdr);

        colNodes[colIdx].forEach((n, rowIdx) => {
          const y = HEADER_H + rowIdx * (NODE_H + ROW_GAP);
          posById.set(n.id, { x, y, w: NODE_W, h: NODE_H, colIdx, rowIdx, node: n });
        });
      });
      svg.appendChild(bgLayer);

      // Determine connected highlight set if a node is selected
      const connectedNodes = new Set();
      const connectedEdgeKeys = new Set();
      if (state.selectedId && posById.has(state.selectedId)) {
        connectedNodes.add(state.selectedId);
        // Walk upstream & downstream flow + direct citations within displayed graph
        for (const e of edges) {
          if (e.from === state.selectedId || e.to === state.selectedId) {
            connectedNodes.add(e.from);
            connectedNodes.add(e.to);
            connectedEdgeKeys.add(`${e.from}|${e.to}|${e.rel}`);
          }
        }
        // Also light up 2nd-hop Q&A provenance (Anchor <-> Question <-> Answer <-> Follow-up)
        const snap = [...connectedNodes];
        for (const e of edges) {
          if (!FLOW_RELATIONS.has(e.rel)) continue;
          if (
            (e.to === state.selectedId || snap.includes(e.to)) &&
            posById.get(e.from)?.colIdx < posById.get(e.to)?.colIdx &&
            (e.from === state.selectedId || snap.includes(e.to))
          ) {
            if (snap.includes(e.to) && posById.get(e.to)?.colIdx <= (posById.get(state.selectedId)?.colIdx || 0)) {
              connectedNodes.add(e.from);
              connectedEdgeKeys.add(`${e.from}|${e.to}|${e.rel}`);
            }
          }
          if (
            snap.includes(e.from) &&
            posById.get(e.from)?.colIdx >= (posById.get(state.selectedId)?.colIdx || 0) &&
            posById.get(e.to)?.colIdx > posById.get(e.from)?.colIdx
          ) {
            connectedNodes.add(e.to);
            connectedEdgeKeys.add(`${e.from}|${e.to}|${e.rel}`);
          }
        }
      }

      // Edges layer
      const edgeLayer = svgEl("g", { class: "ag-edge-layer" });
      for (const e of edges) {
        const src = posById.get(e.from);
        const dst = posById.get(e.to);
        if (!src || !dst) continue;
        const isCite = CITATION_RELATIONS.has(e.rel);
        const isStrong = e.rel === "spawned-finding" || e.rel === "amnesty-upgraded-to" || e.rel === "supersedes";
        const edgeKey = `${e.from}|${e.to}|${e.rel}`;
        const isHi = connectedEdgeKeys.has(edgeKey);
        const isDim = state.selectedId && posById.has(state.selectedId) && !isHi;

        let d = "";
        if (src.colIdx === dst.colIdx) {
          // Intra-column ticket citation arc (curves neatly along the right margin of the lane)
          const x1 = src.x + src.w;
          const y1 = src.y + src.h * 0.5;
          const x2 = dst.x + dst.w;
          const y2 = dst.y + dst.h * 0.5;
          const bulge = Math.min(36, 16 + Math.abs(y2 - y1) * 0.14);
          d = `M ${x1} ${y1} C ${x1 + bulge} ${y1}, ${x2 + bulge} ${y2}, ${x2} ${y2}`;
        } else if (src.colIdx < dst.colIdx) {
          const x1 = src.x + src.w;
          const y1 = src.y + src.h * 0.5;
          const x2 = dst.x;
          const y2 = dst.y + dst.h * 0.5;
          const dx = Math.max(24, (x2 - x1) * 0.48);
          d = `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`;
        } else {
          // Right-to-left back-reference arc (e.g. follow-up or finding citing an earlier task)
          const x1 = src.x;
          const y1 = src.y + src.h * 0.35;
          const x2 = dst.x + dst.w;
          const y2 = dst.y + dst.h * 0.35;
          const lift = -Math.min(34, 16 + Math.abs(x1 - x2) * 0.05);
          const midX = (x1 + x2) * 0.5;
          d = `M ${x1} ${y1} Q ${midX} ${Math.min(y1, y2) + lift}, ${x2} ${y2}`;
        }

        const cls = [
          "ag-edge",
          isCite ? "ag-edge--cite" : "ag-edge--flow",
          isStrong ? "ag-edge--strong" : "",
          isHi ? "is-connected" : "",
          isDim ? "is-dimmed" : "",
        ]
          .filter(Boolean)
          .join(" ");

        const marker = isHi || isStrong
          ? "url(#ag-arrow-accent)"
          : isCite
            ? "url(#ag-arrow-cite)"
            : "url(#ag-arrow-flow)";

        const path = svgEl("path", {
          d,
          class: cls,
          "marker-end": marker,
          "data-edge-rel": e.rel,
        });
        const title = svgEl("title");
        title.textContent = `${e.from} → ${e.to} (${RELATION_LABELS[e.rel] || e.rel})`;
        path.appendChild(title);
        edgeLayer.appendChild(path);
      }
      svg.appendChild(edgeLayer);

      // Nodes layer
      const nodeLayer = svgEl("g", { class: "ag-node-layer" });
      for (const pos of posById.values()) {
        const n = pos.node;
        const isSel = n.id === state.selectedId;
        const isEgo = n.id === state.egoNodeId;
        const isConn = connectedNodes.has(n.id);
        const isDim = state.selectedId && posById.has(state.selectedId) && !isConn;
        const isExternal = meta.mode !== "topic" && n.stratum !== state.stratum;

        const stateVariant =
          n.lane === "finding"
            ? n.state === "accepted"
              ? "ag-node--break-accepted"
              : n.state === "refuted" || n.state === "withdrawn" || n.state === "duplicate"
                ? "ag-node--muted"
                : "ag-node--break-pending"
            : n.isBundle
              ? "ag-node--bundle"
              : n.lane === "hold"
                ? n.amnesty
                  ? "ag-node--amnesty"
                  : "ag-node--hold"
                : n.lane === "question"
                  ? n.state === "open"
                    ? "ag-node--question-open"
                    : "ag-node--question"
                  : `ag-node--${n.lane}`;

        const g = svgEl("g", {
          class: [
            "ag-node",
            stateVariant,
            isSel ? "is-selected" : "",
            isEgo ? "is-ego" : "",
            isConn ? "is-connected" : "",
            isDim ? "is-dimmed" : "",
          ]
            .filter(Boolean)
            .join(" "),
          transform: `translate(${pos.x}, ${pos.y})`,
          role: "button",
          tabindex: "0",
          "data-node-id": n.id,
          "data-node-lane": n.lane,
          "data-untrusted": "",
        });

        // Stacked back-plate for +N hold bundles
        if (n.isBundle) {
          g.appendChild(
            svgEl("rect", {
              x: 4,
              y: 4,
              width: pos.w,
              height: pos.h,
              rx: 8,
              class: "ag-node-stack",
            }),
          );
        }

        const rx = n.lane === "hold" ? 8 : 2;
        g.appendChild(
          svgEl("rect", {
            x: 0,
            y: 0,
            width: pos.w,
            height: pos.h,
            rx,
            class: "ag-node-box",
          }),
        );

        // Left structural pillar for anchors & breaks
        if (n.lane === "anchor" || n.lane === "finding") {
          g.appendChild(
            svgEl("rect", {
              x: 0,
              y: 0,
              width: 4,
              height: pos.h,
              rx: 1,
              class: n.lane === "finding" ? "ag-node-bar ag-node-bar--break" : "ag-node-bar",
            }),
          );
        }

        // Line 1: Kind/Severity prefix + ID
        const prefix =
          n.isBundle
            ? "BUNDLE"
            : n.lane === "finding"
              ? `BREAK${n.severity ? `·${n.severity.slice(0, 4).toUpperCase()}` : ""}`
              : n.lane === "hold"
                ? n.amnesty
                  ? "AMNESTY"
                  : "HOLD"
                : n.lane === "question"
                  ? "QUESTION"
                  : n.lane === "review"
                    ? "REVIEW"
                    : n.lane === "followup"
                      ? "FOLLOW-UP"
                      : (n.id.split("-")[0] || "NODE");

        const kickerText = svgEl("text", { x: 10, y: 17, class: "ag-node-kicker" });
        const extLabel = isExternal ? ` [EXT]` : "";
        kickerText.textContent = n.isBundle
          ? `${prefix} · CLICK TO EXPAND`
          : clipText(`${prefix} · ${n.id}${extLabel}`, hasReviews ? 26 : 30);
        g.appendChild(kickerText);

        // Line 2: Record title
        const titleText = svgEl("text", { x: 10, y: 35, class: "ag-node-title" });
        titleText.textContent = clipText(n.title, hasReviews ? 27 : 31);
        g.appendChild(titleText);

        // Line 3: State + connectivity count
        const deg = (edgesOut.get(n.id)?.length || 0) + (edgesIn.get(n.id)?.length || 0);
        const metaText = svgEl("text", { x: 10, y: 51, class: "ag-node-meta" });
        metaText.textContent = n.isBundle
          ? `${n.memberIds.length} holds folded`
          : clipText(`${n.state}${deg > 0 ? ` · ${deg} links` : ""}`, 30);
        g.appendChild(metaText);

        // Click, double-click, keyboard handlers
        g.addEventListener("click", (ev) => {
          if (n.isBundle) {
            state.expandedBundles.add(n.id);
            renderGraph();
            return;
          }
          if (ev.metaKey || ev.ctrlKey) {
            window.location.assign(n.href);
            return;
          }
          selectNode(n.id);
        });

        g.addEventListener("dblclick", () => {
          if (!n.isBundle && n.href) {
            window.location.assign(n.href);
          }
        });

        g.addEventListener("keydown", (ev) => {
          if (ev.key === "Enter" || ev.key === " ") {
            ev.preventDefault();
            if (n.isBundle) {
              state.expandedBundles.add(n.id);
              renderGraph();
            } else {
              selectNode(n.id);
            }
          }
        });

        nodeLayer.appendChild(g);
      }
      svg.appendChild(nodeLayer);
    }

    // Populate Inline Issue & Connectivity Inspector
    function renderInspector(nodeId) {
      const n = nodeId ? nodesById.get(nodeId) : null;
      if (!n || !inspContent || !inspPlaceholder) {
        if (inspPlaceholder) inspPlaceholder.hidden = false;
        if (inspContent) inspContent.hidden = true;
        return;
      }

      inspPlaceholder.hidden = true;
      inspContent.hidden = false;

      const stInfo = stratumInfoById.get(n.stratum);
      const subInfo = sublayerTitleById.get(n.sublayer);
      if (inspZone) {
        const perim = stInfo?.perimeter === "core" ? "CORE" : "AUXILIARY";
        inspZone.textContent = `${perim} · Zone ${stInfo?.order || ""} ${stInfo?.short_title || n.stratum}${subInfo ? ` · ${subInfo.short_title}` : ""}`;
      }

      if (inspBadges) {
        inspBadges.textContent = "";
        inspBadges.appendChild(htmlEl("span", "tag", n.kind));
        const stCls =
          n.state === "accepted" || n.state === "valid"
            ? "tag tag-good"
            : n.state === "open" || n.state === "in-review"
              ? "tag tag-pending"
              : "tag";
        inspBadges.appendChild(htmlEl("span", stCls, n.state));
        if (n.severity) {
          const sevCls = n.severity === "critical" ? "tag sev-critical" : "tag";
          inspBadges.appendChild(htmlEl("span", sevCls, `severity: ${n.severity}`));
        }
      }

      if (inspId) inspId.textContent = n.id;
      if (inspTitle) inspTitle.textContent = n.title || n.id;
      if (inspSummary) {
        inspSummary.textContent = n.summary || "Open the full record to read the complete analysis, evidence, and history.";
      }
      if (inspPin) {
        if (n.pin) {
          inspPin.textContent = `Pinned: ${n.pin}`;
          inspPin.hidden = false;
        } else {
          inspPin.hidden = true;
        }
      }
      if (inspOpen) {
        inspOpen.setAttribute("href", n.href || "/findings/");
        inspOpen.textContent = `Open ${n.id} →`;
      }
      if (inspEgo) {
        const isAlreadyEgo = state.egoNodeId === n.id;
        inspEgo.textContent = isAlreadyEgo ? "Exit neighborhood" : "Center neighborhood";
      }

      // Build grouped Connected Tickets & Lineage section
      if (inspRelations) {
        inspRelations.textContent = "";

        const groups = [
          { key: "anchors", title: "Code & Spec Anchors", items: [] },
          { key: "questions", title: "Parent Question / Task", items: [] },
          { key: "answers", title: "Answers (Breaks & Holds)", items: [] },
          { key: "reviews", title: "Reviews & Verdicts", items: [] },
          { key: "followups", title: "Spawned Follow-Ups & Next Tasks", items: [] },
          { key: "related", title: "Related Tickets (Citations & Duplicates)", items: [] },
        ];
        const groupMap = Object.fromEntries(groups.map((g) => [g.key, g]));
        const seenPeer = new Set([n.id]);

        const pushRel = (groupKey, peerId, relLabel) => {
          if (!peerId || seenPeer.has(peerId)) return;
          seenPeer.add(peerId);
          const peer = nodesById.get(peerId);
          groupMap[groupKey].items.push({
            id: peerId,
            title: peer ? peer.title : peerId,
            state: peer ? peer.state : "",
            severity: peer ? peer.severity : null,
            href: peer ? peer.href : (peerId.startsWith("FND-") ? `/findings/${peerId}/` : `/node/${peerId}/`),
            relLabel,
            loaded: !!peer,
          });
        };

        for (const t of n.targets || []) pushRel("anchors", t, "target");
        if (n.parent_task) pushRel("questions", n.parent_task, "answers question");

        for (const e of edgesIn.get(n.id) || []) {
          const src = nodesById.get(e.from);
          const label = RELATION_LABELS[e.rel] || e.rel;
          if (CITATION_RELATIONS.has(e.rel)) pushRel("related", e.from, `${label} (incoming)`);
          else if (src?.lane === "anchor") pushRel("anchors", e.from, "anchor");
          else if (src?.lane === "question") pushRel("questions", e.from, label);
          else pushRel("related", e.from, label);
        }

        for (const e of edgesOut.get(n.id) || []) {
          const dst = nodesById.get(e.to);
          const label = RELATION_LABELS[e.rel] || e.rel;
          if (CITATION_RELATIONS.has(e.rel)) pushRel("related", e.to, label);
          else if (e.rel === "reviewed-by" || e.rel === "decided-by" || dst?.lane === "review") pushRel("reviews", e.to, label);
          else if (e.rel === "follow-up" || e.rel === "promoted-lead" || e.rel === "lead-task" || dst?.lane === "followup") pushRel("followups", e.to, label);
          else if (dst?.lane === "finding" || dst?.lane === "hold") pushRel("answers", e.to, label);
          else if (dst?.lane === "question") pushRel("questions", e.to, label);
          else pushRel("related", e.to, label);
        }

        let totalShown = 0;
        for (const grp of groups) {
          if (grp.items.length === 0) continue;
          totalShown += grp.items.length;
          const block = htmlEl("div", "ag-rel-group");
          block.appendChild(htmlEl("p", "ag-rel-heading", `${grp.title} (${grp.items.length})`));
          const ul = htmlEl("ul", "ag-rel-list");
          for (const item of grp.items.slice(0, 14)) {
            const li = htmlEl("li", "ag-rel-item");
            const focusBtn = htmlEl("button", "ag-rel-focus");
            focusBtn.type = "button";
            focusBtn.appendChild(htmlEl("span", "mono ag-rel-id", item.id));
            const metaBit = [item.relLabel, item.severity || item.state].filter(Boolean).join(" · ");
            if (metaBit) focusBtn.appendChild(htmlEl("span", "ag-rel-badge mono", metaBit));
            focusBtn.appendChild(htmlEl("span", "ag-rel-title", clipText(item.title, 68)));
            focusBtn.addEventListener("click", async () => {
              if (!nodesById.has(item.id)) {
                // Load remaining zone shards if cross-zone reference wasn't loaded yet
                for (const s of meta.strata || []) {
                  if (!shardLoaded.has(s.id)) await ensureShard(s.id);
                  if (nodesById.has(item.id)) break;
                }
              }
              if (nodesById.has(item.id)) {
                state.egoNodeId = item.id;
                state.selectedId = item.id;
                renderGraph();
                renderInspector(item.id);
              } else {
                window.location.assign(item.href);
              }
            });
            li.appendChild(focusBtn);

            const openLink = htmlEl("a", "ag-rel-open mono", "Open →");
            openLink.setAttribute("href", item.href);
            openLink.setAttribute("aria-label", `Open ${item.id} page`);
            li.appendChild(openLink);
            ul.appendChild(li);
          }
          block.appendChild(ul);
          inspRelations.appendChild(block);
        }

        if (totalShown === 0) {
          inspRelations.appendChild(htmlEl("p", "muted", "No direct ticket connections recorded in this slice."));
        }
      }
    }

    function selectNode(nodeId) {
      state.selectedId = nodeId;
      renderGraph();
      renderInspector(nodeId);
    }

    function autoPickDefaultSelection() {
      const { nodes } = selectActiveSubgraph();
      if (state.selectedId && nodes.some((n) => n.id === state.selectedId)) {
        renderInspector(state.selectedId);
        return;
      }
      const best =
        nodes.find((n) => n.lane === "finding" && n.state === "accepted") ||
        nodes.find((n) => n.lane === "finding") ||
        nodes.find((n) => n.lane === "question") ||
        nodes.find((n) => !n.isBundle);
      state.selectedId = best ? best.id : null;
      renderGraph();
      renderInspector(state.selectedId);
    }

    // Event bindings: Zone buttons
    section.addEventListener("click", async (ev) => {
      const target = ev.target instanceof Element ? ev.target : null;
      if (!target) return;

      const stratumBtn = target.closest("[data-graph-stratum]");
      if (stratumBtn) {
        const nextStratum = stratumBtn.getAttribute("data-graph-stratum");
        if (!nextStratum) return;
        state.stratum = nextStratum;
        state.sublayer = "";
        state.topicId = "__overview__";
        state.egoNodeId = null;
        state.selectedId = null;
        state.expandedBundles.clear();
        syncStratumPills();
        syncSublayerPills();
        await ensureShard(nextStratum);
        syncTopicOptions();
        renderGraph();
        autoPickDefaultSelection();
        return;
      }

      const subBtn = target.closest("[data-graph-sublayer]");
      if (subBtn) {
        state.sublayer = subBtn.getAttribute("data-graph-sublayer") || "";
        state.topicId = "__overview__";
        state.egoNodeId = null;
        state.selectedId = null;
        state.expandedBundles.clear();
        for (const b of section.querySelectorAll("[data-graph-sublayer]")) {
          b.setAttribute("aria-pressed", (b.getAttribute("data-graph-sublayer") || "") === state.sublayer ? "true" : "false");
        }
        await ensureShard(state.stratum);
        syncTopicOptions();
        renderGraph();
        autoPickDefaultSelection();
        return;
      }

      const toggleBtn = target.closest("[data-graph-toggle]");
      if (toggleBtn) {
        const key = toggleBtn.getAttribute("data-graph-toggle");
        if (key && key in state.toggles) {
          state.toggles[key] = !state.toggles[key];
          toggleBtn.setAttribute("aria-pressed", state.toggles[key] ? "true" : "false");
          if (key === "bundleHolds" && state.toggles.bundleHolds) state.expandedBundles.clear();
          renderGraph();
        }
        return;
      }

      const zoomBtn = target.closest("[data-graph-zoom]");
      if (zoomBtn) {
        const dir = zoomBtn.getAttribute("data-graph-zoom");
        if (dir === "in") state.zoom = Math.min(1.75, Math.round((state.zoom + 0.2) * 100) / 100);
        else if (dir === "out") state.zoom = Math.max(0.65, Math.round((state.zoom - 0.2) * 100) / 100);
        else state.zoom = 1;
        renderGraph();
      }
    });

    if (topicSelect) {
      topicSelect.addEventListener("change", async () => {
        state.topicId = topicSelect.value;
        state.egoNodeId = null;
        state.selectedId = null;
        state.expandedBundles.clear();
        await ensureShard(state.stratum);
        renderGraph();
        autoPickDefaultSelection();
      });
    }

    if (exitEgoBtn) {
      exitEgoBtn.addEventListener("click", () => {
        state.egoNodeId = null;
        renderGraph();
        renderInspector(state.selectedId);
      });
    }

    if (inspEgo) {
      inspEgo.addEventListener("click", () => {
        if (!state.selectedId) return;
        state.egoNodeId = state.egoNodeId === state.selectedId ? null : state.selectedId;
        renderGraph();
        renderInspector(state.selectedId);
      });
    }

    // Ticket / Anchor quick search & jump
    if (searchInput && searchResults) {
      let searchSeq = 0;
      searchInput.addEventListener("input", async () => {
        const q = searchInput.value.trim().toLowerCase();
        if (q.length < 2) {
          searchResults.hidden = true;
          searchResults.textContent = "";
          return;
        }
        const mySeq = ++searchSeq;
        await ensureShard(state.stratum);
        if (mySeq !== searchSeq) return;

        const matches = [];
        for (const n of nodesById.values()) {
          if (meta.mode !== "topic" && meta.fixedStratum && n.stratum !== meta.fixedStratum) continue;
          const hay = `${n.id} ${n.title} ${n.summary} ${(n.targets || []).join(" ")}`.toLowerCase();
          if (hay.includes(q)) {
            const exactPrefix = n.id.toLowerCase().startsWith(q) ? 100 : 0;
            const zoneBonus = n.stratum === state.stratum ? 20 : 0;
            const kindBonus = n.lane === "finding" ? 15 : n.lane === "question" ? 10 : n.lane === "anchor" ? 12 : 0;
            matches.push({ n, score: exactPrefix + zoneBonus + kindBonus });
          }
        }
        matches.sort((a, b) => b.score - a.score || a.n.id.localeCompare(b.n.id));

        searchResults.textContent = "";
        if (matches.length === 0) {
          searchResults.appendChild(htmlEl("p", "ag-search-empty", "No matching records in loaded zones."));
          searchResults.hidden = false;
          return;
        }

        for (const { n } of matches.slice(0, 10)) {
          const btn = htmlEl("button", "ag-search-hit");
          btn.type = "button";
          btn.appendChild(htmlEl("span", "mono ag-hit-id", n.id));
          btn.appendChild(htmlEl("span", "tag", n.kind));
          btn.appendChild(htmlEl("span", "ag-hit-title", clipText(n.title, 72)));
          btn.addEventListener("click", async () => {
            searchResults.hidden = true;
            searchInput.value = n.id;
            if (meta.mode === "hub" && n.stratum !== state.stratum) {
              state.stratum = n.stratum;
              state.sublayer = "";
              syncStratumPills();
              syncSublayerPills();
              await ensureShard(n.stratum);
              syncTopicOptions();
            }
            state.egoNodeId = n.id;
            state.selectedId = n.id;
            renderGraph();
            renderInspector(n.id);
          });
          searchResults.appendChild(btn);
        }
        searchResults.hidden = false;
      });

      document.addEventListener("click", (ev) => {
        if (ev.target instanceof Node && !searchInput.contains(ev.target) && !searchResults.contains(ev.target)) {
          searchResults.hidden = true;
        }
      });
    }

    // Wire external Topographical Map drill-down buttons targeting this workbench
    const wbId = section.id;
    for (const drillBtn of document.querySelectorAll(`[data-topo-drill][data-drill-target='${wbId}']`)) {
      drillBtn.addEventListener("click", async () => {
        const targetStratum = drillBtn.getAttribute("data-drill-stratum") || state.stratum;
        const targetSublayer = drillBtn.getAttribute("data-drill-sublayer") || "";
        const targetTopic = drillBtn.getAttribute("data-drill-topic") || "";

        state.stratum = targetStratum;
        state.sublayer = targetSublayer;
        state.topicId = targetTopic || "__overview__";
        state.egoNodeId = null;
        state.selectedId = null;
        state.expandedBundles.clear();

        syncStratumPills();
        syncSublayerPills();
        await ensureShard(targetStratum);
        syncTopicOptions();
        renderGraph();
        autoPickDefaultSelection();

        section.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    }

    // Drag-to-pan on wide SVG canvas
    if (scrollBox) {
      let dragging = false;
      let startX = 0;
      let startLeft = 0;
      scrollBox.addEventListener("mousedown", (ev) => {
        if (ev.button !== 0 || (ev.target instanceof Element && ev.target.closest(".ag-node"))) return;
        dragging = true;
        startX = ev.clientX;
        startLeft = scrollBox.scrollLeft;
      });
      window.addEventListener("mousemove", (ev) => {
        if (!dragging) return;
        scrollBox.scrollLeft = startLeft - (ev.clientX - startX);
      });
      window.addEventListener("mouseup", () => {
        dragging = false;
      });
    }

    // Initial render + background shard warm-up
    syncStratumPills();
    syncSublayerPills();
    syncTopicOptions();
    renderGraph();
    autoPickDefaultSelection();

    if (meta.mode !== "topic") {
      ensureShard(state.stratum).then(() => {
        syncTopicOptions();
        renderGraph();
        autoPickDefaultSelection();
      });
    }
  }

  for (const section of document.querySelectorAll("[data-atlas-workbench]")) {
    initWorkbench(section);
  }
})();
