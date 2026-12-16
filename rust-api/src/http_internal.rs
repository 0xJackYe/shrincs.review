//! HMAC-signed calls of the gate and the orchestrator. Mirrors api/src/http-internal.ts. Part 8.
use crate::app::{Lane, Route, plain};

/// The per-address limit of `/internal` runs before the handler (app.rs). Signed GETs and involvement never consume a delivery.
pub const ROUTES: &[Route] = &[
    plain("POST", "/internal/events", Lane::Write, events),
    plain("POST", "/internal/quotas/consume", Lane::Write, consume),
    plain("GET", "/internal/leases/verify", Lane::Write, verify),
    plain("GET", "/internal/ids/held", Lane::Read, held_ids),
    plain("GET", "/internal/people", Lane::Write, people),
    plain("GET", "/internal/designations", Lane::Read, designations),
    plain("POST", "/internal/approvals/involvement", Lane::Write, involvement),
    plain("GET", "/internal/leases/reassignable", Lane::Write, reassignable),
    plain("POST", "/internal/orchestrator/credential", Lane::Write, credential),
];

crate::stubs! {
    handler events "handleEvent";
    handler consume "consumeQuota";
    handler verify "verifyLease";
    handler held_ids "heldIds";
    handler people "publicPerson (all)";
    handler designations "effectiveDesignations";
    handler involvement "approverInvolvement";
    handler reassignable "reassignableLeases";
    handler credential "orchestrator credential";
}
