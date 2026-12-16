//! Direct calls of api/src/ops.ts.
use super::{Call, undefined};
use shrincs_api::ops;

pub const CALLS: &[Call] = &[
    ("ops.updateProfile", |ctx, a| ops::update_profile(ctx, a.get(0)?, &a.get(1)?, &a.get::<String>(2)?)),
    ("ops.me", |ctx, a| ops::me(ctx, a.get(0)?, &a.get::<Option<String>>(1)?.unwrap_or("system".into()))),
    ("ops.postLedger", |ctx, a| Ok(ops::post_ledger(ctx, &a.get(0)?, &a.get::<String>(1)?, &a.get::<String>(2)?, a.get(3)?)?.into())),
    ("ops.reverseLedger", |ctx, a| Ok(ops::reverse_ledger(ctx, a.get(0)?, &a.get::<String>(1)?, &a.get::<String>(2)?)?.into())),
    ("ops.myLedger", |ctx, a| ops::my_ledger(ctx, a.get(0)?)),
    ("ops.recordDelivery", |ctx, a| ops::record_delivery(ctx, &a.get::<String>(0)?).map(undefined)),
    ("ops.consumeQuota", |ctx, a| ops::consume_quota(ctx, &a.get(0)?, &a.get::<String>(1)?)),
];
