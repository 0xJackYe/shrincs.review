//! Clean mirror forks: what `config/mirrors.yaml` says about people, and what labels and comments mean. Mirrors
//! checker/src/mirrors.ts. Not ported: `validateMirrorsConfig` and the settings that only the mirror jobs use.
use super::loader::read_content;
use crate::{js, util::{Error, Res}};
use serde_json::Value;
use std::{collections::HashSet, path::Path};

/// The parts of a mirror's entry that say who has a say there. The lists hold GitHub IDs and logins.
pub struct MirrorEntry {
    pub key: String,
    pub upstream_maintainers: Vec<Value>,
    pub trusted_reviewers: Vec<Value>,
}

/// The mirrors of `config/mirrors.yaml`; none without the file.
pub fn load_mirrors(root: &Path) -> Res<Vec<MirrorEntry>> {
    const FILE: &str = "config/mirrors.yaml";
    let bytes = match read_content(root, FILE) {
        Ok(b) => b,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(vec![]),
        Err(e) => return Err(Error::Internal(format!("{FILE}: {e}"))),
    };
    let raw = super::yaml::parse(&js::from_utf8(&bytes)).map_err(|e| Error::Internal(format!("{FILE}: {e}")))?;
    let list = |m: &Value, key: &str| m.get(key).and_then(Value::as_array).cloned().unwrap_or_default();
    Ok(list(&raw, "mirrors").iter().map(|m| MirrorEntry {
        key: m.get("key").filter(|k| !k.is_null()).map_or(String::new(), |k| js::string_of(Some(k))), upstream_maintainers: list(m, "upstream_maintainers"),
        trusted_reviewers: list(m, "trusted_reviewers"),
    }).collect())
}

/// What a maintainer or trusted reviewer said of a finding.
#[derive(Clone, Copy, Default)]
pub struct MirrorSignal {
    /// "useful" | "not-useful" | "needs-info"
    pub usefulness: Option<&'static str>,
    /// "confirmed" | "already-fixed" | "intended-behavior" | "noise" | "invalid" | "needs-repro"
    pub disposition: Option<&'static str>,
    /// "lower" | "higher"
    pub severity_signal: Option<&'static str>,
    pub triggers_second_look: bool,
}

/// Normalize GitHub labels + optional comment slash commands into canonical mirror classification signals.
pub fn parse_mirror_signals(labels: &[String], body: &str) -> MirrorSignal {
    const COMMANDS: [(&str, &str); 9] = [
        ("/useful", "useful"), ("/not-useful", "not-useful"), ("/intended", "intended-behavior"), ("/wontfix", "intended-behavior"), ("/invalid", "invalid"), ("/fixed", "already-fixed"),
        ("/needs-repro", "needs-repro"), ("/severity-lower", "severity-too-high"), ("/severity-higher", "severity-too-low"),
    ];
    let mut set: HashSet<String> = labels.iter().map(|l| js::trim(l).to_lowercase()).collect();
    // Optional comment slash commands (single-word directives at start of line).
    for line in js::trim(body).split(['\n', '\r', '\u{2028}', '\u{2029}']) {
        let line = line.to_ascii_lowercase();
        let says = |command: &str| line.strip_prefix(command).is_some_and(|rest| !rest.starts_with(|c: char| c.is_ascii_alphanumeric() || c == '_'));
        set.extend(COMMANDS.iter().filter(|(command, _)| says(command)).map(|(_, label)| (*label).to_owned()));
    }
    let has = |labels: &[&str]| labels.iter().any(|l| set.contains(*l));
    let (usefulness, disposition) = if has(&["invalid", "false-positive"]) {
        (Some("not-useful"), Some("invalid"))
    } else if has(&["intended-behavior", "wontfix"]) {
        (Some("not-useful"), Some("intended-behavior"))
    } else if has(&["not-useful", "noise"]) {
        (Some("not-useful"), Some("noise"))
    } else if has(&["already-fixed"]) {
        (Some("useful"), Some("already-fixed"))
    } else if has(&["useful"]) {
        (Some("useful"), Some("confirmed"))
    } else if has(&["needs-repro", "needs-info"]) {
        (Some("needs-info"), Some("needs-repro"))
    } else {
        (None, None)
    };
    let severity_signal = if has(&["severity-too-high"]) { Some("lower") } else if has(&["severity-too-low"]) { Some("higher") } else { None };
    let triggers_second_look = matches!(disposition, Some("invalid" | "intended-behavior")) || severity_signal == Some("lower");
    MirrorSignal { usefulness, disposition, severity_signal, triggers_second_look }
}

/// True when the actor tier has final say over mirror classifications.
pub fn is_authoritative_mirror_tier(tier: &str) -> bool {
    matches!(tier, "upstream_maintainer" | "implementer" | "shrincs_maintainer")
}
