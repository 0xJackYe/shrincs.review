//! Direct calls of api/src/mcp/corpus.ts.
use super::{Call, map, set};
use serde_json::{Value, json};
use shrincs_api::{checker::{follow_ups::DerivedLead, knowledge_web::KnowledgeAtlas}, mcp::corpus::{Corpus, Live, corpus}, util::{Object, Res}};

fn atlas(a: &KnowledgeAtlas) -> Value {
    let record = |r: &shrincs_api::checker::knowledge_web::LiveRecordFact| {
        let mut v = json!(r);
        if r.kind != "graveyard" {
            v.as_object_mut().unwrap().shift_remove("boundary_tested");
        }
        v
    };
    json!({
        "baseline": a.baseline, "strataPolicy": a.policy.at(&["strata"]), "strata": a.strata, "records": map(a.records.iter().map(|(id, r)| (id, record(r)))), "curatedNodeIds": set(&a.curated_node_ids),
        "curatedNeighbors": map(&a.curated_neighbors), "topics": map(&a.topics), "topicsByTarget": map(&a.topics_by_target), "webFreshness": map(&a.web_freshness),
        "edgesOut": map(&a.edges_out), "edgesIn": map(&a.edges_in),
    })
}

fn entry(c: &Corpus, e: Live) -> Res<Value> {
    Ok(json!({
        "type": e.typ, "path": e.path, "baseline": e.baseline, "state": e.state, "severity": e.severity, "created": e.created, "updated": e.updated, "authors": e.authors, "targets": e.targets,
        "links": e.links().collect::<Vec<_>>(), "pins": e.pins().collect::<Vec<_>>(), "trusted": e.trusted, "facts": c.facts(&e)?, "id": e.id, "kind": e.kind,
        "text": e.texts().map(|(k, v)| (k.to_owned(), v.into())).collect::<Object>(),
    }))
}

fn follow_up(f: &DerivedLead) -> Value {
    json!({
        "id": f.id, "derived": true, "source": f.source, "source_path": f.source_path, "index": f.index, "title": f.title, "question": f.question, "why": f.why, "targets": f.targets,
        "severity_guess": f.severity_guess, "suggested_kind": f.suggested_kind, "credited": f.credited, "agent": f.agent, "created": f.created, "state": f.state, "promoted_to": f.promoted_to,
    })
}

fn whole(c: &Corpus) -> Res<Value> {
    let entries = c.entries().map(|e| Ok((e.id.clone(), entry(c, e)?))).collect::<Res<Vec<_>>>()?;
    let versions: Object = c.baselines().iter().filter_map(|b| Some((b.clone(), c.spec_versions(b)?.clone()))).collect();
    Ok(json!({
        "entries": map(entries), "incoming": map(c.incoming().map(|(id, from)| (id, set(from)))), "outcomes": map(&c.outcomes), "followUps": c.follow_ups().iter().map(follow_up).collect::<Vec<_>>(),
        "atlas": atlas(&c.atlas), "baselineCurrent": c.baseline_current, "baselines": c.baselines(), "specVersions": versions, "lastUpdated": c.last_updated(), "builtAt": c.built_at,
    }))
}

pub const CALLS: &[Call] = &[("mcp/corpus.corpus", |ctx, _| whole(&*corpus(ctx)?))];
