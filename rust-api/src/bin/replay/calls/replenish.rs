//! Direct calls of api/src/replenish.ts.
use super::Call;
use serde_json::json;
use shrincs_api::replenish;

pub const CALLS: &[Call] = &[
    ("replenish.sourcingProgress", |ctx, a| Ok(json!(replenish::sourcing_progress(ctx, &a.get::<String>(0)?)?))),
    ("replenish.sourcingRefusal", |ctx, a| Ok(json!(replenish::sourcing_refusal(ctx, a.get(0)?, &a.get(1)?)?))),
];
