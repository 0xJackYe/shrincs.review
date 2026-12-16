//! Reads that api/src/app.ts defines itself: live status, the snapshot and the intake page. Part 9.
//! Its other routes are in http_issue_map.rs (part 6), http_community.rs (part 7) and http_mcp.rs (part 10).
use crate::app::{Lane, Route, cached, plain};

/// Only the snapshot is behind the 15 s cache. The others call `app::public_read` themselves.
pub const ROUTES: &[Route] = &[
    cached("/api/v1/snapshot", Lane::Write, snapshot),
    plain("GET", "/api/v1/status/live", Lane::Read, live_status),
    plain("GET", "/findings/:id", Lane::Read, intake),
    plain("GET", "/findings/:id/", Lane::Read, intake),
    plain("GET", "/findings/:id/index.html", Lane::Read, intake),
];

crate::stubs! {
    handler snapshot "readSnapshot";
    handler live_status "liveStatusBytes";
    handler intake "renderIntake";
}
