//! Direct calls of api/src/autoreview.ts.
use super::{Call, or_undefined};
use shrincs_api::autoreview;

pub const CALLS: &[Call] = &[
    ("autoreview.designationRow", |ctx, a| Ok(or_undefined(autoreview::designation_row(ctx, &a.get::<String>(0)?)?))),
    ("autoreview.allDesignations", |ctx, _| Ok(autoreview::all_designations(ctx)?.into())),
];
