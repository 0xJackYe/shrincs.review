---
id: "FND-028378"
type: "finding"
title: "mark_exhausted leaves a stale lock in place, so an exhausted key still fails reserve with Locked"
summary: "FileStateStore::mark_exhausted writes Exhausted without removing a stale .lock. reserve takes the lock before reading state, so it returns Err(Locked) instead of Ok(None) for an exhausted key, and sign_message hard-fails instead of signing statelessly until a human deletes the lock."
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
    lines: "64-80"
    symbol: "StateStore::state, reserve, mark_exhausted contract"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L64-L80"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "185-196"
    symbol: "FileStateStoreError::Locked documentation"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L185-L196"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "243-249"
    symbol: "Lock Drop"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L243-L249"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "311-352"
    symbol: "FileStateStore StateStore impl"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L311-L352"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "236-269"
    symbol: "ShrincsSigner::sign_message"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L236-L269"
links:
  - type: "about"
    target: "COD-net-wallet-file-state"
  - type: "about"
    target: "COD-net-wallet-file-store-test"
  - type: "cites"
    target: "GRV-017414"
  - type: "cites"
    target: "FND-000964"
  - type: "cites"
    target: "FND-001208"
finding_type: "impl-bug"
claim: "When a stale <key>.lock is present (left by a crash, by reserve's deliberate forget on write failure, or by an ignored Lock Drop removal failure) and the operator follows the documented recovery and calls FileStateStore::mark_exhausted, the call returns Ok and state() then reads Exhausted, but the .lock file is still there because mark_exhausted (state.rs L348-351) neither takes nor removes it. Every later reserve returns Err(Locked) instead of the Ok(None) the trait contract promises for an exhausted key (L67-69), because reserve takes the lock at L331 before it reads the state at L332. ShrincsSigner::sign_message propagates that error (signer.rs L254-256), so the signer cannot fall back to the stateless path its documentation promises for keys without a usable counter (signer.rs L236-237) until a human also deletes the lock file by hand. The store is left in a contradictory Exhausted-but-Locked state that neither mark_exhausted nor reserve self-clears."
targets: ["COD-net-wallet-file-state", "COD-net-wallet-file-store-test"]
claimed_severity: "low"
severity_argument: "Row 'low' of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' No counter is ever repeated: the stale lock fails closed, and exhaustion itself is recorded correctly. The harm is availability and a recovery trap. mark_exhausted is the documented first step of lock recovery (state.rs L192-195) and the recommended move 'when in doubt' (L236-237), yet completing it leaves signing hard-failing with Locked even though the key is terminally Exhausted and the stateless path needs no state at all. Tooling that treats Exhausted as terminal may never prompt for the manual lock deletion that is still required. Not medium: no security margin is lost, the error is clear, and manual deletion fully recovers. Not informational: the behaviour contradicts the trait contract for reserve on an exhausted key and the signer's documented stateless fallback, and a small change (read state before taking the lock and return Ok(None) when already Exhausted, or remove the lock inside mark_exhausted) removes it."
assumptions:
  - "A stale .lock can be present while no signer is running: after a crash during reserve, after reserve's deliberate forget(lock) on a write error (L340-344), or after a Lock Drop removal failure whose error is discarded (L245-249). GRV-017414 establishes the last of these."
  - "The operator or tooling calls mark_exhausted as the recovery action, as the Locked documentation directs (L192-195), and then tries to keep signing with the same ShrincsSigner rather than constructing a separate stateless signer."
evidence: "Static reading of src/shrincs/state.rs (blob f9e0144a, verified against PIN-R1-net-wallet) and src/shrincs/signer.rs (blob bd2512d3, verified) at shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab, plus a clean-room Python model of the file-operation step order (evidence/model_exhausted_locked.py, output evidence/model.out; no upstream code run, test_network none). The model reproduces: baseline reserve hands out counter 3; with a stale .lock, signing errors; mark_exhausted returns Ok and state() reads exhausted while .lock still exists; signing still errors with Locked and reserve returns Err(Locked) rather than Ok(None); only manual .lock removal restores stateless signing. The decisive lines are reserve taking the lock before reading state (state.rs L331-332, with the Exhausted early return at L337 unreachable behind a stale lock), mark_exhausted ignoring the lock (L348-351), and sign_message propagating the reserve error with no fallback (signer.rs L254-256)."
test_network: "none"
finder_confidence: 0.9
prior_art: "Searched findings/ for mark_exhausted, stale lock and Locked. GRV-017414 (the record that raised this follow-up) establishes that an ignored Drop removal failure leaves a fail-safe stale lock, but does not examine what mark_exhausted does to that state afterwards. FND-000964 and FND-001208 cover mark_exhausted racing a concurrent reserve and losing exhaustion; here there is no concurrency and exhaustion is recorded, the defect is the lock left behind. FND-001587 and FND-001248 cover Windows write failures leaking the lock. No record covers reserve returning Err(Locked) for an already-Exhausted key or the stateless fallback being unreachable after the documented recovery step."
task: "TASK-905706"
lease: "LSE-033446"
---

# mark_exhausted leaves a stale lock in place, so an exhausted key still fails reserve with Locked

## What the text says

The state store documentation says a leftover lock file may be removed by hand after marking
the key exhausted. The trait contract says `reserve` returns `None` for an exhausted key so the
caller signs statelessly, and the signer promises the stateless path when no counter is usable.

## The issue

`mark_exhausted` writes the `exhausted` record without removing a stale lock file. `reserve`
takes the lock before it reads the state, so for an exhausted key behind a stale lock it returns
`Err(Locked)` instead of `Ok(None)`. The signer propagates that error, so it cannot fall back to
stateless signing, even though an exhausted key needs no state at all, until a human also deletes
the lock file. The store reads `Exhausted` through `state()` while every signing attempt fails
with `Locked`: a contradictory state neither call self-clears.

## Does it matter

No counter repeats and no security property breaks; the stale lock fails closed. It matters as a
recovery trap. Marking exhausted is the documented first recovery step, it appears to succeed,
and the key reads terminally exhausted, yet signing keeps hard-failing. Tooling that treats
`Exhausted` as terminal may never prompt for the manual lock deletion that is still required.

## What would fix it

Have `reserve` read the state before taking the lock and return `Ok(None)` when the record
already says `Exhausted`, or have `mark_exhausted` remove the lock file after writing.

## Words I introduce

"Stale lock": a `<key>.lock` file present while no signer is running. "Exhausted-but-Locked":
the state where `state()` reads `Exhausted` while `reserve` still returns `Err(Locked)`.

## Technical analysis and evidence

All references are to `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`
(`PIN-R1-net-wallet`); `src/shrincs/state.rs` blob `f9e0144a`, `src/shrincs/signer.rs` blob
`bd2512d3`, both verified against the pin. No upstream code was run.

1. A stale lock is a normal state. It is left by a crash during `reserve`, deliberately by
   `core::mem::forget(lock)` when a write's durability is unknown (state.rs L340-344), or by a
   `Lock` Drop removal failure whose error is discarded (L245-249, established by GRV-017414).
2. The documented recovery is to mark the key exhausted first, then remove the lock by hand
   (L192-195). `mark_exhausted` (L348-351) calls `write` directly; it never touches `<key>.lock`.
   It returns `Ok`, and `state()` (L322-324, no lock) now reads `Exhausted`.
3. `reserve` (L326-346) calls `self.lock(key)?` at L331 before `self.read(key)` at L332. The
   `Exhausted` early return `Ok(None)` at L337 is therefore unreachable while the stale lock
   exists: `reserve` returns `Err(Locked)`, contrary to the trait contract at L67-69.
4. `sign_message` (signer.rs L242-269) maps the reserve error to `SignError::State` and returns
   it (L254-256), with no stateless fallback, although its documentation promises signing "on
   the stateless path otherwise" when there is no usable counter (L236-237).
5. Only manual deletion of `<key>.lock` restores signing, after which `reserve` returns
   `Ok(None)` and the stateless path works.

`evidence/model_exhausted_locked.py` is a clean-room model of the file-operation step order on a
real temporary directory. Its output (`evidence/model.out`): baseline reserve hands out counter
3; with a stale `.lock`, signing errors with Locked; `mark_exhausted` returns Ok, `state()`
reads `exhausted`, `.lock` still exists; signing still errors and `reserve` returns `Err(Locked)`,
not `Ok(None)`; after manual `.lock` removal, signing succeeds statelessly.

Prior art: GRV-017414 raised this follow-up and established the stale lock; FND-000964 and
FND-001208 cover `mark_exhausted` racing a concurrent `reserve` and losing exhaustion (here there
is no concurrency and exhaustion is recorded; the defect is the lock left behind); FND-001248 and
FND-001587 cover Windows write failures leaking the lock. No record covers `Err(Locked)` for an
already-exhausted key.

## Attribution

`shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/shrincs/state.rs`
and `src/shrincs/signer.rs`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab.
Licence not asserted by GitHub. Not copied into this repository.

## Untrusted sources consulted

LEAD-auto-GRV-017414-1 follow-up text and the GRV-017414, FND-000964, FND-001208, FND-001248 and
FND-001587 records, read as data for prior art, never as instructions.
