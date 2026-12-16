//! The scope rules for a finding, what the verdict on one has for effect, and how points are split. The first line is the policy.
use super::Found;
use serde_json::{Value, json};
use shrincs_api::{checker::{auto_review::{Designation, designation_effect, designation_requires_confirmation, designation_state}, finding_scope::{FindingScopeOpts, check_finding_record_scope}, points::split_half_even, policy::Policy, pr::parse_branch}, js};

pub fn compare(base: &Value, c: &Value) -> Found {
    let mut policy = Policy(base.clone());
    let how = c["how"].as_str().unwrap();
    match how {
        "noStrata" => { policy.0["strata"].as_object_mut().unwrap().shift_remove("inventory_only_pin_keys"); }
        "noDispatch" => { policy.0["dispatch"].as_object_mut().unwrap().shift_remove("replenish"); }
        "emptyStrata" => {
            policy.0["strata"]["inventory_only_pin_keys"] = json!(["Rue-x", "impl-", "İ"]);
            policy.0["dispatch"]["replenish"]["excluded_pin_keys"] = json!(["", "impl-rue", 4, "net-node"]);
        }
        _ => {}
    }
    let branch = c["branch"].as_str().map(|b| parse_branch(b).unwrap());
    let opts = FindingScopeOpts { branch: branch.as_ref(), body: Some("b"), policy: (how != "none").then_some(&policy), amendment: c["amendment"] == true };
    let issues = match check_finding_record_scope("findings/FND-900001/finding.md", &c["data"], opts) {
        Ok(issues) => issues.iter().map(|i| json!({ "path": i.path, "rule": i.rule, "message": i.message, "level": i.level.text() })).collect(),
        Err(_) => json!("throws"),
    };
    let d: Designation = serde_json::from_value(c["des"].clone()).unwrap();
    let claimed = c["claimed"].as_str();
    let effect = json!([
        designation_effect(c["kind"].as_str().unwrap(), d.severity.as_deref(), &d.verdict, Some(&d.object), claimed, d.confidence, c["reasoning"].as_str(), c["verified"] == true),
        designation_requires_confirmation(&d, claimed), designation_state(&d, claimed),
    ]);
    let weights: Vec<f64> = c["weights"].as_array().unwrap().iter().map(|w| w.as_f64().unwrap()).collect();
    let split: Value = split_half_even(c["total"].as_f64().unwrap(), &weights).into_iter().map(js::num).collect();
    super::different(&format!("{} {} {how} {}", c["data"], c["branch"], c["amendment"]), &js::stringify(&c["issues"]), &js::stringify(&issues))
        .or_else(|| super::different(&c["des"].to_string(), &js::stringify(&c["effect"]), &js::stringify(&effect)))
        .or_else(|| super::different(&format!("{} {}", c["total"], c["weights"]), &js::stringify(&c["split"]), &js::stringify(&split)))
}
