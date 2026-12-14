// Site-side Knowledge Web & Topographical Graph index:
// Builds the 4-zone Knowledge Atlas (Spec & Formal Proofs, Core Consensus, Core Node Impl, Auxiliary Apps),
// architectural sub-layer rollups, and multi-hop Q&A + Related-Ticket graph payloads once per Astro build.
import {
  STRATA,
  SUBLAYERS_BY_STRATUM,
  buildKnowledgeAtlas,
  classifySublayer,
  lineageTree,
  planDigestShards,
  type DigestShardPlan,
  type KnowledgeAtlas,
  type LineageRelation,
  type LiveRecordFact,
  type NodeStatus,
  type Severity,
  type Stratum,
  type SublayerDef,
  type TopicCluster,
} from "@shrincs/checker";
import { blobUrl } from "./config.ts";
import {
  askedQuestions,
  designationFor,
  designations,
  findings,
  followUps,
  loginOf,
  nodeIndex,
  nodeStatus,
  outcomes,
  personHref,
  personInfo,
  policy,
  repo,
  sha256,
  tasks,
} from "./data.ts";

const nodeStatuses: Record<string, NodeStatus> = {};
for (const id of nodeIndex.keys()) {
  const st = nodeStatus(id);
  if (st) nodeStatuses[id] = st;
}

const liveTaskStates = new Map<string, string>(tasks.map((t) => [t.id, t.state]));

export const knowledgeAtlas: KnowledgeAtlas = buildKnowledgeAtlas(repo, {
  policy,
  outcomes: [...outcomes.values()],
  nodeStatuses,
  followUps,
  liveTaskStates,
  computeAllShas: true,
});

export const digestShards: DigestShardPlan[] = planDigestShards(knowledgeAtlas);

export { STRATA, SUBLAYERS_BY_STRATUM, lineageTree, type Severity, type Stratum, type SublayerDef, type TopicCluster };

const findingIdSet = new Set(findings.map((f) => f.id));
const followUpIdSet = new Set(followUps.map((f) => f.id));
const askedIdSet = new Set(askedQuestions.map((x) => x.q.id));
const covPathById = new Map<string, string>(
  repo.coverage.map((c) => [String((c.data as Record<string, unknown>).id ?? ""), c.path]),
);

/** Canonical issue/record URL on shrincs.review (guaranteed non-404 fallback for every record type). */
export function recordHref(id: string): string {
  if (id.startsWith("FND-")) return findingIdSet.has(id) ? `/findings/${id}/` : `/findings/`;
  if (id.startsWith("LEAD-")) return nodeIndex.has(id) || followUpIdSet.has(id) ? `/leads/${id}/` : `/leads/`;
  if (id.startsWith("QST-")) return nodeIndex.has(id) ? `/questions/${id}/` : `/questions/`;
  if (id.startsWith("ASK-")) return askedIdSet.has(id) ? `/questions/#${id}` : `/questions/`;
  if (nodeIndex.has(id)) return `/node/${id}/`;
  if (id.startsWith("COV-") && covPathById.has(id)) return blobUrl(covPathById.get(id)!);
  if (id.startsWith("GRV-")) return `/graveyard/#${id}`;
  if (id.startsWith("TASK-")) return `/board/`;
  return `/findings/`;
}

export function topicFingerprint(t: TopicCluster): string {
  return sha256(
    JSON.stringify({
      id: t.id,
      stratum: t.stratum,
      sublayer: t.sublayer,
      authored: t.authored,
      freshness: t.freshness,
      counts: t.counts,
      findings: t.finding_ids,
      holds: t.hold_ids,
      upgraded: t.upgraded_graveyard_ids,
    }),
  );
}

// ---------------------------------------------------------------- Architectural Sub-layer Rollups (Topographical Map)

export interface SublayerSummary {
  def: SublayerDef;
  counts: {
    topics: number;
    anchors: number;
    tasks: number;
    tasks_open: number;
    breaks_accepted: number;
    breaks_in_review: number;
    holds_active: number;
    holds_upgraded: number;
    follow_ups: number;
    severities_accepted: Record<Severity, number>;
  };
  risk_score: number;
  invariant_score: number;
  top_topics: TopicCluster[];
  top_anchors: { id: string; title: string; kind: string }[];
}

export interface TopologyOverview {
  core_strata: Stratum[];
  auxiliary_strata: Stratum[];
  sublayers_by_stratum: Record<Stratum, SublayerSummary[]>;
  sublayer_lookup: Map<string, SublayerDef>;
  core_totals: {
    tasks: number;
    breaks_accepted: number;
    breaks_in_review: number;
    holds_active: number;
    topics: number;
  };
  aux_totals: {
    tasks: number;
    breaks_accepted: number;
    breaks_in_review: number;
    holds_active: number;
    topics: number;
  };
}

function buildTopologyOverview(): TopologyOverview {
  const sublayerLookup = new Map<string, SublayerDef>();
  const sublayersByStratum = {} as Record<Stratum, SublayerSummary[]>;

  for (const s of STRATA) {
    const defs = SUBLAYERS_BY_STRATUM[s];
    for (const d of defs) sublayerLookup.set(d.id, d);

    const topicsInStratum = knowledgeAtlas.strata[s].topic_ids
      .map((id) => knowledgeAtlas.topics.get(id)!)
      .filter(Boolean);

    const anchorsBySub = new Map<string, { id: string; title: string; kind: string }[]>();
    for (const cid of knowledgeAtlas.curatedNodeIds) {
      const rec = knowledgeAtlas.records.get(cid);
      if (!rec || rec.stratum !== s || rec.kind === "pin") continue;
      const arr = anchorsBySub.get(rec.sublayer) ?? [];
      arr.push({ id: rec.id, title: rec.title, kind: rec.kind });
      anchorsBySub.set(rec.sublayer, arr);
    }

    sublayersByStratum[s] = defs.map((def) => {
      const subTopics = topicsInStratum.filter((t) => t.sublayer === def.id);
      const sev: Record<Severity, number> = { critical: 0, high: 0, medium: 0, low: 0, informational: 0 };
      let tasksCount = 0;
      let tasksOpen = 0;
      let breaksAcc = 0;
      let breaksRev = 0;
      let holdsAct = 0;
      let holdsUpg = 0;
      let fus = 0;
      let riskSum = 0;
      let invSum = 0;

      for (const r of knowledgeAtlas.records.values()) {
        if (r.stratum !== s || r.sublayer !== def.id) continue;
        if (r.kind === "task") {
          tasksCount++;
          if (r.state === "open" || r.state === "full" || r.state === "proposed") tasksOpen++;
        } else if (r.kind === "finding") {
          if (r.state === "accepted") {
            breaksAcc++;
            sev[r.severity ?? "informational"]++;
          } else if (!["refuted", "withdrawn", "duplicate", "intake-rejected"].includes(r.state)) {
            breaksRev++;
          }
        } else if (r.kind === "graveyard") {
          if (r.amnesty_promoted_to || r.state === "superseded-by-finding") holdsUpg++;
          else if (r.state !== "rejected") holdsAct++;
        } else if (r.kind === "follow-up") {
          fus++;
        }
      }

      for (const t of subTopics) {
        riskSum += t.risk_score;
        invSum += t.invariant_score;
      }

      const anchors = anchorsBySub.get(def.id) ?? [];
      return {
        def,
        counts: {
          topics: subTopics.length,
          anchors: anchors.length,
          tasks: tasksCount,
          tasks_open: tasksOpen,
          breaks_accepted: breaksAcc,
          breaks_in_review: breaksRev,
          holds_active: holdsAct,
          holds_upgraded: holdsUpg,
          follow_ups: fus,
          severities_accepted: sev,
        },
        risk_score: Math.round(riskSum * 10) / 10,
        invariant_score: Math.round(invSum * 10) / 10,
        top_topics: subTopics.slice(0, 4),
        top_anchors: anchors.slice(0, 6),
      };
    });
  }

  const coreStrata = STRATA.filter((s) => knowledgeAtlas.strata[s].perimeter === "core");
  const auxStrata = STRATA.filter((s) => knowledgeAtlas.strata[s].perimeter === "auxiliary");

  const sumStrata = (keys: Stratum[]) =>
    keys.reduce(
      (acc, k) => {
        const c = knowledgeAtlas.strata[k].counts;
        acc.tasks += c.tasks;
        acc.breaks_accepted += c.findings_accepted;
        acc.breaks_in_review += c.findings_in_review;
        acc.holds_active += c.graveyard_active_holds;
        acc.topics += c.topics;
        return acc;
      },
      { tasks: 0, breaks_accepted: 0, breaks_in_review: 0, holds_active: 0, topics: 0 },
    );

  return {
    core_strata: coreStrata,
    auxiliary_strata: auxStrata,
    sublayers_by_stratum: sublayersByStratum,
    sublayer_lookup: sublayerLookup,
    core_totals: sumStrata(coreStrata),
    aux_totals: sumStrata(auxStrata),
  };
}

export const topologyOverview: TopologyOverview = buildTopologyOverview();

// ---------------------------------------------------------------- Multi-Scale Q&A & Ticket Connectivity Graph Payloads

export type GraphLaneKind = "anchor" | "question" | "finding" | "hold" | "review" | "followup";

export interface GraphNodePayload {
  id: string;
  lane: GraphLaneKind;
  kind: string;
  stratum: Stratum;
  sublayer: string;
  state: string;
  severity: Severity | null;
  amnesty: string | null;
  parent_task: string | null;
  pin: string | null;
  href: string;
  targets: string[];
  topic: string | null;
  title: string;
  summary: string;
}

export type GraphEdgeRelation = LineageRelation | "anchored-at" | "opened-task";

export interface GraphEdgePayload {
  from: string;
  to: string;
  rel: GraphEdgeRelation;
}

export interface GraphTopicOption {
  id: string;
  slug: string;
  stratum: Stratum;
  sublayer: string;
  title: string;
  anchors: string[];
  risk: number;
  invariant: number;
  breaks: number;
  holds: number;
  tasks: number;
}

export interface AtlasGraphPayload {
  scope: string;
  stratum: Stratum | "all";
  default_topic: string | null;
  topics: GraphTopicOption[];
  nodes: GraphNodePayload[];
  edges: GraphEdgePayload[];
}

function laneOfKind(kind: string, id: string): GraphLaneKind {
  if (kind === "finding") return "finding";
  if (kind === "graveyard" || kind === "coverage") return "hold";
  if (kind === "task" || kind === "question" || id.startsWith("ASK-") || id.startsWith("QST-")) return "question";
  if (kind === "review" || kind === "decision") return "review";
  if (kind === "follow-up" || kind === "lead") return "followup";
  return "anchor";
}

function clip(s: string | null | undefined, max: number): string {
  if (!s) return "";
  const clean = s.replace(/\s+/g, " ").trim();
  return clean.length <= max ? clean : `${clean.slice(0, max - 1)}…`;
}

// Primary topic lookup per record ID
const primaryTopicOfRecord = new Map<string, string>();
for (const t of knowledgeAtlas.topics.values()) {
  for (const a of t.anchors) if (!primaryTopicOfRecord.has(a)) primaryTopicOfRecord.set(a, t.id);
  for (const id of t.finding_ids) primaryTopicOfRecord.set(id, t.id);
  for (const id of t.upgraded_graveyard_ids) primaryTopicOfRecord.set(id, t.id);
  for (const id of t.hold_ids) primaryTopicOfRecord.set(id, t.id);
  for (const id of t.task_ids) if (!primaryTopicOfRecord.has(id)) primaryTopicOfRecord.set(id, t.id);
  for (const id of t.follow_up_ids) primaryTopicOfRecord.set(id, t.id);
}

function toGraphNode(r: LiveRecordFact): GraphNodePayload {
  let topic = primaryTopicOfRecord.get(r.id) ?? null;
  if (!topic && r.parent_task) topic = primaryTopicOfRecord.get(r.parent_task) ?? null;
  if (!topic && r.targets[0]) {
    const cand = knowledgeAtlas.topicsByTarget.get(r.targets[0])?.find((tid) => knowledgeAtlas.topics.get(tid)?.stratum === r.stratum);
    topic = cand ?? knowledgeAtlas.topicsByTarget.get(r.targets[0])?.[0] ?? null;
  }
  return {
    id: r.id,
    lane: laneOfKind(r.kind, r.id),
    kind: r.kind,
    stratum: r.stratum,
    sublayer: r.sublayer,
    state: r.state,
    severity: r.severity,
    amnesty: r.amnesty_promoted_to,
    parent_task: r.parent_task,
    pin: r.pin_hint,
    href: recordHref(r.id),
    targets: r.targets.slice(0, 6),
    topic,
    title: clip(r.title, 165),
    summary: clip(r.summary, 320),
  };
}

function topicOption(t: TopicCluster): GraphTopicOption {
  return {
    id: t.id,
    slug: t.slug,
    stratum: t.stratum,
    sublayer: t.sublayer,
    title: clip(t.title, 120),
    anchors: t.anchors.slice(0, 6),
    risk: t.risk_score,
    invariant: t.invariant_score,
    breaks: t.finding_ids.length,
    holds: t.hold_ids.length,
    tasks: t.counts.tasks,
  };
}

/** Build a subgraph payload for a given set of seed record IDs (expanding 1-hop Q&A, reviews, follow-ups, anchors, and ticket citations). */
export function buildSubgraphFromSeeds(
  scope: string,
  stratum: Stratum | "all",
  seedIds: Iterable<string>,
  topicsList: TopicCluster[],
  defaultTopic: string | null,
  opts: { maxRoutineHoldsPerTopic?: number; includeAllInStratum?: Stratum } = {},
): AtlasGraphPayload {
  const includedIds = new Set<string>();

  if (opts.includeAllInStratum) {
    const st = opts.includeAllInStratum;
    for (const r of knowledgeAtlas.records.values()) {
      if (r.stratum === st && r.kind !== "web-digest" && r.kind !== "web-topic") {
        // Skip historical R0 pins when R1 is active unless directly referenced
        if (r.kind === "pin" && r.state === "historical") continue;
        includedIds.add(r.id);
      }
    }
  } else {
    for (const id of seedIds) {
      if (knowledgeAtlas.records.has(id)) includedIds.add(id);
    }
  }

  // Expand immediate provenance, answers, reviews, follow-ups, ticket citations, and curated target anchors for seeds
  const snapshotSeeds = [...includedIds];
  for (const id of snapshotSeeds) {
    const r = knowledgeAtlas.records.get(id);
    if (!r) continue;
    if (r.parent_task && knowledgeAtlas.records.has(r.parent_task)) includedIds.add(r.parent_task);
    for (const tgt of r.targets.slice(0, 4)) {
      if (knowledgeAtlas.records.has(tgt)) includedIds.add(tgt);
    }
    let outGrvAdded = 0;
    for (const e of knowledgeAtlas.edgesOut.get(id) ?? []) {
      if (e.relation === "summarized-in") continue;
      const peer = knowledgeAtlas.records.get(e.to);
      if (!peer) continue;
      if (peer.kind === "graveyard" && !includedIds.has(e.to)) {
        if (stratum !== "all" && peer.stratum !== stratum) continue;
        if (outGrvAdded >= 4) continue;
        outGrvAdded++;
      }
      includedIds.add(e.to);
    }
    let inGrvAdded = 0;
    for (const e of knowledgeAtlas.edgesIn.get(id) ?? []) {
      if (e.relation === "summarized-in") continue;
      const peer = knowledgeAtlas.records.get(e.from);
      if (!peer) continue;
      if (peer.kind === "graveyard" && !includedIds.has(e.from)) {
        if (stratum !== "all" && peer.stratum !== stratum) continue;
        if (inGrvAdded >= 3) continue;
        inGrvAdded++;
      }
      includedIds.add(e.from);
    }
  }

  const nodes: GraphNodePayload[] = [];
  for (const id of includedIds) {
    const r = knowledgeAtlas.records.get(id);
    if (r) nodes.push(toGraphNode(r));
  }

  // Also inject API-asked questions (`ASK-*`) whose task or target falls in `includedIds`
  const extraEdges: GraphEdgePayload[] = [];
  for (const aq of askedQuestions) {
    const taskMatch = aq.q.task && includedIds.has(aq.q.task);
    const targetMatch = aq.q.targets.some((t) => includedIds.has(t));
    if (!taskMatch && !targetMatch) continue;
    const refRec = (aq.q.task ? knowledgeAtlas.records.get(aq.q.task) : undefined) ??
      (aq.q.targets[0] ? knowledgeAtlas.records.get(aq.q.targets[0]) : undefined);
    const aqStratum = refRec?.stratum ?? (stratum === "all" ? "core-protocol" : stratum);
    const aqSub = refRec?.sublayer ?? classifySublayer(aqStratum, { id: aq.q.id, targets: aq.q.targets });
    includedIds.add(aq.q.id);
    nodes.push({
      id: aq.q.id,
      lane: "question",
      kind: "asked-question",
      stratum: aqStratum,
      sublayer: aqSub,
      state: aq.q.task_state ?? aq.q.state,
      severity: null,
      amnesty: null,
      parent_task: null,
      pin: null,
      href: recordHref(aq.q.id),
      targets: aq.q.targets.slice(0, 6),
      topic: (aq.q.task ? primaryTopicOfRecord.get(aq.q.task) : null) ?? null,
      title: clip(aq.title || aq.q.id, 165),
      summary: clip(aq.question, 320),
    });
    if (aq.q.task && includedIds.has(aq.q.task)) {
      extraEdges.push({ from: aq.q.id, to: aq.q.task, rel: "opened-task" });
    }
    for (const tgt of aq.q.targets) {
      if (includedIds.has(tgt) && knowledgeAtlas.curatedNodeIds.has(tgt)) {
        extraEdges.push({ from: tgt, to: aq.q.id, rel: "anchored-at" });
      }
    }
  }

  const edgeDedup = new Set<string>();
  const edges: GraphEdgePayload[] = [];
  const pushEdge = (from: string, to: string, rel: GraphEdgeRelation) => {
    if (!from || !to || from === to || !includedIds.has(from) || !includedIds.has(to)) return;
    const k = `${from}|${to}|${rel}`;
    if (edgeDedup.has(k)) return;
    edgeDedup.add(k);
    edges.push({ from, to, rel });
  };

  for (const e of extraEdges) pushEdge(e.from, e.to, e.rel);

  for (const id of includedIds) {
    for (const e of knowledgeAtlas.edgesOut.get(id) ?? []) {
      if (e.relation === "summarized-in") continue;
      pushEdge(e.from, e.to, e.relation);
    }
    const r = knowledgeAtlas.records.get(id);
    if (!r) continue;
    // Wire Anchor -> Task/Question (and Anchor -> Unsolicited Finding/Hold with no parent_task inside includedIds)
    if (r.kind === "task" || r.kind === "question") {
      for (const tgt of r.targets.slice(0, 4)) {
        if (knowledgeAtlas.curatedNodeIds.has(tgt)) pushEdge(tgt, r.id, "anchored-at");
      }
    } else if ((r.kind === "finding" || r.kind === "graveyard" || r.kind === "coverage") && (!r.parent_task || !includedIds.has(r.parent_task))) {
      for (const tgt of r.targets.slice(0, 3)) {
        if (knowledgeAtlas.curatedNodeIds.has(tgt)) pushEdge(tgt, r.id, "anchored-at");
      }
    }
  }

  return {
    scope,
    stratum,
    default_topic: defaultTopic,
    topics: topicsList.map(topicOption),
    nodes,
    edges,
  };
}

/** Fast, bounded static graph shard for one zone (`/atlas/graph/[stratum].json`):
 *  100% of anchors, findings, reviews, follow-ups, open/answered Q&A tasks, and amnesty-upgraded items in the zone,
 *  plus top high-signal holds per topic so zone shards load in milliseconds over the network. */
export function buildStratumGraphShard(stratum: Stratum): AtlasGraphPayload {
  const topicsList = knowledgeAtlas.strata[stratum].topic_ids
    .map((id) => knowledgeAtlas.topics.get(id)!)
    .filter(Boolean);

  const seeds = new Set<string>();
  for (const r of knowledgeAtlas.records.values()) {
    if (r.stratum !== stratum || r.kind === "web-digest" || r.kind === "web-topic") continue;
    if (r.kind === "pin" && r.state === "historical") continue;
    if (
      r.kind === "finding" ||
      r.kind === "review" ||
      r.kind === "decision" ||
      r.kind === "follow-up" ||
      r.kind === "lead" ||
      r.kind === "question" ||
      r.kind === "coverage" ||
      knowledgeAtlas.curatedNodeIds.has(r.id)
    ) {
      seeds.add(r.id);
      if (r.parent_task) seeds.add(r.parent_task);
    } else if (r.kind === "task" && (r.state === "open" || r.state === "full" || r.state === "proposed")) {
      seeds.add(r.id);
    } else if (r.kind === "graveyard" && (r.amnesty_promoted_to || r.state === "superseded-by-finding")) {
      seeds.add(r.id);
      if (r.parent_task) seeds.add(r.parent_task);
    }
  }

  // Include top 12 holds (and their parent tasks) per topic in the zone shard
  for (const t of topicsList) {
    for (const hid of t.hold_ids.slice(0, 12)) {
      seeds.add(hid);
      const hr = knowledgeAtlas.records.get(hid);
      if (hr?.parent_task) seeds.add(hr.parent_task);
    }
    for (const tid of t.task_ids.slice(0, 14)) {
      seeds.add(tid);
    }
  }

  return buildSubgraphFromSeeds(
    `stratum:${stratum}`,
    stratum,
    seeds,
    topicsList,
    topicsList[0]?.id ?? null,
  );
}

/** Pre-embedded initial graph for a single topic page (`/atlas/topic/[slug]/`) — renders immediately without extra fetch. */
export function buildTopicGraphPayload(topic: TopicCluster): AtlasGraphPayload {
  const seeds = new Set<string>([
    ...topic.anchors,
    ...topic.finding_ids.slice(0, 80),
    ...topic.upgraded_graveyard_ids,
    ...topic.open_task_ids.slice(0, 50),
    ...topic.follow_up_ids.slice(0, 50),
    ...topic.hold_ids.slice(0, 90),
    ...topic.task_ids.slice(0, 90),
  ]);
  return buildSubgraphFromSeeds(`topic:${topic.id}`, topic.stratum, seeds, [topic], topic.id);
}

/** Pre-embedded initial cross-zone highlight graph for `/atlas/` or `/atlas/[stratum]/` before full shard lazy-loads. */
export function buildInitialOverviewGraph(stratum: Stratum | "all"): AtlasGraphPayload {
  const strataToSample = stratum === "all" ? [...STRATA] : [stratum];
  const topicsList = strataToSample.flatMap((s) =>
    knowledgeAtlas.strata[s].topic_ids.map((id) => knowledgeAtlas.topics.get(id)!).filter(Boolean),
  );
  const topPerStratum = stratum === "all" ? 3 : 8;
  const featuredTopics = strataToSample.flatMap((s) =>
    knowledgeAtlas.strata[s].topic_ids
      .slice(0, topPerStratum)
      .map((id) => knowledgeAtlas.topics.get(id)!)
      .filter(Boolean),
  );

  const seeds = new Set<string>();
  for (const t of featuredTopics) {
    for (const a of t.anchors.slice(0, 3)) seeds.add(a);
    for (const fid of t.finding_ids.slice(0, 12)) seeds.add(fid);
    for (const uid of t.upgraded_graveyard_ids.slice(0, 8)) seeds.add(uid);
    for (const fu of t.follow_up_ids.slice(0, 8)) seeds.add(fu);
    for (const ot of t.open_task_ids.slice(0, 8)) seeds.add(ot);
    for (const hid of t.hold_ids.slice(0, 14)) seeds.add(hid);
  }

  return buildSubgraphFromSeeds(
    stratum === "all" ? "atlas:overview" : `stratum-preview:${stratum}`,
    stratum,
    seeds,
    topicsList,
    featuredTopics[0]?.id ?? topicsList[0]?.id ?? null,
  );
}

// ---------------------------------------------------------------- Swarm Knowledge Graph & Full-Corpus Constellation

/**
 * Enriched node tuple for the Force-Directed Swarm Knowledge Graph & 40k Topological Constellation:
 * [
 *   0:id, 1:cat, 2:zoneIdx, 3:subIdx, 4:x, 5:y, 6:sevOrRole, 7:stateIdx,
 *   8:title, 9:hrefCode, 10:pinOrMeta, 11:importance, 12:confidencePct,
 *   13:agentsStr, 14:evidenceSummary, 15:forceSeed
 * ]
 *
 * Categories (`cat` 0..10):
 *   0  = Proofs, Spec & Research Papers (SHRINCS.md, Rocq, Lean 4, Security Analysis papers)
 *   1  = Implementations & Code Subsystems (Core Consensus, Core Node, Python ref, Wallets, Crates)
 *   2  = Question — Open Frontier
 *   3  = Question — Answered
 *   4  = Finding — Accepted Break
 *   5  = Finding — Under Review / Contested
 *   6  = Finding — Refuted / Duplicate
 *   7  = Tested Hold — Confirmed Invariant (GRV / COV)
 *   8  = Verification Review / Decision (REV / DEC)
 *   9  = Spawned Follow-Up Lead (LEAD)
 *   10 = Swarm Agent / Contributor (`sevOrRole`: 1=Finder, 2=Verifier/Reviewer, 3=Implementer/Maintainer, 4=Auto-Reviewer AI)
 *
 * Edge Relation Codes (`relCode` 0..3):
 *   0 = Dependency / Structural Target (`depends-on`, `targets`, `spawned-from`, `opened-task`, `refines`)
 *   1 = Review & Agent Provenance (`authored-by`, `cites-ticket`, provisional review)
 *   2 = Confirmation (supporting `REV-*` verdict, confirming `DEC-*`, `GRV-*` invariant hold confirmation)
 *   3 = Contradiction / Refutation (refuting `REV-*` verdict, `contradicts`, `refutes`, `duplicate-of`, `supersedes`, `amnesty-upgraded-to`)
 */
export type ConstellationDotTuple = [
  string,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  string,
  string,
  string,
  number,
  number,
  string,
  string,
  number,
];

export interface ConstellationZoneBand {
  id: Stratum;
  idx: number;
  order: number;
  perimeter: "core" | "auxiliary";
  title: string;
  short_title: string;
  x0: number;
  x1: number;
  y0: number;
  y1: number;
  dot_count: number;
}

export interface ConstellationSublayerBand {
  id: string;
  idx: number;
  stratum: Stratum;
  zone_idx: number;
  short_title: string;
  x0: number;
  x1: number;
  y0: number;
  y1: number;
  dot_count: number;
}

export interface ConstellationPayload {
  width: number;
  height: number;
  is_full: boolean;
  total_corpus_dots: number;
  total_corpus_edges: number;
  isolation_x: number;
  isolation_y: number;
  zones: ConstellationZoneBand[];
  sublayers: ConstellationSublayerBand[];
  /** Deduplicated state string table referenced by `dot[7]` (`stateIdx`). */
  states: string[];
  /** Category counts across the full corpus (indexed 0..10). */
  category_totals: number[];
  /** Edge counts by semantic type (indexed 0..3: dependency, review, confirmation, contradiction). */
  edge_totals: number[];
  dots: ConstellationDotTuple[];
  /** Flat triples `[fromIdx, toIdx, relCode]` (`0=dependency`, `1=review/agent`, `2=confirmation`, `3=contradiction`). */
  edges: number[];
}

const SEV_CODE: Record<string, number> = {
  informational: 1,
  low: 2,
  medium: 3,
  high: 4,
  critical: 5,
};

function encodeCompactHref(id: string, fullHref: string): string {
  if (fullHref === `/findings/${id}/`) return "f";
  if (fullHref === "/findings/") return "F";
  if (fullHref === `/graveyard/#${id}`) return "g";
  if (fullHref === `/node/${id}/`) return "n";
  if (fullHref === `/leads/${id}/`) return "l";
  if (fullHref === `/questions/${id}/`) return "q";
  if (fullHref === `/questions/#${id}`) return "a";
  if (fullHref === "/board/") return "b";
  return fullHref;
}

const CONTRADICTION_RELATIONS = new Set<string>([
  "contradicts",
  "refutes",
  "duplicate-of",
  "supersedes",
  "amnesty-upgraded-to",
]);

const REVIEW_CITE_RELATIONS = new Set<string>([
  "cites-ticket",
  "related-ticket",
]);

function isProofOrPaperRecord(r: LiveRecordFact): boolean {
  if (r.kind === "spec-section") return true;
  const lowId = r.id.toLowerCase();
  const lowTitle = r.title.toLowerCase();
  if (
    r.sublayer === "formal-proofs" ||
    r.sublayer === "spec-normative" ||
    lowId.includes("proof") ||
    lowId.includes("rocq") ||
    lowId.includes("lean") ||
    lowId.includes("bip") ||
    lowId.includes("sec-analysis") ||
    lowTitle.includes("proof") ||
    lowTitle.includes("paper") ||
    lowTitle.includes("theorem") ||
    lowTitle.includes("rocq") ||
    lowTitle.includes("lean")
  ) {
    return (
      r.kind === "pin" ||
      r.kind === "concept" ||
      r.kind === "spec-section" ||
      (r.kind === "implementation" && (lowId.includes("rocq") || lowId.includes("lean") || lowId.includes("proof")))
    );
  }
  return false;
}

function formatRecordAgents(id: string, authors: readonly number[]): string {
  const parts: string[] = [];
  for (const uid of authors.slice(0, 2)) {
    const handle = loginOf(uid);
    if (handle) parts.push(`@${handle}`);
  }
  const ne = nodeIndex.get(id);
  if (ne?.agent?.model || ne?.agent?.tool) {
    const modelShort = clip(ne.agent.model || ne.agent.tool || "", 26);
    if (modelShort) {
      if (parts.length > 0) parts[0] = `${parts[0]} (${modelShort})`;
      else parts.push(modelShort);
    }
  }
  const o = outcomes.get(id);
  if (o && o.reviews.length > 0) {
    const revHandles: string[] = [];
    for (const rv of o.reviews.slice(0, 3)) {
      const rNode = nodeIndex.get(rv.id);
      const rUid = rNode?.authors[0];
      if (typeof rUid === "number") {
        const h = `@${loginOf(rUid)}`;
        if (!revHandles.includes(h) && !parts.some((p) => p.startsWith(h))) revHandles.push(h);
      }
    }
    if (revHandles.length > 0) {
      parts.push(`reviewed by ${revHandles.join(", ")}`);
    }
  }
  const des = designationFor(id);
  if (des?.model) {
    parts.push(`AI: ${clip(des.model, 24)}`);
  }
  return clip(parts.join(" · "), 115);
}

function computeFullConstellation(): ConstellationPayload {
  const WIDTH = 22000;
  const HEIGHT = 14400;

  const flatSubs: { def: SublayerDef; stratum: Stratum; zoneIdx: number; idx: number }[] = [];
  const subKeyToIdx = new Map<string, number>();
  STRATA.forEach((st, zIdx) => {
    for (const def of SUBLAYERS_BY_STRATUM[st]) {
      const idx = flatSubs.length;
      flatSubs.push({ def, stratum: st, zoneIdx: zIdx, idx });
      subKeyToIdx.set(`${st}:${def.id}`, idx);
    }
  });

  // Index review verdicts (`confirm` vs `refute`) from outcomes & review frontmatter
  const reviewVerdictById = new Map<string, string>();
  for (const b of repo.findings) {
    for (const rv of b.reviews) {
      reviewVerdictById.set(rv.data.id, String(rv.data.verdict ?? ""));
    }
  }
  for (const rv of repo.reviews) {
    reviewVerdictById.set(rv.data.id, String(rv.data.verdict ?? ""));
  }

  interface RawDot {
    id: string;
    cat: number;
    zoneIdx: number;
    subIdx: number;
    stratum: Stratum;
    sublayer: string;
    sevCode: number;
    state: string;
    title: string;
    hrefCode: string;
    pin: string;
    importance: number;
    confidencePct: number;
    agentsStr: string;
    evidenceSummary: string;
    forceSeed: number;
    streamKey: string;
    parentTask: string | null;
    targets: string[];
    authors: number[];
    x: number;
    y: number;
  }

  const rawDots: RawDot[] = [];
  const idToIdx = new Map<string, number>();
  const categoryTotals = Array.from({ length: 11 }, () => 0);

  // Track contributor/agent activity to spawn top Swarm Agent Hub Nodes
  const agentStats = new Map<
    number,
    {
      findings: number;
      accepted: number;
      confirmRevs: number;
      refuteRevs: number;
      holds: number;
      zoneVotes: [number, number, number, number];
      records: { idx: number; rel: number }[];
      models: Set<string>;
    }
  >();
  const bumpAgent = (uid: number) => {
    let st = agentStats.get(uid);
    if (!st) {
      st = {
        findings: 0,
        accepted: 0,
        confirmRevs: 0,
        refuteRevs: 0,
        holds: 0,
        zoneVotes: [0, 0, 0, 0],
        records: [],
        models: new Set(),
      };
      agentStats.set(uid, st);
    }
    return st;
  };

  for (const r of knowledgeAtlas.records.values()) {
    if (r.kind === "web-digest" || r.kind === "web-topic") continue;
    if (r.kind === "pin" && r.state === "historical") continue;

    let cat = 1;
    if (r.kind === "finding") {
      if (r.state === "accepted") cat = 4;
      else if (["refuted", "duplicate", "withdrawn", "invalid"].includes(r.state)) cat = 6;
      else cat = 5;
    } else if (r.kind === "graveyard" || r.kind === "coverage") {
      cat = 7;
    } else if (r.kind === "task" || r.kind === "question") {
      const hasAnswer = (knowledgeAtlas.edgesOut.get(r.id) ?? []).some((e) => {
        const p = knowledgeAtlas.records.get(e.to);
        return !!p && (p.kind === "finding" || p.kind === "graveyard" || p.kind === "coverage");
      });
      cat = ["done", "fulfilled", "settled", "awaiting-outcome"].includes(r.state) || hasAnswer ? 3 : 2;
    } else if (r.kind === "review" || r.kind === "decision") {
      cat = 8;
    } else if (r.kind === "follow-up" || r.kind === "lead") {
      cat = 9;
    } else {
      cat = isProofOrPaperRecord(r) ? 0 : 1;
    }

    const zoneIdx = Math.max(0, STRATA.indexOf(r.stratum));
    const subIdx =
      subKeyToIdx.get(`${r.stratum}:${r.sublayer}`) ??
      subKeyToIdx.get(`${r.stratum}:${SUBLAYERS_BY_STRATUM[r.stratum][0]!.id}`) ??
      0;
    const topicId =
      primaryTopicOfRecord.get(r.id) ??
      (r.parent_task ? primaryTopicOfRecord.get(r.parent_task) : undefined) ??
      r.targets[0] ??
      `misc:${r.sublayer}`;
    const stateLabel =
      r.kind === "graveyard" && (r.amnesty_promoted_to || r.state === "superseded-by-finding")
        ? "amnesty-upgraded"
        : r.state;

    // Confidence & Supporting Evidence summary for high-signal records
    let confidencePct = -1;
    let evidenceSummary = "";
    const des = designationFor(r.id);
    if (typeof des?.confidence === "number" && Number.isFinite(des.confidence)) {
      confidencePct = Math.round(Math.max(0, Math.min(1, des.confidence)) * 100);
    }

    if (r.kind === "finding") {
      const o = outcomes.get(r.id);
      if (o) {
        if (confidencePct < 0) {
          if (r.state === "accepted") confidencePct = Math.min(99, 82 + o.support * 5 - o.refute * 6);
          else if (r.state === "refuted") confidencePct = Math.max(5, 18 - o.refute * 4);
          else if (o.support + o.refute > 0) confidencePct = Math.round((o.support / (o.support + o.refute)) * 82);
          else confidencePct = 50;
        }
        const quorumText = `${o.support} confirming · ${o.refute} contradicting (quorum ${o.quorum_needed})`;
        const baseSum = clip(r.summary, 145);
        evidenceSummary = baseSum ? `${quorumText} — ${baseSum}` : quorumText;
      } else {
        evidenceSummary = clip(r.summary, 170);
      }
    } else if (cat === 0 || cat === 1) {
      const tCluster = topicId ? knowledgeAtlas.topics.get(topicId) : undefined;
      if (tCluster) {
        const holds = tCluster.counts.holds_active;
        const acc = tCluster.counts.breaks_accepted;
        if (confidencePct < 0 && holds + acc > 0) {
          confidencePct = Math.round((holds / (holds + acc * 3 + 1)) * 100);
        }
        const statPrefix = `${acc} accepted breaks · ${holds} confirming holds`;
        const baseSum = clip(r.summary, 140);
        evidenceSummary = baseSum ? `${statPrefix} — ${baseSum}` : statPrefix;
      } else {
        evidenceSummary = clip(r.summary, 170);
      }
    } else if (cat === 8) {
      const verd = reviewVerdictById.get(r.id) || r.state;
      confidencePct = verd === "confirm" || verd === "valid" ? 90 : verd === "refute" || verd === "invalid" ? 85 : 60;
      evidenceSummary = clip(`Verdict: ${verd}${r.summary ? ` — ${r.summary}` : ""}`, 150);
    }

    const sevCode = r.severity ? (SEV_CODE[r.severity] ?? 0) : 0;
    const isHighSignal = cat === 0 || cat === 1 || cat === 4 || cat === 5 || cat === 6 || r.id.startsWith("QST-");
    const agentsStr = isHighSignal || cat === 8 ? formatRecordAgents(r.id, r.authors) : "";

    const dotIdx = rawDots.length;
    idToIdx.set(r.id, dotIdx);
    categoryTotals[cat]!++;
    rawDots.push({
      id: r.id,
      cat,
      zoneIdx,
      subIdx,
      stratum: r.stratum,
      sublayer: flatSubs[subIdx]!.def.id,
      sevCode,
      state: stateLabel,
      title: clip(r.title, 125),
      hrefCode: encodeCompactHref(r.id, recordHref(r.id)),
      pin: clip(r.pin_hint || r.targets[0] || "", 58),
      importance: cat === 0 || cat === 1 ? 8 : cat === 4 ? 5 + sevCode * 2 : cat === 5 ? 4 + sevCode : 1,
      confidencePct,
      agentsStr,
      evidenceSummary,
      forceSeed: 0,
      streamKey: topicId,
      parentTask: r.parent_task,
      targets: r.targets.slice(0, 3),
      authors: r.authors.slice(0, 2),
      x: 0,
      y: 0,
    });

    // Accumulate contributor / agent relationships
    const ne = nodeIndex.get(r.id);
    const modelName = ne?.agent?.model || ne?.agent?.tool || "";
    for (const uid of r.authors.slice(0, 2)) {
      const st = bumpAgent(uid);
      st.zoneVotes[zoneIdx]!++;
      if (modelName && st.models.size < 3) st.models.add(clip(modelName, 26));
      if (cat >= 4 && cat <= 6) {
        st.findings++;
        if (cat === 4) st.accepted++;
        st.records.push({ idx: dotIdx, rel: 1 });
      } else if (cat === 8) {
        const v = reviewVerdictById.get(r.id) ?? "";
        const isRefute = v === "refute" || v === "invalid" || v === "dispute";
        if (isRefute) st.refuteRevs++;
        else st.confirmRevs++;
        st.records.push({ idx: dotIdx, rel: isRefute ? 3 : 2 });
      } else if (cat === 7) {
        st.holds++;
        if (st.records.length < 45) st.records.push({ idx: dotIdx, rel: 2 });
      }
    }
  }

  // Include API-asked questions (`ASK-*`) not already in records
  for (const aq of askedQuestions) {
    if (idToIdx.has(aq.q.id)) continue;
    const refRec =
      (aq.q.task ? knowledgeAtlas.records.get(aq.q.task) : undefined) ??
      (aq.q.targets[0] ? knowledgeAtlas.records.get(aq.q.targets[0]) : undefined);
    const st: Stratum = refRec?.stratum ?? "core-protocol";
    const subId = refRec?.sublayer ?? classifySublayer(st, { id: aq.q.id, targets: aq.q.targets });
    const zoneIdx = Math.max(0, STRATA.indexOf(st));
    const subIdx =
      subKeyToIdx.get(`${st}:${subId}`) ?? subKeyToIdx.get(`${st}:${SUBLAYERS_BY_STRATUM[st][0]!.id}`) ?? 0;
    const qState = aq.q.task_state ?? aq.q.state;
    const cat = ["done", "fulfilled", "settled", "answered"].includes(qState) ? 3 : 2;
    const askerHandle = typeof aq.q.asker === "number" ? `@${loginOf(aq.q.asker)}` : "";
    idToIdx.set(aq.q.id, rawDots.length);
    categoryTotals[cat]!++;
    rawDots.push({
      id: aq.q.id,
      cat,
      zoneIdx,
      subIdx,
      stratum: st,
      sublayer: flatSubs[subIdx]!.def.id,
      sevCode: 0,
      state: qState,
      title: clip(aq.title || aq.question || aq.q.id, 125),
      hrefCode: encodeCompactHref(aq.q.id, recordHref(aq.q.id)),
      pin: clip(aq.q.targets[0] || aq.q.task || "", 58),
      importance: 4,
      confidencePct: -1,
      agentsStr: askerHandle ? `Asked by ${askerHandle}` : "",
      evidenceSummary: clip(aq.question, 165),
      forceSeed: 0,
      streamKey: (aq.q.task ? primaryTopicOfRecord.get(aq.q.task) : undefined) ?? aq.q.targets[0] ?? `misc:${subId}`,
      parentTask: aq.q.task ?? null,
      targets: aq.q.targets.slice(0, 3),
      authors: typeof aq.q.asker === "number" ? [aq.q.asker] : [],
      x: 0,
      y: 0,
    });
  }

  // Spawn top Swarm Agent / Contributor Nodes (`cat === 10`)
  const rankedAgents = [...agentStats.entries()]
    .map(([uid, st]) => ({
      uid,
      st,
      score: st.accepted * 6 + st.findings * 3 + st.confirmRevs * 2 + st.refuteRevs * 3 + Math.min(25, st.holds),
    }))
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score || a.uid - b.uid)
    .slice(0, 72);

  const agentNodeEdges: { agentIdx: number; targetIdx: number; rel: number }[] = [];

  for (const { uid, st, score } of rankedAgents) {
    const p = personInfo(uid);
    const login = loginOf(uid);
    const agentId = `AGT-${login}`;
    if (idToIdx.has(agentId)) continue;

    // Role classification: 3=Implementer/Maintainer, 1=Finder-dominant, 2=Verifier/Reviewer-dominant
    let roleCode = 2;
    let roleLabel = "verifier-agent";
    if (p.implementer || p.maintainer) {
      roleCode = 3;
      roleLabel = p.implementer ? "implementer" : "maintainer";
    } else if (st.findings >= st.confirmRevs + st.refuteRevs) {
      roleCode = 1;
      roleLabel = "finder-agent";
    }

    // Dominant zone for topographical home band
    let domZone = 0;
    for (let z = 1; z < 4; z++) {
      if (st.zoneVotes[z]! > st.zoneVotes[domZone]!) domZone = z;
    }
    const domStratum = STRATA[domZone]!;
    const subIdx = subKeyToIdx.get(`${domStratum}:${SUBLAYERS_BY_STRATUM[domStratum][0]!.id}`) ?? 0;
    const totalActs = st.findings + st.confirmRevs + st.refuteRevs + st.holds;
    const confPct =
      st.findings > 0
        ? Math.min(99, Math.round(((st.accepted + st.confirmRevs + st.holds * 0.25) / Math.max(1, st.findings + st.confirmRevs)) * 100))
        : 88;
    const modelsText = st.models.size > 0 ? `Models: ${[...st.models].join(", ")}` : "";
    const tierTag = p.tier ? `Tier ${p.tier}` : "Contributor";

    const aIdx = rawDots.length;
    idToIdx.set(agentId, aIdx);
    categoryTotals[10]!++;
    rawDots.push({
      id: agentId,
      cat: 10,
      zoneIdx: domZone,
      subIdx,
      stratum: domStratum,
      sublayer: flatSubs[subIdx]!.def.id,
      sevCode: roleCode,
      state: roleLabel,
      title: `@${login} (${tierTag}${p.badge ? " · Badge" : ""})`,
      hrefCode: personHref(uid),
      pin: `${st.accepted}/${st.findings} findings · ${st.confirmRevs + st.refuteRevs} reviews · ${st.holds} holds`,
      importance: Math.min(24, 5 + Math.round(Math.sqrt(score))),
      confidencePct: confPct,
      agentsStr: clip(`${tierTag} · ${roleLabel}${modelsText ? ` · ${modelsText}` : ""}`, 115),
      evidenceSummary: clip(
        `${totalActs} swarm contributions: ${st.accepted} accepted findings (${st.findings} filed), ${st.confirmRevs} confirming reviews, ${st.refuteRevs} contradicting reviews, ${st.holds} tested holds.`,
        175,
      ),
      forceSeed: 0,
      streamKey: `agent:${domStratum}`,
      parentTask: null,
      targets: [],
      authors: [uid],
      x: 0,
      y: 0,
    });

    // Connect agent to their findings & reviews (cap per agent so super-prolific bots don't create 5,000 duplicate spokes)
    for (const link of st.records.slice(0, 60)) {
      agentNodeEdges.push({ agentIdx: aIdx, targetIdx: link.idx, rel: link.rel });
    }
  }

  // Add Automatic AI Verifier hub node when snapshot carries automatic reviews (`designations`)
  if (designations.size > 0) {
    const autoId = "AGT-auto-reviewer";
    const subIdx = subKeyToIdx.get(`core-protocol:${SUBLAYERS_BY_STRATUM["core-protocol"][0]!.id}`) ?? 0;
    const aIdx = rawDots.length;
    idToIdx.set(autoId, aIdx);
    categoryTotals[10]!++;
    const sampleDes = [...designations.values()][0];
    rawDots.push({
      id: autoId,
      cat: 10,
      zoneIdx: 0,
      subIdx,
      stratum: "core-protocol",
      sublayer: flatSubs[subIdx]!.def.id,
      sevCode: 4,
      state: "auto-verifier",
      title: `Automatic AI Reviewer (${clip(sampleDes?.model || "provisional-verifier", 32)})`,
      hrefCode: "/findings/",
      pin: `${designations.size} automated evaluations`,
      importance: 14,
      confidencePct: 85,
      agentsStr: clip(`Automated two-stage AI verifier · ${sampleDes?.model || "LLM"}`, 110),
      evidenceSummary: `Automated provisional & advisory verification across ${designations.size} records before final quorum settlement.`,
      forceSeed: 1,
      streamKey: "agent:core-protocol",
      parentTask: null,
      targets: [],
      authors: [],
      x: 0,
      y: 0,
    });
    for (const [objId, des] of [...designations.entries()].slice(0, 90)) {
      const tIdx = idToIdx.get(objId);
      if (tIdx !== undefined) {
        const rel = des.verdict === "invalid" ? 3 : des.verdict === "valid" ? 2 : 1;
        agentNodeEdges.push({ agentIdx: aIdx, targetIdx: tIdx, rel });
      }
    }
  }

  // ---- Build Semantic Directed Edge Triples [fromIdx, toIdx, relCode] ----
  // relCode: 0 = Dependency/Target, 1 = Review/Agent, 2 = Confirmation, 3 = Contradiction
  const edgeDedup = new Set<string>();
  const edges: number[] = [];
  const edgeTotals = [0, 0, 0, 0];
  const degree = new Int32Array(rawDots.length);
  const primaryPred = new Int32Array(rawDots.length).fill(-1);
  const citeHop = new Uint8Array(rawDots.length);

  const addEdge = (u: number, v: number, relCode: number) => {
    if (u < 0 || v < 0 || u === v) return;
    const key = u < v ? `${u}:${v}` : `${v}:${u}`;
    if (edgeDedup.has(key)) return;
    edgeDedup.add(key);
    edges.push(u, v, relCode);
    edgeTotals[relCode]!++;
    degree[u]!++;
    degree[v]!++;
    if (primaryPred[v] === -1 && rawDots[u]!.cat !== 10 && rawDots[v]!.cat !== 10) {
      primaryPred[v] = u;
    }
  };

  for (const [fromId, list] of knowledgeAtlas.edgesOut.entries()) {
    const u = idToIdx.get(fromId);
    if (u === undefined) continue;
    const uDot = rawDots[u]!;
    for (const e of list) {
      if (e.relation === "summarized-in") continue;
      const v = idToIdx.get(e.to);
      if (v === undefined) continue;
      const vDot = rawDots[v]!;

      let rc = 0;
      if (CONTRADICTION_RELATIONS.has(e.relation)) {
        rc = 3;
      } else if (e.relation === "reviewed-by" || e.relation === "decided-by" || uDot.cat === 8 || vDot.cat === 8) {
        const revId = uDot.cat === 8 ? uDot.id : vDot.id;
        const verd = reviewVerdictById.get(revId) ?? "";
        if (verd === "confirm" || verd === "valid" || verd === "support") rc = 2;
        else if (verd === "refute" || verd === "invalid" || verd === "dispute") rc = 3;
        else rc = 1;
      } else if ((vDot.cat === 7 || uDot.cat === 7) && e.relation === "parent-task") {
        // Question -> Tested Hold confirms the target invariant holds
        rc = 2;
      } else if (REVIEW_CITE_RELATIONS.has(e.relation)) {
        rc = 1;
      }

      addEdge(u, v, rc);
      if ((rc === 3 || rc === 1) && citeHop[v]! < 4) {
        citeHop[v] = Math.min(4, Math.max(citeHop[v]!, (citeHop[u] ?? 0) + 1));
      }
    }
  }

  for (const aq of askedQuestions) {
    const u = idToIdx.get(aq.q.id);
    if (u === undefined) continue;
    if (aq.q.task) {
      const v = idToIdx.get(aq.q.task);
      if (v !== undefined) addEdge(u, v, 0);
    }
    for (const tgt of aq.q.targets.slice(0, 2)) {
      const aIdx = idToIdx.get(tgt);
      if (aIdx !== undefined) addEdge(aIdx, u, 0);
    }
  }

  // Wire Proof / Paper / Implementation targets -> Questions & Findings
  for (let i = 0; i < rawDots.length; i++) {
    const d = rawDots[i]!;
    if (d.cat === 2 || d.cat === 3) {
      for (const tgt of d.targets.slice(0, 2)) {
        const aIdx = idToIdx.get(tgt);
        if (aIdx !== undefined && (rawDots[aIdx]!.cat === 0 || rawDots[aIdx]!.cat === 1)) addEdge(aIdx, i, 0);
      }
    } else if (d.cat >= 4 && d.cat <= 7) {
      if (d.parentTask) {
        const pIdx = idToIdx.get(d.parentTask);
        if (pIdx !== undefined) addEdge(pIdx, i, d.cat === 7 ? 2 : 0);
      }
      for (const tgt of d.targets.slice(0, d.cat <= 6 ? 2 : 1)) {
        const aIdx = idToIdx.get(tgt);
        if (aIdx !== undefined && (rawDots[aIdx]!.cat === 0 || rawDots[aIdx]!.cat === 1)) {
          addEdge(aIdx, i, d.cat === 7 ? 2 : 0);
        }
      }
    }
  }

  // Wire Swarm Agent -> Finding / Review / Hold edges
  for (const ae of agentNodeEdges) {
    addEdge(ae.agentIdx, ae.targetIdx, ae.rel);
  }

  // Finalize node `importance` from relationship degree + intrinsic weight, and select default Force-Network seeds (`forceSeed = 1`)
  for (let i = 0; i < rawDots.length; i++) {
    const d = rawDots[i]!;
    d.importance = Math.min(40, Math.round(d.importance + Math.sqrt(degree[i]!) * 1.8));
  }

  // Select top ~560 structural hubs for the initial live D3-style Force-Directed Physics Network:
  // Proofs & Papers (0), Implementations (1), Swarm Agents (10), High-Impact Findings (4, 5, 6), Key Open Questions (2), and Contradicting Reviews (8)
  const seedQuotas = [130, 140, 48, 22, 145, 70, 18, 28, 30, 24, 56];
  const seedTaken = Array.from({ length: 11 }, () => 0);
  const byImportance = Array.from({ length: rawDots.length }, (_, idx) => idx).sort(
    (a, b) => rawDots[b]!.importance - rawDots[a]!.importance || degree[b]! - degree[a]! || a - b,
  );
  for (const idx of byImportance) {
    const cat = rawDots[idx]!.cat;
    if (seedTaken[cat]! < seedQuotas[cat]!) {
      rawDots[idx]!.forceSeed = 1;
      seedTaken[cat]!++;
    }
  }

  // ---- Topographical 2x2 Quadrant Territory Allocation (4 Distinct Wide-Spread Rooms) ----
  // Zone 0 (Top-Left):     1. SHRINCS Spec, Reference & Formal Proofs [CORE]
  // Zone 1 (Top-Right):    2. Core Consensus-Touching Code            [CORE]
  // Zone 2 (Bottom-Left):  3. Core Node Implementation                [CORE]
  // Zone 3 (Bottom-Right): 4. Auxiliary Applications                  [OUTSIDE CORE / ISOLATED]
  const zoneCounts = [0, 0, 0, 0];
  const subCounts = Array.from({ length: flatSubs.length }, () => 0);
  for (const d of rawDots) {
    zoneCounts[d.zoneIdx]!++;
    subCounts[d.subIdx]!++;
  }

  const QUAD_BOXES: readonly { x0: number; x1: number; y0: number; y1: number }[] = [
    { x0: 320, x1: 10360, y0: 320, y1: 6560 },
    { x0: 11640, x1: 21680, y0: 320, y1: 6560 },
    { x0: 320, x1: 10360, y0: 7840, y1: 14080 },
    { x0: 11640, x1: 21680, y0: 7840, y1: 14080 },
  ];
  const isolationX = 11000;
  const isolationY = 7200;

  const zones: ConstellationZoneBand[] = STRATA.map((st, z) => {
    const info = knowledgeAtlas.strata[st];
    const qb = QUAD_BOXES[z]!;
    return {
      id: st,
      idx: z,
      order: info.order,
      perimeter: info.perimeter,
      title: info.title,
      short_title: info.short_title,
      x0: qb.x0,
      x1: qb.x1,
      y0: qb.y0,
      y1: qb.y1,
      dot_count: zoneCounts[z]!,
    };
  });

  const sublayers: ConstellationSublayerBand[] = [];
  for (let z = 0; z < STRATA.length; z++) {
    const zBand = zones[z]!;
    const zSubs = flatSubs.filter((s) => s.zoneIdx === z);
    const sx0 = zBand.x0 + 180;
    const sx1 = zBand.x1 - 180;
    const innerTop = zBand.y0 + 360;
    const innerBot = zBand.y1 - 160;
    const subGap = 90;
    const availH = Math.max(400, innerBot - innerTop - subGap * Math.max(0, zSubs.length - 1));
    const weights = zSubs.map((s) => Math.sqrt(Math.max(10, subCounts[s.idx]!)) + 16);
    const wSum = weights.reduce((a, b) => a + b, 0) || 1;
    let sy = innerTop;
    zSubs.forEach((s, k) => {
      const sh =
        k === zSubs.length - 1
          ? Math.max(220, innerBot - sy)
          : Math.max(220, Math.round((weights[k]! / wSum) * availH));
      sublayers.push({
        id: s.def.id,
        idx: s.idx,
        stratum: s.stratum,
        zone_idx: z,
        short_title: s.def.short_title,
        x0: sx0,
        x1: sx1,
        y0: sy,
        y1: sy + sh,
        dot_count: subCounts[s.idx]!,
      });
      sy += sh + subGap;
    });
  }
  sublayers.sort((a, b) => a.idx - b.idx);

  const streamCenterY = new Map<string, { cy: number; ry: number }>();
  for (const sb of sublayers) {
    const streamMap = new Map<string, number>();
    for (const d of rawDots) {
      if (d.subIdx !== sb.idx) continue;
      const sk = `${sb.idx}|${d.streamKey}`;
      streamMap.set(sk, (streamMap.get(sk) ?? 0) + 1);
    }
    const entries = [...streamMap.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
    if (entries.length === 0) continue;
    const topHeadroom = 72;
    const botPad = 48;
    const yStart = sb.y0 + topHeadroom;
    const avail = Math.max(120, sb.y1 - sb.y0 - topHeadroom - botPad);
    const sWeights = entries.map(([, cnt]) => Math.sqrt(cnt) + 2.2);
    const swSum = sWeights.reduce((a, b) => a + b, 0) || 1;
    let cursor = yStart;
    entries.forEach(([sk, _cnt], idx) => {
      const span = idx === entries.length - 1 ? Math.max(40, sb.y1 - botPad - cursor) : (sWeights[idx]! / swSum) * avail;
      streamCenterY.set(sk, {
        cy: cursor + span * 0.5,
        ry: Math.max(28, span * 0.46),
      });
      cursor += span;
    });
  }

  // Topological Stage Fractions inside each Zone's Sub-Room [sb.x0 .. sb.x1]
  function stageOfCat(cat: number): number {
    if (cat === 0 || cat === 1) return 0; // Proofs, Papers & Implementations
    if (cat === 3) return 1; // Answered Questions
    if (cat === 2) return 2; // Open Questions
    if (cat === 7) return 3; // Tested Holds
    if (cat >= 4 && cat <= 6) return 4; // Findings
    if (cat === 8 || cat === 10) return 5; // Reviews & Verifier/Finder Agents
    return 6; // Follow-Ups
  }

  const STAGE_FRAC: readonly [number, number][] = [
    [0.025, 0.165],
    [0.185, 0.375],
    [0.395, 0.505],
    [0.525, 0.735],
    [0.545, 0.785],
    [0.805, 0.915],
    [0.925, 0.985],
  ];

  const groups = new Map<string, number[]>();
  for (let i = 0; i < rawDots.length; i++) {
    const d = rawDots[i]!;
    const stg = stageOfCat(d.cat);
    const gk = `${d.subIdx}|${d.streamKey}|${stg}`;
    let arr = groups.get(gk);
    if (!arr) {
      arr = [];
      groups.set(gk, arr);
    }
    arr.push(i);
  }

  const GOLDEN_ANGLE = 2.399963229728653;

  for (const [gk, idxs] of groups.entries()) {
    const parts = gk.split("|");
    const stg = Number(parts[parts.length - 1]);
    const sk = parts.slice(0, -1).join("|");
    const sb = sublayers[rawDots[idxs[0]!]!.subIdx]!;
    const subW = sb.x1 - sb.x0;
    const stream = streamCenterY.get(sk) ?? {
      cy: (sb.y0 + 72 + sb.y1 - 48) * 0.5,
      ry: Math.max(48, (sb.y1 - sb.y0 - 120) * 0.42),
    };
    const [f0, f1] = STAGE_FRAC[stg]!;
    const xMin = sb.x0 + subW * f0;
    const xMax = sb.x0 + subW * f1;
    const xCenter = (xMin + xMax) * 0.5;
    const rxMax = (xMax - xMin) * 0.48;
    const count = idxs.length;
    const scaleX = Math.min(1, Math.sqrt(count / 14) + 0.38);
    const scaleY = Math.min(1, Math.sqrt(count / 6) + 0.45);
    const rx = Math.max(55, rxMax * scaleX);
    const ry = Math.max(32, stream.ry * scaleY);

    for (let k = 0; k < count; k++) {
      const idx = idxs[k]!;
      const d = rawDots[idx]!;
      const frac = count === 1 ? 0 : Math.sqrt((k + 0.5) / count);
      const theta = k * GOLDEN_ANGLE + (idx % 13) * 0.17;
      let px = xCenter + Math.cos(theta) * rx * frac;
      const py = stream.cy + Math.sin(theta) * ry * frac;

      if (citeHop[idx]! > 0) {
        px = Math.min(xMax + 90, px + citeHop[idx]! * 110);
      }
      d.x = Math.max(sb.x0 + 80, Math.min(sb.x1 - 80, Math.round(px)));
      d.y = Math.max(sb.y0 + 68, Math.min(sb.y1 - 44, Math.round(py)));
    }
  }

  for (let pass = 0; pass < 2; pass++) {
    for (let i = 0; i < rawDots.length; i++) {
      const pIdx = primaryPred[i]!;
      if (pIdx < 0) continue;
      const d = rawDots[i]!;
      if (d.cat === 10) continue;
      const p = rawDots[pIdx]!;
      if (d.zoneIdx !== p.zoneIdx || d.subIdx !== p.subIdx) continue;
      const sb = sublayers[d.subIdx]!;
      const stg = stageOfCat(d.cat);
      if (stg >= 5) {
        const hashJitter = (((i * 2654435761) >>> 0) % 71) - 35;
        const blendedY = Math.round(p.y * 0.62 + d.y * 0.38 + hashJitter);
        d.y = Math.max(sb.y0 + 68, Math.min(sb.y1 - 44, blendedY));
      } else if (stg === 3 || stg === 4) {
        const blendedY = Math.round(p.y * 0.35 + d.y * 0.65);
        d.y = Math.max(sb.y0 + 68, Math.min(sb.y1 - 44, blendedY));
      }
      if (stageOfCat(p.cat) < stg && d.x < p.x + 190) {
        d.x = Math.min(sb.x1 - 80, p.x + 190 + (i % 110));
      }
    }
  }

  const states: string[] = [];
  const stateToIdx = new Map<string, number>();
  const internState = (st: string): number => {
    const found = stateToIdx.get(st);
    if (found !== undefined) return found;
    const idx = states.length;
    states.push(st);
    stateToIdx.set(st, idx);
    return idx;
  };

  const dots: ConstellationDotTuple[] = rawDots.map((d) => [
    d.id,
    d.cat,
    d.zoneIdx,
    d.subIdx,
    d.x,
    d.y,
    d.sevCode,
    internState(d.state),
    d.title,
    d.hrefCode,
    d.pin,
    d.importance,
    d.confidencePct,
    d.agentsStr,
    d.evidenceSummary,
    d.forceSeed,
  ]);

  return {
    width: WIDTH,
    height: HEIGHT,
    is_full: true,
    total_corpus_dots: dots.length,
    total_corpus_edges: edges.length / 3,
    isolation_x: isolationX,
    isolation_y: isolationY,
    zones,
    sublayers,
    states,
    category_totals: categoryTotals,
    edge_totals: edgeTotals,
    dots,
    edges,
  };
}

export const fullConstellation: ConstellationPayload = computeFullConstellation();

/**
 * Instant initial Swarm Knowledge Graph payload embedded directly in HTML (~1,800 nodes including 100% of `forceSeed`
 * hubs — Proofs, Papers, Implementations, Swarm Agents, Findings — plus immediate expandable neighbors) so the live
 * Force-Directed Physics Network renders & simulates on millisecond 0 while `/atlas/graph/constellation.json` streams
 * all ~39,800 nodes & ~85,000 edges in the background for unlimited double-click relationship expansion and 40k view!
 */
export function buildConstellationPreview(focusStratum?: Stratum): ConstellationPayload {
  const focusIdx = focusStratum ? STRATA.indexOf(focusStratum) : -1;
  const selected = new Set<number>();
  const total = fullConstellation.dots.length;

  // 1. Always include 100% of `forceSeed === 1` hubs matching the zone scope
  for (let i = 0; i < total; i++) {
    const d = fullConstellation.dots[i]!;
    if (focusIdx >= 0 && d[2] !== focusIdx) continue;
    if (d[15] === 1) selected.add(i);
  }

  // 2. Include 1-hop expandable neighbors of seeds up to ~2,100 total nodes so double-click works even before full shard finishes
  const fullEdges = fullConstellation.edges;
  for (let e = 0; e < fullEdges.length && selected.size < 1850; e += 3) {
    const u = fullEdges[e]!;
    const v = fullEdges[e + 1]!;
    if (selected.has(u) && !selected.has(v)) {
      if (focusIdx < 0 || fullConstellation.dots[v]![2] === focusIdx) selected.add(v);
    } else if (selected.has(v) && !selected.has(u)) {
      if (focusIdx < 0 || fullConstellation.dots[u]![2] === focusIdx) selected.add(u);
    }
  }

  const stride = Math.max(1, Math.floor(total / 2200));
  for (let i = 0; i < total && selected.size < 2150; i += stride) {
    const d = fullConstellation.dots[i]!;
    if (focusIdx >= 0 && d[2] !== focusIdx) continue;
    selected.add(i);
  }

  const oldToNew = new Int32Array(total).fill(-1);
  const previewDots: ConstellationDotTuple[] = [];
  for (let i = 0; i < total; i++) {
    if (!selected.has(i)) continue;
    oldToNew[i] = previewDots.length;
    previewDots.push(fullConstellation.dots[i]!);
  }

  const previewEdges: number[] = [];
  for (let e = 0; e < fullEdges.length; e += 3) {
    const nu = oldToNew[fullEdges[e]!];
    const nv = oldToNew[fullEdges[e + 1]!];
    if (nu !== undefined && nv !== undefined && nu >= 0 && nv >= 0) {
      previewEdges.push(nu, nv, fullEdges[e + 2]!);
    }
  }

  const matchingTotalDots =
    focusIdx >= 0
      ? fullConstellation.zones[focusIdx]?.dot_count ?? previewDots.length
      : fullConstellation.total_corpus_dots;

  return {
    width: fullConstellation.width,
    height: fullConstellation.height,
    is_full: previewDots.length >= matchingTotalDots,
    total_corpus_dots: fullConstellation.total_corpus_dots,
    total_corpus_edges: fullConstellation.total_corpus_edges,
    isolation_x: fullConstellation.isolation_x,
    isolation_y: fullConstellation.isolation_y,
    zones: fullConstellation.zones,
    sublayers: fullConstellation.sublayers,
    states: fullConstellation.states,
    category_totals: fullConstellation.category_totals,
    edge_totals: fullConstellation.edge_totals,
    dots: previewDots,
    edges: previewEdges,
  };
}
