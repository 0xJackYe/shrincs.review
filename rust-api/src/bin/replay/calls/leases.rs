//! Direct calls of api/src/leases.ts.
use super::Call;
use serde_json::{Value, json};
use shrincs_api::{js, leases, tasks::{self, TaskRow}};

pub const CALLS: &[Call] = &[
    ("leases.leasePublic", |ctx, a| Ok(leases::lease_public(ctx, &a.get(0)?, a.get::<Option<String>>(1)?.as_deref())?.into())),
    ("leases.hasActiveLeaseRoom", |ctx, a| Ok(leases::has_active_lease_room(ctx, a.get(0)?)?.into())),
    ("leases.attention", |ctx, a| {
        let advisory = a.at(1).and_then(|o| o.get("advisory")) != Some(&Value::Bool(false));
        leases::attention(ctx, a.get(0)?, advisory)
    }),
    ("leases.otherAnswerWarning", |ctx, a| Ok(json!(leases::other_answer_warning(ctx, &a.get(0)?, &a.get(1)?)?.map(|w| w.to_json())))),
    ("leases.isDirected", |ctx, a| {
        let t: TaskRow = a.get(0)?;
        Ok(leases::is_directed(ctx, Some(t.id.as_str()).filter(|i| !i.is_empty()), &t.kind, t.priority)?.into())
    }),
    ("leases.reviewDebt", |ctx, a| Ok(js::num(leases::review_debt(ctx, &a.get(0)?)?))),
    // eligibleFor(ctx, p, t, cap, { probation, conflicted, preload? })
    ("leases.eligibleFor", |ctx, a| {
        let (p, t): (shrincs_api::people::PersonRow, TaskRow) = (a.get(0)?, a.get(1)?);
        let on = |k: &str| a.at(3).and_then(|o| o.get(k)) == Some(&Value::Bool(true));
        let why = leases::ineligible(ctx, &p, &t, &a.get(2)?, on("probation"), on("conflicted"), &leases::preload_eligibility(ctx, p.id)?)?;
        Ok(why.map_or_else(|| json!({ "ok": true }), |reason| json!({ "ok": false, "reason": reason })))
    }),
    ("leases.peekFirstTask", |ctx, a| Ok(json!(leases::peek_first_task(ctx, &a.get(0)?)?.map(|t| {
        json!({ "id": t.id, "kind": t.kind, "title": tasks::task_display_title(&t), "synthetic": t.synthetic == 1 })
    })))),
];
