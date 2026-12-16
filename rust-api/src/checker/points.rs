//! Points (01 §9.1–9.3, REQ-901–909, policy/points.yaml): outcomes in, ledger entry drafts out. Mirrors checker/src/points.ts.
//! All amounts are integer centipoints. The API assigns seq/time and appends; nothing is edited (REQ-903).
//! Ported so far: rounding, splitting and reconciling. What each outcome pays belongs to part 4.
use super::{derive::{DeriveContext, FindingOutcome}, locus::LocusIndex, model::{FindingBundle, RepoContent}};
use crate::{js, util::Res};
use indexmap::IndexMap;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{cell::RefCell, collections::{HashMap, HashSet}, rc::Rc};

/// policy/points.yaml as it is: `policy.at(&["points"])`. A caller passes the block and not the policy, as in TypeScript.
pub type PointsPolicy = Value;

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct LedgerDraft {
    pub person: i64,
    #[serde(serialize_with = "js::serialize_num")]
    pub centipoints: f64,
    pub event: String,
    pub subject: String,
    pub policy_version: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub note: Option<String>,
}

type Ask<A, T> = Option<Rc<dyn Fn(A) -> Res<T>>>;

/// Facts from the ledger history the rule needs (REQ-909, §9.2 duplicates and daily caps). None: as if there were none.
/// Override one with `PointsHistory { duplicates_30d: Some(..), ..history.clone() }`.
#[derive(Clone, Default)]
pub struct PointsHistory {
    /// Paid reviews by `reviewer` on `author`'s submissions in the last 30 days, before this computation.
    pub pair_paid: Ask<(i64, i64), f64>,
    /// Maintainer-recorded identity link or one-way review exclusion (REQ-593) between two people.
    pub linked: Ask<(i64, i64), bool>,
    /// Prior non-corroborating duplicates by this person in the last 30 days.
    pub duplicates_30d: Ask<i64, f64>,
    /// Graph points already posted to this person on this UTC day.
    #[allow(clippy::type_complexity)]
    pub graph_points_today: Option<Rc<dyn Fn(i64, &str) -> Res<f64>>>,
    /// Answer points already posted to this person on this UTC day.
    #[allow(clippy::type_complexity)]
    pub answer_points_today: Option<Rc<dyn Fn(i64, &str) -> Res<f64>>>,
}

/// Counters that one settlement shares between finding reviews and object reviews. Pass the same one to both functions.
#[derive(Default)]
pub struct PaidSoFar {
    /// `paidInCall`: payouts by (reviewer, author).
    pub in_call: RefCell<HashMap<(i64, i64), f64>>,
    /// `paidTimestamps`: sliding 30-day payout times by (reviewer, author) (`points-10`).
    pub timestamps: RefCell<HashMap<(i64, i64), Vec<f64>>>,
}

/// `opts` of `pointsForOutcomes`. `paid`, `locusIndex` and `repo` are fields or are derived from them.
#[derive(Clone, Copy)]
pub struct OutcomePointsOptions<'a> {
    pub dctx: &'a DeriveContext,
    pub history: &'a PointsHistory,
    pub repo: Option<&'a RepoContent>,
    /// Built from `repo` when None.
    pub locus_index: Option<&'a LocusIndex>,
    pub paid: &'a PaidSoFar,
}

pub struct ObjectPointsFacts<'a> {
    /// Centipoints fixed at lease time (REQ-904) for the lease that reserved this deliverable's ID. None = none locked.
    #[allow(clippy::type_complexity)]
    pub points_locked: Option<&'a dyn Fn(&str) -> Res<Option<f64>>>,
    /// Pre-derived finding outcomes so settlement does not re-derive findings for breadth milestones.
    pub finding_outcomes: Option<&'a [FindingOutcome]>,
    /// Ledger and link history for pair-cap and linked-account checks on object reviews (`points-9`).
    pub history: &'a PointsHistory,
    pub paid: &'a PaidSoFar,
    /// Accepted REQ-908 `PRF-*` proof IDs settled in the ledger (issue #29120).
    pub accepted_proof_subjects: Option<&'a HashSet<String>>,
}

crate::signatures! {
    /// Drafts for every decided finding, in order of `created` (§9.2).
    pub fn points_for_outcomes(bundles: &[FindingBundle], outcomes: &[FindingOutcome], pp: &PointsPolicy, opts: OutcomePointsOptions) -> Vec<LedgerDraft> = "pointsForOutcomes";
    /// Drafts for accepted graph nodes, deliverables, matched object reviews and bug credits.
    pub fn object_points(repo: &RepoContent, dctx: &DeriveContext, pp: &PointsPolicy, facts: ObjectPointsFacts) -> Vec<LedgerDraft> = "objectPoints";
}

/// Round half to even (banker's rounding) to an integer.
pub fn round_half_even(x: f64) -> f64 {
    let f = x.floor();
    if ((x - f) - 0.5).abs() < 1e-9 {
        return if f % 2.0 == 0.0 { f } else { f + 1.0 };
    }
    js::round(x)
}

/// Split an integer total by weights. Each share is rounded half-even; any residue from rounding is then
/// assigned ±1 centipoint at a time by largest remainder (ties: earlier index), so the parts always sum
/// exactly to the total (REQ-906: a split never raises the total). ADR-1004.
pub fn split_half_even(total: f64, weights: &[f64]) -> Vec<f64> {
    let sum: f64 = weights.iter().sum();
    if sum <= 0.0 {
        return vec![0.0; weights.len()];
    }
    let raw: Vec<f64> = weights.iter().map(|w| total * w / sum).collect();
    let mut parts: Vec<f64> = raw.iter().map(|r| round_half_even(*r)).collect();
    let mut diff = total - parts.iter().sum::<f64>();
    let rem = |i: usize| raw[i] - raw[i].floor();
    let mut order: Vec<usize> = (0..raw.len()).collect();
    order.sort_by(|a, b| if diff > 0.0 { rem(*b).total_cmp(&rem(*a)) } else { rem(*a).total_cmp(&rem(*b)) }.then(a.cmp(b)));
    for i in order.iter().chain(&order) {
        if diff == 0.0 {
            break;
        }
        let step = if diff > 0.0 { 1.0 } else { -1.0 };
        parts[*i] += step;
        diff -= step;
    }
    parts
}

/// Events `object_points` owns. Settlement reconciles the posted ledger against it for exactly these events, so a
/// hand-posted entry under one of them is treated like any other posted entry of that event.
pub const OBJECT_POINT_EVENTS: [&str; 15] = [
    "graph-accepted", "null-result-accepted", "failed-refutation-accepted", "proof-accepted", "vectors-accepted", "adapter-accepted", "explainer-approved",
    "web-digest-accepted", "web-topic-accepted", "object-review-matched", "object-review-mismatched", "object-rejected",
    "bug-report-accepted", "security-report-accepted", "breadth-bonus",
];

pub const REVERSAL_EVENT: &str = "reversal";
/// A take-back whose outcome still stands and only its amount changed; never counts against a person.
pub const RECONCILE_ADJUST_EVENT: &str = "reconcile-adjust";
const REVERSAL_OF: &str = "reversal-of:";

pub fn is_reversal_event(event: &str) -> bool {
    event == REVERSAL_EVENT || event == RECONCILE_ADJUST_EVENT
}

/// Bring a posted ledger in line with a recomputed one without editing history (REQ-312, REQ-903, REQ-5104):
/// for each (person, event, subject) whose posted sum differs, append a take-back of the posted sum and,
/// when the new amount is non-zero, a fresh entry. The take-back is a `reversal` when the outcome no longer stands,
/// and a `reconcile-adjust` when only the amount changed.
///
/// `stands`: whether the outcome behind an entry still stands, whatever amount the rules now pay for it (for example a
/// node still accepted but paid 0 under a daily cap). Without it, only a take-back followed by a fresh entry of the same
/// key is an adjustment.
#[allow(clippy::type_complexity)]
pub fn reconcile_ledger(posted: &[LedgerDraft], desired: &[LedgerDraft], policy_version: &str, stands: Option<&dyn Fn(&LedgerDraft) -> Res<bool>>) -> Res<Vec<LedgerDraft>> {
    type Sums<'a> = IndexMap<String, (&'a LedgerDraft, f64)>;
    let key = |person: i64, event: &str, subject: &str| format!("{person}|{event}|{subject}");
    let sum = |list: &'_ [LedgerDraft]| {
        let mut m: IndexMap<String, (usize, f64)> = IndexMap::new();
        for (i, e) in list.iter().enumerate().filter(|(_, e)| !is_reversal_event(&e.event)) {
            let at = m.entry(key(e.person, &e.event, &e.subject)).or_insert((i, 0.0));
            *at = (i, at.1 + e.centipoints);
        }
        m
    };
    let with_entries = |m: IndexMap<String, (usize, f64)>, list| -> Sums { let list: &[LedgerDraft] = list; m.into_iter().map(|(k, (i, cp))| (k, (&list[i], cp))).collect() };
    let mut p = with_entries(sum(posted), posted);
    // Take-backs in the posted ledger carry the reversed event in `note` as "reversal-of:<event>".
    for e in posted.iter().filter(|e| is_reversal_event(&e.event)) {
        if let Some(event) = e.note.as_deref().and_then(|n| n.strip_prefix(REVERSAL_OF))
            && let Some(cur) = p.get_mut(&key(e.person, event, &e.subject))
        {
            cur.1 += e.centipoints;
        }
    }
    let d = with_entries(sum(desired), desired);
    let mut keys: Vec<&String> = p.keys().chain(d.keys()).collect();
    keys.sort_by(|a, b| js::cmp(a, b));
    keys.dedup();
    let mut out = vec![];
    for k in keys {
        let have = p.get(k).map_or(0.0, |e| e.1);
        let want = d.get(k).filter(|w| w.1 != 0.0);
        if have == want.map_or(0.0, |w| w.1) {
            continue;
        }
        let base = d.get(k).or_else(|| p.get(k)).unwrap().0;
        if have != 0.0 {
            let adjust = want.is_some() || match stands { Some(f) => f(base)?, None => false };
            out.push(LedgerDraft {
                person: base.person, centipoints: -have, event: if adjust { RECONCILE_ADJUST_EVENT } else { REVERSAL_EVENT }.into(), subject: base.subject.clone(),
                policy_version: policy_version.into(), note: Some(format!("{REVERSAL_OF}{}", base.event)),
            });
        }
        if let Some((e, cp)) = want {
            out.push(LedgerDraft { centipoints: *cp, policy_version: policy_version.into(), ..(*e).clone() });
        }
    }
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn splitting() {
        assert_eq!([0.5, 1.5, 2.5, 2.4, -0.5].map(round_half_even), [0.0, 2.0, 2.0, 2.0, 0.0]);
        assert_eq!(split_half_even(100.0, &[1.0, 1.0, 1.0]), [34.0, 33.0, 33.0]);
        assert_eq!(split_half_even(5.0, &[1.0, 1.0]), [3.0, 2.0]);
        assert_eq!(split_half_even(5.0, &[0.0, 0.0]), [0.0, 0.0]);
    }

    #[test]
    fn reconciling() {
        let e = |event: &str, centipoints: f64, note: Option<&str>| LedgerDraft { person: 1, centipoints, event: event.into(), subject: "S".into(), policy_version: "a".into(), note: note.map(str::to_owned) };
        let run = |posted: &[LedgerDraft], desired: &[LedgerDraft], stands: bool| {
            reconcile_ledger(posted, desired, "b", Some(&|_| Ok(stands))).unwrap().into_iter().map(|d| (d.event, d.centipoints, d.note)).collect::<Vec<_>>()
        };
        let note = Some("reversal-of:x".to_owned());
        assert!(run(&[e("x", 5.0, None)], &[e("x", 2.0, None), e("x", 3.0, None)], false).is_empty());
        assert_eq!(run(&[e("x", 5.0, None)], &[e("x", 7.0, None)], false), [("reconcile-adjust".into(), -5.0, note.clone()), ("x".into(), 7.0, None)]);
        assert_eq!(run(&[e("x", 5.0, None)], &[], false), [("reversal".into(), -5.0, note.clone())]);
        assert_eq!(run(&[e("x", 5.0, None)], &[e("x", 0.0, None)], true), [("reconcile-adjust".into(), -5.0, note)]);
        assert!(run(&[e("x", 5.0, None), e("reversal", -5.0, Some("reversal-of:x"))], &[], false).is_empty());
    }
}
