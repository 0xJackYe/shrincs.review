//! Public community reads (ADRs 0016, 0025, 0039). Mirrors api/src/http-community.ts. An unknown subject still
//! has an empty public view. The question queue and the watch feed are in api/src/app.ts.
use crate::{
    app::{Lane, Route, cached, plain, public_read}, context::Ctx, http_boundary::{Reply, TaskRequest},
    implementers::{EntryFilter, all_entries, context_index as context_ids, parse_scope, read_index, snapshot_section, subject_view, watch_items, watch_rss},
    questions::{how_to_ask, question_views, queue_view}, snapshot::follow_up_items, util::{Object, Res},
};
use serde_json::{Value, json};

pub const ROUTES: &[Route] = &[
    cached("/api/v1/follow-ups", Lane::Read, follow_ups),
    cached("/api/v1/implementer", Lane::Read, implementer),
    cached("/api/v1/implementer/subjects/:id", Lane::Read, subject),
    cached("/api/v1/questions", Lane::Read, questions),
    cached("/api/v1/implementer/focus", Lane::Read, focus),
    cached("/api/v1/implementer/context-index", Lane::Read, context_index),
    cached("/api/v1/questions/queue", Lane::Read, question_queue),
    // Calls `app::public_read` itself.
    plain("GET", "/api/v1/implementer/watch", Lane::Read, watch),
];

/// `{ generated_at, ...body }`
fn generated(ctx: &Ctx, body: Value) -> Object {
    let mut out = Object::new();
    out.insert("generated_at".into(), ctx.now_iso().into());
    if let Value::Object(body) = body {
        out.extend(body);
    }
    out
}

fn follow_ups(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    let follow_ups = follow_up_items(ctx, None);
    let proposals = all_entries(ctx, EntryFilter::Kind("focus"))?.into_iter().map(|e| {
        let task = e.round_task.clone();
        let mut out = json!(e);
        out["state"] = if task.as_ref().is_some_and(|t| !t.is_empty()) { "open" } else { "proposed" }.into();
        out["task"] = json!(task);
        out["priority"] = true.into();
        out
    }).collect::<Vec<_>>();
    Ok(Reply::json(200, &generated(ctx, json!({ "follow_ups": follow_ups, "priority_proposals": proposals })).into()))
}
fn implementer(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    let mut out = generated(ctx, snapshot_section(ctx)?);
    out.insert("reads".into(), read_index());
    Ok(Reply::json(200, &out.into()))
}
fn subject(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &subject_view(ctx, c.param("id"), None)?))
}
fn questions(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &generated(ctx, json!({ "questions": question_views(ctx, None)?, "ask": how_to_ask(ctx)? })).into()))
}
fn focus(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &json!({ "proposals": all_entries(ctx, EntryFilter::Kind("focus"))? })))
}
fn context_index(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &generated(ctx, json!({ "context": context_ids(ctx)? })).into()))
}
fn question_queue(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &generated(ctx, queue_view(ctx, None)?).into()))
}

fn watch(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    public_read(ctx, c)?;
    let scope = parse_scope(c.query("scope"))?;
    let items = watch_items(ctx, &scope)?;
    let reply = if c.query("format") == Some("rss") {
        Reply::new(200, "application/rss+xml; charset=utf-8", watch_rss(&ctx.config.site_origin, &scope, &items))
    } else {
        Reply::json_reply(&generated(ctx, json!({ "scope": scope, "items": items })).into())
    };
    Ok(reply.header("cache-control", "public, max-age=60"))
}
