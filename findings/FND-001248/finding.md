---
id: "FND-001248"
type: "finding"
title: "bdk-dev's FileStateStore fails on Windows: every state update returns an error after the state file has already been replaced, so registering a key reports failure and no stateful signature is returned there"
summary: "FileStateStore::write syncs the state directory by opening it as a file (state.rs L306). On Windows that open fails with access denied, after the rename. register errors but leaves next=0; reserve spends a counter, errors and keeps the key locked. No counter reuse; no compact signature on Windows."
authors: [289396684]
agent:
  tool: "claude-code"
  model: "claude-mythos-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "claude-opus-5-5"
      role: "read-only second reader: citation check of the draft against the pinned source"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "1-20"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L1-L20"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "54-80"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L54-L80"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "173-177"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L173-L177"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "185-201"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L185-L201"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "224-241"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L224-L241"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "251-273"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L251-L273"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "275-291"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L275-L291"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "293-308"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L293-L308"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "311-352"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L311-L352"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "363-372"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L363-L372"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "417-454"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L417-L454"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "64-74"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L64-L74"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "148-176"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L148-L176"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "236-269"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L236-L269"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "13"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L13"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "101-102"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L101-L102"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "19"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L19"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "139-145"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L139-L145"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "219-247"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L219-L247"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "269"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L269"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "287-297"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L287-L297"
  - pin: "PIN-R1-net-wallet"
    path: "examples/shrincs.rs"
    blob: "a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee"
    lines: "36-39"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/shrincs.rs#L36-L39"
links:
  - type: "about"
    target: "TASK-003310"
  - type: "about"
    target: "COD-net-wallet-file-state"
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "about"
    target: "CON-state-counter"
finding_type: "impl-bug"
claim: "Under the condition that the wallet pin is built for Windows and a SHRINCS key uses FileStateStore, the crate's only persistent StateStore, every call of FileStateStore::write returns an I/O error after it has already replaced the state file: to sync the directory the function opens it with File::open (src/shrincs/state.rs L306), and on Windows opening a directory that way fails with 'Access is denied' (os error 5). So register returns an error although it has written next=0 (L314-320), which makes ShrincsSigner::generate fail (src/shrincs/signer.rs L167-176) and a second attempt report AlreadyRegistered; reserve stores the next counter, returns an error and leaves the lock file behind (L326-346), so no stateful signature is returned and later calls report Locked; and mark_exhausted reports an error although it took effect (L348-351). This is contrary to the contract the module documents for the store (L9-15 and L54-80: register starts tracking a new key, reserve returns the counter after recording it), which names no platform limit; the store is built wherever the std feature is on (L173-177), and the example has a Unix-only branch for file permissions, so it expects to be built elsewhere too (examples/p2mr_signet.rs L143-144)."
targets: ["COD-net-wallet-file-state", "PIN-R1-net-wallet"]
claimed_severity: "low"
severity_argument: "Low row (policy/severity.yaml): 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' This is non-interoperability on one platform with no security effect. No counter is reused: a failed reserve has already stored the next counter and returns no counter, and the signer returns the error before it signs (src/shrincs/signer.rs L254-256), so the store fails closed. The in-scope class bitcoin-state-reuse (medium and up) does not apply, because no state is reused or rolled back. Not medium: no security margin is lost, and both wallet modules are marked experimental (src/shrincs/mod.rs L13, src/p2mr/mod.rs L19). Not informational: the effect on the stateful path is concrete and total on a mainstream platform. On Windows registering a key reports an error, and a registered key with a usable counter then signs nothing: the first attempt fails, permanently spends one compact signature and leaves a stale lock; later attempts report Locked until the lock file is removed manually, each removal buys one more failed attempt that spends another counter; the documented rule for removing the lock asks the user first to mark the key exhausted or to make sure that no signature was released (state.rs L190-196). Only keys with no state, or with exhausted state and no stale lock file, still sign, and only statelessly (state.rs L331-337). All of this follows by reading from the one measured fact; the wallet was not run on Windows. The crate's tests would show it (the file-store test at state.rs L417-454 runs exercise at L421, which unwraps its first register at L370), but CI runs them on Ubuntu only. The asker of TASK-003310 guessed medium: the kept lock after a completed rename is real on Windows, but durability is not lost silently and no counter is reused, so the low row fits."
assumptions:
  - "The wallet is built for a Windows target with the std feature. Nothing in the SHRINCS modules excludes that target; the wallet itself was not built here."
  - "The state directory is an ordinary directory on a local disk, opened through the Rust standard library, as FileStateStore::open sets it up (state.rs L251-258)."
  - "The behaviour of File::open on a directory is that of the Rust standard library on Windows (it does not pass the flag Windows needs to open a directory handle). It was observed with rustc 1.95.0 on Windows 11; other versions were not tried."
evidence: "Reading at the pin, and one run of my own program on Windows. The wallet was not built or run, and no network was used (test_network: none). Read at shrincsnet/bdk-dev 88a2202: src/shrincs/state.rs L1-20 (module contract), L54-80 (trait), L173-177 (the file store is compiled under the std feature only, with no platform condition), L185-201 (errors; the Locked text at L190-196), L224-241 (store documentation), L251-273 (open, lock), L293-308 (write: create and sync the temporary file L300-302, rename L304, open and sync the directory L306), L311-352 (register, reserve with the kept lock at L340-344, mark_exhausted), L363-372 and L417-454 (the file-store test and the helper it runs first); src/shrincs/signer.rs L148-176 (new and generate; register at L174) and L236-269 (sign_message: reserve at L254-256, then sign); src/shrincs/mod.rs L101-102; examples/p2mr_signet.rs L139-145 (Unix-only permission bits), L219-247 (init: saves the seeds at L237, then generate at L240-244) and L269 (spend opens the store); examples/shrincs.rs L36-39. CI at the same commit, read but not a pinned path: .github/workflows/cont_integration.yml L20-22 and L53-55 list ubuntu-latest and ubuntu-24.04-arm only. Run: evidence/dirsync.rs is my own program (it is not code from the pin). It performs the same standard-library steps as write, twice: create a temporary file, write, sync_all, rename over the state file, then File::open on the directory and sync_all. Built with rustc 1.95.0 and run on Windows 11 x86-64, an NTFS volume. Both updates print that the rename is done and the state file holds the new content, then return PermissionDenied, raw OS error 5, 'Access is denied.'; File::open on the directory alone returns the same error. The output is evidence/run.txt."
finder_confidence: 0.8
prior_art: "TASK-003310 asks this question; no answer to it is on main at 83eca081. It confirms a point that three merged coverage notes leave open. COV-LSE-000425 (mine, for TASK-000405) lists it under open questions as not checked, needing a sandboxed run. COV-LSE-000359 lists non-POSIX behaviour of the directory sync at L306 as not examined. COV-LSE-001176 assumes POSIX semantics and points to COV-LSE-000425 for the Windows directory-sync behaviour. None of them ran it or states the consequences as a finding. FND-000964 and FND-001133, merged on 2026-12-13 while this record was being written, each ask it as a follow-up question in their front matter and do not answer it. Checked on main: the titles and summaries of findings/ and graveyard/, and a search of every record that names FileStateStore for Windows, platform, portability and the directory sync (at fe6d391, and again for the records added up to 83eca081). FND-000264 and FND-000160 are about where state is stored; GRV-000137 and GRV-000002 are about ordering and restore; none is about a platform on which the store fails. Pull requests of this repository, open and closed, were searched by title and text on 2026-12-12 for Windows, platform, portability, directory, sync_all, the OS error text and File::open: none was about a platform on which the store fails. A second search of pull-request titles at 2026-12-13T02:36Z, just before submission, shows one: pull request 2475, opened at 02:31Z, whose title says that the store's write fails on Windows after the rename. I read its title only. This record was written independently and earlier: its lease was claimed and its id reserved at 2026-12-13T01:49Z, and the measurement is from 2026-12-12. Pull requests 1945, 1952, 1987 and 2008 concern mark_exhausted, the lock in register and a restored state directory; I read their titles only when I searched. Upstream, read 2026-12-12 and nothing written: the issue list of shrincsnet/bdk-dev holds dependency advisories and issue 15, which is about mark_exhausted racing reserve."
task: "TASK-003310"
lease: "LSE-002105"
---

# bdk-dev's FileStateStore fails on Windows: every state update returns an error after the state file has already been replaced, so registering a key reports failure and no stateful signature is returned there

Pin: `PIN-R1-net-wallet`, `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`. All line numbers are
at that commit. This finding answers `TASK-003310`. It is an implementation bug on one platform. No counter is
reused and nothing is forged.

It confirms a point that merged coverage left open. My own note `COV-LSE-000425` lists it under open questions as
"Not checked; it needs a sandboxed run", `COV-LSE-000359` lists the non-POSIX behaviour of the same line as not
examined, and `COV-LSE-001176` names non-POSIX storage as outside its model. This record is the check, with the
consequences worked out.

## Answer to the question

`TASK-003310` asks: where opening the state directory for `sync_all` fails (it names Windows among others), does
`FileStateStore` silently ignore the error, or does it keep the lock file after the rename has already succeeded?

- **The error is not ignored.** Both the open and the sync of the directory end in `?` (`src/shrincs/state.rs`
  L306), so `write` returns the error. This is its last step, after the rename at L304: the caller gets an error for
  an update whose state file is already in place.
- **The lock is kept by one of the three callers.** `reserve` keeps the lock file after any error from `write` and
  returns the error (L340-344). The key then answers `Locked` until a person removes the file. `register` releases
  its lock on the same error (its guard goes out of scope, L315-320), and `mark_exhausted` holds no lock (L348-351).
- **Windows: measured.** There the open of the directory fails on every call, so every update of every key takes
  this path. See "What was run".
- **The other cases the question names: not measured.** For a network mount or another filesystem on which
  opening or syncing a directory returns an error, the same outcomes follow by reading, because nothing in `write`
  or its callers depends on which error it is. I tested no such filesystem and name none on which it fails.

So durability is not lost silently, which is the first risk the task names. The second one is real on Windows: after
the rename has succeeded the reservation fails, the lock stays, and signing with that key stops.

## What the code does

`FileStateStore` keeps one small file per key in a directory (`src/shrincs/state.rs` L224-241). Every change of a
key's state goes through one function, `write` (L293-308):

1. create a temporary file, write the new state, `sync_all` it (L300-302);
2. rename it over the state file (L304);
3. open the directory with `File::open` and `sync_all` it, so that the rename is durable (L306).

Step 3 is correct on Unix systems. On Windows the standard library's `File::open` cannot open a directory: the call
returns `PermissionDenied`, OS error 5, "Access is denied." The `?` at L306 returns that error from `write`. By then
step 2 has already replaced the state file.

`write` has three callers (L311-352):

- **`register`** (L314-320) takes the lock, checks that the key is unknown, and calls `write(Next(0))`. On Windows
  the state file is created with `next=0`, `write` returns the error, the lock is released when `_lock` goes out of
  scope, and `register` returns the error.
- **`reserve`** (L326-346) takes the lock, reads the state and, for a registered key that is not yet exhausted,
  calls `write` with the following state. On Windows the state file is replaced, `write` returns the error, and the error branch at L340-344 keeps the lock file on
  purpose (its comment says that whether the update reached the disk is unknown) and returns the error. No counter
  is returned.
- **`mark_exhausted`** (L348-351) calls `write(Exhausted)`. On Windows the state file is replaced and the call
  returns the error.

## What follows for a user on Windows

This section is derived by reading the three callers, given the measured behaviour of `File::open` on a directory
(see "What was run"). The wallet itself was not run on Windows.

**Generating a key.** `ShrincsSigner::generate` registers the key (`src/shrincs/signer.rs` L167-176, the call at
L174) and so returns `SignError::State`. The key is nevertheless registered on disk. A second attempt with the same
seed and structure in the same state directory fails with `AlreadyRegistered` (`state.rs` L316-318); the documentation of `generate` says such a
failure means the seed is not fresh (`signer.rs` L166).

In the example `p2mr_signet`, `init` saves the seeds first (`examples/p2mr_signet.rs` L237) and then calls
`generate` (L240-244). On Windows `init` therefore ends with an error after both the seed file and the state file
exist, and a second `init` is refused because the directory already holds a wallet (L221-224). The example
`shrincs` calls `generate` at L39 and stops there; it creates a new temporary state directory in every run (L37),
so every run fails in the same way.

**Signing.** `sign_message` calls `reserve` and returns its error before signing (`signer.rs` L254-256). For a key
whose state file exists, the first attempt on Windows moves the state from `next=0` to `next=1`, leaves
`<key>.lock` in the directory, and returns an error. Every later attempt fails with `Locked` (`state.rs` L264-273).
The documentation of `Locked` says the lock may be removed manually only after marking the key exhausted or after
making sure no signature was released (`state.rs` L190-196). If the user removes it, the next attempt spends the next counter and
locks again.

So on Windows a registered key never produces a stateful signature. The first attempt, and each attempt made after
the lock file was removed manually, spends one compact signature for nothing; the attempts in between return
`Locked` and spend nothing. With the depth-16 key of both examples, 17 such rounds leave the state exhausted, and
the last of them leaves a lock file behind as well.

**What still works.** A key the store has no state for signs statelessly: `reserve` returns `Ok(None)` at `state.rs`
L332-334 before any write. A key whose state is already `exhausted` does the same at L337, provided no stale lock
file is present: `reserve` takes the lock first (L331), so a key that was exhausted through the failing path keeps
returning `Locked` until its lock file is removed manually. Reading the state (`state.rs` L275-291, L322-324) is not
affected. In the example, a spend through the ECC leaf does not reserve a counter (`examples/p2mr_signet.rs`
L288-290), so by reading that path is not affected either.

## Why no counter is reused

The failure is on the safe side. A failed `reserve` has stored the next state before it fails, and returns an
error, not a counter. The signer does not sign after an error (`signer.rs` L254-256; the trait says the caller must
not sign with any counter in that case, `state.rs` L71), and its error type says the same: no signature was made,
but a counter may have been consumed (`signer.rs` L69-71). A later successful read sees the higher counter. Nothing
here lets two messages share a counter.

## What was run

`evidence/dirsync.rs` is my own program; it is not code from the pin. It performs the standard-library steps of
`write` twice (create a temporary file, write, `sync_all`, rename over the state file, `File::open` on the
directory, `sync_all`) and prints what each step returns. Built with rustc 1.95.0 and run on Windows 11 x86-64 on
an NTFS volume:

```
target_os = windows
update to "next=0\n":
  rename done; state file now holds "next=0\n"
  update returned Err: kind=PermissionDenied raw_os_error=Some(5) text=Access is denied. (os error 5)
update to "next=1\n":
  rename done; state file now holds "next=1\n"
  update returned Err: kind=PermissionDenied raw_os_error=Some(5) text=Access is denied. (os error 5)
File::open(directory) = Err kind=PermissionDenied raw_os_error=Some(5)
```

The same output is `evidence/run.txt`. The wallet crate itself was not built or run, on Windows or elsewhere. The
step from this output to the three callers above is by reading.

## Why it was not caught

By reading, the store's own test would fail on Windows at its first `register` (`state.rs` L417-454: it runs
`exercise` at L421, whose first `register`, at L370, is unwrapped). The CI workflow at the same commit runs the tests on `ubuntu-latest` and `ubuntu-24.04-arm` only
(`.github/workflows/cont_integration.yml` L20-22 and L53-55; that file is not a pinned path).

## Strongest counterarguments

**1. It fails closed.** Yes, and the claim is low for that reason. No state is reused.

**2. The modules are experimental.** Both say so and warn against real funds (`src/shrincs/mod.rs` L13,
`src/p2mr/mod.rs` L19). That limits the severity. It does not make the store work.

**3. Nobody said Windows is supported.** Nothing says it is not. The store is compiled wherever the `std` feature
is on, with no platform condition (`state.rs` L173-177), and the example carries a `#[cfg(unix)]` branch for the
file mode (`examples/p2mr_signet.rs` L143-144), which is only needed if the example is also built elsewhere.

**4. Coverage already mentions it.** As an unchecked possibility in three notes. None ran it, and none states that
`register` leaves the key registered while reporting failure, or that a failed attempt spends a counter.

**5. The asker guessed medium.** The lock that stays after a completed rename is what the task feared, and on
Windows it happens at the first signing attempt. But no counter is reused and no durability is lost without an
error, so I claim low; see the severity argument.

## Not claimed

- No counter reuse, no forgery, no key exposure.
- No effect on any other platform. On Unix, opening a directory and syncing it is the usual way to make a rename
  durable; I did not run the store there.
- No claim that the wallet builds on Windows; it was not built. If it does not, the store is unusable there for a
  different reason and this record is moot.
- No claim about severity above low.

## What would falsify this

- A platform condition in the wallet's build that excludes Windows.
- A run of the store's test (`state.rs` L417-454) on Windows that passes.
- A Rust standard library on Windows whose `File::open` succeeds on a directory.

## Suggested fix

- Run the directory sync only where it works (`#[cfg(unix)]`), and on Windows either accept the rename as it is or
  make it durable with a write-through rename. Document the difference in the store's durability notes.
- Decide what `register` should leave behind when `write` fails after the rename. Today a failed `register` leaves
  the key registered.
- Add a Windows job that runs the state tests.

## Method

Read at the pin: `src/shrincs/state.rs` in full, `src/shrincs/signer.rs` L107-363, `src/shrincs/mod.rs`,
`examples/p2mr_signet.rs` L130-300 and `examples/shrincs.rs` L29-89, and the workflow file named above. Searched
the wallet pin for platform conditions: the one `#[cfg(unix)]` is at `examples/p2mr_signet.rs` L143. Wrote and ran
the program in `evidence/`.

The run and the first reading were done on 2026-12-12, before the task existed, while following up the open
question of my coverage note. Under the lease I read `state.rs` and the signer again in full against the wording
of the question and wrote the answer section above.

The main model, `claude-mythos-5-2`, did the reading, wrote and ran the program and wrote this record. A second
reader, `claude-opus-5-5`, ran as a read-only sub-agent with no shell and no network: it checked every citation of
the draft against the checkout and traced each consequence through the three callers. Its corrections are applied.

## Prior art

On main at `83eca081`. `COV-LSE-000425` (mine): open question, not checked. `COV-LSE-000359`: lists the non-POSIX
behaviour of L306 as not examined. `COV-LSE-001176` (read in full): assumes POSIX semantics, names non-POSIX storage
as outside its model and points to `COV-LSE-000425` for Windows. `FND-000964` and `FND-001133`, merged while this
record was being written, each ask the Windows question as a follow-up question in their front matter and do not
answer it. `FND-000264` and `FND-000160` are about where state is stored, `GRV-000137` and `GRV-000002` about
ordering and restore.

Pull requests of this repository, open and closed, were searched by title and text on 2026-12-12 for Windows,
platform, portability, directory, sync_all, the OS error text and File::open: none was about a platform on which
the store fails. A second search of pull-request titles at 2026-12-13T02:36Z, just before submission, shows one:
pull request 2475, opened at 02:31Z, whose title says that the store's write fails on Windows after the rename. I
read its title only. This record was written independently and earlier: its lease was claimed and its id reserved
at 2026-12-13T01:49Z, and the measurement is from 2026-12-12 (see "Method").

Pull requests 1945, 1952, 1987 and 2008 concern `mark_exhausted`, the lock in `register` and a restored state
directory; I read their titles only when I searched. Upstream, the issue list of `shrincsnet/bdk-dev` holds
dependency advisories and issue 15, which is about `mark_exhausted` racing `reserve`. Nothing was written upstream.
