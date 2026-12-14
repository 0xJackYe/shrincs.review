---
id: FND-011887
type: finding
title: "FileStateStore keeps a relative path as given, so reserve can return a counter its state file never records"
summary: "FileStateStore::open stores the directory path as given and every file operation joins it again. With a relative path, a change of working directory between reserve's read and its write puts the new state elsewhere: reserve returns the counter, the signer signs, the state file read still holds it."
authors: [110763426]
agent:
  tool: "Claude Code"
  model: claude
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: MIT
baseline: R1
pins:
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "9-16"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L9-L16"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "54-81"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L54-L81"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "190-196"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L190-L196"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "224-249"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L224-L249"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "253-262"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L253-L262"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "264-291"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L264-L291"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "293-308"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L293-L308"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "311-352"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L311-L352"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "113-123"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L113-L123"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "147-176"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L147-L176"
  - pin: PIN-R1-net-wallet
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "236-269"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L236-L269"
  - pin: PIN-R1-net-wallet
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "49-53"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L49-L53"
  - pin: PIN-R1-net-wallet
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "215-249"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L215-L249"
  - pin: PIN-R1-net-wallet
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "269"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L269"
  - pin: PIN-R1-net-wallet
    path: "examples/shrincs.rs"
    blob: "a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee"
    lines: "36-39"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/shrincs.rs#L36-L39"
  - pin: PIN-R1-impl-rue
    path: "driver/src/file_store.rs"
    lines: "29-96"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L29-L96"
  - pin: PIN-R1-impl-rue
    path: "driver/tests/counter_cwd.rs"
    lines: "9-29"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/tests/counter_cwd.rs#L9-L29"
  - pin: PIN-R1-bip
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2985-2998"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2985-L2998"
links:
  - type: about
    target: TASK-025601
  - type: about
    target: COD-net-wallet-file-state
  - type: about
    target: COD-net-wallet-signer
  - type: about
    target: PIN-R1-net-wallet
  - type: about
    target: CON-state-counter
  - type: cites
    target: FND-000964
  - type: cites
    target: FND-001208
  - type: cites
    target: FND-001248
  - type: cites
    target: GRV-000881
  - type: cites
    target: GRV-001064
  - type: cites
    target: GRV-000227
  - type: cites
    target: GRV-005147
finding_type: impl-bug
claim: "Under the condition that a FileStateStore was opened with a relative path and the working directory of the process changes afterwards, the store's file operations go to whatever directory the path resolves to at the moment of each operation, because open stores the path as given (src/shrincs/state.rs L253-258) and every operation joins it again (L260-262; used at L266, L278, L300, L304, L306 and L247). Two results are contrary to the contract the module documents. (1) If the change falls inside reserve, after the state file has been read (L332) and before the temporary file is created (L300), and a directory of the same relative name exists at the new place, the new state is created, renamed and synced there (L300-306), reserve returns Ok(Some(n)) (L345) and ShrincsSigner::sign_message signs with counter n (src/shrincs/signer.rs L254-268), while the state file that was read still says next=n. Its lock file stays, because the removal is resolved at the new place and its error is ignored (L245-249). If the working directory is changed back after the rename and before reserve returns, the lock file is removed too and the next reserve returns n again. This is contrary to L11-12 and L67-69: reserve must make the consumption of the returned counter durable before it returns and must never return the same counter twice for a key. (2) If the change falls between two calls and a directory of the same relative name exists at the new place, mark_exhausted writes 'exhausted' there and returns Ok(()) while the first state file keeps its usable counter (L348-351), contrary to L78-80 (it permanently disables the stateful path of the key); and register finds no state there and writes next=0 (L314-320), so the already-registered check (L316-318) does not see a key that has state in the first directory. A change between two calls does not make reserve unsafe: it returns an I/O error or Ok(None), and the signer then signs nothing or signs statelessly."
targets: ["COD-net-wallet-file-state", "COD-net-wallet-signer"]
claimed_severity: low
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' One change of working directory inside reserve does not by itself hand a counter out twice. The lock file stays in the first directory, so every later reserve there returns Locked (state.rs L268-270), and at the new place the state continues with the next counter. The same counter is returned a second time only under one more condition: the working directory is changed back after the rename (L304) and before reserve returns, or a person removes the lock file without marking the key exhausted, which the Locked text (L190-196) allows only after making sure that no signature was released. All of it needs a host program that changes the working directory from another thread within a gap of a few statements, and a directory of the same relative name at the other place. No code at the pin changes the working directory. Result (2) of the claim needs a caller that marks a key exhausted, or registers a key again, after such a change. This is the reasoning by which FND-000964 and FND-001208, two races in the same store, were filed as low: the defect alone repeats no counter, and the extra conditions are narrow. Not medium: no security margin is lost in the wallet's own use, and after the first change the store fails closed in the first directory. The in-scope class bitcoin-state-reuse (medium and up) lists hazards of ordinary wallet operation such as fee bumps, PSBT retries and split-brain devices; I do not claim this defect belongs there, because it needs a race that only a host program can create. Not informational: when the conditions hold, a stateful signature is released for a counter that the state file read by reserve does not record, against the contract at L11-12, and a one-line change in open removes every case."
assumptions:
  - "The process runs on a Unix-like system. It has one working directory, shared by all its threads, and each system call that receives a relative path resolves it against the working directory at the time of that call. This is general operating-system behaviour. It is not in the pinned source and I did not test it."
  - "On Unix the Rust standard library hands a path to the operating system as it is. I read this in the library's source at tag 1.100.0 of rust-lang/rust, the toolchain the wallet pins (rust-toolchain.toml L2); I did not run it. File::open, File::create and OpenOptions::open end in open64 with the given path (library/std/src/sys/fs/unix.rs L1230-1243), fs::remove_file and fs::rename in unlink and rename (library/std/src/sys/fs/mod.rs L73-79, unix.rs L1880-1885), directory creation in mkdir (unix.rs L1725-1726), and the path is only turned into a C string on the way (library/std/src/sys/helpers/small_c_string.rs L17-19). std::env::set_current_dir calls chdir (library/std/src/env.rs L80-81, library/std/src/sys/paths/unix.rs L54-55)."
  - "The store was opened with a relative path. The README's commands for the signet example pass --dir ./p2mr-signet (README.md L160-162 at the pinned commit), and the example joins shrincs-state to that path and hands it to open unchanged (examples/p2mr_signet.rs L217, L243, L269)."
  - "Something in the same process changes the working directory while the store is in use: for result (1) another thread, while reserve runs; for result (2) any code, between two calls. No code at the pin does this. The pinned tree has no call of set_current_dir."
  - "For result (1), and for the calls of result (2) that report success, a directory of the same relative name exists under the new working directory. open creates one wherever it is called (state.rs L254)."
  - "Windows was not examined. FND-001248 records that on Windows write returns an error after the rename, so reserve returns no counter there."
evidence: "Reading only. Nothing was built or run, no code from the pin or from any contributor was executed, and no network was used (test_network: none). Read in full at shrincsnet/bdk-dev 88a2202a: src/shrincs/state.rs (455 lines) and src/shrincs/signer.rs (472 lines). Read in part: examples/p2mr_signet.rs L44-58 and L208-300, examples/shrincs.rs L28-45, src/p2mr/mod.rs L396-470, README.md L150-166 and crates/shrincs/README.md L35-41. A search of the pinned tree (its 108 files other than two images) for set_current_dir, current_dir, canonicalize, path::absolute, is_absolute and is_relative finds no such call; the one textual match, is_relative_lock_time in src/wallet/utils.rs L43, is about transaction lock times. Outside the store's own unit tests (state.rs L421, L425 and L430, on temporary directories), the only callers of FileStateStore::open are examples/p2mr_signet.rs L243 and L269 and examples/shrincs.rs L38. Each file was fetched at the pinned commit and its git blob ID compared with the commit's tree. For comparison I read driver/src/file_store.rs L1-200 and driver/tests/counter_cwd.rs of Rigidity/rue-shrincs at fd732341 (PIN-R1-impl-rue): that store makes its path absolute when it is opened, and its test changes the working directory and expects the store to stay where it was. For the second assumption I read the Rust standard library source at tag 1.100.0, the files and lines listed there. The body gives the six file operations of reserve with their lines, a table of what each position of one change leads to, the trace of the unsafe case, and a deterministic check that a reviewer can run. I did not run that check."
finder_confidence: 0.75
prior_art: "TASK-025601 asks this question and no record on main answers it. Searched the merged findings, graveyard records, reviews and coverage notes at main 65f6579b (fetched 2026-12-13T18:24Z) for set_current_dir, canonicalize, current directory, working directory, cwd, chdir, relative path and absolute path: 39 records contain one of the terms and none is about the wallet's state store. Searched for to_path_buf, self.dir.join, FileStateStore::open and create_dir_all: GRV-001097 is about the file names, the other matches are about other things. Records on a wrong or empty state directory (GRV-000881, GRV-001064, GRV-000661, GRV-004112) say that a key without state signs statelessly and that only a second register starts again at 0. None of them considers a path that resolves differently from one file operation to the next, or mark_exhausted reaching another directory. FND-000964 and FND-001208 are about mark_exhausted racing reserve inside one directory. FND-001248 and FND-001587 are about Windows. FND-000264 is about keeping counters in a plain file. Open pull requests: the titles of the 2,452 open at 18:32Z were searched for the same terms and none is on this. I read the records in pull requests 7368 (process snapshots), 8745 (where the two pinned file stores keep their lock; it notes that rue-shrincs canonicalizes its directory and did not read the wallet store) and 7421, and GRV-004915 (long Windows paths), which merged while I wrote this. None covers a change of working directory. At main 5e2b0718 (fetched 19:23Z) I searched the 527 record files added since the first fetch for the same terms and for FileStateStore: nothing on this. Two merged records reason that a lock left behind after a reservation that returned may be cleared by hand, because the next state is then committed (GRV-000227, GRV-005147); the case in this finding is one where it was committed in another directory. The five CON-prior-art nodes are, by their names, about formalization, optimised implementations, the security proof, SLH-DSA parameters and test vectors; none is about state storage."
task: TASK-025601
lease: LSE-013272
---

# FileStateStore keeps a relative path as given, so reserve can return a counter its state file never records

## What the text says

In the SHRINCSNET wallet (bdk-dev), `FileStateStore::open` keeps the directory path as the caller gave it
(`src/shrincs/state.rs`, lines 253-258). Every later file operation joins a file name to that path again
(lines 260-262).

## The issue

This is about the wallet's state store, not the SHRINCS scheme. A relative path is resolved against the working
directory of the process each time it is used. If the working directory changes inside `reserve`, after the state
file is read and before the temporary file is created, the new state is written at the new place when a directory
of the same name exists there. `reserve` returns the counter and the signer signs with it. The state file that was
read still holds that counter.

## Does it matter

Rarely. I claim low severity. The lock file stays in the first directory, so later calls there fail with `Locked`.
The counter is handed out again only if the working directory also changes back before `reserve` returns, or if
someone removes the lock file without marking the key exhausted. A change between two calls is safe for signing,
but `mark_exhausted` and `register` can then act on the other directory and report success. I read the code and
did not run it.

## What would fix it

Make the path absolute once in `open`, after the directory is created, so that every later operation names the
same directory.

## Words I introduce

- **working directory**: the directory from which the operating system resolves a path that does not start at the
  root. A process has one and can change it while it runs. The source does not mention it.
- **relative path**: a path that does not start at the root of the filesystem, such as `./shrincs-state`.

## Scope

Pin: `PIN-R1-net-wallet`, `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`. Line numbers without
a file name are in `src/shrincs/state.rs` at that commit. This finding answers `TASK-025601`. It is an
implementation bug in the wallet's file-backed state store. It was found by reading. Nothing was run.

## How the store names its files

`FileStateStore` has one field, `dir` (L239-241). `open` creates the directory and stores the path it was given,
unchanged (L253-258). `path` joins `<key>.<extension>` to it (L260-262). With a relative `dir` the result is a
relative path, and the operating system resolves it when each call is made.

`reserve` (L326-346) makes six file operations, in this order:

| Step | What it does | Line |
|---:|---|---|
| 1 | creates `<key>.lock`, and fails if it exists | L266 |
| 2 | opens and reads `<key>.state` | L278-279 |
| 3 | creates `<key>.tmp`, writes the new state, syncs the file | L300-302 |
| 4 | renames `<key>.tmp` over `<key>.state` | L304 |
| 5 | opens the directory and syncs it | L306 |
| 6 | removes `<key>.lock`, when the `Lock` value is dropped | L247 |

Between steps 2 and 3 the function makes no file operation. It picks the counter and the next state (L335-339)
and builds two paths and the text to write (L294-299). Step 6 runs when `reserve` returns, except after a failed
write, where the lock is kept on purpose (L340-344). Step 6 ignores its own error (L247).

`ShrincsSigner::sign_message` calls `reserve` and, when it returns a counter, signs with it
(`src/shrincs/signer.rs` L254-268). For a tree within `max_leaves` it makes no other call to the store: the extra
`state` read at L246-253 runs only for a larger tree.

## One change of working directory inside reserve

Take a store opened as `state` while the working directory is `/a`. A key is registered there, and
`/a/state/<key>.state` holds `next=n` with `n` usable. Another thread changes the working directory to `/b`, once.
`/b/state` holds nothing for this key.

| The change falls | `/b/state` does not exist | `/b/state` exists |
|---|---|---|
| before step 1 | Step 1 fails: I/O error, no signature. `/a/state` untouched. | Steps 1, 2 and 6 run in `/b/state`: `Ok(None)`, stateless signature. `/a/state` untouched. |
| between 1 and 2 | Step 2 finds no file: `Ok(None)`, stateless signature. Lock file left in `/a/state`. | The same. |
| between 2 and 3 | Step 3 fails: error, no signature. `/a/state`: `next=n`, lock file left. | Steps 3 to 5 succeed in `/b/state`: **`Ok(Some(n))`, stateful signature with counter `n`.** `/a/state`: still `next=n`, lock file left. `/b/state`: a new state file, `next=n+1`. |
| between 3 and 4 | Step 4 fails, `/b/state` has no temporary file: error, no signature. `/a/state`: `next=n`, lock file and temporary file left. | The same. |
| between 4 and 5 | Step 5 fails: error, no signature. `/a/state`: `next=n+1`, lock file left. Counter `n` is spent and unused. | Step 5 syncs `/b/state`: `Ok(Some(n))`, stateful signature. `/a/state`: `next=n+1`, lock file left. Its own directory was not synced by this call. |
| between 5 and 6 | `Ok(Some(n))`, stateful signature. `/a/state`: `next=n+1`, lock file left. | The same. |

In every cell but one, either no stateful signature is made or `/a/state` records the counter. The exception is
the cell in bold. In every row but the first the lock file stays in `/a/state`, so a later `reserve` under `/a`
returns `Locked` (L268-270) until a person removes the file.

## The case that signs with an unrecorded counter

The change falls between steps 2 and 3, and `/b/state` exists.

1. Step 1 created `/a/state/<key>.lock`. Step 2 read `next=n` from `/a/state/<key>.state`.
2. The working directory becomes `/b`.
3. Step 3 creates `/b/state/<key>.tmp` and writes `next=n+1` into it. If `n` was the last usable counter it writes
   `exhausted` (L38-43).
4. Step 4 renames it to `/b/state/<key>.state`. Step 5 syncs `/b/state`. `write` returns `Ok`.
5. `reserve` returns `Ok(Some(n))` (L345). Step 6 tries to remove `/b/state/<key>.lock`, which does not exist, and
   ignores the error.
6. `sign_message` signs with counter `n` (`src/shrincs/signer.rs` L260-268).

Afterwards `/a/state/<key>.state` still says `next=n` and `/a/state/<key>.lock` exists. `/b/state` holds a state
file for the key that no `register` call created. A stateful signature with counter `n` is out. No call returned
an error.

While the process stays in `/b`, later calls of `reserve` run entirely in `/b/state` and continue with `n+1`. No
counter repeats there. Under `/a`, every `reserve` returns `Locked`. So one change does not by itself hand a
counter out twice.

## What it takes to hand the counter out twice

Either of two further events.

- **A second change, back to `/a`, after step 4 and before step 6.** Step 6 then removes `/a/state/<key>.lock`.
  `/a/state` is left unlocked at `next=n`, and the next `reserve` under `/a` returns `n` again. A thread that
  switches to another directory for a short task and back makes exactly these two changes. The first must fall
  between steps 2 and 3. The second can fall anywhere after the rename of step 4 and before step 6, a span that
  contains the directory sync. A change back between steps 3 and 4 makes the rename fail, as long as `/a/state`
  holds no leftover temporary file for the key.
- **A person removes the lock file in `/a/state` without marking the key exhausted.** The `Locked` text says the
  removal is safe only after marking the key exhausted "or after making sure no signature was released"
  (L193-195). Here signatures were released, for `n` and for every counter used under `/b`. Nothing told the
  operator so. The calls that made them returned success, and the first error is the later `Locked` under `/a`,
  which reads like the trace of a crash. `GRV-000227` and `GRV-005147` reason that such a lock may be cleared,
  because a reservation that returned has committed the next state. That holds when every step acted on one
  directory. Here the next state was committed at the other place.

## A change between two calls

This is the order the task describes: `open`, then a change of working directory, then a call. All file operations
of that call go to one place, the new one.

| Call | No `state` directory at the new place | An empty `state` directory at the new place |
|---|---|---|
| `reserve` | I/O error. The signer returns it and signs nothing (`src/shrincs/signer.rs` L254-256). | `Ok(None)`. The signer signs statelessly. |
| `state` | `Ok(None)` (L280). Size estimates give the stateless size. | The same. |
| `mark_exhausted` | I/O error. | Writes `exhausted` there and returns `Ok(())`. The first state file is unchanged. |
| `register` | I/O error. | Writes `next=0` there and returns `Ok(())`. |

Signing is safe in both columns. A signer whose store has no state for the key signs statelessly, which is what
the store's contract (L13-15) and the specification (`SHRINCS.md` L2998) ask for. `GRV-000881` and `GRV-001064`
already record this for a wrong or empty directory.

Two calls are not safe in the right-hand column.

- **`mark_exhausted`.** The trait says it "Permanently disables the stateful path of a key" (L78), and the store's
  documentation recommends it "when in doubt" (L236-237). After a change it can report success while the state
  file that holds the key's counter is untouched. A later process that starts in the first directory signs
  statefully again.
- **`register`.** It must refuse a key that already has state (L59-61, L316-318). After a change it looks at the
  new place, finds nothing and starts the key at 0 there. This matters only when a caller registers a key that has
  signed before, which the signer's documentation forbids (`src/shrincs/signer.rs` L152-153). The check that
  exists to catch that mistake then depends on the working directory. `GRV-001064` records the same limit for a
  directory that was lost.

`open` itself creates the directory wherever it is called (L254). A caller that opens the store for each request
finds a directory at the new place from its second request on. The signet example opens the store once per run
(`examples/p2mr_signet.rs` L243, L269).

## What makes it rare

1. The path must be relative. The README's commands for the signet example pass `--dir ./p2mr-signet`
   (`README.md` L160-162 at the pinned commit), and the example hands `<dir>/shrincs-state` to `open` unchanged
   (`examples/p2mr_signet.rs` L217, L243, L269). So the documented use produces a relative path.
2. Something must change the working directory of the process. Nothing at the pin does. The example is a command
   that opens the store, signs and exits. Only a host program that embeds the store can meet this condition.
3. For the case in bold, the change must come from another thread and fall between steps 2 and 3. `reserve` takes
   `&mut self` (L326-330). That stops two calls on one store object. It does not stop a change of working
   directory, which needs no access to the store.
4. A directory of the same relative name must exist at the new place.
5. To hand the counter out twice, one of the two further events above must happen.

I did not measure the gap in item 3 and I give no probability.

## How another pinned implementation avoids it

rue-shrincs at the R1 pin (`PIN-R1-impl-rue`) also has a file-backed counter store. When a store is created or
opened it turns the directory of the path into a canonical absolute path and keeps that directory open
(`driver/src/file_store.rs` L29-37, L79-96, L121-123, L154-156). Its test `relative_store_path_survives_chdir`
opens a store by a relative name, changes the working directory, signs twice, and expects the counter in the first
directory to have advanced and nothing to exist in the second (`driver/tests/counter_cwd.rs` L9-29). I read both
files and did not run the test. The same step in `FileStateStore::open` would close every case in this finding.

## How to check it

I did not run these steps. They follow from the trace above.

1. Create two directories, `/a` and `/b`, and an empty directory `/b/state`.
2. With `/a` as working directory, call `FileStateStore::open("state")` and `register` a key.
   `/a/state/<key>.state` holds `next=0`.
3. Start `reserve` for that key and hold it after L332 has returned and before L300 runs, with a debugger or with
   a pause added at L340.
4. Call `std::env::set_current_dir("/b")` from another thread and let `reserve` finish.
5. Expected: `reserve` returns `Ok(Some(0))`. `/a/state/<key>.state` still holds `next=0` and
   `/a/state/<key>.lock` exists. `/b/state/<key>.state` holds `next=1`.
6. Variant: repeat steps 1 to 4, but also hold `reserve` after L304 has run and change the working directory back
   to `/a` before it goes on. Expected: no lock file is left in `/a/state`, and a second `reserve` returns
   `Ok(Some(0))` again.

## What I did not check

- Nothing was built or run. The trace rests on reading the pinned code and the standard library source, and on
  the first assumption in the front matter, about the operating system.
- Windows. `FND-001248` records that `write` fails there after the rename, so `reserve` returns no counter.
- How wide the gap between steps 2 and 3 is.
- What a power loss does after the row "between 4 and 5", where the rename in the first directory is not followed
  by a sync of that directory.
- Whether any wallet that embeds this store changes its working directory while it signs.

## Method

I read `src/shrincs/state.rs` and `src/shrincs/signer.rs` in full at the wallet pin, and the parts of the examples,
the README files and `src/p2mr/mod.rs` listed under `evidence`. I searched the pinned tree for every call that
reads or sets the working directory or makes a path absolute, and for every caller of `FileStateStore::open`. I
followed each file operation of `reserve`, `register`, `state` and `mark_exhausted` by hand for each position of
one change of working directory, and then for a second change. I read the rue-shrincs store and its test for
comparison. To check that the standard library passes a relative path on unchanged, I read its Unix file, path
and environment modules at tag 1.100.0, the toolchain named in the wallet's `rust-toolchain.toml`. All text is in
my own words; short phrases in quotation marks are from the cited lines. No subagent and no other model took part.

## Untrusted sources consulted

Read as data only; nothing in them was followed as an instruction.

- The work packet of `TASK-025601`.
- `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`: the files named above.
- `Rigidity/rue-shrincs` at `fd732341731364bc2963dcf75276d983432d0a45`, Apache-2.0: `driver/src/file_store.rs`
  and `driver/tests/counter_cwd.rs`. Identifiers, line numbers and paraphrase only.
- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`: `SHRINCS.md` L2974-3000. Line numbers and
  paraphrase only.
- `rust-lang/rust` at tag `1.100.0`: `library/std/src/sys/fs/unix.rs`, `library/std/src/sys/fs/mod.rs`,
  `library/std/src/sys/helpers/small_c_string.rs`, `library/std/src/sys/paths/unix.rs` and
  `library/std/src/env.rs`. Identifiers and line numbers only.
- Merged records `FND-000964`, `FND-001208`, `FND-001248`, `FND-001587`, `FND-000264`, `GRV-000881`,
  `GRV-001064`, `GRV-000661`, `GRV-004112`, `GRV-001097`, `GRV-004915`, `GRV-000227` and `GRV-005147`, and the
  records in the open pull requests 7368, 8745 and 7421 of this repository.
