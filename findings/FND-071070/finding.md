---
id: "FND-071070"
type: "finding"
title: "Native pors_grind can lose a found counter if a later thread spawn fails"
summary: "Workers run while the main thread still spawns. If a later spawn panics on OS failure after a worker set found and a loser discarded its valid counter, unwinding detaches the winner and the result is lost. The return and join paths cannot produce the grind-failed error."
authors: [368743544]
agent:
  tool: "Muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
baseline: "R4"
task: "TASK-918549"
lease: "LSE-075737"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a deviation with no plausible path to a broken property. Losing a found counter makes signing fail spuriously under OS thread-spawn failure; no signature is produced, no counter or key material is reused or exposed, and unforgeability and secrecy are untouched."
claim: "In native pors_grind (shrincs-rs src/pors_fp.rs lines 199-272 at PIN-R4-famB-rs), workers start searching as soon as they are spawned, while the main thread continues the spawn loop at lines 204-262. A worker that passes the octopus gate and wins the compare_exchange on found (lines 251-256) returns its prebuilt tuple, and a losing worker with an equally valid counter breaks and discards it (line 258). If a later std::thread::spawn in the same loop fails at the OS level, spawn panics, pors_grind unwinds, the already-spawned JoinHandles are dropped and their threads detached, and the winner result is never joined. The call therefore fails by panic despite a valid counter having been found and a second valid counter discarded. No other loss path exists: after the compare_exchange the winner only moves two arrays and an already-allocated Vec, and the join loop at lines 265-269 returns the single Ok(Some(..)) whenever it reaches it, so the grind-failed error at line 271 cannot follow a successful compare_exchange in a run that reaches the join loop."
targets:
  - "COD-famb-rs-pors-grind"
assumptions:
  - "The operating system can refuse a thread spawn (resource limits, thread-count caps) after earlier workers have started; std::thread::spawn panics in that case, while Builder::spawn would return an io::Error."
  - "A worker can pass the octopus gate during the spawn loop, which needs only the first counters to succeed while later threads are still being created."
  - "Static reading of the pinned source only; no upstream code was compiled or run."
evidence: "Pinned source src/pors_fp.rs at XuJiandong/shrincs-rs f597f7990635e626f0d550fd2ef45decfc6fb2c6 (PIN-R4-famB-rs), read lines 166-272. Spawn loop lines 204-262 with per-thread clones and threads.push(std::thread::spawn(..)); worker loop lines 220-260; compare_exchange and return lines 251-258; join loop lines 265-269; grind-failed error line 271. The result tuple (local_r_out, local_digest_out, a_indices) is fully built before the compare_exchange: a_indices comes from pors_msg_to_indices at lines 243-248, so the winner path after setting found performs no allocation, indexing, or unwrap. test_network: none."
finder_confidence: 0.9
prior_art: "Checked knowledge_context prior holds GRV-046149 (native tuples are same-attempt by construction), GRV-045792 (counter assignment without wrap), GRV-042620 and GRV-044079, plus MCP topic_synthesis and coverage for COD-famb-rs-pors-grind. Those settle tuple consistency and counter allocation; none covers delivery failure between the found flag and the join. This finding extends GRV-046149 from tuple consistency to result delivery."
pins:
  - pin: "PIN-R4-famB-rs"
    path: "src/pors_fp.rs"
    lines: "199-272"
    symbol: "pors_grind (native std)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L199-L272"
links:
  - type: "about"
    target: "COD-famb-rs-pors-grind"
  - type: "cites"
    target: "GRV-046149"
---

## What the text says

In shrincs-rs, src/pors_fp.rs lines 199 to 272, native pors_grind spawns worker threads that
search counters. The first worker to pass the octopus gate sets a shared found flag and returns
its result; a worker that also passes but loses that race discards its valid counter and stops.
The main thread then joins the workers and returns the one result, or the grind-failed error if
none arrived.

## The issue

Workers begin searching while the main thread is still spawning the remaining workers. If the
operating system refuses one of those later spawns, the spawn call panics and the function
unwinds, dropping the handles of workers already running. A valid counter already found, and a
second valid counter already discarded by the losing worker, are both lost.

## Does it matter

Signing fails spuriously, by panic rather than by the grind-failed error, after success was
already reached. No signature is produced and no security property changes, so the effect is a
rare availability failure under thread-spawn exhaustion, exactly when a signer is already under
resource pressure.

## What would fix it

Use the fallible thread builder and, on a spawn error, stop spawning and proceed to join the
workers already running, returning their result if the found flag was set. That keeps the
discard-on-lose design sound, because the winner is then always joined.

## Words I introduce

None.

## Detail

The delivery path after the flag is set is otherwise sound, which is what makes the spawn loop
the only gap. The winner result tuple is fully built before the compare_exchange at lines 251 to
256: the indices vector is allocated by pors_msg_to_indices at lines 243 to 248, and the two
arrays are fixed-size. After winning, the worker only moves that tuple out of the closure, drops
its local buffers and clones, and exits. There is no allocation, indexing, unwrap, or other
panic source between setting found and the thread returning, and Rust has no thread cancellation
that could interrupt it. Allocation failure in that window is therefore not a path either; the
allocations that could abort happen before the flag is set, or in the main thread spawn loop
clones at lines 205 to 211, which is the same spawn-phase window as the spawn panic.

The join handling at lines 265 to 269 also cannot lose the result. Exactly one worker can win
the compare_exchange, so at most one join yields Ok(Some(..)), every other worker yields
Ok(None), and a worker that panicked before winning yields Err, which the if-let skips while
continuing to later handles. The loop returns as soon as it reaches the winner, in whatever
position the winner sits in the handle vector, and only falls through to the grind-failed error
at line 271 when no worker returned a result, which means no compare_exchange ever succeeded.
Returning early drops the remaining handles and detaches still-running workers, but by then a
valid result is already in hand, and detached workers only read the shared flag and counter and
exit.

So the precise answer to the question behind this record is split. Once the main thread reaches
the join loop, a found counter always delivers, and the grind-failed error cannot follow a
successful compare_exchange. The one path that loses a found counter sits earlier: workers run
concurrently with the spawn loop, so found can be set, and a loser can discard its valid counter,
before all threads exist. A spawn failure at that point panics in the main thread, unwinding
drops every JoinHandle, the detached winner result is discarded with its thread, and the caller
sees a panic instead of the signature material that was already found. Handling the spawn error
and joining the existing workers closes it without changing the search itself.
