//! Ledger settlement (01 §9, REQ-901–903, REQ-908, REQ-1108, REQ-5104). Mirrors api/src/settle.ts. Not ported: part 5.
use crate::{checker::model::RepoContent, context::Ctx};

crate::signatures! {
    /// Append the difference between the points the rules assign now and the posted ledger. Returns the entries posted.
    pub fn settle_ledger(ctx: &Ctx, repo: &RepoContent, request_id: &str) -> i64 = "settleLedger";
}
