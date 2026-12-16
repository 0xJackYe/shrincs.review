//! The public catalog half of api/src/tasks.ts: `taskPublic`, `readTaskCatalog`, `readTaskSummaries`, `allTasksPublic` and the
//! queries they share. Not ported: part 9. The rest is in tasks.rs (part 5).
use crate::{context::Ctx, tasks::TaskRow, util::Object};

crate::signatures! {
    /// `taskPublic(ctx, t)` as the MCP tools call it: occupancy, strict rule and hold are read here.
    pub fn task_public(ctx: &Ctx, t: &TaskRow) -> Object = "taskPublic";
    /// `allTasksPublic(ctx, { backlog })`; `backlog` is true by default.
    pub fn all_tasks_public(ctx: &Ctx, backlog: bool) -> Vec<Object> = "allTasksPublic";
}
