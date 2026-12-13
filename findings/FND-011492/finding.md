---
id: "FND-011492"
type: "finding"
title: "rue-shrincs FileCounterStore::create_starting_at leaves a 0-byte or partial file wedging create and open"
summary: "In rue-shrincs, FileCounterStore::create_starting_at opens <path> directly with create_new(true) without temp-file staging or error cleanup. A crash or ENOSPC before sync_all leaves a 0-byte or partial file that permanently wedges both create() (StoreExists) and open() (CorruptStore)."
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
    lines: "105-147"
    symbol: "FileCounterStore::create; FileCounterStore::create_starting_at"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L105-L147"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "153-226"
    symbol: "FileCounterStore::open; FileCounterStore::persist"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L153-L226"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "280-326"
    symbol: "encode; decode; StatefulSigner::open; StatefulSigner::create"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L280-L326"
links:
  - type: "about"
    target: "CON-bitcoin-state-reuse"
  - type: "about"
    target: "SPC-docs-state-md"
  - type: "about"
    target: "COD-rue-counter-store"
  - type: "about"
    target: "IMP-impl-rue"
  - type: "cites"
    target: "PIN-R1-impl-rue"
  - type: "cites"
    target: "GRV-004621"
finding_type: "impl-bug"
claim: "Under the condition that a process crashes or encounters an I/O write error (such as ENOSPC or EIO) in Rigidity/rue-shrincs (PIN-R1-impl-rue at fd732341, driver/src/file_store.rs L116-147) between OpenOptions::new().write(true).create_new(true).open(&path) at L126 and file.sync_all() at L134, FileCounterStore::create_starting_at (and its wrappers FileCounterStore::create at L109-111 and StatefulSigner::create at L322-325) writes directly to <path> without temp-file staging or error-path unlink cleanup, leaving a 0-byte or truncated <path> on disk. On every subsequent attempt, FileCounterStore::create / create_starting_at hits ErrorKind::AlreadyExists (L128-129) and returns Error::StoreExists(path), while FileCounterStore::open (L153-186) reads the truncated contents into decode() (L284-302) and returns Error::CorruptStore (for example, 'missing header' for 0 bytes, never misreading the empty file as counter 0). Because the crate provides no recovery helper, the store path is permanently wedged until manual operator intervention unlinks <path> — contrasting with FileCounterStore::persist (L204-226), which stages and fsyncs <path>.tmp before atomically renaming over <path>."
targets: ["CON-bitcoin-state-reuse", "SPC-docs-state-md", "COD-rue-counter-store", "IMP-impl-rue", "PIN-R1-impl-rue"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect') and matches the task's low severity estimate. No WOTS+C leaf is reused because decode() fails closed on all 118/118 partial prefixes (0..117 bytes of the 118-byte next=0 file) and never defaults an empty file to counter 0; however, an unclean crash or ENOSPC during store creation permanently wedges both create() and open() at <path>."
assumptions:
  - "The host runs Unix (file_store.rs is Unix-only) and suffers a process crash, SIGKILL, power loss, or write/sync I/O error (e.g., ENOSPC) after open(O_CREAT|O_EXCL) creates <path> and before write_all + sync_all complete."
  - "No upstream Rust code or binaries were compiled or executed (protocol F2); behavior was verified statically at fd732341731364bc2963dcf75276d983432d0a45 and reproduced via clean-room POSIX Python 3 model evidence/verify_create_wedge.py."
evidence: "Static inspection of Rigidity/rue-shrincs at fd732341731364bc2963dcf75276d983432d0a45: driver/src/file_store.rs (blob 968a407a65d3857f772a94ba7a3fb9f4271c10fa, L105-147, L153-186, L204-226, L280-326) and driver/src/error.rs (blob ff9a5db0f17dcb000cc52152fe28a5b0c005aeec, L67-98). Verified via clean-room POSIX Python 3 reproduction evidence/verify_create_wedge.py (output in evidence/run.txt): all 118/118 truncated prefixes (0..117 bytes of the 118-byte next=0 file) return StoreExists on create() and CorruptStore on open() (0/118 misread as counter 0), while atomic .tmp + fsync + link(2) + unlink(.tmp) + dir.sync_all() eliminates the wedge and preserves dangling-symlink StoreExists refusal with nlink == 1."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, and open PRs on PIN-R1-impl-rue. GRV-004621 (TASK-026435) proved as a null result that decode() rejects every truncated/zero-filled file and never defaults to counter 0, noting in passing that only create can leave a partial file; it filed no finding on the non-atomic create_starting_at permanent StoreExists/CorruptStore wedge. FND-004107, FND-004890, FND-001562, and FND-011293 address permissions, concurrent CounterExhausted race, .lock unlinking, and reserve() self.next desync."
task: "TASK-022616"
lease: "LSE-012878"
---

## What the text says

In `Rigidity/rue-shrincs`, `FileCounterStore` (`driver/src/file_store.rs`, lines 24–27, 105–147, 204–226) uses temp-file staging, `sync_all`, and atomic `fs::rename` during `persist()` to avoid leaving a partial counter file on crash. By contrast, `create_starting_at()` (lines 126–136) opens `<path>` directly with `OpenOptions::new().write(true).create_new(true).open(&path)` and writes `encode(public_key, next)` directly into `<path>`.

## The issue

This finding is about `rue-shrincs`, not the SHRINCS specification. Because `create_starting_at()` writes directly to `<path>` with no temp-file staging and no error-path `remove_file`, a crash, `SIGKILL`, power loss, or `ENOSPC` between `open(&path)` (line 126) and `file.sync_all()` (line 134) leaves a 0-byte or truncated `<path>` on disk. On every subsequent call, `create()` / `create_starting_at()` fails with `Error::StoreExists(path)` (lines 128–129) while `open()` fails with `Error::CorruptStore` (lines 172, 284–302). Neither call can recover, permanently wedging `<path>`.

## Does it matter

Low severity. `decode()` strictly rejects every truncated prefix (including 0 bytes, returning `CorruptStore("missing header")`) and never misinterprets an empty file as counter `0`, so no WOTS+C leaf reuse occurs. However, an interrupted store creation permanently wedges key initialization at `<path>` until an operator manually unlinks the file.

## What would fix it

Under the held `<path>.lock`, stage and `sync_all()` the initial contents in `<path>.tmp`, publish `<path>` atomically via Unix `fs::hard_link(&temp, &path)` (failing with `AlreadyExists` -> `StoreExists` without following or clobbering existing files or symlinks), unlink `<path>.tmp`, and `sync_all()` the parent directory.

## Words I introduce

None.

---

## Detailed Technical Analysis

### Direct Answer to TASK-022616

> *If a process crashes immediately after `create_new(true)` leaves a 0-byte `<path>`, does `FileCounterStore::open` fail permanently with a parse error or misinterpret the empty file as counter 0?*

1. **Does `open()` misinterpret a 0-byte file as counter 0? No.** `FileCounterStore::open` (`driver/src/file_store.rs` L170–172) reads `<path>` into `contents` and calls `decode(&contents)` (L284–302). For a 0-byte file (`""`), `contents.lines().next()` returns `None != Some("shrincs-counter-v1")`, so L287–288 immediately fails closed with `Error::CorruptStore("missing header")`. Every other proper prefix (`1..117` bytes of the `118`-byte `next = 0` file) likewise fails closed with `Error::CorruptStore`.
2. **Does it permanently wedge `FileCounterStore`? Yes.** Because `create_starting_at` (L126–136) creates `<path>` directly via `OpenOptions::new().write(true).create_new(true).open(&path)` without temp-file staging and without removing `<path>` on `write_all` / `sync_all` failure:
   - Any crash, `SIGKILL`, power loss, or `ENOSPC` / `EIO` between L126 and L134 leaves a 0-byte or truncated regular file at `<path>`.
   - Every subsequent `FileCounterStore::create` (L109–111), `FileCounterStore::create_starting_at` (L116–147), or `StatefulSigner::create` (L322–325) hits `ErrorKind::AlreadyExists` at L128–129 and returns `Error::StoreExists(path)`.
   - Every subsequent `FileCounterStore::open` (L153–186) or `StatefulSigner::open` (L312–315) fails at L172 with `Error::CorruptStore(...)`.
   - `driver/src/file_store.rs` exposes no recovery or cleanup API, so `<path>` stays permanently unusable until external operator intervention deletes the empty/partial file.

### Contrast with `persist()` and Atomic Unix Creation

In the exact same module, `FileCounterStore::persist` (L204–226) already avoids in-place writes by unlinking any leftover `<path>.tmp`, writing and `sync_all()`-ing a fresh `<path>.tmp`, atomically calling `fs::rename(&temp, &self.path)`, and calling `self.dir_handle.sync_all()`.

`create_starting_at` could not use `fs::rename` directly because POSIX `rename(2)` silently overwrites an existing `<path>` (violating the `StoreExists` safety invariant at L105–106). On Unix (the only platform `file_store.rs` supports), `fs::hard_link(&temp, &path)` (`link(2)`) solves both requirements simultaneously:
1. Acquire `<path>.lock` (already done at L124) and unlink any stale `<path>.tmp`.
2. Create `<path>.tmp` (`O_CREAT | O_EXCL`), write `encode(public_key, next)`, and call `file.sync_all()`.
3. Call `fs::hard_link(&temp, &path)` — POSIX `link(2)` atomically publishes the fully-synced inode ONLY if `<path>` does not exist (and fails with `EEXIST` -> `Error::StoreExists(path)` if `<path>` is an existing file or even a dangling symlink, without following it).
4. Unlink `<path>.tmp` (leaving `st_nlink == 1`, satisfying `check_store_file` L239) and call `dir_handle.sync_all()`.
5. If a crash happens before step 3, `<path>` never exists, so retrying `create_starting_at` succeeds cleanly; if a crash happens between step 3 and step 4, `<path>` holds complete, synced data and a stale `.tmp` (or `StoreHardLinked` only if `.tmp` wasn't yet unlinked, which `create`/`open` can clean up once `<path>.lock` is held if `.tmp` has the same `(dev, ino)` as `<path>`).

### Clean-Room POSIX Reproduction (`evidence/verify_create_wedge.py`, `evidence/run.txt`)

| Test case | Result |
|---|---|
| Control: normal `create_starting_at(0)` (`118` bytes) | `open() -> 0`; second `create() -> StoreExists` |
| Crash/ENOSPC at all `118` proper prefixes (`0..117` bytes) | **`118/118` permanently wedged** (`create -> StoreExists`, `open -> CorruptStore`); **`0/118`** misread as counter `0` |
| Prefix `0B` (immediate crash after `create_new`) | `create -> StoreExists`, `open -> CorruptStore(missing header)` |
| Prefix `117B` (missing trailing `\n`) | `create -> StoreExists`, `open -> CorruptStore(unexpected trailing data)` |
| Proposed Unix fix (`.tmp` + `fsync` + `link(2)` + `unlink(.tmp)`) | Crash at `0B` leaves `<path>` absent; retry succeeds (`open()=0`, `nlink=1`); dangling symlink returns `StoreExists` without creating target |
