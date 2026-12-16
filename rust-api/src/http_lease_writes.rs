//! Lease commands. Mirrors api/src/http-lease-writes.ts. Part 6.
use crate::{app::{Route, mutation}, mutation_boundary::Access::Contributor};

pub const ROUTES: &[Route] = &[
    mutation("POST", "/api/v1/leases/next", Contributor, next),
    mutation("POST", "/api/v1/leases/claim", Contributor, claim),
    mutation("POST", "/api/v1/leases/reserve", Contributor, reserve_task),
    mutation("POST", "/api/v1/leases/confirm", Contributor, confirm_reservation),
    mutation("POST", "/api/v1/leases/reservations/:id/cancel", Contributor, cancel_reservation),
    mutation("POST", "/api/v1/leases/:id/heartbeat", Contributor, heartbeat),
    mutation("POST", "/api/v1/leases/:id/extend", Contributor, extend),
    mutation("POST", "/api/v1/leases/:id/notes", Contributor, notes),
    mutation("POST", "/api/v1/leases/:id/release", Contributor, release),
    mutation("POST", "/api/v1/leases/:id/sourcing-done", Contributor, sourcing_done),
    mutation("POST", "/api/v1/leases/:id/submissions", Contributor, submit),
    mutation("POST", "/api/v1/ids/reserve", Contributor, reserve),
];

crate::stubs! {
    command next "nextTask";
    command claim "claimTask";
    command reserve_task "reserveTask";
    command confirm_reservation "confirmReservation";
    command cancel_reservation "cancelReservation";
    command heartbeat "heartbeat";
    command extend "extend";
    command notes "postNote";
    command release "release";
    command sourcing_done "sourcingDone";
    command submit "linkSubmission";
    command reserve "reserveIds";
}
