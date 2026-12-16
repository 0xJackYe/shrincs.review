//! Public catalog reads, including cacheable resource misses. Mirrors api/src/http-catalog.ts.
//! Ported so far: the protocol, the status and designations. The task routes belong to part 9.
use crate::{
    app::{Lane, Route, cached}, autoreview::{all_designations, claimed_severity_of, designation_row, public_designation}, context::Ctx, http_boundary::{Reply, TaskRequest},
    snapshot::{protocol_info, status_object}, util::{Error, Res},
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

crate::stubs! {
    handler tasks "readTaskCatalog";
    handler task "readTaskCatalog (one)";
    handler queue "readQueue";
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
