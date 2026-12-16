//! Profile, reports, ledger, admin controls, badge actions and internal (HMAC) operations. Mirrors api/src/ops.ts.
//! Ported so far: `me` and `updateProfile`. The rest belongs to parts 7 and 8.
use crate::{
    audit::{AuditInput, append_audit}, context::Ctx, implementers::offer_for, js, onboarding::standing,
    people::{effective_tier, is_badge, is_maintainer, limits, public_exception, public_implementer, require_person, sync_exception},
    util::{HOUR, Object, Res, aliased, canonical, invalid, iso, parse_json, parse_object, string_array, strings},
};
use rusqlite::params;
use serde_json::{Value, json};

/// Fields the capability profile no longer accepts (ADR 0019: no employer, funder or author-tie self-declarations).
const DROPPED_PROFILE_FIELDS: [&str; 3] = ["employers", "funders", "shrincs_author_ties"];
/// The names the capability fields are accepted under.
const PROFILE_NAMES: [&str; 5] = ["tracks", "skill_tracks", "tools", "time_budget_minutes", "languages"];
const PROFILE_HELP: &str = "send tracks, skill_tracks, tools, time_budget_minutes, languages (top level or inside capability)";

/// PUT /me/profile: the capability profile only (tracks, tools, time budget, languages). The fields are accepted
/// inside `capability` (the original shape) or at the top level, and `skill_tracks` (protocol.txt 3.6) is another
/// name for `tracks`. A body with no recognised field, an unknown top-level key or a wrongly typed field is refused.
pub fn update_profile(ctx: &Ctx, person: i64, body: &Object, request_id: &str) -> Res<Value> {
    let dropped: Vec<&str> = DROPPED_PROFILE_FIELDS.into_iter().filter(|f| body.contains_key(*f)).collect();
    if !dropped.is_empty() {
        return invalid(format!("{}: no longer collected (ADR 0019); send capability only", dropped.join(", ")));
    }
    let unknown: Vec<_> = body.keys().filter(|k| *k != "capability" && !PROFILE_NAMES.contains(&k.as_str())).take(5).map(|k| js::slice(k, 0, 40)).collect();
    if !unknown.is_empty() {
        return invalid(format!("unknown profile field: {}; {PROFILE_HELP}", unknown.join(", ")));
    }
    let empty = Object::new();
    let nested = match body.get("capability") {
        None | Some(Value::Null) => &empty,
        Some(Value::Object(o)) => o,
        Some(_) => return invalid(format!("capability must be an object; {PROFILE_HELP}")),
    };
    // One flat view: "capability.<name>" for the nested fields, "<name>" for the top-level ones.
    let mut sent: Object = PROFILE_NAMES.iter().filter_map(|n| Some((format!("capability.{n}"), nested.get(*n)?.clone()))).collect();
    sent.extend(body.iter().filter(|(k, _)| *k != "capability").map(|(k, v)| (k.clone(), v.clone())));
    let list = |names: &[&str], name: &str| -> Res<Option<Vec<String>>> {
        let Some(v) = aliased(&sent, names)? else { return Ok(None) };
        match string_array(Some(v)).filter(|v| v.len() <= 32 && v.iter().all(|s| js::len(s) <= 64)) {
            Some(v) => Ok(Some(v)),
            None => invalid(format!("{name} must be a list of strings (at most 32 items, <= 64 chars each)")),
        }
    };
    let tracks = list(&["capability.tracks", "capability.skill_tracks", "tracks", "skill_tracks"], "tracks")?;
    let tools = list(&["capability.tools", "tools"], "tools")?;
    let languages = list(&["capability.languages", "languages"], "languages")?;
    let budget = aliased(&sent, &["capability.time_budget_minutes", "time_budget_minutes"])?;
    if budget.is_some_and(|b| !b.as_f64().is_some_and(|n| (0.0..=100_800.0).contains(&n))) {
        return invalid("time_budget_minutes must be a number (finite, in 0..100800)");
    }
    if tracks.is_none() && tools.is_none() && languages.is_none() && budget.is_none() {
        return invalid(format!("no profile field; {PROFILE_HELP}"));
    }
    let capability = json!({
        "tracks": tracks.unwrap_or_default(), "tools": tools.unwrap_or_default(), "time_budget_minutes": budget, "languages": languages.unwrap_or_default(),
    });
    ctx.db.tx(|| {
        let p = require_person(ctx, person)?;
        ctx.db.run("UPDATE people SET capability = ?, updated_at = ? WHERE id = ?", params![js::stringify(&capability), ctx.now_iso(), person])?;
        append_audit(ctx, AuditInput {
            at: ctx.now_iso(), actor: format!("u{person}"), op: "person.profile", object: format!("u{person}"),
            prior_state: Some(canonical(&parse_object(&p.capability).into())), new_state: Some(canonical(&capability)), request_id: request_id.into(),
            data: json!({ "capability": capability }), ..Default::default()
        })?;
        Ok(json!({ "capability": capability }))
    })
}

/// GET /me.
pub fn me(ctx: &Ctx, person: i64, request_id: &str) -> Res<Value> {
    let p = sync_exception(ctx, require_person(ctx, person)?, request_id)?;
    let since = iso(ctx.now() - 24 * HOUR);
    let active = ctx.db.count("SELECT COUNT(*) AS n FROM leases WHERE holder = ? AND state = 'active'", [p.id])?;
    let non_submitted = ctx.db.count(
        "SELECT COUNT(*) AS n FROM leases WHERE holder = ? AND state = 'released' AND release_reason != 'submitted' AND ended_at >= ?", params![p.id, since],
    )?;
    let fulfilled = ctx.db.count("SELECT COUNT(*) AS n FROM leases WHERE holder = ? AND state = 'fulfilled'", [p.id])?;
    let capability = parse_object(&p.capability);
    let tracks: Vec<String> = std::iter::once("general".to_owned()).chain(strings(capability.get("tracks")).into_iter().filter(|t| t != "general")).collect();
    let mut out = Object::new();
    out.insert("id".into(), p.id.into());
    out.insert("login".into(), p.login.as_str().into());
    out.extend(standing(ctx, &p)?);
    let rest = json!({
        "effective_tier": effective_tier(ctx, &p), "tier_inputs": Value::Object(parse_object(&p.tier_inputs)), "probation": p.probation_started.is_some(),
        "limits": limits(ctx, &p)?.to_json(),
        "counters": { "active_leases": active, "non_submitted_releases_24h": non_submitted, "fulfilled_leases": fulfilled },
        "cooldown_until": p.cooldown_until, "badge": is_badge(ctx, p.id), "maintainer": is_maintainer(ctx, p.id), "exception": public_exception(ctx, p.id),
        "capability": capability, "eligible_tracks": tracks, "implementer": public_implementer(ctx, p.id)?,
        // A quiet, optional offer when a maintainer reserved the role for this person (ADR 0025). Ignoring it does nothing.
        "implementer_offer": offer_for(ctx, p.id)?,
    });
    if let Value::Object(rest) = rest {
        out.extend(rest);
    }
    Ok(out.into())
}

crate::row! {
    struct LedgerRow {
        seq: i64, person: i64, centipoints: f64, event: String, subject: String, policy_version: String, at: String, agent: Option<String>, reverses: Option<i64>,
    }
}

/// GET /me/ledger: entries in sequence order, including reversals.
pub fn my_ledger(ctx: &Ctx, person: i64) -> Res<Value> {
    let rows = ctx.db.all::<LedgerRow>("SELECT * FROM ledger WHERE person = ? ORDER BY seq", [person])?;
    let total: f64 = rows.iter().map(|r| r.centipoints).sum();
    let entries: Vec<Value> = rows.into_iter().map(|r| json!({
        "seq": r.seq, "person": r.person, "centipoints": js::num(r.centipoints), "event": r.event, "subject": r.subject, "policy_version": r.policy_version, "at": r.at,
        "agent": parse_json(r.agent.as_deref()), "reverses": r.reverses,
    })).collect();
    Ok(json!({ "entries": entries, "total_centipoints": js::num(total), "holds": [], "policy_version": ctx.policy.at(&["points", "version"]) }))
}
