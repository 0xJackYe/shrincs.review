//! Direct calls of the functions that were in bugreport.ts.
use super::Call;
use shrincs_api::bugreport;

pub const CALLS: &[Call] = &[
    ("bugreport.fileBug", |ctx, a| bugreport::file_bug(ctx, a.get(0)?, &a.get(1)?, &a.get::<String>(2)?)),
    ("bugreport.previewBug", |ctx, a| bugreport::preview_bug(ctx, &a.get(0)?)),
];
