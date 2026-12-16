//! The task map, task search and guardrails. These routes are in api/src/app.ts. Part 6.
use crate::app::{Lane, Route, cached, plain};

/// The three task routes call `app::public_read` and `app::optional_person` themselves.
pub const ROUTES: &[Route] = &[
    cached("/api/v1/guardrails", Lane::Read, guardrails),
    plain("GET", "/api/v1/tasks/map", Lane::Write, tasks_map),
    plain("GET", "/api/v1/tasks/search", Lane::Write, tasks_search),
    plain("GET", "/api/v1/tasks/:id/claimability", Lane::Write, claimability),
];

crate::stubs! {
    handler guardrails "guardrailStats";
    handler tasks_map "buildOpenTasksMap";
    handler tasks_search "searchOpenTasks";
    handler claimability "checkTaskClaimability";
}
