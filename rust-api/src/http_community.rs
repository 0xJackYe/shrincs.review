//! Public community reads (ADRs 0016, 0025, 0039). Mirrors api/src/http-community.ts. Parts 7 and 9.
use crate::app::{Lane, Route, cached};

pub const ROUTES: &[Route] = &[
    cached("/api/v1/follow-ups", Lane::Read, follow_ups),
    cached("/api/v1/implementer", Lane::Read, implementer),
    cached("/api/v1/implementer/subjects/:id", Lane::Read, subject),
    cached("/api/v1/questions", Lane::Read, questions),
    cached("/api/v1/implementer/focus", Lane::Read, focus),
    cached("/api/v1/implementer/context-index", Lane::Read, context_index),
];

crate::stubs! {
    handler follow_ups "followUpItems";
    handler implementer "snapshotSection";
    handler subject "subjectView";
    handler questions "questionViews";
    handler focus "allEntries (focus)";
    handler context_index "contextIndex";
}
