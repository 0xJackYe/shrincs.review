//! Policy of the question pool (ADR 0040). Mirrors checker/src/replenish.ts.
//! Ported so far: the two caps per person. The rest belongs to part 5.
use super::policy::Policy;

pub struct ReplenishPolicy {
    pub per_person_concurrent: f64,
    pub per_person_tasks_per_day: f64,
}

pub fn replenish_policy(policy: &Policy) -> ReplenishPolicy {
    let n = |k: &str, d: f64| policy.num(&["dispatch", "replenish", k]).unwrap_or(d);
    ReplenishPolicy { per_person_concurrent: n("per_person_concurrent", 1.0), per_person_tasks_per_day: n("per_person_tasks_per_day", 5.0) }
}
