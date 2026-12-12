# 2002 — How the site joins repo records and snapshot data where the contracts are silent

Status: ACCEPTED (owner, 2026-12-10)
Date: 2026-12-10
Spec references: 01 §3.7.1, §5.11 step 1, §9.5, §12 (finding page, person page, leaderboards, orchestrator), REQ-722, REQ-905, REQ-912, REQ-1202

## Context
Some data the §12 table lists has no field in `checker/src/model.ts` or `snapshot.ts` yet.

## Decisions
- **Wait-barrier input.** `activeReviewLeases(fid)` counts active `finding-review` leases whose `task` is the finding ID or a repo task targeting it. A `subject` field on `SnapshotLease` would be cleaner.
- **Discussion link and reply count (REQ-722).** No URL is recorded for finding threads; the page links to a GitHub Discussions search for the ID and shows no reply count. QST nodes use their `discussion_url`.
- **after_public_review (§3.7.1).** Not computable from merged records; not shown.
- **Match results (REQ-912).** A review "matched" when the finding is decided accepted/refuted/duplicate and the verdict class agrees (duplicate also needs the same `duplicate_of`); reviews the checker marks not counted are excluded. Window filter uses the review's `created` date.
- **Ranking eligibility (REQ-905).** People with tier T0 in the snapshot are not ranked; unknown tiers are treated as T1 (the checker's convention).
- **Tracks (REQ-911).** Ledger events map to tracks as in `site/src/lib/data.ts` `TRACKS`; `reversal` and `reconcile-adjust` entries inherit the track of the entry they reverse.
- **Orchestrator approval rate.** Not in the snapshot; the page links to the PR list on GitHub instead.
- **Intake vs repo.** If an ID exists both in `intake[]` and in the repo, the repo record wins (the PR merged).
- **Logins.** Resolved from snapshot people, then `people/u<id>.md`, governance rosters, intake and lease records; unknown logins fall back to `u<id>`, and the person page then lives at `/people/u<id>/` itself.
- **Protocol versions.** `/swarm/protocol-<version>.txt` is generated for every `protocol-v*` git tag in `CONTENT_ROOT`, every byte copy `protocol/versions/protocol-v<version>.txt` (added 2026-12-10, so released versions stay served without their tags in the build checkout) plus the working-tree version (parsed from a `Version:` line in the first 15 lines, else `config.protocolVersion`). A missing file yields a plain-text "not yet published, do nothing" placeholder.

## Consequences
Each gap above is listed in the WP2 report as a contract request for the lead.
