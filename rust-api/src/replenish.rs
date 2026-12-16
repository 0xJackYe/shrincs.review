//! Refilling the question pool (ADR 0040). Mirrors api/src/replenish.ts.
//! Ported so far: what eligibility and the stuck-lease rule read. The rest belongs to part 5.
use crate::{checker::replenish::replenish_policy, context::Ctx, tasks::TaskRow, util::{Object, Res}};
use rusqlite::params;
use serde_json::Value;

/// Synthetic-task subject suffix of a question-sourcing task: `<area node ID>#sourcing`.
pub const SOURCING_SUFFIX: &str = "#sourcing";
/// Subject suffix of a task that asks for a knowledge-web digest.
pub const DIGEST_SUFFIX: &str = "#digest";
/// Audit reasons (`task.state`, open to done) of a closed sourcing or digest task. A rebuild replays them.
pub const SOURCING_COMPLETE: &str = "sourcing-complete";
pub const SOURCING_EXHAUSTED: &str = "sourcing-exhausted";
pub const SOURCING_NOT_NEEDED: &str = "sourcing-not-needed";
pub const SOURCING_OFF: &str = "sourcing-off";
pub const DIGEST_FRESH: &str = "digest-fresh";
pub const DIGEST_OFF: &str = "digest-off";
pub const SOURCING_CLOSE_REASONS: [&str; 6] = [SOURCING_COMPLETE, SOURCING_EXHAUSTED, SOURCING_NOT_NEEDED, SOURCING_OFF, DIGEST_FRESH, DIGEST_OFF];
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

#[derive(Clone, Debug, Default, serde::Serialize)]
pub struct ReplenishResult {
    /// False when the pool was counted less than `check_interval_seconds` ago and nothing was done.
    pub ran: bool,
    pub pool: Option<i64>,
    pub opened: Vec<String>,
    pub closed: Vec<String>,
    pub paid: i64,
}

crate::row! {
    /// The columns of a lease that sourcing reads.
    pub struct LeaseLite {
        pub id: String, pub task: String, pub holder: i64, pub state: String, pub issued_at: String, pub agent: String,
    }
}

/// The caller's active sourcing lease, as `sourcing_lease_for` finds it. `pol` is `replenish_policy(&ctx.policy)`.
#[derive(Clone, Debug)]
pub struct SourcingLease {
    pub lease: LeaseLite,
    pub task: TaskRow,
    /// Node ID of the part the questions are about.
    pub area: String,
}

crate::signatures! {
    /// Opens and closes sourcing tasks so that the question pool stays filled, and pays for batches.
    pub fn replenish(ctx: &Ctx, request_id: &str, force: bool) -> ReplenishResult = "replenish";
    /// The lease named in a question's `lease` field; refused when it is not the caller's. `lease` is the field as sent.
    pub fn sourcing_lease_for(ctx: &Ctx, person: i64, lease: &Value) -> SourcingLease = "sourcingLeaseFor";
    /// Refuses a sourced question that is not plain or not about the area.
    pub fn check_sourced_question(ctx: &Ctx, src: &SourcingLease, title: &str, question: &str, targets: &[String]) -> () = "checkSourcedQuestion";
    /// How many questions the task still asks for; refused when there is no room.
    pub fn require_sourcing_room(ctx: &Ctx, src: &SourcingLease) -> i64 = "requireSourcingRoom";
    /// The record or entry a sourced question repeats.
    pub fn sourced_duplicate_of(ctx: &Ctx, title: &str, question: &str) -> Option<String> = "sourcedDuplicateOf";
    /// The `sourcing` block of the answer to an accepted question.
    pub fn after_sourced_question(ctx: &Ctx, src: &SourcingLease, request_id: &str) -> Value = "afterSourcedQuestion";
    /// POST /leases/:id/sourcing-done.
    pub fn sourcing_done(ctx: &Ctx, person: i64, lease: &str, request_id: &str) -> Value = "sourcingDone";
    /// Rebuild: the task of a `task.synthesize` entry, from the entry's `data`.
    pub fn restore_sourcing_task(ctx: &Ctx, task: &str, data: &Object) -> () = "restoreSourcingTask";
    /// Rebuild: the same for a digest task.
    pub fn restore_digest_task(ctx: &Ctx, task: &str, data: &Object) -> () = "restoreDigestTask";
}
