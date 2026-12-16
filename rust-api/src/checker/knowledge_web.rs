//! The Knowledge Atlas: records, topics, lineage, freshness. Mirrors parts 2 and 3 of checker/src/knowledge-web.ts; part 1 is
//! locus.rs. Ported so far: the types and the two hashes. The rest belongs to part 10.
use super::{derive::{DeriveContext, FindingOutcome}, follow_ups::DerivedLead, model::{RecordFile, RepoContent, Stratum}, policy::Policy};
use crate::{context::Ctx, js, util::{Object, sha256}};
use indexmap::{IndexMap, IndexSet};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{collections::HashMap, sync::Arc};

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct WebRecordInput {
    pub id: String,
    pub sha256: String,
    pub state: String,
    pub severity: Option<String>,
}

/// Stable SHA-256 fingerprint of a parsed record's front matter + body for Merkle input tracking.
pub fn record_content_sha256(rec: &RecordFile) -> String {
    // Only the top-level keys are sorted.
    let mut entries: Vec<(&String, &Value)> = rec.data.as_object().into_iter().flatten().collect();
    entries.sort_by(|a, b| js::cmp(a.0, b.0));
    let data: Object = entries.into_iter().map(|(k, v)| (k.clone(), v.clone())).collect();
    sha256(format!("{}\n{}\n{}", rec.path, js::stringify(&data.into()), rec.body))
}

/// Deterministic Merkle digest over sorted `(id, sha256, state, severity)` child record tuples.
pub fn compute_inputs_merkle_root(inputs: &[WebRecordInput]) -> String {
    let mut lines: Vec<String> = inputs.iter().map(|r| format!("{}|{}|{}|{}", r.id, r.sha256, r.state, r.severity.as_deref().unwrap_or(""))).collect();
    lines.sort_by(|a, b| js::cmp(a, b));
    sha256(lines.join("\n"))
}

#[derive(Clone, Debug, Serialize)]
pub struct DirtyRecordDelta {
    pub id: String,
    /// "state-changed" | "severity-changed" | "content-changed" | "graveyard-upgraded" | "missing"
    pub reason: &'static str,
    pub recorded_state: String,
    pub live_state: Option<String>,
    pub live_severity: Option<String>,
}

#[derive(Clone, Debug, Serialize)]
pub struct WebFreshness {
    pub id: String,
    pub fresh: bool,
    pub recorded_merkle_root: String,
    pub computed_merkle_root: String,
    pub dirty_records: Vec<DirtyRecordDelta>,
    pub needs_refresh: bool,
}

#[derive(Clone, Debug)]
pub struct LiveRecordFact {
    pub id: String,
    pub kind: String,
    pub path: Option<String>,
    pub finding_type: Option<String>,
    pub stratum: Stratum,
    pub sublayer: String,
    pub sha256: String,
    pub state: String,
    pub severity: Option<String>,
    pub amnesty_promoted_to: Option<String>,
    pub reproduction: Option<String>,
    pub parent_task: Option<String>,
    pub pin_hint: Option<String>,
    pub pin_paths: Option<Vec<String>>,
    pub targets: Vec<String>,
    pub title: String,
    pub summary: String,
    pub assumptions: Option<Vec<String>>,
    pub boundary_tested: Option<String>,
    pub authors: Vec<i64>,
    pub created: String,
}

#[derive(Clone, Debug, Serialize)]
pub struct LineageEdge {
    pub from: String,
    pub to: String,
    /// A `LineageRelation`.
    pub relation: &'static str,
}

#[derive(Clone, Debug, Default, Serialize)]
pub struct TopicCounts {
    pub tasks: i64,
    pub tasks_open: i64,
    pub breaks_accepted: i64,
    pub breaks_in_review: i64,
    pub breaks_refuted_or_other: i64,
    pub holds_active: i64,
    pub holds_upgraded_amnesty: i64,
    pub follow_ups: i64,
    /// Severity to count.
    pub severities_accepted: Object,
}

#[derive(Clone, Debug, Serialize)]
pub struct TopicCluster {
    pub id: String,
    pub slug: String,
    pub stratum: Stratum,
    pub sublayer: String,
    pub title: String,
    pub summary: String,
    /// True when backed by an authored `web/topics/TOP-*.md` file; false when deterministically synthesized from anchors.
    pub authored: bool,
    pub authored_status: Option<String>,
    /// "fresh" | "stale" | "deterministic"
    pub freshness: &'static str,
    pub needs_refresh: bool,
    pub dirty_count: i64,
    pub anchors: Vec<String>,
    pub themes: Vec<String>,
    pub risk_score: f64,
    pub invariant_score: f64,
    pub counts: TopicCounts,
    pub finding_ids: Vec<String>,
    pub hold_ids: Vec<String>,
    pub upgraded_graveyard_ids: Vec<String>,
    pub task_ids: Vec<String>,
    pub open_task_ids: Vec<String>,
    pub follow_up_ids: Vec<String>,
    pub digest_ids: Vec<String>,
    pub body: Option<String>,
}

#[derive(Clone, Debug, Default, Serialize)]
pub struct StratumCounts {
    pub curated_nodes: i64,
    pub tasks: i64,
    pub findings: i64,
    pub findings_accepted: i64,
    pub findings_in_review: i64,
    pub graveyard_active_holds: i64,
    pub graveyard_upgraded_amnesty: i64,
    pub topics: i64,
    pub authored_topics: i64,
    pub digests: i64,
    pub stale_nodes: i64,
    /// Severity to count.
    pub severities_accepted: Object,
}

#[derive(Clone, Debug, Serialize)]
pub struct StratumSummary {
    pub id: Stratum,
    pub order: i64,
    /// "core" | "auxiliary"
    pub perimeter: String,
    pub title: String,
    pub short_title: String,
    pub summary: String,
    pub counts: StratumCounts,
    pub topic_ids: Vec<String>,
}

#[derive(Clone, Debug, Serialize)]
pub struct DigestShardPlan {
    pub shard_id: String,
    pub stratum: Stratum,
    pub primary_anchor: String,
    pub record_ids: Vec<String>,
    pub inputs_merkle_root: String,
    pub existing_digest_id: Option<String>,
    pub fresh: bool,
}

pub struct KnowledgeAtlas {
    pub baseline: String,
    /// `strataPolicy` is read from its `strata`.
    pub policy: Arc<Policy>,
    pub strata: IndexMap<Stratum, StratumSummary>,
    pub records: IndexMap<String, LiveRecordFact>,
    pub curated_node_ids: IndexSet<String>,
    /// Undirected 1-hop adjacency among curated graph nodes (`SPC-*`, `COD-*`, `CON-*`, `IMP-*`, `PRF-*`, `PIN-*`, etc.).
    pub curated_neighbors: IndexMap<String, Vec<String>>,
    pub topics: IndexMap<String, TopicCluster>,
    pub topics_by_target: IndexMap<String, Vec<String>>,
    pub web_freshness: IndexMap<String, WebFreshness>,
    pub edges_out: IndexMap<String, Vec<LineageEdge>>,
    pub edges_in: IndexMap<String, Vec<LineageEdge>>,
}

/// None and false are what TypeScript reads when the option is absent.
#[derive(Default)]
pub struct BuildAtlasOptions<'a> {
    pub policy: Option<Arc<Policy>>,
    pub dctx: Option<&'a DeriveContext>,
    pub outcomes: Option<&'a [FindingOutcome]>,
    /// `DerivedAll::nodes`.
    pub node_statuses: Option<&'a Object>,
    pub follow_ups: Option<&'a [DerivedLead]>,
    /// Live task states keyed by TASK-id.
    pub live_task_states: Option<&'a HashMap<String, String>>,
    /// Compute SHA-256 over every record body eagerly (needed only when generating shard Merkle roots).
    pub compute_all_shas: bool,
}

/// The task a lease context is made for.
pub struct LeaseKnowledgeInput<'a> {
    pub task_id: &'a str,
    pub targets: &'a [String],
    /// Pin IDs.
    pub pins: &'a [String],
    pub subject: Option<&'a str>,
    pub site_origin: &'a str,
}

crate::signatures! {
    pub fn build_knowledge_atlas(repo: &RepoContent, opts: BuildAtlasOptions) -> KnowledgeAtlas = "buildKnowledgeAtlas";
    /// The `knowledge_context` of a work packet. `ctx` is for `envelope` only.
    pub fn build_lease_knowledge_context(ctx: &Ctx, atlas: &KnowledgeAtlas, input: &LeaseKnowledgeInput, boundary: &str) -> Value = "buildLeaseKnowledgeContext";
    pub fn plan_digest_shards(atlas: &KnowledgeAtlas) -> Vec<DigestShardPlan> = "planDigestShards";
}
