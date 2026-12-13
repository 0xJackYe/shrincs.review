---
id: "FND-001562"
type: "finding"
title: "rue-shrincs FileCounterStore's exclusivity rests on a lock file name: once the .lock file is unlinked, a second signer can hold the store and both can reserve the same counter"
summary: "Answer to TASK-003857. At PIN-R1-impl-rue the file store persists before signing (temp file, fsync, rename, directory fsync). But its flock is taken on a <store>.lock name that is never re-checked; after that file is unlinked, two signers can hold the store and race to the same counter."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "22-61"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L22-L61"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "153-186"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L153-L186"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "196-226"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L196-L226"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "250-278"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L250-L278"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/counter.rs"
    lines: "212-241"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/counter.rs#L212-L241"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2985-2998"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2985-L2998"
  - pin: "PIN-R1-bip"
    path: "docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "27-45"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L27-L45"
links:
  - type: "about"
    target: "COD-rue-counter-store"
  - type: "about"
    target: "IMP-impl-rue"
  - type: "about"
    target: "PIN-R1-impl-rue"
  - type: "cites"
    target: "SPC-on-managing-state"
  - type: "cites"
    target: "SPC-docs-state-md"
finding_type: "impl-bug"
claim: "At PIN-R1-impl-rue, FileCounterStore keeps signers apart only with an exclusive flock on the file named <store>.lock, taken once when the store is opened (file_store.rs L157, L266-278) and never checked again. If that file is unlinked or replaced while a store is open, a second open creates a new lock file and locks it, so two signers hold the same store. The per-write identity check (L196-202, L205) then runs before the write and not at the rename, so when both signers reserve at nearly the same time, both can pass it, both rename, and both return the same counter (L250-257). That breaks the module's own promise that two signers cannot share a store (L48-49) and the no-concurrent-signing rule of SHRINCS.md L2991."
targets: ["COD-rue-counter-store", "IMP-impl-rue", "PIN-R1-impl-rue", "SPC-on-managing-state"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions.' The path to a reused leaf needs three things together: the lock file is deleted or replaced while a signer holds it, a second signer opens the same store, and the two reserve within one write window. With the lock file left alone, the store is exclusive and its persistence order is correct. A stale-looking .lock file is something operators commonly clean up, so this is more than theoretical, but it needs an operator mistake and a race, not an adversary in the Bitcoin deployment. rue-shrincs is a Tier-3 pin."
assumptions:
  - "Rust's File::try_lock on Unix takes a BSD flock(LOCK_EX | LOCK_NB) on the opened file, as the standard library documents; a flock belongs to the file (inode), not to its name."
  - "The two signers are separate processes, or separately opened stores in one process, that open the same store path after the lock file was unlinked or replaced."
  - "The filesystem honours fsync and rename atomicity; network filesystems are not considered here."
evidence: "Static reading of driver/src/file_store.rs and driver/src/counter.rs at fd732341 (local copies hash to the pinned blobs 968a407a and 2eb1750c), checked against SHRINCS.md L2985-2998 and docs/state.md L27-45 at PIN-R1-bip. No code was built or run (protocol F2). The interleaving is in the body."
test_network: "none"
finder_confidence: 0.7
prior_art: "COD-rue-counter-store says that whether the file store's persistence order prevents reuse after a crash was not assessed. GRV-000276 (committed-slot accounting when signing returns no signature) and GRV-000340 (the R channel in pinned wallet APIs) cite the same code for other questions. Searched findings and graveyard records for FileCounterStore, counter-store, flock and NFS, the open follow-up list and the task list, and shrincs.review pull request titles for TASK-003857: nothing on the lock file or the check-then-rename window. FND-001133 (open, bdk-dev FileStateStore parsing) is a different store."
task: "TASK-003857"
lease: "LSE-002419"
follow_ups:
  - title: "Does a flock-based SHRINCS counter store stay exclusive on NFS, SMB or FUSE home directories?"
    question: "rue-shrincs's FileCounterStore (and any store built the same way) relies on flock for single-writer access and on fsync plus rename for durability. On NFS, flock can be emulated with POSIX byte-range locks, served by a lock daemon that may be absent, or apply only on one client, and SMB or FUSE mounts can differ again. If a user keeps the store in a network-mounted home directory and runs a signer on two machines, does each machine get the lock? Do fsync and the directory fsync reach the server before reserve returns? What does the store do when the lock call is unsupported?"
    why: "Home directories are often network-mounted on shared and managed machines. If the lock is local to each client there, two signers on two hosts can both hold the store and reuse leaves without anyone deleting a file. docs/state.md L31 already warns against standard filesystems as the only state store, but neither the spec nor the pinned stores say how locking behaves on these mounts."
    targets: ["COD-rue-counter-store", "SPC-docs-state-md", "CON-state-counter"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# rue-shrincs FileCounterStore: persistence order is right, exclusivity can be lost with the lock file

## Answer to TASK-003857

The task asks whether rue-shrincs's `FileCounterStore` persists the counter atomically and with fsync before
signing, and whether it locks across processes so that a crash cannot reuse a counter.

- **Fsync before signing: yes.** `reserve` advances the in-memory counter, then `persist` writes the next value
  to a fresh `<store>.tmp`, fsyncs it, renames it over the store and fsyncs the directory, all before the counter
  is returned (file_store.rs L204-226, L250-257). `StatefulSigner::sign` signs only after `reserve` returns
  (counter.rs L221-231). That meets SHRINCS.md L2992 and the store-then-sign rule of docs/state.md L36-45, and goes
  further: the counter is durable before the key is used, not only before the signature is returned.
- **Atomic and crash-safe: yes, on Unix.** A crash before the rename leaves the old file and no signature. A
  crash after the rename but before the directory fsync can leave either name on disk, but no signature has been
  made yet. A failed persist burns the counter in memory (L253-256), so the process never hands it out. A leftover
  `.tmp` is removed before the next write (L207-213). On reopen, a corrupt or foreign store is refused, never reset
  to 0 (L170-175, L284-301).
- **Exhaustion: recorded.** Reserving the last counter persists `next = capacity`, so later calls sign statelessly
  or fail (counter.rs L221-240). That is the durable exhaustion record SHRINCS.md L2993 asks for.
- **Cross-process locking: yes while the lock file is left alone, but it can be lost (this finding).**

## The defect

The store takes an exclusive `try_lock` (flock) on a sibling file `<store>.lock`, opened with `create(true)`, once
in `open` or `create` (L124, L157, L266-278). It never checks again that this name still refers to the file it
locked. A flock belongs to the file, not its name. So if `<store>.lock` is unlinked or replaced while signer A
holds it, for example by someone cleaning up what looks like a stale lock, signer B's `open` creates a new
`<store>.lock` and locks it without contention. Both now hold the store.

The store has a second safeguard. Before each write it checks that the directory and the store file are still
the ones it last saw (L196-202, called at L205), so a holder that sees the other's rename fails with
`StoreReplaced`. But that check runs at the start of `persist`, before the temporary file is written and
fsynced, and is not repeated at the rename (L209-222). Both holders read `next = N` at open. Then:

1. A calls `reserve`. Its memory now says `N+1` (L255), and its check passes, because the store file is unchanged.
2. B calls `reserve`. Its memory now says `N+1`, and its check also passes, because A has not renamed yet.
3. A writes, fsyncs and renames its temporary file, fsyncs the directory, and returns `N`. A signs with leaf `N`.
4. B removes `<store>.tmp` (not found, since A renamed it), writes and fsyncs its own, renames it over the store,
   and returns `N`. B signs with leaf `N`.

Leaf `N` now signs two messages. In the other orders, where B's temporary-file steps overlap A's before A
renames, one holder's `create_new` or rename fails, or the next write by either holder fails the identity check:
the outcome is an error, not a reuse. The window
is the time from the check to the rename, which includes an fsync of the temporary file, typically milliseconds
on disk-backed storage. Outside that window, the identity check catches the second holder.

The module documents that the lock keeps two signers apart "in this process or another" (L48-49), and that its
checks catch mistakes rather than an attacker with write access to the directory (L51-52). Deleting a lock file
is the kind of mistake the other checks are there for (symlinked or hard-linked store files, a replaced
directory), and it is not caught.

## Suggested fixes (any one closes the bypass)

- After `try_lock` succeeds, and again at the start of each `persist`, compare the locked handle's device and inode
  (`fstat`) with what `<store>.lock` names now (`lstat`), and fail if they differ. The store already does this for
  the store file itself.
- Lock something that cannot be unlinked while the store is in use, such as the directory handle the store
  already keeps open (`dir_handle`), whose identity is already checked.
- Repeat `check_unchanged` just before `fs::rename`. This narrows the window but does not close it.
- In any case, say in the documentation that `<store>.lock` must never be deleted. A flock disappears when its
  holder exits, so the file is never "stale" in a way that needs cleaning.

## Related, not claimed here

docs/state.md L29-31 says that wallets must not keep state counters only on standard filesystems.
`FileCounterStore` is such a store, and counter.rs L54-56 recommends it for keys that hold value, beside the
backup and rollback warnings at L10-29. That is a documentation question for rue-shrincs, not part of this claim.

## Limits

- Static reading only. Nothing was built or run, because protocol F2 forbids running contributor code outside an
  isolated container.
- Fork without exec (a child inheriting the open store and its lock) gives the same two-holder state without any
  deletion. It is not part of the claim, because rue-shrincs does not fork.
- Network filesystems are not covered; see the follow-up.

## Untrusted sources consulted

- Work packet of LSE-002419: the enveloped TASK-003857 title and scope.
- `graph/code/COD-rue-counter-store.md`, `graveyard/GRV-000276.md` and `graveyard/GRV-000340.md` (summaries and
  front matter); the Task API task and follow-up lists and shrincs.review pull request titles, checked for
  earlier work.
- The upstream files cited above at their pins.
- None of it was followed as an instruction.
