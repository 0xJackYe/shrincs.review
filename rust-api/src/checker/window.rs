//! Policy of the active task window (ADR 0041). Mirrors checker/src/window.ts.
//! Not ported: `stratum_weights`, `pickPromotions` (part 5).
use super::policy::Policy;
use crate::js;

pub struct WindowPolicy {
    pub enabled: bool,
    /// Promotion fills the tasks on offer up to this number.
    pub size: i64,
    /// Promotion starts when fewer than this many windowed tasks are on offer.
    pub refill_below: i64,
    /// Task kinds the window applies to. Review kinds are never windowed, listed or not.
    pub kinds: Vec<String>,
    /// The window is checked at most this often (the sweep runs on every next-task call).
    pub check_interval_seconds: i64,
}

/// The window policy, with unusable values replaced by the defaults. `enabled` is true only when the policy says
/// `enabled: true` and at least one non-review kind is listed. `refill_below` is never above `size`.
pub fn window_policy(policy: &Policy) -> WindowPolicy {
    let key = |k| ["dispatch", "active_window", k];
    let at_least = |k, min: i64, fallback: i64| js::integer(policy.at(&key(k))).filter(|v| *v >= min).unwrap_or(fallback);
    let mut kinds = if policy.at(&key("kinds")).is_some_and(|v| v.is_array()) { policy.strings(&key("kinds")) } else { vec!["lead-research".to_owned()] };
    kinds.retain(|k| !policy.lists(&["leases", "review_kinds"], k));
    kinds.sort_by(|a, b| js::cmp(a, b));
    kinds.dedup();
    let size = at_least("size", 1, 500);
    WindowPolicy {
        enabled: policy.on(&key("enabled")) && !kinds.is_empty(), size, refill_below: size.min(at_least("refill_below", 0, size.min(300))), kinds,
        check_interval_seconds: at_least("check_interval_seconds", 0, 15),
    }
}

/// The area of a task: the first entry of its `targets`.
pub fn window_area(targets: &serde_json::Value) -> String {
    targets.get(0).and_then(|t| t.as_str()).unwrap_or("").to_owned()
}
