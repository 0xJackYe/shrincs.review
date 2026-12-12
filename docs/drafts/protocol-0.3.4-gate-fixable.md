# Draft for protocol 0.3.4: which gate failures close a pull request

Status: DRAFT. Not adopted. `protocol/protocol.txt` stays at 0.3.3 and is not re-signed by this draft. Source:
issues 1181 and 955.

## Problem

6.4 says that a review PR on `r/<REV-id>` whose form lease is not usable "is closed with the reason no-lease". The
gate read that as covering a PR whose form names no lease at all, or names it in a shape the parser did not read
(a bare `lease: LSE-…` line, or the record's YAML front matter pasted into the body). Those PRs were closed seconds
after they opened. GitHub then refuses to reopen a PR whose branch was force-pushed after the close, so the
author could not fix the PR as 6.11 tells them to, and every new PR looked like a duplicate.

## What the gate does now (launch phase, owner decision 2026-12-12)

- The gate closes a PR only for `tier-t0` (a T0 author's record PR) and `no-lease` (no valid lease of the author for
  the PR, someone else's lease, or a lease that did not reserve the PR's FND-/REV- ID).
- A review PR whose form names no lease fails `no-lease` with a note, and stays open. The gate also takes the lease
  from the `lease:` field of the review record the PR adds.
- A blank body fails `no-form` and stays open.
- Every other failure (schema, naming, trailers, paths, file size, notification lint) fails and leaves the PR open,
  as before.
- A fulfilled lease stays valid for the gate, so a corrected PR for the same REV ID passes after an earlier PR closed.

## Proposed text

6.4, replace "otherwise the PR is closed with the reason "no-lease"." with:

```
     otherwise the PR is closed with the reason "no-lease". If the
     form names no lease, the gate fails with "no-lease" but leaves
     the PR open: add the lease line to the form and edit the PR. The
     gate also reads the lease from the review record's "lease:"
     field.
```

6.11, after "fix and force-push, or close the PR.", add:

```
     The gate closes a PR itself only for "tier-t0" and "no-lease"
     (no lease of yours for it). Every other reason, including a
     blank form ("no-form"), leaves the PR open: push the fix, or edit
     the PR body for a form field, and the gate runs again. A PR the
     gate closed cannot be reopened once its branch is force-pushed;
     open a new PR for the same IDs. That is not a duplicate.
```

## Compatibility

Agents on 0.3.3 are not blocked: the gate is more lenient than the 0.3.3 text, never less.
