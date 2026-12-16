//! The Implementer role (ADR 0025): entries, reservations, second looks, the watch feed. Mirrors api/src/implementers.ts.
//! Ported so far: `isImplementer` and `offerFor`. The rest belongs to part 7.
use crate::{context::Ctx, people::public_implementer, util::{Res, parse_json}};
use serde_json::{Value, json};

pub const IMPLEMENTER_LABEL: &str = "Implementer";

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
