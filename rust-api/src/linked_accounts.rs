//! Linked accounts (REQ-593 rings/clusters, REQ-596 independence violations, REQ-204 conflicts register). One source for
//! settlement (a linked reviewer's own review payout is withheld) and derivation (a linked reviewer's review does not
//! count toward quorum, `DeriveContext.notCounted`). Mirrors api/src/linked-accounts.ts.
//! Not ported: `linkedAccountNotCounted` (part 4).
use crate::{checker::model::RepoContent, context::Ctx, controls::clusters, util::Res};
use regex::Regex;
use serde_json::Value;
use std::{collections::{HashMap, HashSet}, sync::LazyLock};

static SECOND_ACCOUNT_RE: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"(?i-u:\b)(?i:second account of)\s+@?([A-Za-z0-9-]+)(?-u:\b)").unwrap());

/// Directed (a, b) links. Cluster and second-account links hold both ways; a violation row holds reviewer to author.
pub struct LinkedAccounts(HashSet<(i64, i64)>);

impl LinkedAccounts {
    /// Whether `a` is linked to `b`.
    pub fn linked(&self, a: i64, b: i64) -> bool {
        self.0.contains(&(a, b))
    }
    /// True when no review is ever excluded for a link.
    pub fn is_empty(&self) -> bool {
        self.0.is_empty()
    }
}

/// Directed account links from the live database and the given repo content:
/// - every pair of members of a flagged cluster (`controls` scope `cluster:*`), both ways;
/// - every (reviewer, author) pair of a `review_history` row with `violation = 1`, reviewer to author only;
/// - every `governance/conflicts.yaml` entry whose relationship reads "second account of @login", both ways.
///
/// Built fresh on each call: the inputs change between imports (a maintainer flags a cluster, an outcome event records
/// a violation), so a caller that wants a cache scopes it to one derivation or settlement pass.
pub fn linked_accounts(ctx: &Ctx, repo: Option<&RepoContent>) -> Res<LinkedAccounts> {
    let mut pairs = HashSet::new();
    let link_both = |pairs: &mut HashSet<(i64, i64)>, a: i64, b: i64| {
        if a != b {
            pairs.extend([(a, b), (b, a)]);
        }
    };
    for members in clusters(ctx)? {
        for (i, a) in members.iter().enumerate() {
            members[i + 1..].iter().for_each(|b| link_both(&mut pairs, *a, *b));
        }
    }
    let violations = ctx.db.all::<(i64, i64)>("SELECT DISTINCT reviewer, author FROM review_history WHERE violation = 1", [])?;
    pairs.extend(violations.into_iter().filter(|(a, b)| a != b));
    let conflicts = ctx.governance.conflicts.iter().chain(repo.iter().flat_map(|r| &r.governance.conflicts));
    let second: Vec<_> = conflicts.filter_map(|c| Some((c, SECOND_ACCOUNT_RE.captures(&c.relationship)?[1].to_lowercase()))).collect();
    if !second.is_empty() {
        let mut by_login: HashMap<String, i64> = HashMap::new();
        for p in repo.iter().flat_map(|r| &r.people) {
            if let (Some(id), Some(login)) = (p.get("id").and_then(Value::as_i64), p.str("login")) {
                by_login.insert(login.to_lowercase(), id);
            }
        }
        by_login.extend(ctx.governance.org_admins.iter().chain(&ctx.governance.maintainers).map(|m| (m.login.to_lowercase(), m.id)));
        by_login.extend(ctx.db.all::<(String, i64)>("SELECT login, id FROM people", [])?.into_iter().map(|(login, id)| (login.to_lowercase(), id)));
        for (c, other) in second {
            let a = c.id.or_else(|| by_login.get(&c.login.as_ref()?.to_lowercase()).copied());
            if let (Some(a), Some(b)) = (a, by_login.get(&other)) {
                link_both(&mut pairs, a, *b);
            }
        }
    }
    Ok(LinkedAccounts(pairs))
}
