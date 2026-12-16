//! Automatic review designations (ADR 0035). Mirrors checker/src/auto-review.ts.
//! Ported so far: what a designation decides. The panel and the validation of its answers belong to part 4.
use super::model::RecordFile;
use crate::util::strings;
use regex::Regex;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::sync::LazyLock;

pub const AUTO_REVIEW_VERDICTS: [&str; 5] = ["valid", "invalid", "duplicate", "needs-info", "out-of-scope"];

/// A validated answer of the panel, or of one of its members.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct AutoReviewOutput {
    pub verdict: String,
    pub severity: Option<String>,
    pub confidence: f64,
    pub citations: Vec<Value>,
    pub duplicate_of: Option<String>,
    pub reasoning: String,
    /// The record depends on a formal proof or claims one is wrong, incomplete or unrepresentative (prover rule).
    pub proof_related: bool,
}

crate::signatures! {
    /// The inner error is `error` of `{ ok: false, error }`. `kind` is "finding" or "object"; `citations` are the job's `CitationRef`s.
    pub fn parse_auto_review_output(text: &str, kind: &str, citations: &[Value]) -> Result<AutoReviewOutput, String> = "parseAutoReviewOutput";
}

/// Minimum model confidence for an unconfirmed `valid` designation on a TVS-* or ADP-* deliverable to auto-accept.
pub const DELIVERABLE_CONFIRM_MIN_CONFIDENCE: f64 = 0.75;

/// Whether auto-review reasoning explicitly admits that vectors, adapters, or harness execution could not be verified.
pub fn has_unverified_execution_caveat(reasoning: &str) -> bool {
    static CAVEAT: LazyLock<Regex> = LazyLock::new(|| Regex::new(concat!(
        r"(?i-u)\b(could not (be )?verif|cannot (be )?verif|can't (be )?verif|unable to (verif|execut|run)|not independently (verif|execut)",
        r"|without (running|executing|verifying) (the )?(harness|vectors|adapter|tests?)|harness( output)? (could|can) ?not be|(test )?vectors (could|can) ?not be)\b",
    )).unwrap());
    CAVEAT.is_match(reasoning)
}

/// Whether `object` is a cross-test vector set (`TVS-*`) or adapter (`ADP-*`) whose execution requires verification.
pub fn is_execution_deliverable(object: &str) -> bool {
    object.starts_with("TVS-") || object.starts_with("ADP-")
}

fn needs_confirmation_at(severity: Option<&str>) -> bool {
    matches!(severity, Some("high" | "critical"))
}

/// "decides" or "provisional". `opts` of TypeScript: `object`, `claimed_severity`, `confidence`, `reasoning`.
pub fn designation_effect(
    kind: &str, severity: Option<&str>, verdict: &str, object: Option<&str>, claimed_severity: Option<&str>, confidence: Option<f64>, reasoning: Option<&str>,
) -> &'static str {
    let provisional = verdict == "valid" && if kind == "object" {
        object.is_some_and(is_execution_deliverable)
            && (reasoning.is_some_and(has_unverified_execution_caveat) || confidence.is_some_and(|c| c < DELIVERABLE_CONFIRM_MIN_CONFIDENCE))
    } else {
        needs_confirmation_at(severity.or(claimed_severity))
    };
    if provisional { "provisional" } else { "decides" }
}

/// Prover rule detection from the record alone: any target or link to a proof node (PRF-*), any reference to a
/// `PIN-*-sa-lean-*` pin, or a `PIN-*-libshrincs` pin cited at a proof path. The caller adds the model's own flag.
pub fn is_proof_related(record: &RecordFile) -> bool {
    /// A pinned proof path: `.v` / `.lean` files or a proof directory.
    static PROOF_PATH: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"(?i-u)(^|/)(proofs?|lean|rocq|coq|theories)(/|$)|\.(v|lean)$").unwrap());
    static SA_LEAN_PIN: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^PIN-[A-Za-z0-9]+-sa-lean-").unwrap());
    static LIBSHRINCS_PIN: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^PIN-[A-Za-z0-9]+-libshrincs(?-u:\b)").unwrap());
    let items = |key: &str| record.get(key).and_then(Value::as_array).into_iter().flatten();
    let text = |v: &Value, key: &str| v.get(key).and_then(Value::as_str).map(str::to_owned);
    let mut ids = strings(record.get("targets")).into_iter().chain(items("links").filter_map(|l| text(l, "target")));
    ids.any(|id| id.starts_with("PRF-") || SA_LEAN_PIN.is_match(&id)) || items("pins").any(|p| text(p, "pin").is_some_and(|pin| {
        SA_LEAN_PIN.is_match(&pin) || (LIBSHRINCS_PIN.is_match(&pin) && text(p, "path").is_some_and(|path| PROOF_PATH.is_match(&path)))
    }))
}

/// Designation as derive.ts sees it.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Designation {
    pub object: String,
    pub verdict: String,
    pub severity: Option<String>,
    pub duplicate_of: Option<String>,
    /// "decides" | "provisional"
    pub effect: String,
    pub confirmed: bool,
    /// ISO time of the designation (start of the overturn window).
    pub at: String,
    /// ISO time of the first designation in the current unbroken run of accepting designations for this object
    /// (a re-designation after an edit keeps it; a clear or a non-accepting designation ends the run). Absent = `at`.
    /// Only settlement sets it: it dates the acceptance for the daily graph cap (issue #584).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub accepted_since: Option<String>,
    /// Prover rule: advisory until prover_verified.
    pub proof_related: bool,
    pub prover_verified: bool,
    /// Model confidence in [0, 1] when supplied (used to gate unconfirmed TVS/ADP deliverables).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub confidence: Option<f64>,
    /// Whether the model's reasoning admitted vectors/harness/execution could not be independently verified.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub unverified_execution: Option<bool>,
}

/// Advisory = shown, but sets no outcome (prover rule, before a prover verification is recorded).
pub fn designation_advisory(d: &Designation) -> bool {
    d.proof_related && !d.prover_verified
}

/// Whether a designation requires maintainer confirmation (`d.confirmed`) before deciding an accepted outcome:
/// 1. Any designation explicitly marked `effect == "provisional"`;
/// 2. Any `valid` designation whose designated (or fallback claimed) severity is `high` or `critical`;
/// 3. Any `valid` designation on a `TVS-*` or `ADP-*` deliverable with confidence < 0.75 or an unverified-execution caveat.
pub fn designation_requires_confirmation(d: &Designation, claimed_severity: Option<&str>) -> bool {
    d.effect == "provisional" || (d.verdict == "valid" && (needs_confirmation_at(d.severity.as_deref().or(claimed_severity))
        || (is_execution_deliverable(&d.object) && (d.unverified_execution == Some(true) || d.confidence.is_some_and(|c| c < DELIVERABLE_CONFIRM_MIN_CONFIDENCE)))))
}

/// The finding state a designation sets ("accepted", "refuted", "duplicate"), or None when it sets none.
pub fn designation_state(d: &Designation, claimed_severity: Option<&str>) -> Option<&'static str> {
    if designation_advisory(d) || (designation_requires_confirmation(d, claimed_severity) && !d.confirmed) {
        return None;
    }
    match d.verdict.as_str() {
        "valid" => Some("accepted"),
        "invalid" | "out-of-scope" => Some("refuted"),
        "duplicate" if d.duplicate_of.as_ref().is_some_and(|o| !o.is_empty()) => Some("duplicate"),
        _ => None, // needs-info
    }
}
