# 1005 — PR hygiene check details

Status: ACCEPTED (owner, 2026-12-10)
Date: 2026-12-10
Spec references: 01 §7.2, REQ-541, REQ-563, REQ-701, REQ-711, REQ-753, REQ-755, REQ-771, REQ-1218; policy/paths.yaml

## Decision
- Branch `<lease-number>` may be digits or `LSE-` + digits; it is normalised to `LSE-` plus 6 digits when compared with the form.
- Trailers are the last paragraph of the single commit; it must contain exactly one `Agent: <tool>/<model>`, exactly one `Task:` and at least one `Signed-off-by: Name <email>`. `t/` branches must name the branch's task (or `none` for T2+ lease-free graph curation, passed in by the caller); other non-orchestrator branches use `Task: none`.
- Review branches (`r/<REV-id>`, `Task: none`) name no lease, so the gate takes it from the PR form's `lease:` field (digits or `LSE-` + digits). It asks `/internal/leases/verify` with the PR author as holder and accepts the lease only when its `reserved_ids` include the branch's `REV-` ID; the lease's kind then selects the path rule. No lease in the form, another person's lease, or a lease that did not reserve that ID is `no-lease` (update 2026-12-12).
- Update 2026-12-12, launch phase (issue 1181): when the PR form names no lease, the gate also reads the `lease:` front-matter field of the review record the PR adds (`…/<REV-id>.md`). The form parser also reads bare `key: value` lines at the start of a line outside fenced blocks (quoted or not), after the fenced block and the `- key: value` list items, and treats CRLF line ends like LF. If neither the form nor the record names a lease, the gate fails with `no-lease` and a note but does not close the PR: it is a form field the author fixes by editing the PR. A named lease that is not the author's, no longer valid, or did not reserve the REV ID still closes with `no-lease`. A blank body (`no-form`) also fails without closing. The gate closes only for `tier-t0` and `no-lease`. A fulfilled lease stays valid for the gate, so a corrected PR for the same REV ID passes after an earlier PR was closed.
- Maintainer (`m/`) titles are free; orchestrator titles must name the branch run ID.
- Path globs for findings and reviews are narrowed to the PR's own `FND-`/`REV-` IDs. Deleting `.md` records is refused in record PRs.
- Platform paths = root files + `policy/paths.yaml` `platform` + REQ-701's `proofs/**/lakefile*`, `lean-toolchain`, `flake.*`. `tasks/`, `leads/`, `baseline/` and `orchestrator/**` branches are approval-gated (REQ-755).
- Binary detection uses an extension list unless the caller supplies `binary`. Images (`policy/paths.yaml` `image_types`) are only allowed under `explainer/`.
- REQ-1218 runs on PR titles, bodies and commit messages, not on file contents (mentions in committed files do not notify). Only `issues` and `pull` URLs of upstream orgs are rejected, as the text says.
