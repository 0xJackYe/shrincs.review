//! Public community reads (ADRs 0016, 0025, 0039). Mirrors api/src/http-community.ts. Part 7.
//! The question queue and the watch feed are in api/src/app.ts.
use crate::app::{Lane, Route, cached, plain};

pub const ROUTES: &[Route] = &[
    cached("/api/v1/follow-ups", Lane::Read, follow_ups),
    cached("/api/v1/implementer", Lane::Read, implementer),
    cached("/api/v1/implementer/subjects/:id", Lane::Read, subject),
    cached("/api/v1/questions", Lane::Read, questions),
    cached("/api/v1/implementer/focus", Lane::Read, focus),
    cached("/api/v1/implementer/context-index", Lane::Read, context_index),
    cached("/api/v1/questions/queue", Lane::Read, question_queue),
    // Calls `app::public_read` itself.
    plain("GET", "/api/v1/implementer/watch", Lane::Read, watch),
];

crate::stubs! {
    handler follow_ups "followUpItems";
    handler implementer "snapshotSection";
    handler subject "subjectView";
    handler questions "questionViews";
    handler focus "allEntries (focus)";
    handler context_index "contextIndex";
    handler question_queue "queueView";
    handler watch "watchItems";
}
