//! What the snapshot counts about all leases, in one pass over them instead of one query for each purpose: the occupancy and the answers of
//! the tasks, the recent work of the people, and the guardrail releases. `read_links` reads the pull requests, `scan` a part of the leases
//! (several threads take one each), and `finish` puts the parts together, where the contexts of one build find them
//! (`Ctx::once_for_all`). Debug builds compare the result with the queries. Every other caller asks the database, with the queries that say what is counted:
//! `task_catalog::read_occupancy` and `read_strict`, `throughput::read_activity`, `guardrail::declared_ends`.
use crate::{context::Ctx, guardrail::{DeclaredEnds, count_end, share_ends}, task_catalog::{TaskLeases, share_task_leases}, throughput::{Activity, activity_since, share_activity}, util::Res};
use parking_lot::Mutex;
use rustc_hash::FxHashMap;
use std::collections::HashMap;

#[derive(Clone, Copy, PartialEq)]
enum State {
    Open,
    Merged,
    Other,
}
impl State {
    fn of(s: &str) -> State {
        match s { "open" => State::Open, "merged" => State::Merged, _ => State::Other }
    }
}

/// What the pull requests of one lease say.
#[derive(Default)]
struct Link {
    /// A closing submission is merged; a submission is still open (`MERGED_LEASE_SQL`).
    merged_closing: bool,
    open: bool,
    /// Its task has an answer that is merged, or one in review (`read_strict`).
    answered: bool,
    in_review: bool,
    /// The authors of its open and merged pull requests (`LEASE_HAS_HOLDER_PR_SQL`).
    author: Option<i64>,
    others: Vec<i64>,
}
impl Link {
    fn credit(&mut self, author: i64) {
        if self.author.is_none() { self.author = Some(author) } else { self.others.push(author) }
    }
}

struct Links {
    by_lease: FxHashMap<String, Link>,
    people: HashMap<i64, Activity>,
}

pub fn read_links(ctx: &Ctx) -> Res {
    ctx.once_for_all(|| {
        let since = activity_since(ctx);
        let (mut prs, mut by_lease, mut people) = (FxHashMap::default(), FxHashMap::<String, Link>::default(), HashMap::<i64, Activity>::new());
        ctx.db.each("SELECT pr, author, state, failing_since IS NULL, updated_at, lease FROM prs", [], |r| {
            let (author, text) = (r.get::<_, i64>(1)?, r.text(2)?);
            let state = State::of(&text);
            people.entry(author).or_default().add_pr(&text, r.get::<_, i64>(3)? == 1, *r.text(4)? >= *since);
            prs.insert(r.get::<_, i64>(0)?, (author, state));
            if state != State::Other && let Some(lease) = r.maybe_text(5)? {
                let link = by_lease.entry(lease.into_owned()).or_default();
                link.credit(author);
                if state == State::Merged { link.answered = true } else { link.in_review = true }
            }
            Ok(())
        })?;
        ctx.db.each("SELECT lease, pr, closing, finding_id IS NOT NULL FROM submissions", [], |r| {
            let (pr, closing) = (prs.get(&r.get::<_, i64>(1)?), r.get::<_, i64>(2)? == 1);
            let answers = closing || r.get::<_, i64>(3)? == 1;
            let link = by_lease.entry(r.text(0)?.into_owned()).or_default();
            match pr {
                // One that the gate never recorded counts as open for the answers only.
                None => link.in_review |= answers,
                Some((_, State::Other)) => {}
                Some((author, state)) => {
                    link.credit(*author);
                    if *state == State::Merged {
                        link.merged_closing |= closing;
                        link.answered |= answers;
                    } else {
                        link.open = true;
                        link.in_review |= answers;
                    }
                }
            }
            Ok(())
        })?;
        Ok(Links { by_lease, people })
    }).map(drop)
}

#[derive(Default)]
struct Part {
    tasks: FxHashMap<String, TaskLeases>,
    holders: FxHashMap<i64, (i64, i64)>,
    ends: DeclaredEnds,
}
#[derive(Default)]
struct Parts(Mutex<Vec<Part>>);

/// The numbers of the first row and of the one after the last.
pub fn bounds(ctx: &Ctx) -> Res<(i64, i64)> {
    Ok((ctx.db.count("SELECT MIN(rowid) FROM leases", [])?, ctx.db.count("SELECT MAX(rowid) FROM leases", [])? + 1))
}

/// Counts the leases with a rowid from `from` until before `to`. After `read_links`.
pub fn scan(ctx: &Ctx, from: i64, to: i64) -> Res {
    let links = ctx.once_for_all::<Links>(|| unreachable!("the links are read first"))?;
    let (now, since, mut part) = (ctx.now_iso(), activity_since(ctx), Part::default());
    ctx.db.each("SELECT id, task, holder, state, expires_at, hard_deadline, ended_at, kind, agent, release_reason FROM leases WHERE rowid >= ? AND rowid < ?", [from, to], |r| {
        let (id, task, state) = (r.text(0)?, r.text(1)?, r.text(3)?);
        let link = links.by_lease.get(&*id);
        let (active, fulfilled) = (state == "active", state == "fulfilled");
        let live = active && *r.text(4)? > *now && *r.text(5)? > *now;
        if active || fulfilled || link.is_some_and(|l| l.answered || l.in_review) {
            if !part.tasks.contains_key(&*task) {
                part.tasks.insert(task.clone().into_owned(), TaskLeases::default());
            }
            let t = part.tasks.get_mut(&*task).expect("just added");
            t.active += i64::from(live);
            t.fulfilled += i64::from(fulfilled);
            t.held |= active;
            if let Some(l) = link {
                t.merged += i64::from(fulfilled && l.merged_closing && !l.open);
                t.answered |= l.answered;
                t.in_review |= l.in_review;
            }
        }
        if active || fulfilled {
            let holder = r.get::<_, i64>(2)?;
            let worked = fulfilled && link.is_some_and(|l| l.author == Some(holder) || l.others.contains(&holder)) && r.maybe_text(6)?.is_some_and(|at| *at >= *since);
            let h = part.holders.entry(holder).or_default();
            *h = (h.0 + i64::from(worked), h.1 + i64::from(live));
        }
        if !active {
            count_end(&mut part.ends, &r.text(7)?, &r.text(8)?, state == "released" && r.maybe_text(9)?.is_some_and(|x| x == "guardrail"));
        }
        Ok(())
    })?;
    ctx.parts::<Parts>().0.lock().push(part);
    Ok(())
}

/// After all parts.
pub fn finish(ctx: &Ctx) -> Res {
    let links = ctx.once_for_all::<Links>(|| unreachable!("the links are read first"))?;
    let mut parts = std::mem::take(&mut *ctx.parts::<Parts>().0.lock()).into_iter();
    let mut all = parts.next().unwrap_or_default();
    for p in parts {
        for (task, n) in p.tasks {
            let t = all.tasks.entry(task).or_default();
            (t.active, t.fulfilled, t.merged) = (t.active + n.active, t.fulfilled + n.fulfilled, t.merged + n.merged);
            (t.held, t.answered, t.in_review) = (t.held || n.held, t.answered || n.answered, t.in_review || n.in_review);
        }
        for (holder, n) in p.holders {
            let h = all.holders.entry(holder).or_default();
            *h = (h.0 + n.0, h.1 + n.1);
        }
        for (agent, kinds) in p.ends.0 {
            let to = all.ends.0.entry(agent).or_default();
            for (kind, n) in kinds {
                let k = to.entry(kind).or_default();
                *k = (k.0 + n.0, k.1 + n.1);
            }
        }
    }
    share_activity(ctx, links.people.clone(), all.holders)?;
    share_ends(ctx, all.ends)?;
    share_task_leases(ctx, all.tasks)
}
