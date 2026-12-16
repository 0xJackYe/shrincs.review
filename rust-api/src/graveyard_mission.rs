//! The graveyard cross-check mission and misalignment checks. Mirrors api/src/graveyard-mission.ts.
//! Ported so far: how a misalignment task is recognised, and the designations of promoted misalignments. The rest belongs to part 7.
use crate::{
    audit::AuditEntry,
    checker::{auto_review::Designation, derive::FindingOutcome, model::RepoContent, points::{LedgerDraft, PointsPolicy}},
    context::Ctx, leases::LeaseRow, tasks::TaskRow, util::{Object, Res},
};
use indexmap::IndexMap;

pub const MISALIGNMENT_SUFFIX: &str = "#misalignment";

pub fn is_misalignment_task(t: &TaskRow) -> bool {
    t.synthetic == 1 && t.subject.as_ref().is_some_and(|s| s.ends_with(MISALIGNMENT_SUFFIX))
}

/// Designations of promoted misalignments, by their original record, in the order of the table.
/// Promoted misalignments dispute/reject their original `GRV-*` record in `derive_node_status` so an auto-accepted
/// graveyard null-result overturned by 5-agent verification is immediately marked `rejected`.
pub fn promoted_misalignment_designations(ctx: &Ctx) -> Res<IndexMap<String, Designation>> {
    let rows = ctx.db.all::<(String, Option<String>, Option<String>, String)>("SELECT grv_id, promoted_at, decided_at, created_at FROM misalignments WHERE state = 'promoted'", [])?;
    Ok(rows.into_iter().map(|(grv, promoted_at, decided_at, created_at)| {
        let at = promoted_at.or(decided_at).unwrap_or(created_at);
        (grv.clone(), Designation { object: grv, verdict: "invalid".into(), effect: "decides".into(), confirmed: true, at, ..Default::default() })
    }).collect())
}

crate::signatures! {
    /// Called by `import_repo`: new graveyard records join the mission. Returns how many. `repo` defaults to `ctx.repo`.
    pub fn enroll_graveyard_mission(ctx: &Ctx, repo: Option<&RepoContent>) -> i64 = "enrollGraveyardMission";
    /// Called by `import_repo`.
    pub fn settle_misalignment_repo_deliverables(ctx: &Ctx, repo: &RepoContent, request_id: &str, actor: &str) -> () = "settleMisalignmentRepoDeliverables";
    /// Called by settlement, with the outcomes it derived.
    pub fn misalignment_finding_origin_credit(ctx: &Ctx, repo: &RepoContent, outcomes: &[FindingOutcome], pp: &PointsPolicy) -> Vec<LedgerDraft> = "misalignmentFindingOriginCredit";
    /// Called by settlement.
    pub fn misalignment_origin_bonus_drafts(ctx: &Ctx, repo: &RepoContent, pp: &PointsPolicy) -> Vec<LedgerDraft> = "misalignmentOriginBonusDrafts";
    /// Called when a lease of a misalignment task is released with reason `guardrail`.
    pub fn record_misalignment_guardrail_release(ctx: &Ctx, l: &LeaseRow, request_id: &str) -> () = "recordMisalignmentGuardrailRelease";
    /// Rebuild. False when the entry is not one of the mission's.
    pub fn replay_graveyard_mission_audit(ctx: &Ctx, e: &AuditEntry) -> bool = "replayGraveyardMissionAudit";
    /// Rebuild: the verification task of a `task.synthesize` entry, from the entry's `data`.
    pub fn restore_misalignment_task(ctx: &Ctx, task: &str, data: &Object) -> () = "restoreMisalignmentTask";
}
