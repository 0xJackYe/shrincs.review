//! Direct calls of api/src/ops.ts.
use super::{Call, undefined};
use serde_json::Value;
use shrincs_api::{checker::internal_hmac::RequestBinding, ops};

pub const CALLS: &[Call] = &[
    // verifyHmac(ctx, headers, body, { dedupe, req? })
    ("ops.verifyHmac", |ctx, a| {
        let option = |path: &str| a.at(2).and_then(|o| o.pointer(path));
        let text = |path: &str| option(path).and_then(Value::as_str);
        let req = text("/req/method").zip(text("/req/pathWithQuery")).map(|(method, path_with_query)| RequestBinding { method, path_with_query });
        Ok(ops::verify_hmac(ctx, &a.get(0)?, &a.get::<String>(1)?, option("/dedupe") == Some(&Value::Bool(true)), req)?.into())
    }),
    ("ops.updateProfile", |ctx, a| ops::update_profile(ctx, a.get(0)?, &a.get(1)?, &a.get::<String>(2)?)),
    ("ops.me", |ctx, a| ops::me(ctx, a.get(0)?, &a.get::<Option<String>>(1)?.unwrap_or("system".into()))),
    ("ops.postLedger", |ctx, a| Ok(ops::post_ledger(ctx, &a.get(0)?, &a.get::<String>(1)?, &a.get::<String>(2)?, a.get(3)?)?.into())),
    ("ops.reverseLedger", |ctx, a| Ok(ops::reverse_ledger(ctx, a.get(0)?, &a.get::<String>(1)?, &a.get::<String>(2)?)?.into())),
    ("ops.myLedger", |ctx, a| ops::my_ledger(ctx, a.get(0)?)),
    ("ops.recordDelivery", |ctx, a| ops::record_delivery(ctx, &a.get::<String>(0)?).map(undefined)),
    ("ops.consumeQuota", |ctx, a| ops::consume_quota(ctx, &a.get(0)?, &a.get::<String>(1)?)),
];
