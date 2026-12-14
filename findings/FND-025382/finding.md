---
id: "FND-025382"
type: "finding"
title: "bdk-dev FileStateStore mark_exhausted skips the key lock, so a concurrent reserve can undo the exhaustion"
summary: "In bdk-dev's FileStateStore, mark_exhausted writes without the key's lock, through the temporary file reserve also uses. A reserve that read next=n before the mark writes next=n+1 after the mark returned Ok, so the key is no longer exhausted. Overlapping writes can corrupt the state."
authors: [23396902]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-903156"
lease: "LSE-029696"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "policy/severity.yaml low: a deviation with no plausible path to a broken property on its own. Counters stay monotonic, so the race alone reuses no one-time key; it only loses an operator's exhaustion, which matters when the key was being exhausted because its state was in doubt (for example after a suspected rollback), and it needs two processes acting on one key at once."
claim: "In shrincsnet/bdk-dev at 88a2202a, src/shrincs/state.rs: FileStateStore::reserve (lines 326-346) takes the key's lock, reads next=n, computes the following state and writes it. FileStateStore::mark_exhausted (lines 348-351) writes exhausted without taking the lock ('Deliberately ignores the lock: exhausting a key is always safe'). Both write through write() (lines 293-307), which uses the same {key}.tmp path, then renames it over {key}.state. If mark_exhausted runs after a concurrent reserve has read next=n and before that reserve writes, the reserve then writes next=n+1 over the exhausted state. mark_exhausted has already returned Ok, and later reservations continue at n+1. If the two writes overlap on the shared temporary file, which File::create truncates and both write from offset 0, the state can end as a mix such as 'next=6\\nd\\n', which read() reports as Corrupt. That outcome fails safe. Taking the lock in mark_exhausted, waiting for it or failing, would remove both outcomes."
targets:
  - "COD-net-wallet-file-store-test"
assumptions:
  - "Static reading of src/shrincs/state.rs at 88a2202a; two processes (or two store handles) act on the same key at once, one reserving and one marking it exhausted. Nothing compiled or run."
evidence: "src/shrincs/state.rs lines 293-307 (write: File::create on {key}.tmp, write_all, sync_all, rename, directory sync), 326-346 (reserve under lock: read, compute, write), 348-351 (mark_exhausted: write without lock, with the comment that exhausting is always safe), and the module documentation (lines 1-20) describing mark_exhausted as the safe way to stop stateful signing when in doubt."
finder_confidence: 0.85
prior_art: "Records on this store cover durability ordering, the read-error lock path, empty locks, recovery after a lock, file names and permissions; none covers mark_exhausted ignoring the lock or its race with reserve."
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "293-351"
    symbol: "FileStateStore::write, reserve, mark_exhausted"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L293-L351"
links:
  - type: "about"
    target: "COD-net-wallet-file-store-test"
  - type: "cites"
    target: "PIN-R1-net-wallet"
---

## What the text says

In the wallet's file store, a reservation takes the key's lock, reads the stored counter, then writes the next value.
Marking a key exhausted writes "exhausted" without taking the lock, and a comment says that is always safe. Both
writes go through the same temporary file, which is then renamed over the state file.

## The issue

If a key is marked exhausted while a reservation is between its read and its write, the reservation then writes the next
counter over "exhausted". The mark reported success, but the key is no longer exhausted. Overlapping writes to the
shared temporary file can also leave a mixed, unreadable state.

## Does it matter

Counters still only increase, so this race alone reuses no key. It does defeat the operator's way to stop stateful
signing when a key's state is in doubt.

## What would fix it

Take the key's lock in mark_exhausted, waiting for it or failing, as reservations do.

## Words I introduce

None.

## Details

- Lost exhaustion, step by step: reserve locks and reads `next=5`; mark_exhausted writes `exhausted` and returns `Ok`;
  reserve writes `next=6` and returns 5; the next reserve returns 6.
- Corruption: `File::create` on `{key}.tmp` truncates and both writers start at offset 0, so "exhausted\n" followed by
  "next=6\n" leaves "next=6\nd\n". `read` reports that as Corrupt, an error and never a reset, so this outcome fails
  safe.
