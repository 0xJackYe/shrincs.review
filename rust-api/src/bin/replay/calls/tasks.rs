//! Direct calls of api/src/tasks.ts.
use super::{Call, map, or_undefined, set};
use serde_json::{Value, json};
use shrincs_api::{tasks::{self, SlotCounts, TaskRow}, util::Object};

fn counts(c: SlotCounts) -> Value {
    json!({ "active": c.active, "fulfilled": c.fulfilled })
}

pub const CALLS: &[Call] = &[
    ("tasks.taskRow", |ctx, a| Ok(or_undefined(tasks::task_row(ctx, &a.get::<String>(0)?)?))),
    ("tasks.slotCounts", |ctx, a| Ok(counts(tasks::slot_counts(ctx, &a.get::<String>(0)?)?))),
    ("tasks.allSlotCounts", |ctx, _| Ok(map(tasks::all_slot_counts(ctx)?.into_iter().map(|(t, c)| (t, counts(c)))))),
    ("tasks.mergedSlots", |ctx, a| Ok(tasks::merged_slots(ctx, &a.get::<String>(0)?)?.into())),
    ("tasks.liveState", |ctx, a| {
        let (t, given) = (a.get::<TaskRow>(0)?, a.get::<Option<Object>>(1)?);
        let n = |k: &str| given.as_ref().and_then(|g| g.get(k)).and_then(Value::as_i64);
        let counts = given.as_ref().map(|_| SlotCounts { active: n("active").unwrap_or(0), fulfilled: n("fulfilled").unwrap_or(0) });
        Ok(tasks::live_state(ctx, &t.id, &t.base_state, t.slots, counts, n("merged"))?.into())
    }),
    ("tasks.singleAnswerKinds", |ctx, _| Ok(json!(tasks::single_answer_kinds(ctx)))),
    ("tasks.answerOf", |ctx, a| {
        let t: TaskRow = a.get(0)?;
        Ok(json!(tasks::answer_of(ctx, &t.id, &t.kind)?.map(|r| json!({ "records": r.records, "leases": r.leases, "merged_at": r.merged_at }))))
    }),
    ("tasks.hasPendingAnswer", |ctx, a| {
        let t: TaskRow = a.get(0)?;
        Ok(tasks::has_pending_answer(ctx, &t.id, &t.kind)?.into())
    }),
    ("tasks.answeredOrPendingTaskIds", |ctx, _| {
        let s = tasks::answered_or_pending_task_ids(ctx)?;
        Ok(json!({ "answered": set(s.answered), "pending": set(s.pending) }))
    }),
    ("tasks.withheldSets", |ctx, _| {
        let s = tasks::withheld_sets(ctx, tasks::answered_or_pending_task_ids(ctx)?)?;
        Ok(json!({ "answered": set(s.answered), "inReview": set(s.in_review), "held": set(s.held), "reserved": set(s.reserved) }))
    }),
    // The test may give only `id` and `kind`; TypeScript then reads the row itself.
    ("tasks.withheld", |ctx, a| {
        let mut t: TaskRow = a.get(0)?;
        if a.at(0).is_some_and(|v| v.get("synthetic").is_none()) && let Some(row) = tasks::task_row(ctx, &t.id)? {
            t = TaskRow { kind: t.kind, ..row };
        }
        let exclude = a.at(1).and_then(|o| o.get("excludeReservationHolder")).and_then(Value::as_i64);
        Ok(json!(tasks::withheld(ctx, &t, exclude)?.map(|w| w.text())))
    }),
];
