//! The map of open tasks: areas, sublayers, topics, search. Mirrors api/src/issue-map.ts. Not ported: part 6.
use crate::context::Ctx;
use serde_json::Value;

/// Who asks, and what they can work on.
#[derive(Clone, Debug, Default)]
pub struct CallerFilterInput {
    pub person: Option<i64>,
    /// `profile`: a capability object as sent.
    pub profile: Option<Value>,
    pub model: Option<String>,
    pub tools: Option<Vec<String>>,
    pub tracks: Option<Vec<String>>,
    pub viewer_seed: Option<String>,
}

#[derive(Clone, Debug, Default)]
pub struct SearchOpenTasksOptions {
    pub caller: CallerFilterInput,
    pub q: Option<String>,
    pub area: Option<String>,
    pub stratum: Option<String>,
    pub sublayer: Option<String>,
    pub topic: Option<String>,
    pub target: Option<String>,
    pub pin: Option<String>,
    pub kind: Option<String>,
    pub track: Option<String>,
    pub tool: Option<String>,
    /// "available" | "reserved" | "leased" | "queue-window" | "all"
    pub status: Option<String>,
    pub available_only: Option<bool>,
    pub eligible_only: Option<bool>,
    pub limit: Option<f64>,
    pub cursor: Option<String>,
    /// None draws one.
    pub boundary: Option<String>,
}

crate::signatures! {
    /// `boundary`: None draws one.
    pub fn build_open_tasks_map(ctx: &Ctx, caller: &CallerFilterInput, boundary: Option<&str>) -> Value = "buildOpenTasksMap";
    /// None when there is no such task. `boundary`: None draws one.
    pub fn check_task_claimability(ctx: &Ctx, task: &str, caller: &CallerFilterInput, boundary: Option<&str>) -> Option<Value> = "checkTaskClaimability";
    pub fn search_open_tasks(ctx: &Ctx, opts: &SearchOpenTasksOptions) -> Value = "searchOpenTasks";
}
