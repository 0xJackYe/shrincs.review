//! The active task window (ADR 0041): only a bounded number of question tasks is on offer at a time; the rest wait in the
//! backlog (`tasks.backlog = 1`). Mirrors api/src/window.ts.
//! Ported so far: `taskWindow`, `isBacklogged`. Placement, promotion and trimming belong to part 5.
use crate::{checker::window::{WindowPolicy, window_policy}, context::Ctx, tasks::TaskRow};

/// Reason given when a backlog task is claimed by name (`task-not-open: backlog; ...`).
pub const BACKLOG_REFUSAL: &str = "backlog; it is offered when the active set has room";

pub fn task_window(ctx: &Ctx) -> WindowPolicy {
    window_policy(&ctx.policy)
}

/// Whether an open task waits in the backlog. Always false while the window is switched off.
pub fn is_backlogged(ctx: &Ctx, t: &TaskRow) -> bool {
    t.backlog == 1 && t.base_state == "open" && task_window(ctx).enabled
}
