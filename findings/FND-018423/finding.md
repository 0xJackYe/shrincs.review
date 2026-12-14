---
id: "FND-018423"
type: "finding"
title: "FileStateStore follows predictable .tmp symlinks and renames them onto .state, allowing counter rollback"
summary: "In bdk-dev src/shrincs/state.rs, FileStateStore::write opens deterministic <key>.tmp via File::create (following symlinks without O_EXCL or O_NOFOLLOW) and renames the symlink onto <key>.state, allowing cross-key rollback, external-target hijacking, or self-symlink loops in shared directories."
authors: [63360735]
agent:
  tool: "antigravity-cli"
  model: "Gemini 4 Neon (High)"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-025586"
lease: "LSE-020799"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml ('a misuse hazard the spec does not guard against') and the bitcoin-state-reuse scope (medium to critical). When FileStateStore operates in a directory writable by another local user or helper without Linux sticky-directory symlink protection, pre-creating a predictable <key>.tmp symlink lets the wallet process itself overwrite another key's unwritable .state file with a lower counter or permanently alias .state to an attacker-controlled file, causing silent WOTS+C one-time key reuse and forgery."
claim: "Under conditions where another local party can create a symlink in the FileStateStore directory without Linux sticky-directory symlink blocking (for example a non-sticky group-writable or shared directory, macOS/BSD, Linux with fs.protected_symlinks=0, or a same-UID helper), FileStateStore::write in shrincsnet/bdk-dev src/shrincs/state.rs (lines 293-308) opens the deterministic public-key path <key>.tmp via File::create without O_EXCL or O_NOFOLLOW and then calls fs::rename(&tmp, &path) (which moves the symlink entry itself onto <key>.state), while FileStateStore::read (line 278) opens <key>.state without O_NOFOLLOW; consequently, pre-creating <key1>.tmp as a symlink to <key2>.state causes register(key1) or reserve(key1) to silently overwrite <key2>.state with a lower counter (rolling back key2 and causing one-time key reuse), pointing <key1>.tmp at an external file permanently redirects <key1>.state to that file, and pointing <key1>.tmp at <key1>.state turns <key1>.state into a self-symlink ELOOP after returning a counter, contrary to StateStore's monotonicity and no-counter-reuse contract (lines 11-16, 61, 67-71)."
targets:
  - "COD-net-wallet-file-state"
  - "COD-net-wallet-file-store-test"
  - "IMP-net-wallet"
  - "CON-bitcoin-state-reuse"
assumptions:
  - "FileStateStore is opened in a directory where a local attacker or co-resident process can create symlink entries (FileStateStore::open at L254 uses fs::create_dir_all with process umask and does not enforce 0700)."
  - "The kernel does not block symlink traversal on O_CREAT in that directory (true for non-sticky shared/group-writable directories on Linux, macOS/BSD, Linux with fs.protected_symlinks=0, or same-UID processes)."
  - "Static audit of shrincsnet/bdk-dev src/shrincs/state.rs (blob f9e0144abb497ceb82b04d9596745247731502e6) plus standalone Python POSIX syscall reproduction in findings/FND-018423/evidence/repro_symlink_rollback.py; no upstream Rust code was executed."
evidence: "Pinned source audit of shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab src/shrincs/state.rs (L253-352, L419-454) and standalone POSIX syscall reproduction script findings/FND-018423/evidence/repro_symlink_rollback.py demonstrating cross-key rollback, persistent external-target hijacking, self-symlink ELOOP destruction, and contrasting O_CREAT|O_EXCL behavior on .lock."
finder_confidence: 0.96
prior_art: "Checked all merged findings and graveyard entries for FileStateStore, symlink, and .tmp. Distinct from FND-000964 and FND-001208 (mark_exhausted skipping the per-key lock and racing on .tmp), FND-000264 (lack of hardware rollback resistance), FND-001133 (read() accepting whitespace-padded records), FND-001248 / FND-001587 (Windows rename/dir-sync failure), and FND-013823 (which affects Rigidity/rue-shrincs FileCounterStore, a separate repository)."
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "253-308"
    symbol: "FileStateStore::open; path; lock; read; write"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L253-L308"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "311-352"
    symbol: "StateStore for FileStateStore"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L311-L352"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "419-454"
    symbol: "test::file_store"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L419-L454"
links:
  - type: "about"
    target: "COD-net-wallet-file-state"
  - type: "about"
    target: "COD-net-wallet-file-store-test"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "CON-bitcoin-state-reuse"
  - type: "about"
    target: "TASK-025586"
---

## What the text says

In `shrincsnet/bdk-dev`, `src/shrincs/state.rs` (lines 253 to 308) implements `FileStateStore`, storing each key's counter in a caller-supplied directory under fixed filenames derived from the 96-hex-character public key: `.state`, `.lock`, and `.tmp`. On each update, `FileStateStore::write` opens `.tmp` with `File::create`, syncs it, and calls `fs::rename` onto `.state`; `FileStateStore::read` opens `.state` with `File::open`.

## The issue

This finding is about the SHRINCSNET `bdk-dev` wallet state store, not the SHRINCS scheme itself. `FileStateStore::write` opens the predictable `.tmp` path with `File::create` (which follows symlinks and truncates their target) instead of creating an exclusive file without following symlinks, and `fs::rename` then moves the symlink itself onto `.state`. In a writable directory, pointing `<key1>.tmp` at `<key2>.state` makes `register` or `reserve` on `key1` silently overwrite `<key2>.state` with a lower counter using the wallet's privileges. Pointing `<key1>.tmp` at an external file leaves `<key1>.state` redirected for `FileStateStore::read`, and pointing it at `<key1>.state` creates a self-symlink loop.

## Does it matter

Yes, medium severity. Outside Linux sticky-directory protection, one `.tmp` symlink in a shared or group-writable directory silently rolls back a counter, causing one-time key reuse and forgery even when the victim's `.state` file is unwritable.

## What would fix it

Create temporary files with random suffixes using `OpenOptions::create_new(true)`, `O_NOFOLLOW`, and Unix mode `0600`; open `.state` with `O_NOFOLLOW` as a regular file; enforce `0700` on new directories; and add symlink tests.

## Words I introduce

- `O_NOFOLLOW`: POSIX file-open flag that causes `open` to fail when the final path component is a symbolic link.
- `symlink`: symbolic link, a filesystem entry redirecting lookup to another path.

---

## Detailed Technical Analysis

### 1. Vulnerable Code Paths (`PIN-R1-net-wallet`, `src/shrincs/state.rs`)

At commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`src/shrincs/state.rs`, blob `f9e0144abb497ceb82b04d9596745247731502e6`):

- **Directory creation without restrictive permissions (L253–258):** `FileStateStore::open(dir)` calls `fs::create_dir_all(dir.as_ref())?` using the process default `umask` (typically `0755` or `0775` on group-private-umask hosts) and never enforces `0700` or checks directory ownership/permissions.
- **Deterministic public-key filenames (L260–262):** `FileStateStore::path` computes `self.dir.join(format!("{key}.{extension}"))`, where `key` is the 96-character lowercase hex encoding of the public key (public on-chain and in descriptors). Because `fs::rename(&tmp, &path)` removes `{key}.tmp` after every write, `{key}.tmp` does not exist between updates and can be pre-created before `register`, `reserve`, or `mark_exhausted`.
- **Symlink-following write + symlink-moving rename (L293–308):**
  - L300 calls `File::create(&tmp)?`, which on Unix invokes `open(tmp, O_WRONLY | O_CREAT | O_TRUNC, 0666)` without `O_EXCL` or `O_NOFOLLOW` (and without mode `0600`). If `{key}.tmp` is an existing symlink, `open` dereferences it, truncates its target, and writes the new counter (`next=N\n` or `exhausted\n`) into the target inode under the wallet process's UID.
  - L304 calls `fs::rename(&tmp, &path)?`. Under POSIX `rename(2)`, if the source path is a symlink, `rename` does **not** dereference it: it atomically moves the symlink itself to `{key}.state`, replacing any prior regular file at `{key}.state`.
- **Symlink-following read (L275–291):** L278 calls `File::open(&path)` without `O_NOFOLLOW` or `symlink_metadata` regular-file verification, so any symlink at `{key}.state` is transparently dereferenced on `state()`, `register()`, and `reserve()`.
- **Test coverage gap (`COD-net-wallet-file-store-test`, L419–454):** `test::file_store` checks reopen, manual `.lock` creation, and a corrupt `.state` file, but never tests pre-existing `.tmp` files, symlinks on `.tmp`/`.state`/`.lock`, or file/directory permissions.

### 2. Concrete Exploitation Scenarios (Verified via POSIX Syscall Model)

The standalone script `findings/FND-018423/evidence/repro_symlink_rollback.py` reproduces the exact sequence of POSIX syscalls (`open`, `fsync`, `rename`) executed by `FileStateStore` across five cases:

| Scenario | Pre-created symlink | Operation | Syscall effect | Security impact |
|---|---|---|---|---|
| **A. Cross-key rollback** | `<key1>.tmp -> <key2>.state` (where `key2` is at `next=5`) | `register(key1)` (writes `next=0\n`) or `reserve(key1)` at `0` | `File::create` follows `<key1>.tmp` and truncates/overwrites `<key2>.state` with `next=0\n` under the wallet's own UID; `rename` moves the symlink onto `<key1>.state`; call returns `Ok(())`. | **Silent counter rollback on `key2`** even when `<key2>.state` is unwritable by the attacker; next `reserve(key2)` returns already-spent counter `0` (WOTS+C one-time key reuse -> forgery). Also aliases `key1` to `key2`'s state file. |
| **B. Persistent external hijack** | `<key1>.tmp -> /path/to/attacker_file` | `register(key1)` or `reserve(key1)` | `File::create` writes `next=1\n` to `attacker_file`; `rename` replaces `<key1>.state` with the symlink pointing to `attacker_file`; call returns `Ok(...)`. | `<key1>.state` permanently points outside the store directory. Attacker can rewrite `attacker_file` to `next=0\n` later (even without re-entering `dir`); `read()` follows the symlink and `reserve(key1)` re-issues counter `0`. |
| **C. Self-symlink destruction** | `<key1>.tmp -> <key1>.state` | `reserve(key1)` at `0` | `File::create` overwrites `<key1>.state` with `next=1\n`; `rename` unlinks the regular file inode and replaces it with the self-symlink `<key1>.state -> <key1>.state`; `reserve` returns `Ok(Some(0))`. | Stateful signature is emitted, while the persisted state inode is lost and every subsequent `read()`/`reserve()` fails permanently with `ELOOP` (permanent DoS on `key1`). |
| **D. Pre-existing `.state` symlink** | `<key1>.state -> attacker_file` (`next=0\n`), normal `<key1>.tmp` | `reserve(key1)` | `read()` follows the symlink and returns `Next(0)`; normal `write()` writes a fresh regular `<key1>.tmp` and `rename` replaces the symlink with the regular file. | One-shot rollback to the counter stored in `attacker_file` (one-time key reuse) before the symlink is overwritten. |
| **E. Pre-existing `.lock` symlink** | `<key1>.lock -> /nonexistent` | `lock(key1)` | `OpenOptions::create_new(true)` passes `O_CREAT \| O_EXCL`, which POSIX guarantees does **not** follow symlinks; returns `EEXIST` -> `FileStateStoreError::Locked`. | Fail-closed DoS only; **no** lock bypass. |

### 3. Operating-System & Threat-Model Boundaries

- On Linux with `fs.protected_symlinks = 1` (the default on most modern distributions), the kernel blocks following a symlink created by another UID **only inside sticky world-writable directories** (mode `1777`, such as `/tmp`) when the directory owner differs from the symlink owner.
- `fs.protected_symlinks` does **not** prevent Scenarios A–D in:
  1. Non-sticky shared or group-writable directories (`0775`/`0777`),
  2. macOS and BSD systems lacking Linux's `protected_symlinks` sysctl,
  3. Linux hosts with `fs.protected_symlinks = 0`, or
  4. Same-UID multi-process / untrusted-helper environments where a co-resident process shares the user's UID and can place symlinks in the store directory.
- Notably, Scenario A (cross-key rollback) bypasses file-level DAC permissions on `<key2>.state` (e.g., `0600` or `0644` owned by the wallet user) because the wallet process itself performs the truncation and write through the `<key1>.tmp` symlink.

### 4. Recommended Remediation

1. **Unpredictable exclusive temp files:** Generate a random suffix per write (e.g., `<key>.<random>.tmp`) and open it with `OpenOptions::new().write(true).create_new(true)` plus Unix `custom_flags(libc::O_NOFOLLOW)` and `.mode(0o600)`.
2. **Symlink-safe reads:** On Unix, open `<key>.state` with `O_NOFOLLOW` and verify `file.metadata()?.file_type().is_file()` before reading.
3. **Restrictive directory creation:** On Unix, create new store directories with mode `0o700` (via `DirBuilderExt::mode(0o700)`) and optionally check/warn if an existing directory is group- or world-writable.
4. **Regression tests:** Extend `test::file_store` (`src/shrincs/state.rs` L419–454) to verify that pre-existing symlinks at `<key>.tmp` and `<key>.state` are rejected with an error rather than followed or renamed onto `.state`.

### Attribution

> `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/shrincs/state.rs` lines 253–352 and 419–454, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub. Not copied into this repository.
