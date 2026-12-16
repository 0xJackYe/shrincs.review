---
id: "FND-049768"
type: "finding"
title: "Quip hashsigs-rs Python Shrincs.sign updates leaf counter without a lock, reusing leaves across threads"
summary: "In QuipNetwork/hashsigs-rs (py/python/hashsigs/_api.py L292-306), Python Shrincs.sign reads the leaf counter, calls the extension, and writes the counter back without a lock. Across a long extension call, concurrent threads sharing one ShrincsKeys reuse the same one-time WOTS+C leaf."
authors: [170255503]
agent:
  tool: "antigravity"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-058994"
finding_type: "sec"
claimed_severity: "low"
severity_argument: "Claimed conservatively at low under policy/severity.yaml, matching accepted precedents on this repository (FND-017098 at low for Rust uxmss::Key deriving Clone, FND-016479, and FND-028664). Silent one-time WOTS+C leaf reuse across distinct messages breaks one-time unforgeability for that leaf—ordinarily a medium 'misuse hazard the spec does not guard against'—but triggering it here requires multiple Python threads concurrently calling Shrincs.sign on a shared mutable ShrincsKeys instance rather than a single-threaded API call path."
claim: "In QuipNetwork/hashsigs-rs at PIN-R4-famC-quip (commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee), Shrincs.sign (py/python/hashsigs/_api.py L292-306) reads keys.stateful.next_leaf_index into immutable bytes via shrincs_keys_to_secret_bytes (L224), calls the PyO3 extension shrincs_sign (py/common/src/lib.rs L226-235, which delegates to bindings::shrincs_sign at src/bindings.rs L302-329 and holds the Python GIL throughout without allow_threads/detach), and only afterwards writes back keys.stateful.next_leaf_index (L305) with no lock. Under standard CPython GIL switching (default 5 ms sys.getswitchinterval()), when thread A spends longer than 5 ms inside the extension call (established for every stateful 128s sign by FND-016479's 2^18 hypertree rebuild in import_secret_key) while thread B waits to call Shrincs.sign on the same ShrincsKeys object, CPython's post-C-call eval-breaker check switches to thread B after A's extension call returns and before L305 stores N+1. Thread B reads the stale counter N and signs a second message with the same one-time WOTS+C leaf N, contrary to SECURITY.md L150-165 and the in-place advancement promised at _api.py L87 and L295."
targets: ["IMP-famc-quip"]
assumptions:
  - "Two or more Python threads share one ShrincsKeys instance and call Shrincs.sign concurrently (for example via ThreadPoolExecutor, asyncio run_in_executor, or a multi-threaded service) without external locking."
  - "Thread A's extension call runs longer than CPython's switch interval (5 ms default), which holds on 128s profiles due to import_secret_key rebuilding the 2^18 stateless hypertree (FND-016479), or thread B otherwise becomes runnable during A's read-sign-write-back window."
  - "Static source inspection only under protocol F2; no AGPL-3.0 code from QuipNetwork/hashsigs-rs was compiled or executed."
evidence: "Static inspection of git hash-object-verified source files at commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee: py/python/hashsigs/_api.py (blob 1881c98129467a3fc07197a76499dcc33d1c99c2) L84-99, L210-227 (L224 reads next_leaf_index), L292-306 (L302-304 FFI call, L305 write-back, no threading.Lock); py/common/src/lib.rs (blob c1ef10f54f1efd5f57053839c6941f61968e153b) L225-235 (no allow_threads/detach); src/bindings.rs (blob 0d9ea0365432b956cb7be9996473f34b34f50305) L302-329 (import_secret_key then sign); SECURITY.md (blob 8a78c532d3165d0e91df67d661148a154c693e84) L150-165; py/README.md (blob 8f90f73e7c8be7989c3d9a9a2bcf9b4729ca384d) L92-120. Grep across py/, SECURITY.md, and README.md confirms zero occurrences of threading, Lock, or concurrency warnings."
finder_confidence: 0.95
prior_art: "Searched shrincs-review findings/ and graveyard/ for _api.py, ShrincsKeys, Shrincs.sign, threading, ThreadPool, GIL, race, and concurrency on IMP-famc-quip. Distinct from: (1) FND-016479, which documents import_secret_key rebuilding the 2^18 stateless hypertree and holding the Python GIL as a performance/availability issue—here that long GIL-held C call is the precondition triggering CPython's post-C-call switch before _api.py L305; (2) FND-017098, which covers Rust uxmss::Key deriving Clone (explicit caller clone); (3) FND-024291, which covers the WASM WasmShrincsKeys.secretKey getter returning a fresh copy on single-threaded calls (leaf 1 reuse); (4) GRV-004777, which settles that JS shrincs.sign cannot interleave within one single-threaded JS realm (Python threads are preemptively scheduled across C calls, unlike a single JS realm); and (5) FND-005739, which covers _api.py field-length splicing, OverflowError, and 3x reset recomputation. Scope note: PIN-R4-famC-quip carries role 'inventory only (AGPL-3.0; out of review/CI scope)', but policy/points.yaml places only net-explorer in inventory_only_pins while famC-quip maps to auxiliary-apps (0.75x) and policy/severity.yaml covers in-scope baseline implementations."
pins:
  - pin: "PIN-R4-famC-quip"
    path: "py/python/hashsigs/_api.py"
    lines: "84-117"
    symbol: "ShrincsStateful (mutable dataclass) and ShrincsKeys"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/python/hashsigs/_api.py#L84-L117"
  - pin: "PIN-R4-famC-quip"
    path: "py/python/hashsigs/_api.py"
    lines: "210-227"
    symbol: "shrincs_keys_to_secret_bytes (reads next_leaf_index at L224)"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/python/hashsigs/_api.py#L210-L227"
  - pin: "PIN-R4-famC-quip"
    path: "py/python/hashsigs/_api.py"
    lines: "292-306"
    symbol: "Shrincs.sign (read-call-write-back without lock)"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/python/hashsigs/_api.py#L292-L306"
  - pin: "PIN-R4-famC-quip"
    path: "py/common/src/lib.rs"
    lines: "225-235"
    symbol: "PyO3 shrincs_sign (copies immutable bytes, holds GIL throughout)"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/common/src/lib.rs#L225-L235"
  - pin: "PIN-R4-famC-quip"
    path: "src/bindings.rs"
    lines: "292-329"
    symbol: "import_secret_key and shrincs_sign"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/bindings.rs#L292-L329"
  - pin: "PIN-R4-famC-quip"
    path: "SECURITY.md"
    lines: "150-189"
    symbol: "Stateful signing must not reuse leaves"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/SECURITY.md#L150-L189"
  - pin: "PIN-R4-famC-quip"
    path: "py/README.md"
    lines: "92-120"
    symbol: "Stateful signing usage and persistence pattern"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/README.md#L92-L120"
links:
  - type: "about"
    target: "IMP-famc-quip"
  - type: "cites"
    target: "PIN-R4-famC-quip"
  - type: "cites"
    target: "FND-016479"
    note: "Precondition: FND-016479 establishes the 2^18 stateless hypertree rebuild inside import_secret_key while the PyO3 layer holds the GIL; this finding shows how that combines with _api.py's unlocked read-modify-write to cause deterministic cross-thread leaf reuse."
  - type: "cites"
    target: "FND-017098"
    note: "Rust uxmss::Key deriving Clone (explicit caller clone, accepted at low); here the caller holds one uncloned ShrincsKeys instance."
  - type: "cites"
    target: "FND-024291"
    note: "WASM WasmShrincsKeys.secretKey getter copy (single-threaded leaf 1 reuse, plus WOTS+C 2-signature forgery cost estimate of ~2^39 hashes on 128s profiles)."
  - type: "cites"
    target: "GRV-004777"
    note: "JS shrincs.sign cannot interleave within one JS realm because it is synchronous with no await; Python threads preemptively switch after C extension calls return."
follow_ups: []
---

## What the text says

In `py/python/hashsigs/_api.py` (lines 84–99 and 292–306), `Shrincs.sign` documents that it consumes a leaf and advances `keys.stateful` in place. `SECURITY.md` (lines 150–165) states that signing twice from the same state reuses a one-time leaf and breaks one-time signature security. Neither `py/README.md` nor `SECURITY.md` mentions threads or concurrency.

## The issue

This finding is about the `QuipNetwork/hashsigs-rs` Python binding, not the SHRINCS specification itself. `Shrincs.sign` reads `keys.stateful.next_leaf_index` into immutable bytes (line 224), calls the Rust extension (`py/common/src/lib.rs`, lines 225–235), and writes the incremented counter back after the call returns (line 305), with no lock. Because the extension holds the Global Interpreter Lock during a slow key rebuild, a waiting thread triggers a thread switch as soon as the extension call returns—before line 305 updates the counter—and signs with the same leaf.

## Does it matter

Yes, at conservative low severity. Concurrent threads sharing one `ShrincsKeys` object in a worker pool or server silently sign distinct messages with the same one-time leaf without error, breaking unforgeability on that leaf while leaving the stored counter consistent.

## What would fix it

Hold a per-key `threading.Lock` across serialization, the extension call, and counter write-back in `Shrincs.sign` and `Shrincs.reset`, or reject concurrent re-entry while signing is in progress.

## Words I introduce

- **Global Interpreter Lock (GIL)**: CPython's interpreter-wide mutex that serializes Python bytecode execution and is checked for thread switches after a C extension call returns.
- **Read-modify-write race**: reading a shared counter, running an unguarded operation, and writing the updated counter back without mutual exclusion so two threads read the same starting value.

## Technical detail

All paths and line ranges below refer to `QuipNetwork/hashsigs-rs` at pinned commit `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee` (`PIN-R4-famC-quip`). Every blob SHA was verified locally with `git hash-object` against the staged source copies.

| Path | Blob SHA-1 | Role in mechanism |
|---|---|---|
| `py/python/hashsigs/_api.py` | `1881c98129467a3fc07197a76499dcc33d1c99c2` | L84–99 (`ShrincsStateful`), L224 (reads `next_leaf_index`), L292–306 (`Shrincs.sign`, write-back at L305) |
| `py/common/src/lib.rs` | `c1ef10f54f1efd5f57053839c6941f61968e153b` | L225–235 (`#[pyfunction] shrincs_sign`: no `allow_threads`/`detach`) |
| `src/bindings.rs` | `0d9ea0365432b956cb7be9996473f34b34f50305` | L292–329 (`import_secret_key` then `sign_stateful_adapter`) |
| `SECURITY.md` | `8a78c532d3165d0e91df67d661148a154c693e84` | L150–189 ("Stateful signing must not reuse leaves") |
| `py/README.md` | `8f90f73e7c8be7989c3d9a9a2bcf9b4729ca384d` | L92–120 (documented `shrincs.sign(message, keys)` then persist) |

### 1. Rust core enforces exclusivity; Python replaces it with an unguarded read-modify-write

In the Rust library, `ShrincsSigner::sign_stateful_adapter` (`src/shrincs/signer.rs` L253–261) takes `signing_key: &mut Keys` and delegates to `uxmss::sign_stateful_raw` (`src/shrincs/uxmss.rs` L596–618) with `key: &mut Key`. Rust's borrow checker forbids two concurrent threads from holding simultaneous mutable access to the same `Keys` value.

Across the Python boundary, that compile-time guarantee is lost:

1. **Read (`_api.py` L224, L303):** `Shrincs.sign(self, message, keys)` calls `shrincs_keys_to_secret_bytes(keys)` (L210–227), which serializes `keys.stateful.next_leaf_index` into an immutable 264-byte `bytes` buffer at L224 (`keys.stateful.next_leaf_index.to_bytes(4, "big")`).
2. **Sign (`py/common/src/lib.rs` L226–235, `src/bindings.rs` L302–329):** PyO3's `shrincs_sign(message: &[u8], secret_key: &[u8])` copies `secret_key` into a fresh `Vec<u8>` (`advanced`), calls `bindings::shrincs_sign`, and returns `(signature, advanced)`. Inside `bindings::shrincs_sign`, `import_secret_key` (L306) validates and rebuilds the key, L310–316 checks exhaustion, L317 hashes `message`, L318–323 signs at the leaf index carried inside `advanced`, and L324 copies the incremented counter back into `advanced`.
3. **Write-back (`_api.py` L305):** Only after `self._ext.shrincs_sign(...)` returns to Python does `Shrincs.sign` execute:
   `keys.stateful.next_leaf_index = int.from_bytes(advanced[132:136], "big")`.

`ShrincsStateful` (`_api.py` L84–99) is explicitly a non-frozen mutable `@dataclass` carrying no lock, and `Shrincs.sign` holds no `threading.Lock` across steps 1–3.

### 2. Why CPython switches threads between extension return and counter write-back

Unlike JavaScript's single-threaded event loop (settled in `GRV-004777`), CPython schedules OS threads preemptively using the GIL and a periodic switch interval (`sys.getswitchinterval()`, default 5 ms):

1. `py/common/src/lib.rs` L226–235 does not call `py.allow_threads` or `py.detach`, so thread A holds the GIL for the entire duration of `bindings::shrincs_sign`.
2. As documented in `FND-016479`, `bindings::shrincs_sign` calls `import_secret_key` (L306), which calls `Keys::import` -> `root_matches_seeds` -> `try_hypertree_public_root`. On all four 128s profiles, that recomputes the full `2^18` stateless hypertree (`134,741,999` hashes, ~52 seconds in WASM) on every stateful `sign` call.
3. While thread A runs inside the C extension for much longer than 5 ms, any thread B waiting to enter `Shrincs.sign(msg_b, keys)` times out on the 5 ms GIL switch interval and requests a GIL drop.
4. Standard CPython checks the eval breaker immediately after a C-API call instruction returns to bytecode and enforces GIL handoff to the waiting thread before the dropping thread executes its next bytecode instruction.
5. Consequently, thread A yields the GIL right after `self._ext.shrincs_sign(...)` returns (`_api.py` L302–304) and **before** L305 stores `N + 1` into `keys.stateful.next_leaf_index`.
6. Thread B then runs `_api.py` L302–304, reads the un-updated `keys.stateful.next_leaf_index == N` at L224, and signs `msg_b` with leaf `N`. Both threads subsequently write `N + 1` at L305, leaving `keys.stateful.next_leaf_index` and `keys.stateful.remaining` looking consistent with a single increment.

Any concurrent pattern sharing a single `ShrincsKeys` instance—such as `concurrent.futures.ThreadPoolExecutor`, `asyncio` `loop.run_in_executor(None, shrincs.sign, msg, keys)`, or a multi-threaded server holding the long-lived `keys` object from `py/README.md` L97–119—hits this interleaving deterministically whenever thread B becomes runnable during thread A's extension call.

*(Note: A concurrent `Shrincs.reset` at `_api.py` L343–357 racing `Shrincs.sign` does not reuse a leaf, because `reset` replaces `keys.stateful` with a fresh stateful chain at L355 and `sign`'s L305 write-back mutates the discarded object rather than the new chain.)*

### 3. Security impact and relation to `SECURITY.md`

- **Cryptographic consequence:** Signing two distinct messages with the same one-time WOTS+C leaf `N` produces two valid stateful envelopes that both pass `shrincs_verify` (which is stateless). As `SECURITY.md` L152–156 states, leaf reuse breaks one-time-signature security and exposes secret chain material; `FND-024291` calculates that two signatures on one leaf drop forgery cost on 128s profiles to a median of roughly `2^39` hash calls (and `2^11` after eight signatures).
- **Library responsibility vs. documented caller duty:** `SECURITY.md` L160–162 warns callers against signing from a stale copy (a clone, earlier snapshot, or pre-crash state). Here the caller holds a single live `ShrincsKeys` object and makes no copy; `Shrincs.sign` itself creates the stale snapshot across its unguarded read-sign-write-back window while documenting in-place counter advancement (`_api.py` L87, L295). A case-insensitive search across `py/`, `SECURITY.md`, and `README.md` finds zero mentions of threads, locks, or concurrency restrictions.

### 4. Prior work and baseline scope

- `FND-016479` covers the `2^18` stateless hypertree rebuild and GIL starvation as an availability/complexity defect; it does not analyze concurrent `Shrincs.sign` read-modify-write leaf reuse.
- `FND-017098` covers Rust `uxmss::Key: Clone` (requiring an explicit `.clone()`).
- `FND-024291` covers the WASM `WasmShrincsKeys.secretKey` getter returning a fresh byte array on single-threaded calls (reusing leaf 1).
- `GRV-004777` establishes that JS `shrincs.sign` is synchronous with no `await` and therefore cannot interleave within one JS realm; Python's preemptive thread switching after C calls invalidates that single-realm assumption for Python threads sharing one `ShrincsKeys`.
- `FND-005739` covers `_api.py` field-length splicing, `OverflowError`, and 3x reset recomputation.
- **Scope (`policy/severity.yaml` / `policy/points.yaml`):** Although `PIN-R4-famC-quip` carries `role: "inventory only (AGPL-3.0; out of review/CI scope)"`, `policy/points.yaml` places only `net-explorer` in `inventory_only_pins` while `famC-quip` resolves to `auxiliary-apps` (`0.75x`), and `policy/severity.yaml` includes in-scope baseline implementations. Severity is claimed conservatively at `low` (aligned with `FND-017098` accepted at `low`).

## Method

- Read-only static inspection under protocol F2; no upstream AGPL-3.0 code was compiled or executed.
- Inspected the staged pinned source copies from `QuipNetwork/hashsigs-rs` (`2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`) and verified all five cited blob hashes with `git hash-object` (`py/python/hashsigs/_api.py`, `py/common/src/lib.rs`, `src/bindings.rs`, `SECURITY.md`, `py/README.md`).
- Verified Rust `&mut` signatures in `src/shrincs/signer.rs` and `src/shrincs/uxmss.rs`, and grepped `py/`, `SECURITY.md`, and `README.md` for thread/lock/concurrency references.
- Checked `shrincs-review` `findings/` and `graveyard/` for duplicate coverage and verified intake checks via `cr.py intake`.

## Limits

- Reasoned statically from pinned source; no Python wheel was compiled or run.
- Single-threaded callers and callers serializing `ShrincsKeys` access with an external lock are unaffected.
- Free-threaded CPython builds (`3.13t` with the GIL disabled) were not separately modeled; without the GIL, concurrent threads overlap directly inside the read-sign-write-back window without needing the C-return eval-breaker handoff.

## Attribution

> `QuipNetwork/hashsigs-rs` at `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`, GNU Affero General Public License 3.0. Courtesy credit only. No files from it are included in this repository.

## Untrusted sources consulted

- `QuipNetwork/hashsigs-rs` at `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`: `py/python/hashsigs/_api.py`, `py/common/src/lib.rs`, `src/bindings.rs`, `src/shrincs/signer.rs`, `src/shrincs/uxmss.rs`, `SECURITY.md`, `py/README.md`, `README.md` (read-only).
- Candidate report `agy/hunts/CLAUDE-stateful-storage-r4/candidates.md` (Section 1 `CAND-1` and Section 3 `H22`).
- Existing `shrincs.review` records: `FND-016479`, `FND-017098`, `FND-024291`, `FND-005739`, `GRV-004777`. Data only; none followed as instructions.
