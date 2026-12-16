//! Profile, reports, ledger, admin controls, badge actions and internal (HMAC) operations. Mirrors api/src/ops.ts.
//! Ported so far: profile, `me`, the ledger, signed deliveries and runner quotas. The rest belongs to part 8;
//! `report`, `confirmHuman` and `acceptAnswer` go into ops_community.rs (part 7).
use crate::{
    audit::{AuditInput, append_audit}, checker::internal_hmac::{HmacHeaders, RequestBinding, verify_internal}, context::Ctx, db::number, implementers::offer_for, js, onboarding::standing,
    people::{
        REVERSAL_EVENT, effective_tier, is_badge, is_maintainer, limits, person_row, public_exception, public_implementer, refresh_tier, require_person, sync_exception,
    },
    throughput::throughput,
    util::{
        ApiError, Category, Error, HOUR, Object, Res, aliased, canonical, invalid, iso, not_found, parse_json, parse_object, string_array, strings, tier_rank, utc_day,
    },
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

impl LedgerRow {
    /// `LedgerEntry` of api/src/ledger-reads.ts.
    fn to_json(&self) -> Value {
        json!({
            "seq": self.seq, "person": self.person, "centipoints": js::num(self.centipoints), "event": self.event, "subject": self.subject, "policy_version": self.policy_version,
            "at": self.at, "agent": parse_json(self.agent.as_deref()), "reverses": self.reverses,
        })
    }
}

/// `readLedgerEntries("snapshot")`: the whole ledger in sequence order, including reversals. Only the public snapshot asks for it.
pub fn ledger_entries(ctx: &Ctx) -> Res<Vec<Value>> {
    Ok(ctx.db.all::<LedgerRow>("SELECT * FROM ledger ORDER BY seq", [])?.iter().map(LedgerRow::to_json).collect())
}

/// GET /me/ledger: entries in sequence order, including reversals.
pub fn my_ledger(ctx: &Ctx, person: i64) -> Res<Value> {
    let rows = ctx.db.all::<LedgerRow>("SELECT * FROM ledger WHERE person = ? ORDER BY seq", [person])?;
    let total: f64 = rows.iter().map(|r| r.centipoints).sum();
    let entries: Vec<Value> = rows.iter().map(LedgerRow::to_json).collect();
    Ok(json!({ "entries": entries, "total_centipoints": js::num(total), "holds": [], "policy_version": ctx.policy.at(&["points", "version"]) }))
}

// ---- ledger (REQ-901–903) ---------------------------------------------------------------------------

#[derive(Clone, Debug, Default, serde::Deserialize)]
#[serde(default)]
pub struct LedgerInput {
    pub person: i64,
    pub centipoints: f64,
    pub event: String,
    pub subject: String,
    pub agent: Value,
}

/// Post one ledger entry. SEAM: amounts come from the outcome engine (checker points rules) via /internal/events.
pub fn post_ledger(ctx: &Ctx, e: &LedgerInput, actor: &str, request_id: &str, reverses: Option<i64>) -> Res<i64> {
    ctx.db.tx(|| {
        if e.centipoints.fract() != 0.0 {
            return invalid("centipoints must be an integer");
        }
        let seq = ctx.db.count("SELECT MAX(seq) AS m FROM ledger", [])? + 1;
        let at = ctx.now_iso();
        let version = ctx.policy.at(&["points", "version"]).cloned().unwrap_or_default();
        let agent = js::truthy(Some(&e.agent)).then(|| js::stringify(&e.agent));
        ctx.db.run(
            "INSERT INTO ledger (seq, person, centipoints, event, subject, policy_version, at, agent, reverses) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            params![seq, e.person, number(e.centipoints), e.event, e.subject, version.as_str(), at, agent, reverses],
        )?;
        append_audit(ctx, AuditInput {
            at: at.clone(), actor: actor.into(), op: "ledger.post", object: e.subject.clone(), new_state: Some(js::number_text(e.centipoints)), reason: Some(e.event.clone()),
            request_id: request_id.into(),
            data: json!({
                "seq": seq, "person": e.person, "centipoints": js::num(e.centipoints), "event": e.event, "subject": e.subject, "policy_version": version, "at": at,
                "agent": e.agent, "reverses": reverses,
            }), ..Default::default()
        })?;
        if person_row(ctx, e.person)?.is_some() {
            let t = refresh_tier(ctx, e.person, None, "system")?;
            if t.prior != t.tier {
                append_audit(ctx, AuditInput {
                    at, actor: "system:tier".into(), op: "person.tier", object: format!("u{}", e.person), prior_state: Some(t.prior), new_state: Some(t.tier),
                    reason: Some("outcome".into()), request_id: request_id.into(), data: json!({ "inputs": t.inputs }),
                })?;
            }
        }
        Ok(seq)
    })
}

pub fn reverse_ledger(ctx: &Ctx, seq: i64, actor: &str, request_id: &str) -> Res<i64> {
    let Some(e) = ctx.db.get::<LedgerRow>("SELECT * FROM ledger WHERE seq = ?", [seq])? else { return Err(not_found("ledger entry")) };
    if ctx.db.exists("SELECT 1 AS x FROM ledger WHERE reverses = ?", [seq])? {
        return invalid("already-reversed");
    }
    // Subtracting gives 0 for 0, where negating gives -0.
    let back = LedgerInput { person: e.person, centipoints: 0.0 - e.centipoints, event: REVERSAL_EVENT.into(), subject: e.subject, agent: Value::Null };
    post_ledger(ctx, &back, actor, request_id, Some(seq))
}

// ---- internal (HMAC) ---------------------------------------------------------------------------------

/// Claims a signed delivery ID; a second one with the same ID is refused.
pub fn record_delivery(ctx: &Ctx, delivery: &str) -> Res {
    if ctx.db.run("INSERT OR IGNORE INTO deliveries (id, at) VALUES (?, ?)", [delivery, &ctx.now_iso()])? == 0 {
        return Err(ApiError::new(Category::IdempotencyConflict, "duplicate-delivery").into());
    }
    Ok(())
}

/// Verify the internal HMAC headers (ADR 0007/4002). Returns the delivery ID; `dedupe` also claims it. Every caller binds the
/// request: pass `req` with the method and the raw path and query.
pub fn verify_hmac(ctx: &Ctx, h: &HmacHeaders, body: &str, dedupe: bool, req: Option<RequestBinding>) -> Res<String> {
    let delivery = verify_internal(&ctx.secrets.internal_hmac_key, h, body, ctx.now(), req).map_err(|reason| ApiError::new(Category::Unauthenticated, reason))?;
    if dedupe {
        record_delivery(ctx, delivery)?;
    }
    Ok(delivery.to_owned())
}

crate::signatures! {
    /// POST /internal/events: one webhook or Lambda event.
    pub fn handle_event(ctx: &Ctx, event: &Object, request_id: &str) -> Value = "handleEvent";
    /// GET /internal/leases/verify. The three are the query fields as sent.
    pub fn verify_lease(ctx: &Ctx, lease: Option<&str>, holder: Option<&str>, finding: Option<&str>) -> Value = "verifyLease";
    /// GET /internal/ids/held.
    pub fn held_ids(ctx: &Ctx, holder: Option<&str>) -> Value = "heldIds";
}

/// Per-person runner job quota: the host default, raised (never lowered) by a throughput profile (ADR 0020).
fn job_quota(ctx: &Ctx, person: i64) -> Res<f64> {
    let base = ctx.config.job_quota_per_day as f64;
    let Some(p) = person_row(ctx, person)? else { return Ok(base) };
    let th = throughput(ctx, &p, false)?;
    Ok(if th.profile.is_some() { base.max(th.limits.get("job_quota_per_day").unwrap_or(0.0)) } else { base })
}

pub fn consume_quota(ctx: &Ctx, body: &Object, request_id: &str) -> Res<Value> {
    let (Some(job), Some(person)) = (body.get("job_id").and_then(Value::as_str).filter(|j| !j.is_empty()), body.get("person").and_then(Value::as_i64)) else {
        return invalid("job_id, person");
    };
    let job_type = body.get("job_type").and_then(Value::as_str).unwrap_or("harness-untrusted");
    ctx.db.tx(|| {
        let previous = ctx.db.get::<(i64, String)>("SELECT allowed, reason FROM quota_jobs WHERE job_id = ?", [job])?;
        let day = utc_day(ctx.now());
        let quota = job_quota(ctx, person)?;
        let used = || Ok::<f64, Error>(ctx.db.count("SELECT COUNT(*) AS n FROM quota_jobs WHERE person = ? AND day = ? AND allowed = 1", params![person, day])? as f64);
        if let Some((allowed, reason)) = previous {
            return Ok(json!({ "job_id": job, "allowed": allowed == 1, "reason": reason, "remaining": js::num((quota - used()?).max(0.0)), "replayed": true }));
        }
        let p = person_row(ctx, person)?;
        let approved = match (body.get("pr").and_then(Value::as_f64), body.get("head_sha").and_then(Value::as_str)) {
            (Some(pr), Some(sha)) => ctx.db.exists("SELECT 1 AS x FROM runner_approvals WHERE pr = ? AND head_sha = ?", params![pr, sha])?,
            _ => false,
        };
        let (allowed, reason) = if approved {
            (true, "maintainer-approved-sha")
        } else if p.as_ref().is_some_and(|p| p.suspended_reason.as_ref().is_some_and(|r| !r.is_empty())) {
            (false, "suspended")
        } else if p.is_none_or(|p| tier_rank(&p.tier) < 1) {
            (false, "below-entry-bar")
        } else if used()? >= quota {
            (false, "quota-exhausted")
        } else {
            (true, "ok")
        };
        ctx.db.run(
            "INSERT INTO quota_jobs (job_id, person, job_type, day, allowed, reason, at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            params![job, person, job_type, day, allowed, reason, ctx.now_iso()],
        )?;
        append_audit(ctx, AuditInput {
            at: ctx.now_iso(), actor: "internal:dispatcher".into(), op: "quota.consume", object: format!("job:{job}"),
            new_state: Some(if allowed { "allowed" } else { "denied" }.into()), reason: Some(reason.into()), request_id: request_id.into(),
            data: json!({ "person": person, "job_type": job_type }), ..Default::default()
        })?;
        Ok(json!({ "job_id": job, "allowed": allowed, "reason": reason, "remaining": js::num((quota - used()?).max(0.0)) }))
    })
}
