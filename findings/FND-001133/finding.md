---
id: "FND-001133"
type: "finding"
title: "FileStateStore::read accepts truncated, whitespace-padded, and non-canonical counter files instead of returning Corrupt"
summary: "FileStateStore::read uses trim_end() and u64::from_str without requiring a terminating LF or canonical decimal digits. Truncated multi-digit files (next=1 from next=10), trailing-whitespace-corrupted digits, and leading-zero forms parse as smaller counters."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "185-214"
    symbol: "FileStateStoreError"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L185-L214"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "275-308"
    symbol: "FileStateStore::read; FileStateStore::write"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L275-L308"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "314-352"
    symbol: "StateStore for FileStateStore"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L314-L352"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "417-454"
    symbol: "file_store"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L417-L454"
links:
  - type: "about"
    target: "COD-net-wallet-file-state"
  - type: "about"
    target: "COD-net-wallet-file-store-test"
  - type: "about"
    target: "CON-bitcoin-state-reuse"
  - type: "about"
    target: "PIN-R1-net-wallet"
license: "MIT"
finding_type: "impl-bug"
claim: "Under the condition that a FileStateStore state file at PIN-R1-net-wallet (shrincsnet/bdk-dev 88a2202a, src/shrincs/state.rs) is truncated mid-number (losing its trailing LF and one or more trailing decimal digits, e.g., next=10\\n truncated to next=1), has trailing decimal digit(s) corrupted into whitespace (e.g., a 1-bit flip 0x30->0x20 turning next=10\\n into next=1 \\n), or has a leading digit corrupted into '0' or '+' (e.g., next=15\\n -> next=05\\n or next=+5\\n), FileStateStore::read (L275-291) silently accepts the file and returns a strictly smaller KeyState::Next counter rather than FileStateStoreError::Corrupt. Subsequent FileStateStore::reserve (L326-346) then hands out an already-consumed WOTS+C counter and overwrites the file with the rolled-back successor. This occurs because read() calls content.trim_end() (stripping arbitrary trailing Unicode White_Space without requiring the single LF written by FileStateStore::write at L297-298) and delegates number parsing to u64::from_str (accepting leading '+' and leading zeros), contrary to the documented fail-closed corruption contract (FileStateStoreError::Corrupt at L197-198 and the file_store test comment at L444) and the canonical wire format emitted by write()."
targets:
  - "COD-net-wallet-file-state"
  - "COD-net-wallet-file-store-test"
  - "CON-bitcoin-state-reuse"
  - "PIN-R1-net-wallet"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' In normal single-writer POSIX operation, FileStateStore::write (state.rs L293-308) writes the canonical LF-terminated payload to a temporary file, calls sync_all(), atomically renames it over <key>.state, and syncs the directory. Reaching a truncated, trailing-whitespace-corrupted, or leading-zero state file therefore requires a fault outside FileStateStore::write's normal atomic-rename path (such as storage or filesystem truncation, a partial non-atomic copy, single-bit media corruption, or an external tool modifying the file). Because no normal-use path produces these malformed files in isolation, this is not claimed as medium or high. It is above informational because it is a concrete parser implementation bug whose silent acceptance turns detectable framing/encoding corruptions into WOTS+C counter rollback and reuse on the very next reserve(), and the existing test suite (L444-453) tests only one malformed string (next=banana\\n)."
assumptions:
  - "A key's state file <key>.state already holds a multi-digit counter (n >= 10) written by FileStateStore::write, or a non-canonical file is introduced by external tooling, partial copy, storage truncation, or bit corruption."
  - "Normal single-writer POSIX operation of FileStateStore::write uses atomic rename after sync_all() and does not itself truncate <key>.state; a separate concurrency hazard involving unlocked mark_exhausted is outside this finding."
evidence: "Static inspection of src/shrincs/state.rs (blob f9e0144abb497ceb82b04d9596745247731502e6 at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab) and reproducible Rust integration test findings/FND-001133/evidence/parser_audit.rs executed against bdk_wallet with rustc 1.100.0 (captured output in findings/FND-001133/evidence/parser_audit.out; test_network: none). All 60 test cases plus 3 end-to-end FileStateStore::reserve counter-reuse assertions and a u64::MAX round-trip assertion pass, confirming exact accept/reject behaviour across truncated, padded, CRLF, NUL, invalid-UTF-8, overflow, leading-zero, plus-sign, and spliced multi-line inputs."
finder_confidence: 0.95
prior_art: "Checked all CON-prior-art-* nodes (none relate to bdk-dev state persistence), merged findings and graveyard records on main (FND-000160 covers p2mr_signet colocating seeds and state; FND-000186 covers unbounded per-call counter drain via hostile PSBTs; FND-000264 covers FileStateStore using plain-text filesystem storage without rollback resistance or MACs; GRV-000129 covers committed reservation semantics; GRV-000137 covers commit-before-sign ordering), and open PRs/tasks on FileStateStore (FND-000964 covers mark_exhausted skipping the lock; TASK-003302 covers register locking; TASK-003303 covers crash between rename and unlock; TASK-003306 covers symlink traversal and umask; TASK-003395 covers u64::MAX serialization tests). None examines FileStateStore::read's plain-text parser grammar or silent rollback on truncated/whitespace-corrupted/non-canonical state files."
task: "TASK-003308"
lease: "LSE-001990"
follow_ups:
  - title: "Does FileStateStore::write fail on Windows after rename when syncing the directory?"
    question: "In src/shrincs/state.rs L306, FileStateStore::write calls File::open(&self.dir)?.sync_all()? immediately after fs::rename(&tmp, &path)? (L304). On Windows, File::open on a directory fails with PermissionDenied. Does this cause register() to return an error after already persisting <key>.state, and cause reserve() to permanently leak the lock file on every reservation on Windows?"
    why: "If directory open fails after rename on Windows, FileStateStore is broken on a tier-1 Rust std target and wedges keys behind leaked lock files after mutating state."
    targets: ["COD-net-wallet-file-state", "COD-net-wallet-file-store-test"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does p2mr_signet Stored::load silently misread corrupted or truncated wallet files?"
    question: "In examples/p2mr_signet.rs L125-137, Stored::load parses line 3 with `next()? == \"hybrid\"` (mapping any unrecognized string to plain) and treats a missing line 4 as `secp256k1_secret: None`. Can a typo, corruption, or 3-line truncation of a hybrid/secp256k1 wallet file silently derive a different P2MR descriptor and address instead of failing closed?"
    why: "Silently deriving a mismatched descriptor from a corrupted or truncated wallet file can cause funds to be sent to or looked up under the wrong script tree without warning."
    targets: ["IMP-net-wallet", "PIN-R1-net-wallet"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# FileStateStore::read accepts truncated, whitespace-padded, and non-canonical counter files instead of returning Corrupt

## Answer to TASK-003308

**Question:** Can `FileStateStore`'s plain-text parser misread truncated, padded, or CRLF counter files?

**Yes, with an important split between what fails closed and what silently rolls back.**

At `PIN-R1-net-wallet` (`shrincsnet/bdk-dev` commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/shrincs/state.rs` blob `f9e0144abb497ceb82b04d9596745247731502e6`), `FileStateStore::write` (L293-308) emits a strict canonical two-form wire format:

- `next=<n>\n` (canonical base-10 `u64` with no leading `+` and no leading zeros unless `n == 0`, terminated by a single ASCII LF `0x0a`), or
- `exhausted\n`.

However, `FileStateStore::read` (L275-291) does **not** enforce that format. It reads the file into a `String` (L278-282), strips *all* trailing Unicode `White_Space` via `content.trim_end()` (L283), checks `"exhausted"` (L284), and otherwise strips `"next="` and calls `u64::from_str` (`n.parse::<u64>()`, L285-288). Because of those two permissive choices (`trim_end()` and `u64::from_str`), `read()` misreads three classes of malformed counter files as valid, **strictly smaller** counters instead of returning `FileStateStoreError::Corrupt`:

1. **Prefix-truncated multi-digit counter files:** Because a terminating `\n` is not required, truncating `next=10\n` (8 bytes) by 2 bytes to `next=1` (6 bytes) — or `next=123\n` to `next=1` or `next=12`, or `next=18446744073709551615\n` to `next=1844674407370955161` — parses as `Ok(Some(KeyState::Next(1)))` (or `Next(12)`, etc.) instead of `Corrupt`.
2. **Trailing-whitespace-corrupted digits:** Because `trim_end()` strips arbitrary trailing Unicode `White_Space` (`' '`, `'\t'`, `'\r'`, `'\n'`, U+00A0, U+2003, etc.), replacing trailing decimal digit(s) with whitespace — including a single-bit flip `0x30 ('0') ^ 0x10 = 0x20 (' ')` that turns `next=10\n` into `next=1 \n`, or replacing `'0'` with `'\r'` (`next=1\r\n`), `'\t'` (`next=1\t\n`), or `'\n'` (`next=1\n\n`) — silently parses as `Ok(Some(KeyState::Next(1)))`.
3. **Non-canonical `u64::from_str` forms (leading zeros and leading `+`):** `u64::from_str` accepts leading zeros (`next=05\n`, `next=00\n`) and a leading `'+'` (`next=+1\n`, `next=+0\n`). Thus a single-bit flip `0x31 ('1') ^ 0x01 = 0x30 ('0')` turning `next=15\n` into `next=05\n`, or corrupting `'1'` into `'+'` (`next=+5\n`), silently parses as `Next(5)` even though `write()` never emits leading zeros or `'+'`.

On the next `FileStateStore::reserve()` call (L326-346), `FileStateStore` hands out that already-consumed counter (e.g., `1` or `5`) and atomically overwrites `<key>.state` with the rolled-back successor (`next=2\n` or `next=6\n`), leading to WOTS+C one-time leaf reuse (`CON-bitcoin-state-reuse`).

**What CRLF and other malformed inputs do:**

- **Intact CRLF files (`next=5\r\n`, `exhausted\r\n`):** Accepted without error by `trim_end()`. On an intact counter file, CRLF does not change the parsed integer (`5` stays `5`), though it violates canonical framing and creates ambiguity with digit-to-CR corruption (`next=10\n` -> `next=1\r\n` -> `Next(1)`).
- **Intact trailing padding (`next=5   \t\r\n\n`, Unicode NBSP/EM-space, trailing blank lines):** Accepted as `Next(5)` by `trim_end()`.
- **Inputs properly rejected (fail closed):** Empty file (`""`), `next=`, `next=\n`, `exh`/`exhauste`, leading whitespace (`" next=5\n"`, `"\tnext=5\n"`, `"\nnext=5\n"`), UTF-8 BOM, internal whitespace (`"next= 5\n"`), NUL bytes in any position (`"next=5\0"`, `"next=5\n\0"`, `"\0next=5\n"`), negative numbers (`"next=-1\n"`), underscores (`"next=1_000\n"`), hex (`"next=0x10\n"`), `u64` overflow (`"next=18446744073709551616\n"`), and multi-line/spliced files with non-whitespace after the newline (`"next=1\ned\n"`, `"next=1\nnext=99\n"`, `"exhausted\nnext=0\n"`, `"next=1\nexhausted\n"`) all return `Err(FileStateStoreError::Corrupt(_))`.
- **Invalid UTF-8 (`b"next=5\xff\n"`, `b"\xff\xfe"`):** Fails closed via `file.read_to_string(&mut content)?` (L279), returning `Err(FileStateStoreError::Io(InvalidData))` rather than `Corrupt`. Because `register()` (L316) and `reserve()` (L332) propagate all errors from `read()`, invalid UTF-8 never resets state or falls back to `Ok(None)`.

## Complete Empirical Test Matrix

All 60 input cases plus 3 end-to-end counter-reuse checks and a `u64::MAX` round-trip check were executed directly against `bdk_wallet::shrincs::FileStateStore` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`findings/FND-001133/evidence/parser_audit.rs` and `parser_audit.out`, `test_network: none`):

| Input class | Representative raw bytes | Observed `FileStateStore::state` | Expected under strict framing | Risk |
|---|---|---|---|---|
| Canonical | `b"next=10\n"`, `b"exhausted\n"` | `Next(10)`, `Exhausted` | Accept | None |
| Canonical `u64::MAX` | `b"next=18446744073709551615\n"` | `Next(u64::MAX)` (then `reserve` writes `exhausted\n`) | Accept | None |
| Prefix truncation (multi-digit) | `b"next=1"` (from `next=10\n`), `b"next=12"` (from `next=123\n`), `b"next=1844674407370955161"` | `Next(1)`, `Next(12)`, `Next(1844674407370955161)` | `Corrupt` | **Silent rollback & counter reuse** |
| Missing trailing LF (intact) | `b"next=0"`, `b"next=10"`, `b"exhausted"` | `Next(0)`, `Next(10)`, `Exhausted` | `Corrupt` | Removes truncation terminator |
| Short truncation / empty | `b""`, `b"n"`, `b"next"`, `b"next="`, `b"exh"`, `b"exhauste"` | `Corrupt` | `Corrupt` | Safe (fails closed) |
| Trailing digit -> whitespace | `b"next=1 \n"`, `b"next=1\t\n"`, `b"next=1\r\n"`, `b"next=1\n\n"` | `Next(1)` | `Corrupt` | **Silent rollback & counter reuse** |
| Trailing CRLF / whitespace padding | `b"next=5\r\n"`, `b"next=5\r"`, `b"next=5   \t\r\n\n"`, `"next=5\u{00A0}\u{2003}\n"`, `b"next=1\n\n\n"` | `Next(5)` / `Next(1)` | `Corrupt` | Non-canonical framing accepted |
| Leading whitespace / BOM / internal space | `b" next=5\n"`, `b"\tnext=5\n"`, `b"\nnext=5\n"`, `b"\xef\xbb\xbfnext=5\n"`, `b"next= 5\n"` | `Corrupt` | `Corrupt` | Safe (fails closed) |
| NUL bytes anywhere | `b"next=5\0"`, `b"next=5\0\n"`, `b"next=5\n\0"`, `b"\0next=5\n"`, `b"exhausted\0\n"` | `Corrupt` | `Corrupt` | Safe (fails closed) |
| Invalid UTF-8 | `b"next=5\xff\n"`, `b"\xff\xfe"` | `Io(InvalidData)` | `Corrupt` or `Io` | Safe (fails closed; `Io` instead of `Corrupt`) |
| Leading `+` or leading zeros | `b"next=+1\n"`, `b"next=+0\n"`, `b"next=00\n"`, `b"next=05\n"`, `b"next=+0005\n"` | `Next(1)`, `Next(0)`, `Next(0)`, `Next(5)`, `Next(5)` | `Corrupt` | **Silent rollback on `next=15\n` -> `next=05\n` / `next=+5\n`** |
| Negative / underscore / hex / overflow | `b"next=-1\n"`, `b"next=-0\n"`, `b"next=1_000\n"`, `b"next=0x10\n"`, `b"next=18446744073709551616\n"` | `Corrupt` | `Corrupt` | Safe (fails closed) |
| Spliced / multi-line non-whitespace | `b"next=1\ned\n"`, `b"next=1\nnext=99\n"`, `b"exhausted\nnext=0\n"`, `b"next=1\nexhausted\n"`, `b"next=1 2\n"` | `Corrupt` | `Corrupt` | Safe (fails closed) |

## End-to-End Counter Reuse Reproduction

In `findings/FND-001133/evidence/parser_audit.rs`, a `Structure::balanced(5)` key is registered and reserves counters `0..=9` via `FileStateStore::reserve`, producing canonical disk state `b"next=10\n"` (8 bytes). Three minimal corruptions then all cause `reserve()` to hand out an already-spent counter and overwrite `<key>.state` with a rolled-back value:

1. **2-byte prefix truncation (`b"next=10\n"` -> `b"next=1"`):** `state()` returns `Ok(Some(KeyState::Next(1)))`, `reserve()` returns `Ok(Some(1))` (reusing counter `1`), and writes `b"next=2\n"`.
2. **1-bit flip in trailing `'0'` (`0x30 ^ 0x10 = 0x20`, `b"next=10\n"` -> `b"next=1 \n"`):** `state()` returns `Ok(Some(KeyState::Next(1)))`, `reserve()` returns `Ok(Some(1))`, and writes `b"next=2\n"`.
3. **1-bit flip in leading `'1'` (`0x31 ^ 0x01 = 0x30`, `b"next=15\n"` -> `b"next=05\n"`):** `state()` returns `Ok(Some(KeyState::Next(5)))`, `reserve()` returns `Ok(Some(5))`, and writes `b"next=6\n"`.

The existing unit test `file_store` (`COD-net-wallet-file-store-test`, `src/shrincs/state.rs` L444-453) checks only one corrupt payload (`b"next=banana\n"`) and therefore does not catch any of these permissive parser paths.

## Strongest Counterarguments & Scope Boundaries

1. **Normal single-writer POSIX writes are atomic:** `FileStateStore::write` (L293-308) writes to `<key>.tmp`, calls `file.sync_all()`, closes the handle, atomically renames `<key>.tmp` over `<key>.state`, and syncs the directory. Under a healthy POSIX filesystem and single writer, `<key>.state` is never truncated mid-write. This is why the finding is rated `low` (defence-in-depth parser bug) rather than `medium` or `high`.
2. **Grammar validation cannot substitute for cryptographic integrity:** Even a strict parser cannot detect a corruption that turns one canonical counter into another canonical counter (e.g., `next=25\n` -> `next=15\n`). Absence of authenticated/rollback-resistant storage is already tracked by `FND-000264`. Still, a strict parser eliminates an entire class of trivial prefix-truncation and whitespace/leading-zero rollback modes at zero runtime cost.
3. **Distinct from concurrency bugs:** `mark_exhausted` racing without a lock (`FND-000964`) and `register` locking (`TASK-003302`) are separate issues not claimed here.

## Suggested Fix

Enforce exact canonical framing and canonical base-10 digits in `FileStateStore::read` (`src/shrincs/state.rs` L283-290):

1. Require a single terminating `'\n'` via `content.strip_suffix('\n')` instead of `content.trim_end()`, rejecting missing newlines, CRLF, trailing spaces/tabs/blank lines, and Unicode whitespace.
2. After `strip_prefix("next=")`, reject empty strings, leading `'+'`, any non-ASCII-digit byte (`!n.bytes().all(|b| b.is_ascii_digit())`), and multi-digit strings starting with `'0'` (`n.len() > 1 && n.starts_with('0')`) before calling `n.parse::<u64>()`.
3. Optionally map `io::ErrorKind::InvalidData` from `read_to_string` (or read bounded raw bytes and validate UTF-8) to `FileStateStoreError::Corrupt(path)` so invalid UTF-8 is classified consistently as file corruption.
4. Expand `file_store` (`src/shrincs/state.rs` L444-453) to assert `Err(FileStateStoreError::Corrupt(_))` on truncated prefixes (`b"next=1"`, `b"next="`, `b""`), trailing whitespace (`b"next=1 \n"`, `b"next=1\r\n"`), leading zeros (`b"next=05\n"`), and leading plus (`b"next=+1\n"`).

## Attribution

References to `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/shrincs/state.rs` lines `185-214`, `275-308`, `314-352`, and `417-454`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub (`Cargo.toml` states `MIT OR Apache-2.0`). Not copied into this repository.
