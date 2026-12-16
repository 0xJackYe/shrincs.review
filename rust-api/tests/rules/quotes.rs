//! The limits on quotations.
use super::Found;
use serde_json::{Value, json};
use shrincs_api::{checker::lint_quotes::lint_quotes, js};

pub fn compare(policy: &Value, c: &Value) -> Found {
    let pins: Vec<&Value> = c[1].as_array().unwrap().iter().collect();
    let got: Value = lint_quotes(c[0].as_str().unwrap(), "x.md", &pins, policy).iter().map(|i| json!({ "path": i.path, "rule": i.rule, "message": i.message, "level": i.level.text() })).collect();
    super::different(&c[0].to_string(), &js::stringify(&c[2]), &js::stringify(&got))
}
