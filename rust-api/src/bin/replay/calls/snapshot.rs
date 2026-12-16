//! Direct calls of api/src/snapshot.ts.
use super::Call;
use serde_json::json;
use shrincs_api::{ops, snapshot};

pub const CALLS: &[Call] = &[
    ("snapshot.protocolInfo", |ctx, a| Ok(json!(snapshot::protocol_info(ctx, &a.get::<String>(0)?)?))),
    ("snapshot.lastSignedProtocolVersion", |ctx, _| Ok(json!(snapshot::last_signed_protocol_version(ctx)?))),
    ("snapshot.ledgerEntries", |ctx, _| Ok(ops::ledger_entries(ctx)?.into())),
    ("snapshot.statusObject", |ctx, _| snapshot::status_object(ctx)),
    ("snapshot.followUpItems", |ctx, a| Ok(snapshot::follow_up_items(ctx, a.get::<Option<String>>(0)?.as_deref()).into())),
];
