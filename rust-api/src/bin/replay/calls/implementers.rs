//! Direct calls of api/src/implementers.ts.
use super::Call;
use shrincs_api::implementers;

pub const CALLS: &[Call] = &[
    ("implementers.offerFor", |ctx, a| implementers::offer_for(ctx, a.get(0)?)),
    ("implementers.operatorAuditEntries", |ctx, _| Ok(implementers::operator_audit_entries(ctx)?.into())),
    ("implementers.reservations", |ctx, _| Ok(implementers::reservations(ctx)?.into())),
    ("implementers.pendingRoster", |ctx, _| Ok(implementers::pending_roster(ctx)?.into())),
];
