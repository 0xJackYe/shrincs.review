//! The loader on the content of the tests.
use shrincs_api::{autoreview::finding_content_hash, checker::loader, js};
use std::path::Path;

/// The hash of a finding, as production has it in `designations.finding_hash`: it must not change.
#[test]
fn finding_hash() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).parent().unwrap().join("rust-api/tests/fixtures/repo");
    let repo = loader::load_repo(&root).unwrap();
    let b = repo.findings.iter().find(|b| b.finding.id() == "FND-000001").unwrap();
    assert_eq!(finding_content_hash(b), "09b9eb1ca94251b064d0798f226b51f3f70a15cf7cd561e2dcf962bcbf58b9b1");
}

/// Content loaded next to other content shares what is the same, and only that.
#[test]
fn shares_unchanged_records() {
    let dir = std::env::temp_dir().join(format!("shrincs-share-{}", std::process::id()));
    let fixture = Path::new(env!("CARGO_MANIFEST_DIR")).parent().unwrap().join("rust-api/tests/fixtures/repo");
    assert!(std::process::Command::new("cp").arg("-r").arg(&fixture).arg(&dir).status().unwrap().success());
    let task = dir.join("tasks/TASK-000002.md");
    // The same fields in another order: equal as JSON, another hash.
    let text = std::fs::read_to_string(&task).unwrap();
    std::fs::write(&task, text.replace("id: TASK-000002\ntype: task\n", "type: task\nid: TASK-000002\n")).unwrap();
    let old = loader::load_repo(&fixture).unwrap();
    let (alone, shared) = (loader::load_repo(&dir).unwrap(), loader::load_repo_after(&dir, Some(&old)).unwrap());
    assert_eq!(js::stringify(&serde_json::to_value(&alone).unwrap()), js::stringify(&serde_json::to_value(&shared).unwrap()));
    for (a, b) in old.tasks.iter().zip(&shared.tasks) {
        assert_eq!(std::sync::Arc::ptr_eq(a, b), a.id() != "TASK-000002", "{}", a.path);
    }
    assert!(std::sync::Arc::ptr_eq(&old.findings[0].finding, &shared.findings[0].finding));
    std::fs::remove_dir_all(dir).unwrap();
}
