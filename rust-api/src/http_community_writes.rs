//! Add-only contributions and profile replacement. Mirrors api/src/http-community-writes.ts.
use crate::{app::{Route, mutation}, auth::Auth, context::Ctx, http_boundary::TaskRequest, mutation_boundary::Access::Contributor, ops, util::{Object, Res}};
use serde_json::Value;

pub const ROUTES: &[Route] = &[
    mutation("PUT", "/api/v1/me/profile", Contributor, profile),
    mutation("POST", "/api/v1/me/implementer/accept", Contributor, accept),
    mutation("POST", "/api/v1/me/implementer/decline", Contributor, decline),
    mutation("POST", "/api/v1/implementer/context", Contributor, context),
    mutation("POST", "/api/v1/implementer/addressed", Contributor, addressed),
    mutation("POST", "/api/v1/implementer/second-look", Contributor, second_look),
    mutation("POST", "/api/v1/implementer/focus", Contributor, focus),
    mutation("POST", "/api/v1/implementer/answers", Contributor, answer),
    mutation("POST", "/api/v1/reviews/:id/confirm-human", Contributor, confirm_human),
    mutation("POST", "/api/v1/questions", Contributor, ask),
    mutation("POST", "/api/v1/questions/:n/accept-answer", Contributor, accept_answer),
    mutation("POST", "/api/v1/reports/prior-work", Contributor, prior_work),
    mutation("POST", "/api/v1/reports/bug", Contributor, bug),
    mutation("POST", "/api/v1/reports/content-concern", Contributor, concern),
];

fn profile(ctx: &Ctx, a: &Auth, body: &Object, c: &TaskRequest) -> Res<Value> {
    ops::update_profile(ctx, a.person, body, &c.request_id)
}

crate::stubs! {
    command accept "respond (accept)";
    command decline "respond (decline)";
    command context "addContext";
    command addressed "addAddressed";
    command second_look "requestSecondLook";
    command focus "proposeFocus";
    command answer "addAnswer";
    command confirm_human "confirmHuman";
    command ask "askQuestion";
    command accept_answer "acceptAnswer";
    command prior_work "report (prior-work)";
    command bug "configuredFileBugEffect";
    command concern "report (content-concern)";
}
