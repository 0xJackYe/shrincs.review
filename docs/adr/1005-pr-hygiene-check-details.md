# 1005 — PR hygiene check details

Status: ACCEPTED (owner, 2026-12-10)
Date: 2026-12-10
Spec references: 01 §7.2, REQ-541, REQ-563, REQ-701, REQ-711, REQ-753, REQ-755, REQ-771, REQ-1218; policy/paths.yaml

## Decision
- Branch `<lease-number>` may be digits or `LSE-` + digits; it is normalised to `LSE-` plus 6 digits when compared with the form.
- Trailers are the last paragraph of the single commit; it must contain exactly one `Agent: <tool>/<model>`, exactly one `Task:` and at least one `Signed-off-by: Name <email>`. `t/` branches must name the branch's task; other non-orchestrator branches use `Task: none`.
- Review branches (`r/<REV-id>`, `Task: none`) name no lease, so the gate takes it from the PR form's `lease:` field (digits or `LSE-` + digits). It asks `/internal/leases/verify` with the PR author as holder and accepts the lease only when its `reserved_ids` include the branch's `REV-` ID; the lease's kind then selects the path rule. No lease in the form, another person's lease, or a lease that did not reserve that ID is `no-lease` (update 2026-12-12).
- Maintainer (`m/`) titles are free; orchestrator titles must name the branch run ID.
- Path globs for findings and reviews are narrowed to the PR's own `FND-`/`REV-` IDs. Deleting `.md` records is refused in record PRs.
- Platform paths = root files + `policy/paths.yaml` `platform` + REQ-701's `proofs/**/lakefile*`, `lean-toolchain`, `flake.*`. `tasks/`, `leads/`, `baseline/` and `orchestrator/**` branches are approval-gated (REQ-755).
- Binary detection uses an extension list unless the caller supplies `binary`. Images (`policy/paths.yaml` `image_types`) are only allowed under `explainer/`.
- REQ-1218 runs on PR titles, bodies and commit messages, not on file contents (mentions in committed files do not notify). Only `issues` and `pull` URLs of upstream orgs are rejected, as the text says.
- Update 2026-12-12 (owner decision, issue 1132): no lease-free graph curation. The trailer check no longer accepts `Task: none` on a `t/` branch from a T2 or T3 author (`leaseFreeGraphCuration` is gone from `checkPr` and `checkCommits`), and the gate no longer skips the lease check for a `graph-curation` deliverable whose lease the Task API reports as not valid for a T2+ author. That exemption let a PR pass on someone else's (or an expired) graph-curation lease number. A graph-curation PR now needs the author's own valid lease like every other `t/` PR; otherwise it fails and closes with `no-lease`. The routes are a graph-curation lease, or a `p/` proposal that adds a graph-curation task. Protocol wording: `docs/drafts/protocol-0.3.4-graph-curation.md`.
