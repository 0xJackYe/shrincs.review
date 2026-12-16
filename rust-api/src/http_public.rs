//! Routes that api/src/app.ts defines itself: live status, task map and search, the watch feed, MCP, the intake page,
//! the snapshot, the question queue and guardrails. Parts 6, 7, 9 and 10.
use crate::app::{Lane, Route, cached, plain};

/// Only the first three are behind the 15 s cache. The others call `app::public_read` themselves.
pub const ROUTES: &[Route] = &[
    cached("/api/v1/questions/queue", Lane::Read, question_queue),
    cached("/api/v1/guardrails", Lane::Read, guardrails),
    cached("/api/v1/snapshot", Lane::Write, snapshot),
    plain("GET", "/api/v1/status/live", Lane::Read, live_status),
    plain("GET", "/api/v1/tasks/map", Lane::Write, tasks_map),
    plain("GET", "/api/v1/tasks/search", Lane::Write, tasks_search),
    plain("GET", "/api/v1/tasks/:id/claimability", Lane::Write, claimability),
    plain("GET", "/api/v1/implementer/watch", Lane::Read, watch),
    plain("POST", "/api/v1/mcp", Lane::Write, mcp),
    plain("GET", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("DELETE", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("PUT", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("PATCH", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("GET", "/findings/:id", Lane::Read, intake),
    plain("GET", "/findings/:id/", Lane::Read, intake),
    plain("GET", "/findings/:id/index.html", Lane::Read, intake),
];

crate::stubs! {
    handler question_queue "queueView";
    handler guardrails "guardrailStats";
    handler snapshot "readSnapshot";
    handler live_status "liveStatusBytes";
    handler tasks_map "buildOpenTasksMap";
    handler tasks_search "searchOpenTasks";
    handler claimability "checkTaskClaimability";
    handler watch "watchItems";
    handler mcp "handleMcpEffect";
    handler mcp_method_error "mcpMethodError";
    handler intake "renderIntake";
}
