---
id: "FND-028622"
type: "finding"
title: "FileStateStore lock claim omits its single-filesystem scope"
summary: "FileStateStore docs say its per-key lock excludes concurrent signers, but the lock is only an O_EXCL file create: it excludes only signers sharing one coherent filesystem view, not two hosts sharing a volume or an incoherent NFS mount."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "224-237"
    symbol: "FileStateStore documentation"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L224-L237"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "260-273"
    symbol: "FileStateStore::lock"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L260-L273"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "293-346"
    symbol: "FileStateStore::write; FileStateStore::reserve"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L293-L346"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2985-2998"
    symbol: "On Managing State"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2985-L2998"
links:
  - type: "about"
    target: "COD-net-wallet-file-state"
  - type: "about"
    target: "SPC-on-managing-state"
  - type: "cites"
    target: "FND-000964"
finding_type: "docs"
claim: "Under the condition that two signer hosts share one state directory through a non-cluster filesystem mounted on both, or through an NFS mount whose create-exclusive and cache-coherence semantics do not give one coherent view, both can pass FileStateStore::lock, read the same next counter, and both return it, contrary to the unqualified documentation that a lock file per key excludes concurrent signers. The lock is only OpenOptions create_new on a per-key path, and the rollback warning beside it covers backup, copy and cloud sync but not concurrent shared mounting."
targets: ["COD-net-wallet-file-state", "SPC-on-managing-state"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a deviation with no plausible path to a broken property under the documented single-host use, and a defence-in-depth documentation fix. The hazard needs an operator to share the state directory between hosts, which the adjacent never-copy warning partly discourages; but shared mounting is not copying, and the unqualified lock sentence invites exactly that reading. Counter reuse would be serious, yet it requires the extra shared-mount precondition, so this is not medium."
assumptions:
  - "Two hosts mount the same volume or export without cluster-filesystem coherence, or NFS client caching delays lock-file visibility."
  - "Both signers use the same key and state directory and reserve concurrently."
evidence: "Static reading of PIN-R1-net-wallet src/shrincs/state.rs at 88a2202a87c4cce92db474c5c0c4997ada2d4cab (blob f9e0144abb497ceb82b04d9596745247731502e6): L227-228 states the lock excludes concurrent signers; L230-237 warns about snapshot, backup, copy and cloud sync, not shared mounting; L264-273 implements the lock as create_new(true) on the per-key .lock path with AlreadyExists mapped to Locked; L326-346 reserve locks, reads next, writes the successor via a fixed per-key .tmp path (L293-308), and returns the counter. SHRINCS.md L2988-2991 forbids backing up, restoring, exporting or importing counters and concurrent signing. No code was run."
finder_confidence: 0.9
prior_art: "Searched merged findings and graveyard for FileStateStore lock, O_EXCL, create_new and NFS. FND-000964 and FND-001208 cover mark_exhausted skipping the lock on one filesystem; FND-000160 covers backup-directory layout; FND-000264 covers plain-file storage. None reports the shared-mount or NFS scope of the lock claim. This task is LEAD-auto-GRV-004111-1."
task: "TASK-905391"
lease: "LSE-033730"
follow_ups: []
---

# FileStateStore lock claim omits its single-filesystem scope

## What the text says

The wallet state store documentation says a lock file per key excludes
concurrent signers (src/shrincs/state.rs lines 227-228). Beside it, a
warning covers snapshots, backups, copying and cloud sync (lines
230-237). The lock is only an exclusive create of a per-key lock file
(lines 264-273).

## The issue

Yes, the scope should be stated. Exclusive create only excludes signers
sharing one coherent view of the directory. Two hosts mounting one volume
without a cluster filesystem, or an NFS mount with incoherent caching,
can both create the lock, read the same counter, and both return it.
Shared mounting is not named in the adjacent warning, and it is not
copying, so an operator can satisfy never-copy while split-brain signing.

## Does it matter

On one filesystem the lock works. The risk is redundant signer hosts over
shared storage believing the unqualified sentence and reusing one-time
leaves, which breaks the scheme.

## What would fix it

Qualify the sentence: the lock excludes concurrent signers only on a
single coherent filesystem, the directory must not be shared between
hosts by mounting or NFS, and multi-host signing needs real mutual
exclusion.

## Words I introduce

None.

---

## Detailed trace


# FileStateStore lock claim omits its single-filesystem scope

## What the text says

`FileStateStore` documentation says a lock file per key excludes concurrent
signers (src/shrincs/state.rs L227-228, PIN-R1-net-wallet). The warning
beside it says the store is not rollback-resistant: a filesystem can be
restored from a snapshot or backup, copied to another machine, or
synchronized by a cloud client, so the directory must be excluded from
backups and never copied (L230-237). The lock itself is an exclusive create
of the per-key `.lock` path: `create_new(true)`, with `AlreadyExists`
reported as locked (L264-273). `reserve` takes that lock, reads the stored
counter, writes its successor, and returns the counter (L326-346).

## The issue

Yes, the documentation should state the scope. An exclusive file create
only excludes signers that share one coherent view of the directory. It
does nothing between two hosts that mount one block volume with a
non-cluster filesystem, where each host has its own cached metadata and
both creates can succeed. On NFS, whether exclusive create and the
subsequent read see the other host's files depends on protocol version,
mount options and client caching, so the guarantee is deployment-dependent
rather than a property of the store. In either case both signers can read
`next=N`, both write `next=N+1` through the same fixed `.tmp` name
(L293-308), and both return counter `N` for different messages: one-time
leaf reuse, which SHRINCS.md L2988-2991 forbids along with concurrent
signing. Shared mounting is also not covered by the adjacent warning,
which names backup, copy and cloud sync; an operator can read never-copy
as satisfied while two machines mount the same directory.

## Does it matter

It matters as documentation, not as a single-host bug. On one coherent
filesystem the lock works as claimed, and FND-000964 already covers the
separate `mark_exhausted` lock bypass. The risk is an operator deploying
redundant signer hosts over shared storage, believing the lock sentence,
and silently reusing counters. That is a plausible deployment for a wallet
service and exactly the split-brain shape state guidance warns about.

## What would fix it

Qualify the lock sentence next to the rollback warning: the lock excludes
concurrent signers only on a single host, or more precisely only where all
signers share one coherent filesystem view with atomic exclusive create;
the directory must not be shared between hosts by mounting, NFS or any
other mechanism, and multi-host signing needs a store with real mutual
exclusion and rollback resistance.

## Words I introduce

None.
