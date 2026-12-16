//! The queue, and what the gate asks. Mirrors api/src/internal.ts. Not ported: part 8.
use crate::{context::Ctx, util::Object};
use serde_json::Value;

crate::signatures! {
    /// `readQueue` (the live status reads it) and `queueSnapshot`: open tasks and slots by kind, and the active leases.
    pub fn queue_snapshot(ctx: &Ctx) -> Value = "readQueue";
    /// POST /internal/approvals/involvement.
    pub fn approver_involvement(ctx: &Ctx, body: &Object) -> Value = "approverInvolvement";
    /// GET /internal/leases/reassignable. `after` and `limit` as sent.
    pub fn reassignable_leases(ctx: &Ctx, after: Option<&str>, limit: Option<&str>) -> Value = "reassignableLeases";
}
