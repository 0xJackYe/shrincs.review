//! Who is in force on a date. Mirrors the lookups of checker/src/governance.ts.
//! Not ported: `validateGovernance` and the bug-credit rules (part 3).
use super::model::{GovernanceRoster, Implementer, TierException};
use crate::js::{Ms, utc_day};

/// The exception in force for `id` on `now` (granted_at <= today < expires, UTC dates), if any.
pub fn active_exception(g: &GovernanceRoster, id: i64, now: Ms) -> Option<&TierException> {
    let today = utc_day(now);
    g.exceptions.iter().find(|e| e.id == id && e.granted_at <= today && today < e.expires)
}

/// Roster entries in force on `now` (granted_at <= today < expires, UTC dates).
pub fn active_implementers(g: &GovernanceRoster, now: Ms) -> impl Iterator<Item = &Implementer> {
    let today = utc_day(now);
    g.implementers.iter().filter(move |e| e.granted_at <= today && today < e.expires)
}
