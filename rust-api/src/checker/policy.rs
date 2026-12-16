//! Policy files (policy/*.yaml), loosely typed as in checker/src/policy.ts.
use crate::{js, util::strings};
use serde_json::Value;

/// The parsed policy files as one object: `quorum`, `severity`, `points`, `tiers`, `leases`, `rates`, `dispatch`, `paths`,
/// `labels`, `linkTypes`, `contentLint`, `quotes`, `throughput`, `strata`.
#[derive(Clone, Debug, Default)]
pub struct Policy(pub Value);

impl Policy {
    /// The value at a path of keys: `policy.at(&["leases", "stuck"])`. None where TypeScript reads `undefined`.
    pub fn at(&self, path: &[&str]) -> Option<&Value> {
        path.iter().try_fold(&self.0, |v, k| v.get(*k))
    }
    /// The value when it is a number.
    pub fn num(&self, path: &[&str]) -> Option<f64> {
        self.at(path)?.as_f64()
    }
    /// `Number(value ?? fallback)`.
    pub fn number(&self, path: &[&str], fallback: f64) -> f64 {
        match self.at(path) { None | Some(Value::Null) => fallback, v => js::number_of(v) }
    }
    pub fn str(&self, path: &[&str]) -> Option<&str> {
        self.at(path)?.as_str()
    }
    /// The strings of a list; empty when there is none.
    pub fn strings(&self, path: &[&str]) -> Vec<String> {
        strings(self.at(path))
    }
    /// Whether a list of strings holds `s`.
    pub fn lists(&self, path: &[&str], s: &str) -> bool {
        self.at(path).and_then(Value::as_array).is_some_and(|a| a.iter().any(|x| x.as_str() == Some(s)))
    }
    /// `value === true`.
    pub fn on(&self, path: &[&str]) -> bool {
        self.at(path) == Some(&Value::Bool(true))
    }
    /// `policy.rates[key] ?? fallback`.
    pub fn rate(&self, key: &str, fallback: f64) -> f64 {
        self.number(&["rates", key], fallback)
    }
}
