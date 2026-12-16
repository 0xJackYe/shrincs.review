//! Maintainer commands. Mirrors api/src/http-admin-writes.ts. Part 8.
use crate::{app::{Lane, Route, mutation, plain}, mutation_boundary::Access::{Maintainer, Steward}};

/// Only reassignment permits a run credential in place of a fresh maintainer session. ADR 0030: the two control paths miss
/// routing altogether unless `admin_http_controls` is on (app.rs).
pub const ROUTES: &[Route] = &[
    mutation("POST", "/api/v1/admin/leases/:id/reassign", Steward, reassign),
    mutation("POST", "/api/v1/admin/leases/:id/revoke", Maintainer, revoke),
    mutation("POST", "/api/v1/admin/questions/review", Maintainer, review_questions),
    mutation("POST", "/api/v1/admin/prs/:pr/approve-runner", Maintainer, approve),
    mutation("POST", "/api/v1/admin/control", Maintainer, control),
    plain("GET", "/api/v1/admin/controls", Lane::Write, list),
];

crate::stubs! {
    command reassign "reassign";
    command revoke "revoke";
    command review_questions "reviewQuestions";
    command approve "approveRunner";
    command control "control";
    handler list "listControls";
}
