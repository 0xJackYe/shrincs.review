---
id: "FND-029343"
type: "finding"
title: "Zero total Or weights make compilation panic on NaN instead of returning an error"
summary: "Or with both weights zero passes validation, divides 0 by 0, and the resulting NaN probability reaches the ordered-float comparison, which unwraps and panics. The weight sum is also unchecked for overflow."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: true
  guardrail_note: "Execution-risk notice fired on fork clone output; proceeded under operator approval Dec 14 2026 with hooks disabled and no repo code executed."
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/miniscript/mod.rs"
    blob: "aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2"
    lines: "21-35"
    symbol: "script contexts and miniscript modules the policy compiler targets"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/mod.rs#L21-L35"
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "FND-021395"
    note: "follow-up source in the same compiler"
finding_type: "impl-bug"
claim: "Under the condition that a concrete Or policy has two children with weights 0 and 0, compilation panics instead of returning a policy or compiler error, contrary to the Result-returning compile API. Validation checks only that Or has two children, the compiler divides each weight by the zero total giving NaN branch probabilities, and a NaN probability stored in the policy cache is later compared through OrdF64::cmp, which unwraps partial_cmp and panics. The same unguarded usize weight sum also overflows for weights such as usize::MAX and 1: an arithmetic panic with overflow checks, or a wrapped zero total and infinite branch weights without them."
targets: ["IMP-net-miniscript"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a deviation with no plausible path to a broken property. No script is emitted and no validity rule changes; a caller compiling an untrusted or generated weighted policy gets a process panic instead of the documented error return, which is an availability and robustness defect only. Not medium because the input is degenerate, the panic is in the caller's own process, and a single zero weight beside a positive one works as intended."
assumptions:
  - "The policy is built programmatically as Or(vec![(0, pk A), (0, pk B)]) with distinct keys, or parsed from equivalent zero weights if the parser admits them; the public enum makes the programmatic form reachable regardless."
  - "Compilation is through Policy::compile or compile_to_descriptor in a segwit context; no upstream code was run, the trace is static."
evidence: "Static trace at PIN-R1-net-miniscript commit 5365f5e14b8cd98ed564e226441faf93ed03565c; src/policy/compiler.rs and src/policy/concrete.rs are outside the PIN path map, so they are cited by commit and line here and the pin entry anchors the mapped module. concrete.rs is_valid (L727-751) rejects Or only when its length is not two and never inspects weights; compile (L380-388) therefore proceeds. compiler.rs Or arm (L846-849) computes total = subs[0].0 + subs[1].0 as f64 with no zero or overflow check, so lw = rw = 0/0 = NaN. The left child is then compiled with sat_prob NaN and dissat_prob Some(NaN) (L912-924). For a Key child, insert_best_wrapped (L735-758) recurses with dissat None, caching (policy, OrdF64(NaN), None) in the policy cache (L1053-1056); the second wrapped candidate repeats that recursion, and the cache lookup (L772-776) compares the search key against the cached key: policies equal, so OrdF64::cmp (L34-39) unwraps NaN.partial_cmp(NaN) and panics, exactly as its own comment warns. Overflow: the L847 addition is plain usize addition, so usize::MAX + 1 panics with overflow checks and wraps to zero without them, giving infinite branch weights."
finder_confidence: 0.95
prior_art: "This task is LEAD-auto-FND-021395-1, raised from FND-021395 on a different compiler defect (malleability guard). No merged record found giving the zero-weight NaN panic trace; the follow-up itself asks whether it happens."
task: "TASK-905568"
lease: "LSE-034592"
follow_ups: []
---

# Zero total Or weights make compilation panic on NaN instead of returning an error

## What the text says

A weighted choice between two sub-policies carries a weight for
each branch, used only to estimate how often each branch is taken
so the compiler can pick the cheaper script. Compilation returns
a result type, so invalid policies should come back as errors.
Validation checks that a choice has exactly two branches, but
never looks at the weights themselves.

## The issue

When both weights are zero, each branch probability is zero
divided by zero: not a number. That value flows into the
compiler's cache of already-compiled sub-policies, whose keys
are compared with an ordering that explicitly panics on such
values. Compiling a choice between two distinct keys with both
weights zero therefore crashes the caller instead of returning
an error. The weight sum is also unchecked, so two huge weights
overflow before the division.

## Does it matter

Only for robustness. No script is produced and no spending rule
changes, but a wallet compiling a generated or imported weighted
policy can be crashed by a degenerate weight pair that validation
accepted.

## What would fix it

Reject a zero total weight during validation, and add the two
weights with a checked addition that returns an error on
overflow. A single zero weight beside a positive one is
meaningful and should keep working.

## Words I introduce

None.

---

## Detailed trace

At commit `5365f5e14b8cd98ed564e226441faf93ed03565c`:

1. `Policy::compile` (`src/policy/concrete.rs` L380-388) calls
   `is_valid()` then `compiler::best_compilation`. `is_valid`
   (L727-751) checks timelocks, duplicate keys, and that `And`
   and `Or` each have exactly two children. Weights are not
   inspected, so `Or(vec![(0, Key A), (0, Key B)])` with distinct
   keys passes, as does the safety check (keys are safe and
   non-malleable in a segwit context).
2. The `Or` arm of `best_compilations`
   (`src/policy/compiler.rs` L846-849) computes
   `total = (subs[0].0 + subs[1].0) as f64`, then
   `lw = 0.0 / 0.0 = NaN` and `rw = NaN`.
3. The left child is compiled with `sat_prob = lw * 1.0 = NaN`
   and first dissat probability `Some(0.0 + rw * 1.0) = Some(NaN)`
   (L912-924).
4. For a `Key` child, `insert_best_wrapped` (L735-758) is called
   for each candidate form. Because dissat probability is `Some`,
   it recurses into `best_compilations(policy, NaN, None)`, which
   on completion inserts `(Key A, OrdF64(NaN), None)` into the
   policy cache (L1053-1056). Inserting into an empty cache
   compares nothing, so this first pass survives.
5. The second candidate form repeats the recursion. The cache
   lookup at entry (L772-776) now compares the search key
   `(Key A, OrdF64(NaN), None)` against the cached key. Tuple
   ordering compares policies first (equal), then `OrdF64`, whose
   `cmp` (L34-39) is `self.0.partial_cmp(&other.0).unwrap()` with
   the comment "will panic if given NaN". `NaN.partial_cmp(NaN)`
   is `None`, so compilation panics. Any earlier NaN comparison
   inside candidate insertion would panic at the same unwrap;
   either way the caller gets a panic, not a `CompilerError`.

Overflow is the same unguarded line: `subs[0].0 + subs[1].0` is
plain `usize` addition (L847). Weights `usize::MAX` and `1` panic
on the addition itself with overflow checks enabled, and wrap to
a zero total without them, making both branch weights infinite
(`MAX as f64 / 0.0` and `1.0 / 0.0`) rather than probabilities.
Weights `usize::MAX` and `usize::MAX` wrap to `usize::MAX - 1`,
silently giving each branch a weight near 1 instead of one half.
A checked addition plus a zero-total rejection in `is_valid`
closes both forms while preserving the legitimate single-zero
case (`0` beside a positive weight gives probabilities 0 and 1).
