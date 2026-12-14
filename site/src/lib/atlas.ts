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
import { askedQuestions, findings, followUps, nodeIndex, nodeStatus, outcomes, policy, repo, sha256, tasks } from "./data.ts";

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
