//! Reads a content checkout, in parallel. Mirrors `loadRepo` of checker/src/loader.ts, `loadPolicy` and `loadGovernance`:
//! same files, same order.
//! Not ported: symbolic links, collecting issues instead of stopping, the record cache (part 3).
use super::{frontmatter::{parse_front_matter, parse_yaml}, model::{FindingBundle, GovernanceRoster, RecordFile, Records, RepoContent}, policy::Policy, text::locale_cmp};
use rayon::prelude::*;
use regex::Regex;
use serde_json::{Value, json};
use std::{path::{Path, PathBuf}, sync::Arc};

fn walk(dir: &Path, keep: &dyn Fn(&Path) -> bool, out: &mut Vec<PathBuf>) {
    let Ok(read) = std::fs::read_dir(dir) else { return };
    let mut entries: Vec<_> = read.flatten().collect();
    entries.sort_by_key(|e| e.file_name());
    for e in entries {
        match e.file_type() {
            Ok(t) if t.is_dir() => walk(&e.path(), keep, out),
            Ok(t) if t.is_file() && keep(&e.path()) => out.push(e.path()),
            _ => {}
        }
    }
}

struct Checkout<'a>(&'a Path);

impl Checkout<'_> {
    fn path(&self, p: &Path) -> String {
        p.strip_prefix(self.0).unwrap_or(p).to_string_lossy().into_owned()
    }
    fn text(&self, p: &Path) -> Result<String, String> {
        std::fs::read(p).map(|b| String::from_utf8_lossy(&b).into_owned()).map_err(|e| format!("{}: {e}", self.path(p)))
    }
    fn record(&self, p: &Path) -> Result<Arc<RecordFile>, String> {
        let path = self.path(p);
        let (data, body) = parse_front_matter(&self.text(p)?, &path)?;
        Ok(Arc::new(RecordFile { path, data, body }))
    }
    fn files(&self, dir: &str, keep: &dyn Fn(&Path) -> bool) -> Vec<PathBuf> {
        let mut out = vec![];
        walk(&self.0.join(dir), keep, &mut out);
        out
    }
    /// Records below `dir` whose file name matches.
    fn records(&self, dir: &str, name: &str) -> Result<Records, String> {
        let name = Regex::new(name).unwrap();
        self.files(dir, &|p| p.file_name().is_some_and(|n| name.is_match(&n.to_string_lossy()))).par_iter().map(|p| self.record(p)).collect()
    }

    fn findings(&self) -> Result<Vec<FindingBundle>, String> {
        let name = Regex::new(r"^FND-\d{6,}$").unwrap();
        let mut dirs: Vec<String> = std::fs::read_dir(self.0.join("findings")).into_iter().flatten().flatten()
            .filter_map(|e| e.file_name().into_string().ok()).filter(|n| name.is_match(n)).collect();
        dirs.sort();
        dirs.par_iter().filter(|n| self.0.join("findings").join(n).join("finding.md").exists()).map(|n| {
            let dir = format!("findings/{n}");
            let withdrawal = self.0.join(&dir).join("withdrawal.md");
            Ok(FindingBundle {
                finding: self.record(&self.0.join(&dir).join("finding.md"))?,
                reviews: self.records(&format!("{dir}/reviews"), r"^REV-\d+\.md$")?,
                decisions: self.records(&format!("{dir}/decisions"), r"^DEC-\d+\.md$")?,
                withdrawal: if withdrawal.exists() { Some(self.record(&withdrawal)?) } else { None },
                evidence: self.files(&format!("{dir}/evidence"), &|_| true).iter().map(|p| self.path(p)).collect(),
                dir,
            })
        }).collect()
    }
}

pub fn load_repo(root: &Path) -> Result<RepoContent, String> {
    let c = Checkout(root);
    let mut nodes = vec![];
    for (dir, name) in [
        ("graph", r"^(CON|SPC|COD|IMP|QST)-.+\.md$"), ("web/digests", r"^DIG-.+\.md$"), ("web/topics", r"^TOP-.+\.md$"), ("explainer/modules", r"^EXP-.+\.md$"),
        ("proofs/registry", r"^PRF-.+\.md$"), ("crosstest/vectors", r"^TVS-.+\.md$"),
    ] {
        nodes.extend(c.records(dir, name)?);
    }
    let adapter = Regex::new(r"/ADP-[^/]+/ADP-[^/]+\.md$").unwrap();
    for p in c.files("crosstest/adapters", &|p| adapter.is_match(&p.to_string_lossy())) {
        nodes.push(c.record(&p)?);
    }
    let mut campaigns = vec![];
    for p in c.files("campaigns", &|p| p.ends_with("campaign.yaml")) {
        campaigns.push((c.path(&p), parse_yaml(&c.text(&p)?)?));
    }
    campaigns.sort_by(|a, b| locale_cmp(&a.0, &b.0));
    Ok(RepoContent {
        root: root.to_string_lossy().into_owned(),
        baseline_current: std::fs::read_to_string(root.join("baseline/CURRENT")).map_or("R0".into(), |s| s.trim().to_owned()),
        pins: c.records("baseline", r"^PIN-(?:R\d+|EXT)-.+\.md$")?,
        tasks: c.records("tasks", r"^TASK-\d+\.md$")?,
        findings: c.findings()?,
        reviews: c.records("reviews", r"^REV-\d+\.md$")?,
        decisions: c.records("decisions", r"^DEC-\d+\.md$")?,
        leads: c.records("leads", r"^LEAD-\d+\.md$")?,
        graveyard: c.records("graveyard", r"^GRV-\d+\.md$")?,
        nodes,
        coverage: c.records("findings/coverage", r"^COV-.+\.md$")?,
        people: c.records("people", r"^u\d+\.md$")?,
        governance: load_governance(root)?,
        campaigns: campaigns.into_iter().map(|(path, data)| json!({ "path": path, "data": data })).collect(),
        memo: Default::default(),
    })
}

/// governance/*.yaml; a missing file is an empty list.
pub fn load_governance(root: &Path) -> Result<GovernanceRoster, String> {
    let mut out = crate::util::Object::new();
    for key in ["maintainers", "badges", "exceptions", "conflicts", "throughput", "implementers", "org_admins", "bug_credits", "trusted_reporters", "unranked"] {
        let file = root.join("governance").join(format!("{}.yaml", key.replace('_', "-")));
        let list = if file.exists() { parse_yaml(&Checkout(root).text(&file)?)?.get(key).filter(|v| !v.is_null()).cloned() } else { None };
        out.insert(key.into(), list.unwrap_or_else(|| json!([])));
    }
    serde_json::from_value(out.into()).map_err(|e| format!("governance: {e}"))
}

/// policy/*.yaml.
pub fn load_policy(root: &Path) -> Result<Policy, String> {
    let mut out = crate::util::Object::new();
    for (key, file) in [
        ("quorum", "quorum"), ("severity", "severity"), ("points", "points"), ("tiers", "tiers"), ("leases", "leases"), ("rates", "rates"), ("dispatch", "dispatch"),
        ("paths", "paths"), ("labels", "labels"), ("linkTypes", "link-types"), ("contentLint", "content-lint"), ("quotes", "quotes"), ("throughput", "throughput"),
    ] {
        out.insert(key.into(), parse_yaml(&Checkout(root).text(&root.join("policy").join(format!("{file}.yaml")))?)?);
    }
    let strata = root.join("policy/strata.yaml");
    // TypeScript falls back to DEFAULT_STRATA_POLICY; every checkout since strata-1 has the file.
    out.insert("strata".into(), if strata.exists() { parse_yaml(&Checkout(root).text(&strata)?)? } else { Value::Null });
    Ok(Policy(out.into()))
}
