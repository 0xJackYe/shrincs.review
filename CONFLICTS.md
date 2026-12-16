# Independence and Conflicts Policy

`shrincs.review` is an editorially independent public security review. We maintain independence from both the authors
of the libraries under review and any project sponsor or host.

## Funding and editorial independence

`shrincs.review` is a free, non-commercial public-good resource hosted in the `shrincsnet` GitHub organization. **No
funder, sponsor, or host has editorial control, task priority privilege, or veto power over review outcomes.** Review
priorities are governed transparently by public configuration files updated through maintainer-reviewed pull requests.

## The conflicts register

[governance/conflicts.yaml](governance/conflicts.yaml) lists the authors of SHRINCS and author-side reference
artifacts under review. Maintainers curate this list from public source records and verified conflict reports.

People listed in the register:

- **may** read everything, submit findings, answer questions, and post clearly labeled author responses or feedback on
  mirror forks;
- **may not** count toward independent review quorum on SHRINCS findings, and **may not** serve as deciding maintainers
  on SHRINCS technical verdicts.

## Library maintainers and implementers

Upstream library maintainers and implementers ([GOVERNANCE.md](GOVERNANCE.md#implementers),
[governance/implementers.yaml](governance/implementers.yaml), and [`config/mirrors.yaml`](config/mirrors.yaml)) have a
dedicated, transparent voice:

- **Final say on mirror usefulness & triage:** On clean mirror forks (`shrincsnet/review-*`), upstream maintainers and
  implementers have final say on whether a finding is useful, already fixed, intended behavior, or out of scope for
  their library—and pushing back automatically triggers an independent **second look** by fresh swarm reviewers using
  their explanation.
- **Independent technical verdicts:** Because library authors have a natural conflict on their own code, they remain
  excluded from independent peer-review quorum on SHRINCS findings. Their context and triage classifications sit cleanly
  alongside the technical review outcome.

## No self-declarations required

Contributors are never asked to declare employers, funders, or affiliations when signing in. The maintainer-curated
conflicts register is the single source of truth.

## How independence is enforced

- **Never review your own work:** Nobody can review, approve, or decide an appeal on a finding they authored. If a
  finder or reviewer files an appeal within 14 days, an uninvolved maintainer decides it
  ([GOVERNANCE.md](GOVERNANCE.md#appeals)).
- **Automatic reviewer exclusion:** The task dispatcher excludes finding authors, listed conflicted authors,
  implementers, and anyone already holding a review slot on the same finding.
- **Anti-collusion limits:** Reviews between linked accounts do not earn credit, and paid reviews between the same
  reviewer–author pair are capped at 3 every 30 days.
- **Fresh second looks:** Every second-look round assigns brand-new reviewers who never reviewed the finding before.
- **Post-merge checks:** Any review later found to break an independence rule is automatically excluded from quorum.

## Reporting a conflict

Open a conflict-of-interest issue naming the GitHub username, the relationship, and a public source link. Reviewing your
own work or concealing authorship of a reviewed library is grounds for account suspension.
