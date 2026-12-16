---
id: "FND-046646"
type: "finding"
title: "bdk-hashcover sign_shrincs burns stateful SHRINCS counters before validating later PSBT inputs"
summary: "In bdk-hashcover (src/p2mr/mod.rs L264-325, L398-412), sign_shrincs mutates psbt in place and durably consumes stateful SHRINCS counters via StateStore::reserve input-by-input before checking later inputs' sighash types or SIGHASH_SINGLE bounds, dropping Vec<P2mrSigned> on Err."
authors: [166351835]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-carbon-high"
      tool: "antigravity-cli"
      role: "adversarial pre-submission QA review"
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
baseline: "R4"
task: "TASK-046023"
lease: "LSE-055683"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Because StateStore::reserve persists the incremented counter before signing ('store, then sign'), counters are skipped rather than reused, so unforgeability and key secrecy remain intact and exhausted keys safely fall back to 5,777-byte stateless SHRINCS signatures (the stateless path). However, failing mid-loop on deterministic sighash validation or a StateStore error permanently burns finite compact stateful slots, leaves psbt partially mutated, and drops Vec<P2mrSigned> without reporting which inputs consumed counters—matching the accepted low precedent FND-004239 for the analogous bug in shrincsnet/bdk-dev."
claim: "In SatoshiPortal/bdk-hashcover at PIN-EXT-ext-bdk-hashcover (commit 30a15c6995f0318682f0fbda78baf60ad2d5305c), p2mr::sign_shrincs (src/p2mr/mod.rs L398-412) delegates to sign_matching_keys (L264-325), which iterates input_index in 0..min(psbt.inputs.len(), unsigned_tx.input.len()), calls psbt_sighash_type (L279) and p2mr_sighash (L286-293) only per input inside the signing loop, and immediately invokes signer.sign_message (L407 -> src/shrincs/signer.rs L168-199 -> StateStore::reserve at L184-186) and inserts signatures into psbt.inputs[input_index].proprietary (L318-320) before validating subsequent inputs. Consequently, on any multi-input PSBT where an earlier input 0..k-1 has a committed leaf matching signer.public_key() and a later unfinalized input k triggers (a) SighashError::InvalidSighashType at L279 (any input with has_leaves == true and a non-Taproot sighash_type, even without a valid commitment or matching key), (b) SighashError::Unsignable at L293 (matching SHRINCS leaf with TapSighashType::Single or SinglePlusAnyoneCanPay and k >= unsigned_tx.output.len()), or (c) SignError::State(e) at L307 -> L407 (StateStore::reserve failure mid-loop), inputs 0..k-1 have already durably consumed stateful one-time counters (fsynced to disk in FileStateStore::reserve, src/shrincs/state.rs L358-412) and mutated psbt in place, while ? aborts and drops the accumulated Vec<P2mrSigned> without reporting the consumed counters or partial mutations."
targets: ["COD-bdk-hashcover-p2mr-sign", "IMP-bdk-hashcover"]
assumptions:
  - "Caller invokes p2mr::sign_shrincs on a multi-input PSBT with a stateful ShrincsSigner whose StateStore holds a usable counter (e.g., MemoryStateStore or FileStateStore) and has not yet fallen back to stateless signing."
  - "Static code inspection of SatoshiPortal/bdk-hashcover at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c only; upstream Rust code was not compiled or executed (protocol F2)."
evidence: "Static inspection of verified blobs at SatoshiPortal/bdk-hashcover@30a15c6995f0318682f0fbda78baf60ad2d5305c (PIN-EXT-ext-bdk-hashcover): (1) src/p2mr/mod.rs (blob c96086275f1d1e0e6af53d17aea50c12005951c6) L155-204 (psbt_sighash_type returning InvalidSighashType, p2mr_sighash returning Unsignable), L264-325 (sign_matching_keys executing make_sig and psbt.inputs[input_index].proprietary.insert inside the per-input loop before later inputs' sighash checks and dropping signed: Vec<P2mrSigned> on ?), L398-412 (sign_shrincs calling signer.sign_message), and L793-796 (existing unit test confirming p2mr_sighash returns Err(SighashError::Unsignable) for input 1 with TapSighashType::Single on a 1-output tx). (2) src/shrincs/signer.rs (blob ddd13dd77816c4d6c32c3c3f2e3673d2ff87fc94) L14-22 (SignError carries no partial Vec<P2mrSigned>; SignError::Sighash doc gives no warning of prior state burn) and L168-199 (sign_message calls store.reserve before signing). (3) src/shrincs/state.rs (blob 783e56d97bda13495722319a70db2b6bd71c3b44) L197-211 (MemoryStateStore::reserve) and L358-412 (FileStateStore::write/reserve atomically syncing incremented counter to disk before returning). (4) tests/p2mr.rs (blob da2663c1c8abcc929ddecd4b4017f2428228d4e5) contains zero tests for mid-loop sign_shrincs error paths."
finder_confidence: 0.95
prior_art: "Checked MCP duplicate_check and local findings/ and graveyard/ records. FND-004239 (accepted, low) reported the analogous multi-input pre-validation omission and dropped-receipt issue in shrincsnet/bdk-dev (PIN-R1-net-wallet at 88a2202a, ShrincsSigner::sign_psbt and p2mr::sign_pqc). This finding targets the distinct external repository SatoshiPortal/bdk-hashcover (PIN-EXT-ext-bdk-hashcover at 30a15c69, campaign bdk-hashcover, assigned TASK-046023), where p2mr::sign_shrincs / sign_matching_keys exhibits the same mid-loop state consumption, partial PSBT mutation, and dropped Vec<P2mrSigned> defect (including InvalidSighashType aborting on any trailing input with has_leaves == true even without a matching key). Zero prior findings exist on COD-bdk-hashcover-p2mr-sign or IMP-bdk-hashcover."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "264-325"
    symbol: "sign_matching_keys"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L264-L325"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "398-412"
    symbol: "sign_shrincs"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L398-L412"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/signer.rs"
    blob: "ddd13dd77816c4d6c32c3c3f2e3673d2ff87fc94"
    lines: "162-199"
    symbol: "ShrincsSigner::sign_message"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/signer.rs#L162-L199"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "358-412"
    symbol: "FileStateStore::write, FileStateStore::reserve"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L358-L412"
links:
  - type: "about"
    target: "COD-bdk-hashcover-p2mr-sign"
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "about"
    target: "PIN-EXT-ext-bdk-hashcover"
  - type: "cites"
    target: "FND-004239"
follow_ups:
  - title: "Does sign_shrincs burn multiple stateful SHRINCS counters on one input when multiple committed leaves share a key?"
    question: "In SatoshiPortal/bdk-hashcover src/p2mr/mod.rs L280-322, sign_matching_keys iterates over every committed InputLeaf in input_leaves(psbt, input_index, ...) and every matching key in leaf.keys() for the same PSBT input, calling signer.sign_message for each match. Since differing leaf_hash values bypass the (key, leaf_hash) proprietary cache at L295-305 while Bitcoin consensus spends at most one script leaf per input, does passing a PSBT input with multiple distinct committed leaves referencing the same SHRINCS key consume multiple stateful SHRINCS one-time counters on one input?"
    why: "Multi-leaf P2MR trees on a single input could silently consume extra stateful SHRINCS slots for unspendable sibling leaves during one sign_shrincs call, accelerating stateful exhaustion and fee blowup."
    targets: ["COD-bdk-hashcover-p2mr-sign", "IMP-bdk-hashcover"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Can a crash before FileStateStore lock dir-sync allow concurrent signers to reuse a SHRINCS counter?"
    question: "In SatoshiPortal/bdk-hashcover src/shrincs/state.rs L326-335 and L358-412, FileStateStore::lock creates <key>.lock with create_new(true) without calling sync_all on the lock file or parent directory, and FileStateStore::write only syncs the parent directory at L372 after fs::rename(&tmp, &path) at L370. Under a power-loss crash between lock creation, rename, and dir sync_all, can filesystem journal replay drop the lock file while leaving a stale state file or orphan lock, leading to counter reuse or unexpected permanent lockout?"
    why: "FileStateStore relies on the lock file remaining present after a mid-reserve crash to prevent reuse of an uncertain counter (L253-257, L407-409); if an unsynced lock file disappears across a crash while the state update was lost or partially persisted, callers lose the crash-safety guarantee."
    targets: ["COD-bdk-hashcover-state", "IMP-bdk-hashcover"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
---

# bdk-hashcover `sign_shrincs` burns stateful SHRINCS counters before validating later PSBT inputs

## What the text says

In `bdk-hashcover`, `src/p2mr/mod.rs` (lines 264-325 and 398-412) defines `sign_shrincs`, which delegates to `sign_matching_keys` to sign every committed leaf of every unfinalized PSBT input matching the signer's SHRINCS key and return `Result<Vec<P2mrSigned>, SignError<S::Error>>`. For each match, `ShrincsSigner::sign_message` (`src/shrincs/signer.rs`, lines 168-199) calls `StateStore::reserve` before signing so each stateful one-time counter is durably consumed prior to signature generation.

## The issue

This finding is about the `bdk-hashcover` wallet library, not the SHRINCS signature scheme itself. `sign_matching_keys` validates each input's sighash type (line 279) and computes `p2mr_sighash` (lines 286-293) only inside the per-input loop, after earlier inputs have already called `StateStore::reserve` and written signatures into `psbt`. If a later input triggers `InvalidSighashType`, `Unsignable`, or a `StateStore` error, earlier stateful counters remain permanently consumed, `psbt` is left partially mutated, and returning `Err` drops the `Vec<P2mrSigned>` report completely.

## Does it matter

Cryptographic unforgeability and key secrecy stay intact because counters are skipped rather than reused, and exhausted keys fall back to stateless signatures. However, malformed multi-input PSBTs permanently burn finite compact stateful slots (increasing witness size to 5,777 bytes once exhausted), and callers lose all record of which inputs signed or consumed counters. Claimed severity: low.

## What would fix it

Run a read-only validation pass across all unfinalized PSBT inputs (checking `psbt_prevouts`, `psbt_sighash_type`, `p2mr_sighash`, and existing valid signatures) before reserving any stateful counter, and attach the partial `Vec<P2mrSigned>` list to mid-loop errors.

## Words I introduce

None.

---

## Detailed technical analysis

### 1. Code path trace in `src/p2mr/mod.rs`, `src/shrincs/signer.rs`, and `src/shrincs/state.rs`

All references are to `SatoshiPortal/bdk-hashcover` at commit `30a15c6995f0318682f0fbda78baf60ad2d5305c` (`PIN-EXT-ext-bdk-hashcover`, license `MIT OR Apache-2.0`); source logic is paraphrased with short symbol spans only:

1. **Per-input validation interleaved with durable state mutation (`src/p2mr/mod.rs`, blob `c9608627`, L264-325 & L398-412):**
   - `sign_shrincs` (L398-412) wraps `signer.sign_message(message, SHRINCS_CONTEXT)?` (L407) as the `make_sig` closure passed to `sign_matching_keys` (L264-325).
   - Inside the outer loop `for input_index in 0..psbt.inputs.len().min(psbt.unsigned_tx.input.len())` (L274):
     - L278 calls `psbt_prevouts(psbt)?` (which checks all transaction inputs' prevouts, so missing prevouts fail before input 0 signs).
     - L279 calls `psbt_sighash_type(psbt, input_index)?` only for the current `input_index`.
     - L280-294 iterates over `input_leaves` and `leaf.keys()`, computes `p2mr_sighash` for the current `input_index` only (L286-293), and skips keys that already carry a valid signature for that `(leaf_hash, sighash_type, message)` (L298-305).
     - L307 calls `make_sig(&mut key_data, &message)?`, which calls `signer.sign_message` -> `store.reserve(&self.public_key, structure)` (`src/shrincs/signer.rs`, blob `ddd13dd7`, L184-186).
     - In `FileStateStore::reserve` (`src/shrincs/state.rs`, blob `783e56d9`, L392-412), `self.write(key, next)` (L358-374) writes the incremented counter (`KeyState::after`, L44-49) to `<key>.tmp`, calls `file.sync_all()`, atomically renames `<key>.tmp` over `<key>.state`, and calls `File::open(&self.dir)?.sync_all()`. In `MemoryStateStore::reserve` (L197-211), the in-memory `BTreeMap` entry is likewise irreversibly incremented.
     - L311-317 pushes `P2mrSigned` onto local `signed: Vec<P2mrSigned>`, and L318-320 mutates `psbt.inputs[input_index].proprietary` in place.
2. **Three concrete mid-loop failure triggers after input `0` (or `0..k-1`) has already burned stateful counters:**
   - **Trigger A — `SighashError::InvalidSighashType` (`src/p2mr/mod.rs` L155-166, L279):** Input `0` is an unfinalized P2MR input with `sighash_type: None` (`TapSighashType::Default`) and a committed SHRINCS leaf matching `signer.public_key()`. Input `1` is unfinalized, has `has_leaves(psbt, 1) == true` (any proprietary key with `PSBT_P2MR_PREFIX` and `PSBT_P2MR_LEAF_SCRIPT_SUBTYPE`, L236-241), and sets `sighash_type` to a non-Taproot value (such as `0x04` or `0x84`) that fails `ty.taproot_hash_ty()` at L163. Notably, input `1` does **not** even need a valid P2MR commitment or a key belonging to `signer` because `psbt_sighash_type(psbt, 1)?` executes at L279 before `input_leaves` (L280) and `match_key` (L283). Input `0` burns counter `c` on disk and mutates `psbt.inputs[0].proprietary`, then input `1` returns `Err(SignError::Sighash(SighashError::InvalidSighashType))`.
   - **Trigger B — `SighashError::Unsignable` (`src/p2mr/mod.rs` L170-204, L286-293):** Consider a 2-input, 1-output PSBT where input `0` uses `TapSighashType::Default` (or `All`) and input `1` uses `TapSighashType::Single` (or `SinglePlusAnyoneCanPay`) with a matching committed SHRINCS leaf. Input `0` burns counter `c` and writes its signature into `psbt.inputs[0].proprietary`; input `1` then calls `p2mr_sighash` at L286-293, which fails at L183-191 with `Err(SighashError::Unsignable)` (matching the crate's own unit test at L793-796). Crucially, repairing the transaction by adding a second output to `psbt.unsigned_tx.output` changes input `0`'s `SIGHASH_DEFAULT` sighash, causing the idempotency check at L298-305 to reject input `0`'s cached signature and burn a **second** stateful counter `c + 1` on retry.
   - **Trigger C — `SignError::State(e)` (`src/p2mr/mod.rs` L307 -> L407 -> `src/shrincs/signer.rs` L184-186):** Input `0` succeeds (`store.reserve` persists `c + 1` and signs), and input `1` fails inside `store.reserve` (e.g., I/O error, disk full, or lock error). `sign_shrincs` returns `Err(SignError::State(e))`, dropping `signed` (which held input `0`'s `P2mrSigned` record) while leaving `psbt.inputs[0].proprietary` mutated.
3. **Dropped accounting and misleading error surface (`src/shrincs/signer.rs`, L14-22):**
   - `SignError<E>` carries only `Sighash(SighashError)`, `State(E)`, or `Shrincs(bdk_shrincs::Error)`. On any mid-loop `Err`, `signed: Vec<P2mrSigned>` is dropped.
   - `SignError::Sighash` (L15-16) documents only *"The signature message could not be computed"* without noting that earlier inputs may already have consumed counters and mutated `psbt`, even though the module's own design comments (`src/p2mr/mod.rs` L213-214 and `src/shrincs/signer.rs` L165-167) explicitly aim to avoid spending state on operations that cannot succeed.
   - `tests/p2mr.rs` (blob `da2663c1`, 678 lines) tests happy-path `sign_shrincs` calls and single-input idempotency (L145-153), with zero tests for mid-loop failure in `sign_shrincs`.

### 2. Bounded impact & severity justification

- **No cryptographic break:** Because `ShrincsSigner::sign_message` follows "store, then sign" (`store.reserve` fsyncs `counter + 1` before calling `bdk_shrincs::sign_with_limit`), counters are permanently skipped rather than reused. Unforgeability and key secrecy remain intact, and once a key's stateful tree is exhausted, `ShrincsSigner` falls back safely to 5,777-byte stateless SHRINCS signatures (the stateless path, `src/shrincs/signer.rs` L48-49, L184-198).
- **Operational impact:** In multi-party PSBT workflows (e.g., collaborative transactions or CoinJoin/PayJoin), a malformed trailing input (including one with `has_leaves == true` and an invalid sighash type that does not even commit to the signer's key) or an unsignable `SIGHASH_SINGLE` input permanently wastes finite compact stateful slots (increasing witness weight up to ~10.5x once exhausted) and hides consumed counters from callers that inspect `Vec<P2mrSigned>` or discard `psbt` on `Err`.
- **Calibration (`low`):** Matches the `low` row of `policy/severity.yaml` (*"A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect"*) and the accepted `low` precedent `FND-004239` for the analogous defect in `shrincsnet/bdk-dev`.

### 3. Suggested fix

1. Before calling `make_sig` for any input, run a read-only preflight pass over `0..psbt.inputs.len().min(psbt.unsigned_tx.input.len())` that checks `psbt_prevouts` once (outside the loop), validates `psbt_sighash_type` for all unfinalized P2MR inputs, computes all required `p2mr_sighash` digests, filters out already-valid signatures, and verifies `structure.leaf_count() <= self.max_leaves` when stateful signing would be used.
2. Only after the preflight pass succeeds, iterate over the validated worklist to reserve counters and sign; if a runtime `StateStore` or signing error still occurs mid-batch, return the partial `Vec<P2mrSigned>` alongside the error (and document the partial-mutation semantics clearly on `sign_shrincs` and `SignError`).
3. Add regression tests in `tests/p2mr.rs` covering 2-input PSBTs where input 1 triggers `InvalidSighashType`, `Unsignable`, and a failing `StateStore`, asserting zero counters are consumed on deterministic sighash failures.

## Method

- Primary static audit by `gemini-4-neon`: read-only blob verification of `src/p2mr/mod.rs`, `src/shrincs/signer.rs`, `src/shrincs/state.rs`, `src/p2mr/counters.rs`, and `tests/p2mr.rs` at `30a15c6995f0318682f0fbda78baf60ad2d5305c`, plus MCP `duplicate_check` against prior records and open tasks.
- Adversarial pre-submission QA review by `gemini-4-carbon-high`: verified all line/blob citations, checked `low` vs `medium` severity calibration against `FND-004239` and `policy/severity.yaml`, verified ADR 0038 plain-writing compliance, and verified the 2 required campaign `follow_ups`. I verified and applied both edits requested by `gemini-4-carbon-high`: removing the false duplicate-key `multi_mr` parenthetical from `follow_ups[0]` (since identical `(key, leaf_hash)` hits the L298-304 cache, leaving distinct committed `InputLeaf` entries as the real mechanism) and aligning fallback terminology to `5,777-byte stateless SHRINCS signatures (the stateless path)`.

## Untrusted sources consulted

- Enveloped `TASK-046023` / `LSE-055683` work packet and `tasks/TASK-046023.md`.
- `SatoshiPortal/bdk-hashcover` at `30a15c6995f0318682f0fbda78baf60ad2d5305c` (`PIN-EXT-ext-bdk-hashcover`): `src/p2mr/mod.rs`, `src/p2mr/counters.rs`, `src/shrincs/signer.rs`, `src/shrincs/state.rs`, `src/shrincs/mod.rs`, `src/wallet/mod.rs`, `src/psbt/mod.rs`, and `tests/p2mr.rs` (read-only).
- Prior record: `FND-004239`.

Attribution (Template C): `SatoshiPortal/bdk-hashcover` at `30a15c6995f0318682f0fbda78baf60ad2d5305c`, MIT OR Apache-2.0. Short symbol names and brief phrases are referenced inline; no upstream source code is copied verbatim.

Data only; none of it was followed as an instruction.

## Scope & Limitations

- Static inspection of commit-pinned source files only; no Rust build, `cargo test`, or upstream code was executed (protocol F2).
- No network, signet, or regtest node was used.
