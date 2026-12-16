//! The graveyard cross-check mission and misalignment checks. Mirrors api/src/graveyard-mission.ts.
//! Ported so far: how a misalignment task is recognised. The rest belongs to part 7.
use crate::tasks::TaskRow;

pub const MISALIGNMENT_SUFFIX: &str = "#misalignment";

pub fn is_misalignment_task(t: &TaskRow) -> bool {
    t.synthetic == 1 && t.subject.as_ref().is_some_and(|s| s.ends_with(MISALIGNMENT_SUFFIX))
}
