//! Public catalog reads, including cacheable resource misses. Mirrors api/src/http-catalog.ts.
use crate::{
    app::{Lane, Route, cached}, autoreview::{all_designations, claimed_severity_of, designation_row, public_designation}, context::Ctx, http_boundary::{Reply, TaskRequest},
    internal::queue_snapshot, snapshot::{protocol_info, status_object}, task_catalog::{all_tasks_public, one_task_public}, util::{Error, Res},
};
use serde_json::{Value, json};

pub const ROUTES: &[Route] = &[
    cached("/api/v1/tasks", Lane::Read, tasks),
    cached("/api/v1/tasks/:id", Lane::Read, task),
    cached("/api/v1/queue", Lane::Read, queue),
    cached("/api/v1/protocol/:version", Lane::Read, protocol),
    cached("/api/v1/status", Lane::Read, status),
    cached("/api/v1/designations", Lane::Read, designations),
    cached("/api/v1/designations/:id", Lane::Read, designation),
];

/// The cache key and the filters both take the first occurrence of a parameter, including an empty value.
fn tasks(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    let given = |k| c.query(k).filter(|v| !v.is_empty());
    let (kind, state) = (given("kind"), given("state"));
    let claimable = matches!(c.query("claimable"), Some("true" | "1"));
    let review_kinds = if claimable { ctx.policy.strings(&["leases", "review_kinds"]) } else { vec![] };
    let mut tasks = all_tasks_public(ctx, true)?;
    if kind.is_some() || state.is_some() || claimable {
        tasks.retain(|t| {
            let is = |k: &str, want: &str| t[k].as_str() == Some(want);
            kind.is_none_or(|k| is("kind", k)) && state.is_none_or(|s| is("state", s))
                && (!claimable || (is("state", "open") && !t.contains_key("withheld") && !review_kinds.iter().any(|k| is("kind", k))))
        });
    }
    Ok(Reply::json(200, &json!({ "generated_at": ctx.now_iso(), "tasks": tasks })))
}

fn task(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    Ok(one_task_public(ctx, c.param("id"))?.map_or_else(|| missing("task"), |t| Reply::json(200, &t.into())))
}

fn queue(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &queue_snapshot(ctx)?))
}

/// A miss is an answer of the route, so the 15 s cache keeps it; an `ApiError` would not be kept.
fn missing(what: &str) -> Reply {
    Reply::json(404, &json!({ "error": "invalid-input", "reason": format!("not-found: {what}") }))
}

fn protocol(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    Ok(protocol_info(ctx, c.param("version"))?.map_or_else(|| missing("protocol version"), |p| Reply::json(200, &json!(p))))
}

fn status(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    let status = status_object(ctx)?;
    // A malformed rates version invalidates the contract; policy extensions remain public.
    if !status.pointer("/limits/rates/version").is_some_and(Value::is_string) {
        return Err(Error::Internal("status: limits.rates.version is not a string".into()));
    }
    Ok(Reply::json(200, &status))
}

fn designations(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &json!({ "designations": all_designations(ctx)? })))
}

fn designation(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    let id = c.param("id");
    let Some(row) = designation_row(ctx, id)? else { return Ok(missing("designation")) };
    Ok(Reply::json(200, &public_designation(&row, claimed_severity_of(ctx.repo.as_deref(), id).as_deref())?))
}
