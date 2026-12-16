//! Direct calls of api/src/throughput.ts.
use super::{Call, undefined};
use serde_json::Value;
use shrincs_api::{people::PersonRow, throughput, util::Error};

pub const CALLS: &[Call] = &[
    ("throughput.preloadEarnedActivity", |ctx, _| throughput::preload_earned_activity(ctx).map(undefined)),
    // throughputOf(ctx, id, limitsKey, { suppressEarned?, person? }): Rust takes the whole person.
    ("throughput.throughputOf", |ctx, a| {
        let opts = a.at(2).cloned().unwrap_or_default();
        let mut p = match opts.get("person") {
            Some(p) => serde_json::from_value::<PersonRow>(p.clone()).map_err(|e| Error::Internal(e.to_string()))?,
            None => shrincs_api::people::person_row(ctx, a.get(0)?)?.unwrap_or_default(),
        };
        p.id = a.get(0)?;
        let key: String = a.get(1)?;
        Ok(throughput::throughput_of(ctx, &p, &key, opts.get("suppressEarned") == Some(&Value::Bool(true)))?.to_json())
    }),
];
