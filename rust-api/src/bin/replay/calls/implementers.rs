//! Direct calls of api/src/implementers.ts.
use super::Call;
use shrincs_api::implementers;

pub const CALLS: &[Call] = &[("implementers.offerFor", |ctx, a| implementers::offer_for(ctx, a.get(0)?))];
