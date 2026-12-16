//! Bug reports: validation, duplicates, filing. Mirrors api/src/bugreport.ts. Not ported: part 7.
use crate::{context::Ctx, util::Object};
use serde_json::Value;

/// `BUG_LIMITS`.
pub const BUGS_PER_PERSON_PER_DAY: i64 = 25;
pub const BUGS_PER_DAY: i64 = 500;
pub const PLUS_ONE_PER_PERSON_PER_DAY: i64 = 25;

crate::signatures! {
    /// The input schema of the MCP tool.
    pub fn bug_json_schema() -> Value = "bugJsonSchema";
    /// The report as it would be filed. Files nothing.
    pub fn preview_bug(ctx: &Ctx, body: &Object) -> Value = "previewBug";
    /// `configuredFileBugEffect`: files with the issue filer of the server (an outbound call, so not inside a transaction).
    pub fn file_bug(ctx: &Ctx, person: i64, body: &Object, request_id: &str) -> Value = "configuredFileBugEffect";
}
