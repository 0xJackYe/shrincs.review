//! Direct calls of the functions that were in mirror-feedback.ts.
use super::{Call, map};
use serde_json::json;
use shrincs_api::{mirror_feedback as m, util::Object};

pub const CALLS: &[Call] = &[
    ("mirror-feedback.recordMirrorPublished", |ctx, a| m::record_mirror_published(ctx, &a.get::<Object>(0)?, &a.get::<String>(1)?)),
    ("mirror-feedback.recordMirrorFeedback", |ctx, a| m::record_mirror_feedback(ctx, &a.get::<Object>(0)?, &a.get::<String>(1)?)),
    ("mirror-feedback.resolveMirrorActorTier", |ctx, a| {
        Ok(m::resolve_mirror_actor_tier(ctx, &a.get::<String>(0)?, a.get(1)?, &a.get::<String>(2)?, a.get::<Option<String>>(3)?.as_deref())?.into())
    }),
    ("mirror-feedback.mirrorViewForFinding", |ctx, a| {
        let v = m::mirror_view_for_finding(ctx, &a.get::<String>(0)?, a.get::<Option<String>>(1)?.as_deref())?;
        Ok(json!({ "publications": v.publications, "classification": v.classification, "feedback": v.feedback }))
    }),
    ("mirror-feedback.mirrorSnapshotData", |ctx, _| m::mirror_snapshot_data(ctx)),
    ("mirror-feedback.mirrorLearningIndex", |ctx, _| {
        let x = m::mirror_learning_index(ctx)?;
        Ok(json!({ "byFinding": map(x.by_finding), "utilityByPinKey": map(x.utility_by_pin_key) }))
    }),
];
