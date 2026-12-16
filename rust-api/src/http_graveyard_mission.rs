//! The graveyard mission and misalignment feeds. Mirrors api/src/http-graveyard-mission.ts. Part 7.
use crate::{app::{Lane, Route, cached, mutation, plain}, mutation_boundary::Access::Contributor};

/// The mission routes have their own idempotency (`schnitzelWrite`), so they are not `mutation`s. The two public reads answer
/// with `Reply::json_reply`: the cache never stores them.
pub const ROUTES: &[Route] = &[
    cached("/api/v1/misalignments", Lane::Read, misalignments),
    cached("/api/v1/misalignments/:id", Lane::Read, misalignment),
    plain("GET", "/api/v1/missions/graveyard/status", Lane::Write, status),
    plain("GET", "/api/v1/missions/graveyard/leases", Lane::Write, leases),
    plain("POST", "/api/v1/missions/graveyard/claim", Lane::Write, claim),
    plain("POST", "/api/v1/missions/graveyard/heartbeat", Lane::Write, heartbeat),
    plain("POST", "/api/v1/missions/graveyard/release", Lane::Write, release),
    plain("POST", "/api/v1/missions/graveyard/verdicts", Lane::Write, verdicts),
    mutation("POST", "/api/v1/misalignments/:id/verify", Contributor, verify),
];

crate::stubs! {
    handler misalignments "listMisalignmentsPublic";
    handler misalignment "misalignmentDetailPublic";
    handler status "graveyardMissionStatus";
    handler leases "listMissionLeases";
    handler claim "claimMissionBatch";
    handler heartbeat "heartbeatMissionBatch";
    handler release "releaseMissionBatch";
    handler verdicts "submitMissionVerdicts";
    command verify "verifyMisalignment";
}
