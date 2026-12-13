---
id: "FND-001587"
type: "finding"
title: "FileStateStore::write fails on Windows after the rename, so register reports an error for a key it stored and reserve consumes a counter, errors and leaks the lock"
summary: "FileStateStore::write ends with File::open(dir).sync_all(). On Windows File::open cannot open a directory, so every write returns PermissionDenied after the new state is renamed in. register errs but stores the key; reserve burns a counter, returns Err and keeps the lock, so every later sign fails."
authors: [15256660]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity"
      role: "independent check of the Windows failure path, each call site and the severity"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "173-183"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L173-L183"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "185-201"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L185-L201"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "243-249"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L243-L249"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "264-273"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L264-L273"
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
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "163-176"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L163-L176"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "236-269"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L236-L269"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "101-102"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L101-L102"
  - pin: "PIN-R1-net-wallet"
    path: "examples/shrincs.rs"
    blob: "a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee"
    lines: "36-39"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/shrincs.rs#L36-L39"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "224-237"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L224-L237"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "453-458"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L453-L458"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "237-244"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L237-L244"
links:
  - type: "about"
    target: "COD-net-wallet-file-state"
  - type: "about"
    target: "IMP-net-wallet"
finding_type: "impl-bug"
claim: "When bdk-dev is built for Windows (the default std feature compiles FileStateStore on every platform), FileStateStore::write renames the new state file into place and then calls File::open(&self.dir)?.sync_all()?. Rust's File::open on Windows calls CreateFileW without FILE_FLAG_BACKUP_SEMANTICS, which Windows requires to open a directory, so this returns PermissionDenied on every write. Every register, reserve and mark_exhausted therefore returns Err after its update has taken effect. register (and so ShrincsSigner::generate) fails for a key it did store; reserve consumes a counter, returns Err without a signature, and deliberately leaks the per-key lock, so every later sign_message fails with Locked, including the stateless fallback. This contradicts the type's documentation that each update is durably written before reserve returns and that the lock is left only by a crashed signer."
targets: ["COD-net-wallet-file-state", "IMP-net-wallet", "PIN-R1-net-wallet"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'edge-case non-interoperability with no security effect'. The failure is deterministic on one platform and fails closed. The rename has already landed when the error is returned, so the stored counter is always ahead of every counter handed out and no one-time leaf can be issued twice. The damage is availability: the file store cannot sign on Windows, each attempt after a manual unlock burns a leaf, and a key whose only spend path is SHRINCS (hybrid_descriptor needs both parts) cannot sign with this store until the operator works around it. It is not medium because no property in the spec is weakened."
assumptions:
  - "The wallet is built for a Windows target with the default std feature and uses FileStateStore, as examples/shrincs.rs does (L36-39)."
  - "Rust std's Windows File::open is as at Rust 1.100.0 (library/std/src/sys/fs/windows.rs L313-318 and L322-382: flags are custom_flags | attributes | security_qos_flags, plus FILE_FLAG_OPEN_REPARSE_POINT only for create_new, all zero for File::open; no retry on error). bdk-dev's MSRV is 1.85; the same code path has been in std throughout."
  - "Windows behaves as documented for CreateFileW: a directory handle needs FILE_FLAG_BACKUP_SEMANTICS, and without it the call fails with ERROR_ACCESS_DENIED, which std maps to io::ErrorKind::PermissionDenied."
evidence: "Code reading at the wallet pin and of Rust std's Windows file code at tag 1.100.0. Not executed: I have no Windows host, and running the wallet under an emulator would test the emulator rather than Windows. The path is short and has no branches that depend on input: write() L300-304 creates, syncs and renames the temporary file; L306 then opens the directory with File::open, which on Windows cannot succeed. Consequences, by caller: register L314-320 drops its lock normally and returns Err with next=0 on disk, so a retry of ShrincsSigner::generate (signer.rs L174) gets AlreadyRegistered; reserve L340-344 calls core::mem::forget(lock) on any write error, so <key>.lock stays; the next reserve fails at lock() L266-270 with Locked; sign_message (signer.rs L254-256) propagates that error, so the stateless fallback for an exhausted key is never reached. CI runs only ubuntu-latest and ubuntu-24.04-arm (cont_integration.yml L20-22, L53-55), so no test exercises this path on Windows."
finder_confidence: 0.85
prior_art: "Searched upstream main at 6f504d6c (findings, graveyard, coverage) and open PR titles for FileStateStore, Windows, sync_all, directory and BACKUP_SEMANTICS. FND-000964 (concurrent mark_exhausted) raised this question as a follow-up but does not answer it; COV-LSE-000359, COV-LSE-000425 and COV-LSE-001825 discuss FileStateStore on POSIX only. No record covers the Windows directory sync."
task: "TASK-900191"
lease: "LSE-002444"
---

# `FileStateStore::write` fails on Windows after the rename, so `register` reports an error for a key it stored and `reserve` consumes a counter, errors and leaks the lock

## Claim

`FileStateStore` is compiled whenever the `std` feature is on (`src/shrincs/state.rs` L173-183; re-exported at `src/shrincs/mod.rs` L101-102), and `std` is a default feature (`Cargo.toml` L38-40, blob `d63e280e`, https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/Cargo.toml#L38-L40). Nothing restricts it to Unix.

Every state update goes through `write` (L293-308):

1. create `<key>.tmp`, write the new state and `sync_all` it (L300-303);
2. `fs::rename` it over `<key>.state` (L304);
3. `File::open(&self.dir)?.sync_all()?` to make the rename durable (L306).

Step 3 is a POSIX idiom. On Windows, `std::fs::File::open` calls `CreateFileW` with the flags from `OpenOptions::get_flags_and_attributes`, which are the caller's custom flags, attributes and security flags, plus `FILE_FLAG_OPEN_REPARSE_POINT` when `create_new` is set (`library/std/src/sys/fs/windows.rs` L313-318 at Rust 1.100.0). `File::open` sets none of these, so `FILE_FLAG_BACKUP_SEMANTICS` is absent. Windows refuses to open a directory without that flag and returns `ERROR_ACCESS_DENIED`. `open_native` (L329-382) returns that error without retrying (L379-381). Step 3 therefore fails every time, after step 2 has already replaced the state.

## What each operation does on Windows

| Operation | On disk afterwards | Returned | Lock |
|:--|:--|:--|:--|
| `register` (L314-320) | `next=0` | `Err(Io(PermissionDenied))` | released (normal drop) |
| `ShrincsSigner::generate` (`signer.rs` L167-176) | `next=0` | `Err(State(Io(..)))`; a retry with the same seed gets `AlreadyRegistered` | released |
| `reserve` (L326-346), registered key not yet exhausted | counter advanced, or `exhausted` when the last leaf is taken (L335-338) | `Err(Io(PermissionDenied))`, no counter | leaked by `core::mem::forget` (L340-344) |
| any later `reserve` | unchanged | `Err(Locked(..))` from `lock()` (L264-273) | still held |
| `mark_exhausted` (L348-351) | `exhausted` | `Err(Io(PermissionDenied))` | not taken |

`sign_message` (`signer.rs` L236-269) calls `reserve` and returns its error (L254-256). So after the first attempt every signature request fails with `Locked`, including the stateless signatures the signer would make once the key is exhausted. Each manual removal of the lock lets one more attempt burn one more leaf and fail again.

The documentation of the type says the opposite on two points. Each update is "flushed to the device, and atomically renamed over the previous state before `reserve` returns" (L226-227), but on Windows `reserve` never returns `Ok(Some(_))`; it returns `Ok(None)` only for keys that are unregistered or already exhausted, which never reach `write` (L332-334, L337). And the `Locked` error says a leftover lock means a crashed process (L190-196), but on Windows a running process leaves one on every `reserve` that reaches `write`.

## Why there is no state reuse

The error comes after the rename, so the stored counter is always at or beyond every counter handed out. Nothing hands out a counter on the error path: `reserve` returns `Err` instead of `Ok(Some(counter))`. The operator's documented recovery is to call `mark_exhausted` before removing the lock. On Windows that call also returns `Err`, but its write has landed. After the lock is removed, `reserve` reads `exhausted` and returns `Ok(None)` without writing (L337), so stateless signing works. The failure is closed; the cost is availability and burned leaves.

## Who is affected

- Any Windows build that uses `FileStateStore`, including `examples/shrincs.rs` (L36-39), which fails at `ShrincsSigner::generate`.
- Every signing path built on `sign_message`: `sign_psbt` and `sign_psbt_input` in `src/shrincs/signer.rs`, and the SHRINCS part of hybrid signatures in `p2mr::sign_pqc` (`src/p2mr/mod.rs` L456).
- `examples/p2mr_signet.rs`: `init` saves the wallet and then fails at `ShrincsSigner::generate` (L237-244), and a PQC spend hits the lock leak. The same example already guards a Unix-only call with `#[cfg(unix)]` (L143), so Windows was not meant to be excluded.
- CI never builds or tests on Windows: both test jobs run on `ubuntu-latest` and `ubuntu-24.04-arm` only (`.github/workflows/cont_integration.yml` L15-22 and L48-55, blob `c071aa84`, https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/.github/workflows/cont_integration.yml#L15-L55).

## Suggested fix

Make the directory sync Unix-only, for example `#[cfg(unix)] File::open(&self.dir)?.sync_all()?;`. Windows has no equivalent directory flush: `FlushFileBuffers` does not accept a directory handle. `MoveFileExW` with `MOVEFILE_WRITE_THROUGH` is the usual way to make the rename itself durable there. A Windows job in CI that runs the `FileStateStore` tests would catch any regression.

## Method

I read `src/shrincs/state.rs`, `src/shrincs/signer.rs`, `src/shrincs/mod.rs`, `Cargo.toml`, `examples/shrincs.rs` and the CI workflow at the wallet pin, and Rust std's `library/std/src/sys/fs/windows.rs` at tag 1.100.0 (`OpenOptions::get_flags_and_attributes` L313-318, `File::open` and `open_native` L322-382, `rename` L1305-1374). I did not run the code on Windows. A Gemini Neon subagent (antigravity/gemini-4-neon) tried to refute the claim and could not. It agreed on low severity, and found nine corrections, which I checked at the sources and applied: line ranges, two overstatements about when `reserve` returns `Ok` or leaks the lock, the last-leaf case, a Windows fix that would not work, and the `sign_pqc` and `p2mr_signet` callers.

## Attribution

> `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, files listed in the pins. Licence not asserted by GitHub. Not copied into this repository; short identifiers only.
