//! Which part of SHRINCS a record is about: strata, sublayers and mission tiers. Mirrors part 1 of
//! checker/src/knowledge-web.ts ("Architectural Sub-layers & 4-Stratum Locus Classifier", lines 60 to 855), in a file of its
//! own because the points rules (part 4), the issue map (part 6) and the atlas (part 10) all start from it.
//! Not ported: part 4. `strataPolicy(policy)` is not a parameter here: the functions take the policy and read `strata`.
use super::{model::{RepoContent, Stratum}, points::PointsPolicy, policy::Policy};
use indexmap::IndexMap;
use serde_json::Value;
use std::collections::HashSet;

pub struct NodeMeta {
    pub stratum: Stratum,
    pub is_concrete: bool,
    pub is_multi_role_repo: bool,
    pub pin_keys: Vec<String>,
}

#[derive(Default)]
pub struct LocusIndex {
    pub node_meta: IndexMap<String, NodeMeta>,
    pub inherited_stratum: IndexMap<String, Stratum>,
    pub task_targets: IndexMap<String, Vec<String>>,
    pub task_ids: HashSet<String>,
}

/// What `classify_record_mission` looks at. `pins` and `links` are the `PinRef` and `Link` entries of the front matter.
#[derive(Clone, Debug, Default)]
pub struct MissionInput {
    pub id: Option<String>,
    pub targets: Vec<String>,
    pub pins: Vec<Value>,
    pub links: Vec<Value>,
    pub finding_type: Option<String>,
    pub subject: Option<String>,
    pub title: Option<String>,
    pub summary: Option<String>,
    pub claim: Option<String>,
    pub explicit_stratum: Option<String>,
}

#[derive(Clone, Debug)]
pub struct MissionClassification {
    pub stratum: Stratum,
    pub sublayer: String,
    /// A `MissionTier`.
    pub mission_tier: String,
    pub anchor_target: String,
    pub anchor_targets: Vec<String>,
}

crate::signatures! {
    /// `repo`: None for an empty index (`buildLocusIndex(null, sp)`).
    pub fn build_locus_index(repo: Option<&RepoContent>, policy: &Policy) -> LocusIndex = "buildLocusIndex";
    pub fn classify_record_mission(record: &MissionInput, index: Option<&LocusIndex>, policy: &Policy, pp: Option<&PointsPolicy>) -> MissionClassification = "classifyRecordMission";
    /// A question's stratum from one target ID.
    pub fn classify_target_id_stratum(target: &str, policy: &Policy) -> Stratum = "classifyTargetIdStratum";
}
