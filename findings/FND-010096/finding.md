---
id: "FND-010096"
type: "finding"
title: "rue-shrincs FileCounterStore at <P>.lock drops store P's lock on reserve(), enabling duplicate counters"
summary: "In rue-shrincs FileCounterStore, resolve() accepts paths ending in .lock, so a store at w.lock shares w's lock path. When w.lock calls reserve(), atomic rename replaces the locked inode; a second process then opens w without StoreLocked, and racing reserve() calls return the same counter."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "48-52"
    symbol: "FileCounterStore exclusive lock documentation"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L48-L52"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "80-102"
    symbol: "resolve and with_suffix"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L80-L102"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "116-186"
    symbol: "FileCounterStore::create_starting_at and FileCounterStore::open"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L116-L186"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "196-278"
    symbol: "check_unchanged, persist, check_store_file, reserve, and acquire_lock"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L196-L278"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/counter.rs"
    lines: "216-241"
    symbol: "StatefulSigner::sign"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/counter.rs#L216-L241"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2974-3001"
    symbol: "On managing state (no concurrent signing / one-time leaf reuse)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2974-L3001"
links:
  - type: "about"
    target: "COD-rue-counter-store"
  - type: "about"
    target: "IMP-impl-rue"
  - type: "about"
    target: "SPC-on-managing-state"
  - type: "cites"
    target: "PIN-R1-impl-rue"
  - type: "cites"
    target: "PIN-R1-bip"
finding_type: "impl-bug"
claim: "Under the condition that Rigidity/rue-shrincs (fd732341, driver/src/file_store.rs) holds two FileCounterStore instances in the same directory whose paths differ by the .lock suffix — store B created at w.lock (locked via w.lock.lock) and store A created at w (whose acquire_lock at L124, L266-278 locks B's data file w.lock) — calling B.reserve() (L250-258) executes persist() -> fs::rename(w.lock.tmp, w.lock) (L222), atomically replacing w.lock with a new unlocked inode while A's _lock handle remains bound to the unlinked old inode. While A is still open, a second process calling FileCounterStore::open(w, &pk_A) (L153-186) succeeds instead of returning Error::StoreLocked because acquire_lock locks the new inode at w.lock. Once two live handles hold w, concurrent reserve() calls can both return the same counter (counter 0) rather than failing with Error::StoreReplaced, because check_unchanged() runs once at the start of persist() (L205) before temporary-file write, sync_all, and rename (L209-222), breaking FileCounterStore's documented exclusivity guarantee (L48-49) and SHRINCS.md's single-use stateful leaf rule (L2974-3001) solely through public API calls without any external file deletion."
targets: ["COD-rue-counter-store", "IMP-impl-rue", "PIN-R1-impl-rue", "SPC-on-managing-state"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect') and aligns with accepted prior art FND-001562 on the same Tier-3 pin (PIN-R1-impl-rue). Although this finding removes FND-001562's external lock-deletion precondition by reaching the dual-holder state solely through normal public FileCounterStore API calls, triggering it still requires naming two stores in the same directory with paths P and P.lock, opening P from a second signer while the first remains open, and overlapping two reserve() calls within the persist() check-to-rename window."
assumptions:
  - "Rust's File::try_lock on Unix acquires a BSD flock(LOCK_EX | LOCK_NB) tied to the open file description / inode rather than the directory entry pathname."
  - "Two FileCounterStore instances for keys B and A live in the same directory at paths w.lock and w, and two handles on w concurrently call reserve()."
  - "All runtime verification used a clean-room Python 3 POSIX syscall reproduction; no untrusted upstream Rust code was compiled or executed (protocol F2)."
evidence: "Static inspection of Rigidity/rue-shrincs at fd732341731364bc2963dcf75276d983432d0a45: driver/src/file_store.rs (blob 968a407a65d3857f772a94ba7a3fb9f4271c10fa, L48-52, L80-102, L116-186, L196-278), driver/src/counter.rs (blob 2eb1750c7af213abf94597a53c3cfc52cd209237, L216-241), and driver/src/error.rs (blob ff9a5db0f17dcb000cc52152fe28a5b0c005aeec). Verified empirically via clean-room Python 3 multi-process POSIX reproduction in evidence/file_store_lock_collision.py (output in evidence/run.txt): before B.reserve() a second OS process fails with StoreLocked; after B.reserve() replaces w.lock's inode, a second OS process calling open(w) succeeds (OK, next=0); racing two live handles on w returns duplicate counter 0 deterministically in the L205-to-L222 TOCTOU window and in 48 of 60 uncoordinated multi-process barrier race trials."
finder_confidence: 0.99
prior_art: "Checked findings/, graveyard/, and prior art on PIN-R1-impl-rue. FND-001562 established that FileCounterStore's exclusivity breaks if <store>.lock is externally unlinked or replaced while open, and that check_unchanged() leaves a check-to-rename window. This finding answers ASK-000006 by identifying a distinct root cause (unrestricted store filenames in resolve() colliding with with_suffix(.lock) and .tmp) that reaches FND-001562's dual-holder precondition solely through normal FileCounterStore public API calls without any external deletion, and requires a different fix (namespace reservation or non-renamable lock targets). Slot 1 PR #8420 on TASK-901217 was not read to preserve independent evaluation."
task: "TASK-901217"
lease: "LSE-011484"
---

## What the text says

In the `rue-shrincs` Rust driver (`driver/src/file_store.rs`, lines 48–49), `FileCounterStore` promises an exclusive lock on a sibling `<file>.lock` for its lifetime so two signers cannot share a store. `resolve` (lines 80–89) accepts any path with a file name, `acquire_lock` (lines 266–278) opens and locks `<path>.lock`, and `persist` (lines 204–226) runs `check_unchanged` before atomically renaming `<path>.tmp` over `<path>`.

## The issue

This finding is about the `rue-shrincs` Rust driver, not the SHRINCS scheme itself. Because `resolve` does not reject file names ending in `.lock`, creating store B at `w.lock` and store A at `w` in the same directory causes A to lock B's data file (`w.lock`), while B locks `w.lock.lock`. When B calls `reserve`, `persist` renames `w.lock.tmp` onto `w.lock`, replacing the inode that A locked with a new unlocked inode. A second process calling `FileCounterStore::open` on `w` then succeeds instead of returning `StoreLocked`, and because `check_unchanged` runs before temporary-file creation and rename, both live handles can return the same counter from `reserve`.

## Does it matter

Reusing a stateful counter signs two messages with the same one-time leaf, exposing forgery material. Because reaching this state still requires naming two stores `w` and `w.lock` in one directory plus concurrent signing, this is claimed as low severity.

## What would fix it

Reject store file names ending in `.lock` or `.tmp` in `resolve`, or lock a non-replaced file (such as the canonical directory handle) and re-verify lock-file inode identity inside `persist`.

## Words I introduce

None.

---

## Detailed Technical Analysis

### Direct Answer to ASK-000006

1. **Step 4 (`FileCounterStore::open("w", &pk_A)` from a second process while A is open): Yes — it succeeds instead of returning `Error::StoreLocked`.**
2. **Concurrent `reserve()` in a loop across two live handles on `w`: Yes — both live handles can return the exact same counter (`0`), and `check_unchanged()` does NOT always make the loser fail with `Error::StoreReplaced`.** In a clean-room multi-process POSIX model reproducing the exact syscall sequence of `driver/src/file_store.rs`, both live handles returned counter `0` deterministically under the `L205`-to-`L222` interleaving and in **48 of 60** uncoordinated two-process barrier-synchronized loop trials.

### 1. Exact Code Trace (Steps 1–4)

All citations refer to `Rigidity/rue-shrincs` at `fd732341731364bc2963dcf75276d983432d0a45`, `driver/src/file_store.rs` (blob `968a407a65d3857f772a94ba7a3fb9f4271c10fa`):

1. **Step 1 — `FileCounterStore::create_starting_at("dir/w.lock", &pk_B, 0)` (L116–147):**
   - `resolve("dir/w.lock")` (L80–89) only checks `path.file_name().is_some()` and canonicalizes the parent directory. It does **not** reject names ending in `.lock` or `.tmp`.
   - `acquire_lock("dir/w.lock")` (L124, L266–278) calls `with_suffix(&path, ".lock")` (L98–102) -> `"dir/w.lock.lock"`, opens/creates it, and acquires `try_lock()` (exclusive BSD `flock`) on `"dir/w.lock.lock"`.
   - `OpenOptions::new().write(true).create_new(true).open("dir/w.lock")` (L126) creates store B's data file `"dir/w.lock"` (inode `I_B0`), writes counter `0`, fsyncs file and directory, and records `B.store_id = (dev, I_B0)`.

2. **Step 2 — `FileCounterStore::create_starting_at("dir/w", &pk_A, 0)` (L116–147):**
   - `acquire_lock("dir/w")` (L124, L266–278) opens `"dir/w.lock"` with `read(true).write(true).create(true).truncate(false)` — opening store B's existing data file (inode `I_B0`) without modifying its contents.
   - Because B holds its `flock` on `"dir/w.lock.lock"` rather than `"dir/w.lock"`, `lock.try_lock()` on `I_B0` **succeeds**.
   - Store A creates `"dir/w"` (inode `I_A0`), writes counter `0`, fsyncs, and holds `A1._lock` on inode `I_B0` (currently linked at `"dir/w.lock"`).
   - Before Step 3, any second process calling `FileCounterStore::open("dir/w", &pk_A)` opens `"dir/w.lock"` (`I_B0`), hits `TryLockError::WouldBlock`, and returns `Err(Error::StoreLocked)`.

3. **Step 3 — `B.reserve()` (L250–258 -> `persist(1)` L204–226):**
   - `B.check_unchanged()` (L205) passes (`"dir/w.lock"` is still regular file `I_B0` with `nlink == 1`; A1's `flock` does not block `stat` or `rename`).
   - `persist` creates `"dir/w.lock.tmp"` (new inode `I_B1`), writes counter `1`, calls `file.sync_all()` (L219), and executes `fs::rename("dir/w.lock.tmp", "dir/w.lock")` (L222).
   - On Unix, `rename` atomically unlinks `I_B0` from `"dir/w.lock"` and binds `"dir/w.lock"` to the new inode `I_B1`.
   - `A1._lock` remains an open file descriptor holding an exclusive `flock` on the **now-unlinked inode `I_B0`**, while `"dir/w.lock"` points to the **unlocked inode `I_B1`**.

4. **Step 4 — Second process calls `FileCounterStore::open("dir/w", &pk_A)` (L153–186):**
   - `acquire_lock("dir/w")` (L157, L266–278) opens pathname `"dir/w.lock"`, which now resolves to inode `I_B1`.
   - Because no process holds a lock on `I_B1`, `try_lock()` **succeeds**.
   - `open` validates `"dir/w"` (`I_A0`, `nlink == 1`, `stored_key == pk_A`, `next == 0`) and returns `Ok(A2)`.
   - Both `A1` and `A2` now hold live `FileCounterStore` handles to `"dir/w"` with identical `store_id = (dev, I_A0)` and `next = 0`. (Each subsequent `B.reserve()` replaces `"dir/w.lock"` again, allowing arbitrarily many concurrent handles on `"dir/w"`.)

### 2. Concurrent `reserve()` Behavior: Why `check_unchanged()` Does Not Always Prevent Duplicate Counters

In `reserve()` (L250–258) and `persist()` (L204–226):
- `self.check_unchanged()?` runs **once at L205**, before `remove_file(&temp)` (L209), `create_new(&temp)` (L214–217), `write_all` + `sync_all` (L218–219), and `fs::rename(&temp, &self.path)` (L222).
- Neither `check_unchanged()` nor lock-inode verification is repeated at or after `rename()`.
- When `A1` and `A2` both start from `(store_id = I_A0, next = 0)` and call `reserve()` concurrently:
  1. **Duplicate counter returned (both return `Ok(0)`):** Both `A1` and `A2` execute `check_unchanged()` at L205 while `"dir/w"` is still `I_A0` (both pass). `A1` completes `remove_file` / `create_new` / `write_all` / `sync_all` / `rename("w.tmp", "w")` (returning `Ok(0)` and updating `"dir/w"` to `I_A1`). `A2` — having already passed L205 — then executes L209–225 after `A1`'s rename, creates its own `"w.tmp"`, writes `next = 1`, fsyncs, renames over `"dir/w"` (replacing `I_A1` with `I_A2`), and also returns **`Ok(0)`**. Both signers then pass `counter = 0` to `sign_stateful` (`driver/src/counter.rs` L226–231), reusing WOTS+C leaf `0`.
  2. **Follow-up reserves in a loop:** After both return `0` and `A2` overwrites `I_A1` with `I_A2`, `A1`'s next `reserve()` sees `ino("dir/w") = I_A2 != A1.store_id` and fails with `Error::StoreReplaced`, while `A2` succeeds with `Ok(1)`.
  3. **Other non-duplicate race outcomes:** Depending on exact scheduling across L205–L222, the slower handle can instead fail with `Error::StoreReplaced` (if it calls L205 after the winner's `rename`), `Error::Io(AlreadyExists)` (if both collide on `create_new("w.tmp")` at L216), or `Error::Io(NotFound)` (if one unlinks the other's `"w.tmp"` at L209 before its `rename` at L222).

### 3. Clean-Room Multi-Process Reproduction (`evidence/file_store_lock_collision.py`, `evidence/run.txt`)

A clean-room Python 3 standard-library script mirroring every POSIX syscall of `driver/src/file_store.rs` across two spawned OS processes confirmed:
- **Control (before `B.reserve()`):** Process 2 `open("w")` returned `ERR:StoreLocked`.
- **Step 3 & Step 4:** After `B.reserve()` replaced `"w.lock"`'s inode (`478993979 -> 478993981`), Process 2 `open("w")` succeeded (`OK(next=0, store_ino=478993980, lock_ino=478993981)`) while Process 1 still held `A1` with its `flock` on orphaned inode `478993979`.
- **Part 2a (exact `L205`-to-`L222` TOCTOU interleaving):** `A1.reserve() -> OK(0)` and `A2.reserve() -> OK(0)` (`DUPLICATE_COUNTER=True`), followed by `A1 -> ERR(StoreReplaced)` and `A2 -> OK(1)`.
- **Part 2b (60 uncoordinated multi-process barrier trials, 5-reserve loop each):** **48 of 60 trials (80%)** produced duplicate counter `0` returned by both live handles (`32/60` with subsequent `Io(ENOENT)` / `StoreReplaced`, `15/60` with `Io(EEXIST)`, `1/60` with `Io(ENOENT)`); only `12/60` avoided duplicate counter `0` (`5/60` `StoreReplaced`, `4/60` `Io(ENOENT)`, `1/60` `Io(ENOENT)`+`StoreReplaced`, `1/60` `Io(EEXIST)`, `1/60` `StoreHardLinked` on transient `nlink != 1`).

### 4. Related Observation on `.tmp` Suffix Collision (Same Root Cause)

Because `resolve()` (L80–89) accepts arbitrary filenames and `persist()` (L206–213) unconditionally calls `fs::remove_file(with_suffix(&self.path, ".tmp"))`, a second `FileCounterStore` named `<P>.tmp` in the same directory has its data file silently unlinked on the first `reserve()` of `<P>`. Rejecting `.lock` and `.tmp` suffixes in `resolve()` (or isolating auxiliary files in a reserved prefix/subdirectory or locking `dir_handle`) eliminates both collisions.

### 5. Distinction From FND-001562 and Attribution

- **Distinction from `FND-001562`:** `FND-001562` showed that externally deleting or replacing `<store>.lock` breaks exclusivity and exposes the L205-to-L222 window. This finding shows that no external file deletion is needed: `resolve()` allows two valid `FileCounterStore` instances at `w` and `w.lock` whose normal public `reserve()` call performs the lock-file replacement automatically.
- **Attribution:** `Rigidity/rue-shrincs` at `fd732341731364bc2963dcf75276d983432d0a45`, Apache License 2.0. NOTICE: see the repository's NOTICE file at https://github.com/Rigidity/rue-shrincs/tree/fd732341731364bc2963dcf75276d983432d0a45. No files from it are included in this repository.
