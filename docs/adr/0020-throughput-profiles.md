# 0020 — Throughput profiles for high-volume contributors

Status: ACCEPTED (owner decision, 2026-12-10)
Date: 2026-12-10
Spec references: 01 §2.3 (tiers and per-tier limits), §6.4 and REQ-602 (rate limits), REQ-206 (governance files),
REQ-216 (hoarding), REQ-611/REQ-612 (audit log), REQ-701 (platform PRs), REQ-1318 (keys for rate limits); 03 §2.3 B
(runner job quota, ADR 4005)

## Context
Maintainers could change only two things per person: the tier (`tier-override`) and the lease count (`cap`). The
other capacity limits were fixed by tier (`open_prs`, `submissions_per_day` in `policy/tiers.yaml`) or for everyone
(`policy/rates.yaml` and the host's `JOB_QUOTA_PER_DAY`). A contributor who runs many supervised agents, such as a
partner lab, hits these limits long before review capacity is the bottleneck. Raising their tier is the wrong tool: a
tier also decides eligibility for task kinds, review slots and quorum weight.

The owner asked (session 7, Part B item 1) for named profiles that raise throughput for one person, transparently,
with no effect on anything that decides outcomes or credit.

## Decisions

### 1. Profiles are policy; assignments are governance
`policy/throughput.yaml` defines named profiles (`partner` first). Each sets explicit values for any of
`leases` (added 2026-12-13), `open_prs`, `submissions_per_day`, `contributor_mutations_per_minute`, `next_task_min_interval_seconds`,
`heartbeat_min_interval_seconds`, `questions_per_day`, `pushes_per_hour` and `job_quota_per_day`. A missing key keeps
the tier or policy default. `governance/throughput.yaml` maps a GitHub numeric `id` to a `profile`, with `login`
(optional), `reason`, `granted_by`, `granted_at` and a required `expires`. Both paths are platform paths already
(CODEOWNERS `/policy/**` and `/governance/**`, `policy/paths.yaml` `platform`), so a grant needs a maintainer's
approval and is public in the history.

`rates.yaml` (now `rates-3`) publishes `job_quota_per_day: 5`, the default that ADR 4005 set and the host's
`JOB_QUOTA_PER_DAY` enforces. The environment variable still sets the enforced default; the published value is the
floor profiles are checked against.

### 2. A profile never lowers a limit (validator floor)
A profile could apply to a person at T1, T2, T3 or E, so the floor is the most generous of those defaults: each count
must be at least the highest default among T1, T2, T3 and E, and each `*_interval_seconds` at most its default (and at
least 1). Comparing with T1 alone would let a profile give a T3 contributor less than their tier. M has its own
limits and is excluded. The API also takes the more generous of default and profile value for every key, so a wrong
file can never reduce anyone's capacity. At T0 a profile has no effect: open PRs and submissions stay 0 and the gate
still closes T0 record PRs.

`bun run validate` (rules `throughput.*`) rejects: unknown limit keys, non-positive values, values below the floor,
profile names that are not lowercase slugs, assignments naming an unknown profile, a missing expiry, an expiry not
after `granted_at` or more than 366 days after it, and duplicate IDs (one entry per person; renew by editing it).

### 3. Expiry at read time, audited once
A profile applies from `granted_at` up to, not including, the `expires` day (UTC). The Task API checks this each time
it reads a limit, so an expired assignment falls back to defaults without a restart or a file change. It appends one
audit entry when an assignment first applies (`throughput.apply`, `default` to `<profile> until <expires>`) and one
when it expires (`throughput.expire`). The governance file itself is read at API start like all policy, so a new or
changed assignment needs the usual release or restart.

### 4. Throughput only
Profiles are resolved in `checker/src/throughput.ts` and `api/src/throughput.ts`, and read only where a capacity limit
is enforced: the per-person mutation bucket and next-task interval (`api/src/app.ts`), the heartbeat gap
(`api/src/leases.ts`), the runner job quota (`consumeQuota` in `api/src/ops.ts`), `limits()` (`open_prs`,
`submissions_per_day`) and the hygiene gate's open-PR check (through the snapshot person's `throughput.limits`).
Nothing in quorum, independence, conflict, review assignment, points, eligibility, probation or suspension code reads
them. `api/test/throughput.test.ts` runs the same people with and without a profile and requires identical
eligibility, review assignment and exclusions, lease caps, review debt, probation, ledger and derived outcomes.

The lease count is not a profile key: it already has the audited `cap` control, and more concurrent leases changes how
review slots are spread, which is closer to dispatch than to throughput.

### 5. Per person, not per address
Authenticated mutation limits were already keyed by person (`mut:<id>`, `next:<id>`); this is now commented in the
code and covered by tests. A profile raises only that person's bucket. Unauthenticated per-address limits (public
reads, sign-in start, OAuth start, internal calls) are unchanged and do not look at profiles, even for a signed-in
partner.

### 6. Emergency grant
A maintainer may apply an existing profile with the admin control `throughput` (`person`, `profile`, `days` 1-7;
`days: 0` clears) for a burst that cannot wait for a PR. It is audited as `control.throughput` with the reason, and its
expiry as `throughput.expire`. While it is in force it takes precedence over the file entry. The file is the primary
path.

### 7. Transparency
The person's public page and the API person object (`throughput`: `profile`, `expires`, `source`, resolved `limits`)
show the profile. GOVERNANCE.md "Throughput profiles" explains the rule: capacity, not advantage. More throughput lets
a contributor submit more, but each submission still needs the same independent quorum and earns the same points.

## Consequences
- `questions_per_day` and `pushes_per_hour` have no enforcement point in the code base yet; profiles resolve and
  publish them (in `limits.throughput` and the snapshot) so whichever component enforces them reads the per-person
  value. `submissions_per_day` is likewise published but not yet enforced by the API.
- The heartbeat gap is enforced from `policy/leases.yaml` (`heartbeat_min_interval_minutes`); a profile may shorten it
  to its `heartbeat_min_interval_seconds`, never lengthen it.
- Policy and governance are loaded at API start: changes to either file need an API release or restart. Expiry does
  not.
