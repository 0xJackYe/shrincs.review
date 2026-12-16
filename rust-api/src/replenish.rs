//! Refilling the question pool (ADR 0040). Mirrors api/src/replenish.ts.
//! Ported so far: what eligibility and the stuck-lease rule read. The rest belongs to part 5.
use crate::{checker::replenish::replenish_policy, context::Ctx, tasks::TaskRow, util::Res};
use rusqlite::params;

/// Synthetic-task subject suffix of a question-sourcing task: `<area node ID>#sourcing`.
pub const SOURCING_SUFFIX: &str = "#sourcing";
/// `implementer_entries.subject` of a question sent under a sourcing lease: `sourcing:<lease ID>`.
pub const SOURCED_SUBJECT_PREFIX: &str = "sourcing:";

pub fn is_sourcing(t: &TaskRow) -> bool {
    t.synthetic == 1 && t.kind == "lead-research" && t.subject.as_ref().is_some_and(|s| s.ends_with(SOURCING_SUFFIX))
}

/// When the questions of a sourcing lease came in: progress for the stuck-lease rule (they stand in for notes).
pub fn sourcing_progress(ctx: &Ctx, lease: &str) -> Res<Vec<String>> {
    ctx.db.all("SELECT at FROM implementer_entries WHERE kind = 'question' AND subject = ?", [format!("{SOURCED_SUBJECT_PREFIX}{lease}")])
}

/// Why this person cannot take a sourcing task now: their caps on holding several and per day.
pub fn sourcing_refusal(ctx: &Ctx, person: i64, t: &TaskRow) -> Res<Option<&'static str>> {
    if !is_sourcing(t) {
        return Ok(None);
    }
    let pol = replenish_policy(&ctx.policy);
    let count = |condition: &str, value: &str| ctx.db.count(
        &format!("SELECT COUNT(*) AS n FROM leases l JOIN tasks t ON t.id = l.task WHERE l.holder = ? AND t.kind = 'lead-research' AND t.synthetic = 1 AND t.subject LIKE ? AND {condition} = ?"),
        params![person, format!("%{SOURCING_SUFFIX}"), value],
    );
    if count("l.state", "active")? as f64 >= pol.per_person_concurrent {
        return Ok(Some("sourcing:concurrent-cap"));
    }
    if count("substr(l.issued_at, 1, 10)", &ctx.now_iso()[..10])? as f64 >= pol.per_person_tasks_per_day {
        return Ok(Some("sourcing:daily-cap"));
    }
    Ok(None)
}
