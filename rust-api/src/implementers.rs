//! The Implementer role (ADR 0025): entries, reservations, second looks, the watch feed. Mirrors api/src/implementers.ts.
//! Ported so far: `isImplementer`, `offerFor`, the operator audit and the maintainer's two listings. The rest belongs to part 7.
use crate::{context::Ctx, js, people::{person_row, public_implementer}, util::{Object, Res, parse_json, parse_json_or}};
use rusqlite::params;
use serde_json::{Value, json};

pub const IMPLEMENTER_LABEL: &str = "Implementer";

/// Subjects of generated tasks: `<finding>#second-look`, `IMN-<n>#focus`, `ASK-<n>#question`.
pub const SECOND_LOOK_SUFFIX: &str = "#second-look";
pub const FOCUS_SUFFIX: &str = "#focus";
pub const QUESTION_SUFFIX: &str = "#question";
/// Audit op of an asked question. A rebuild replays it.
pub const QUESTION_OP: &str = "question.ask";

pub fn is_implementer(ctx: &Ctx, person: i64) -> Res<bool> {
    Ok(!public_implementer(ctx, person)?.is_null())
}

/// The quiet offer shown by /me (and the account page) to a reserved person who signed in on their own.
pub fn offer_for(ctx: &Ctx, person: i64) -> Res<Value> {
    if is_implementer(ctx, person)? {
        return Ok(Value::Null);
    }
    let Some(scope) = ctx.db.get::<String>("SELECT scope FROM implementer_reservations WHERE person = ?", [person])? else { return Ok(Value::Null) };
    let scope = Some(parse_json(Some(&scope))).filter(|s| !s.is_null()).unwrap_or_else(|| json!([]));
    Ok(json!({
        "role": IMPLEMENTER_LABEL,
        "message": "You have been invited to the Implementer role. Accept or decline.",
        "scope": scope,
        "optional": true,
        "accept": "POST /api/v1/me/implementer/accept",
        "decline": "POST /api/v1/me/implementer/decline",
        "about": "/governance/#implementers",
    }))
}

// ---- private operator audit (never exported) ----------------------------------------------------------------------------

/// Private operator audit: reservations only. Not hash-chained into the public log, never exported or served.
pub fn operator_audit(ctx: &Ctx, actor: &str, op: &str, object: &str, reason: Option<&str>, data: &Value, request_id: &str) -> Res {
    ctx.db.run(
        "INSERT INTO operator_audit (at, actor, op, object, reason, data, request_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
        params![ctx.now_iso(), actor, op, object, reason, js::stringify(data), request_id],
    ).map(drop)
}

crate::row! {
    struct OperatorAuditRow {
        seq: i64, at: String, actor: String, op: String, object: String, reason: Option<String>, data: String, request_id: String,
    }
}

pub fn operator_audit_entries(ctx: &Ctx) -> Res<Vec<Value>> {
    let rows = ctx.db.all::<OperatorAuditRow>("SELECT * FROM operator_audit ORDER BY seq", [])?;
    Ok(rows.into_iter().map(|r| json!({
        "seq": r.seq, "at": r.at, "actor": r.actor, "op": r.op, "object": r.object, "reason": r.reason, "data": parse_json_or(&r.data, json!({})), "request_id": r.request_id,
    })).collect())
}

/// The maintainer's own controls listing: the only response that ever contains reservations.
pub fn reservations(ctx: &Ctx) -> Res<Vec<Value>> {
    let rows = ctx.db.all::<(i64, String, String, String, String)>("SELECT person, scope, note, by, at FROM implementer_reservations ORDER BY person", [])?;
    Ok(rows.into_iter().map(|(person, scope, note, by, at)| json!({ "person": person, "scope": parse_json_or(&scope, json!([])), "note": note, "by": by, "at": at })).collect())
}

/// Accepted reservations whose roster entry is not yet in governance/implementers.yaml (the maintainer step).
pub fn pending_roster(ctx: &Ctx) -> Res<Vec<Value>> {
    let rows = ctx.db.all::<(i64, String, String)>("SELECT person, scope, at FROM implementer_accepted ORDER BY person", [])?;
    rows.into_iter().filter(|r| !ctx.governance.implementers.iter().any(|e| e.id == r.0)).map(|(person, scope, at)| {
        Ok(json!({ "person": person, "login": person_row(ctx, person)?.map(|p| p.login), "scope": parse_json_or(&scope, json!([])), "accepted_at": at }))
    }).collect()
}

crate::signatures! {
    /// Maintainer control `implementer-reserve`. `by` is an actor such as "u1".
    pub fn reserve(ctx: &Ctx, by: &str, body: &Object, reason: &str, request_id: &str) -> Value = "reserve";
    /// Maintainer control `verify-fixed`.
    pub fn verify_fixed(ctx: &Ctx, maintainer: i64, body: &Object, reason: &str, request_id: &str) -> Value = "verifyFixed";
    /// What implementers said about one subject. `boundary`: None draws one.
    pub fn subject_view(ctx: &Ctx, subject: &str, boundary: Option<&str>) -> Value = "subjectView";
    /// The `implementers` section of the snapshot. Draws a boundary.
    pub fn snapshot_section(ctx: &Ctx) -> Value = "snapshotSection";
    /// Rebuild: the task of a `task.synthesize` entry of a question or focus, from the entry's `data`.
    pub fn restore_ask_task(ctx: &Ctx, task: &str, data: &Object) -> () = "restoreAskTask";
    /// Rebuild: the same for a second look.
    pub fn restore_second_look(ctx: &Ctx, task: &str, data: &Object) -> () = "restoreSecondLook";
}
