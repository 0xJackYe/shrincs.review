// Site-side Knowledge Web index: builds the 4-stratum Knowledge Atlas once per Astro build from the loaded repo,
// derived finding outcomes, node statuses, follow-ups, and live task states.
import {
  STRATA,
  buildKnowledgeAtlas,
  lineageTree,
  planDigestShards,
  type DigestShardPlan,
  type KnowledgeAtlas,
  type NodeStatus,
  type Stratum,
  type TopicCluster,
} from "@shrincs/checker";
import { followUps, nodeIndex, nodeStatus, outcomes, policy, repo, sha256, tasks } from "./data.ts";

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

export { STRATA, lineageTree, type Stratum, type TopicCluster };

export function recordHref(id: string): string {
  if (id.startsWith("FND-")) return `/findings/${id}/`;
  if (id.startsWith("LEAD-")) return `/leads/${id}/`;
  if (id.startsWith("QST-")) return `/questions/${id}/`;
  if (nodeIndex.has(id)) return `/node/${id}/`;
  return `/findings/`;
}

export function topicFingerprint(t: TopicCluster): string {
  return sha256(
    JSON.stringify({
      id: t.id,
      stratum: t.stratum,
      authored: t.authored,
      freshness: t.freshness,
      counts: t.counts,
      findings: t.finding_ids,
      holds: t.hold_ids,
      upgraded: t.upgraded_graveyard_ids,
    }),
  );
}
