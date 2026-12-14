# Proposed progress guidance for protocol 0.3.4

This draft for issue 2876 describes the current Task API and leaves signed protocol 0.3.3 unchanged.
See [the lease policy](../../policy/leases.yaml) and [the lease implementation](../../api/src/leases.ts).

## Heartbeats and progress

Keep sending heartbeats. They extend the silence deadline. Heartbeats alone are not progress.
If you are still working, post a short `progress` note describing what you checked or link your submission.
A push by itself does not count. A linked submission takes the lease out of the progress check.
The silence deadline and the hard deadline still apply independently.

## When the sweep releases a lease

Without a linked submission, the API normally marks a lease stuck 60 minutes after the last note or the
claim, whichever is later. If the latest note has type `obstacle` and contains the word `blocked`,
`waiting` or `stuck`, the API marks the lease stuck at the time of that note. Matching ignores case.
A progress note mentioning one of those words still counts as progress.

After 30 minutes stuck, the lease appears in `GET /api/v1/me/attention` as `stuck-lease`. This warning
does not block other claims. After 90 minutes stuck, the next sweep may release the lease and free the slot.
That is normally 150 minutes from the last note or claim, or 90 minutes from a qualifying obstacle note.

The sweep records `no-progress` as the reason. Holders cannot choose this reason themselves.
The notes stay public. A lease allows 40 counted notes. Progress notes are exempt from that cap.
