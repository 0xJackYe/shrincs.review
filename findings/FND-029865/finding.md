---
id: "FND-029865"
type: "finding"
title: "Duplicate-and-compare example does not address ineffective faults"
summary: "The fault section's only example detects faults that change a result. Ineffective faults leave both copies agreeing, yet whether a fault is ineffective can depend on secret bits, and repeated signing reuses the same core seed."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: true
  guardrail_note: "Fork clone tripped an execution-risk check; Dale approved fork clone work on 2026-12-14. Hooks disabled on every git call, no repo code executed, fork AGENTS.md not read."
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3357-3364"
    symbol: "Computation Faults"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3357-L3364"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1053-1069"
    symbol: "PRF"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1053-L1069"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "465-471"
    symbol: "key generation inputs"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L465-L471"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1090-1094"
    symbol: "PRF_msg_sl opt_rand"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1090-L1094"
links:
  - type: "about"
    target: "SPC-computation-faults"
  - type: "cites"
    target: "GRV-012640"
finding_type: "docs"
claim: "Under the condition that a fault-exposed signer follows only the duplicate-and-compare example in the Computation Faults section, a fault whose effect is secret-dependent but output-preserving passes both copies and the released signature, contrary to a reading of that example as a complete fault countermeasure; repeated signing supplies many such trials over the same sk_seed."
targets: ["SPC-computation-faults"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a defence-in-depth guidance gap on fault-exposed hardware, with no defect in the algorithms or in a conforming signer that uses stronger countermeasures. Not informational because the section's sole example can be read as satisfying its MUST while leaving a known statistical fault class unaddressed against the core seed. Not medium because exploitation needs repeated physical glitching, a secret-dependent ineffectiveness oracle, and an implementation whose non-linear gadgets provide it; no pinned target is shown to do so."
assumptions:
  - "The attacker can glitch many signing operations and learn whether each released signature verifies."
  - "The signer's hash implementation has non-linear gadgets, masked or not, where a fault's ineffectiveness can depend on secret data, as in statistical ineffective fault attacks."
evidence: "SHRINCS.md lines 3359-3362 frame the fault risk as a one-time key signing two values, note verify-before-release and random opt_rand do not prevent it, and require fault countermeasures with duplicate-and-compare of intermediate roots as the only example. By construction that example only detects faults that change a compared result; an ineffective fault leaves both copies and the signature correct, so the comparison is silent while the attacker learns the fault was ineffective. Lines 1053-1069 show every secret preimage is derived by PRF from the same sk_seed with only the public address varying, and line 469 calls sk_seed the core component whose exposure compromises the keypair, so repeated signing gives repeated trials over one secret. Lines 1090-1094 allow deterministic opt_rand equal to pk_seed, which repeats whole computations on request; hedged signing varies the message randomizer but does not change the repeated sk_seed input to PRF. This is the statistical ineffective fault attack class (Dobraunig et al., TCHES 2018, cited in GRV-012640). No code was run."
finder_confidence: 0.88
prior_art: "Searched merged findings and graveyard for ineffective, SIFA, duplicate-and-compare and fault-hardened. GRV-012640 establishes the masked-circuit case split and raised this follow-up; it claims no defect in the section. GRV-006595 concerns storage rollback that fault checks cannot stop, a different mechanism. No merged record asks the Computation Faults section to distinguish effective from ineffective faults."
task: "TASK-905624"
lease: "LSE-035212"
follow_ups: []
---

# Duplicate-and-compare example does not address ineffective faults

## What the text says

The fault section warns that a fault can make a one-time key sign two
values. It requires countermeasures on fault-exposed hardware and gives
one example: compute intermediate roots twice and compare them.

## The issue

That example only catches faults that change a result. A fault that
leaves the output unchanged passes both copies, yet whether it is
unchanged can depend on secret bits. Repeated signing reuses the same
core seed, so an attacker who can glitch repeatedly and check which
signatures verify collects exactly that signal.

## Does it matter

Only on fault-exposed hardware, and only where the hash gadgets make
ineffectiveness secret-dependent. There, following the example literally
can still leak core-seed information over many trials.

## What would fix it

Say the example covers effective faults only, and that fault-hardened
signers also need ineffective-fault countermeasures, such as infective
computation or fault-resistant masked gadgets.

## Words I introduce

None.

---

## Detailed accounting

Duplicate-and-compare is a detection mechanism for a changed value. For
an ineffective fault there is no changed value to detect: both copies
agree, verify-before-release passes, and the observable is precisely
that the signature is still correct. Statistical ineffective fault
attacks turn that one-bit observable, accumulated over many faulted
runs over the same secret, into secret information when ineffectiveness
is secret-dependent, for example inside masked non-linear gadgets.

The repeated-secret condition is structural here. Every secret preimage
comes from the same core seed through the address-varying PRF, on both
signing paths, so ordinary repeated signing supplies the trials.
Deterministic signing repeats a whole computation exactly on request.
Hedged signing is not by itself the fix: it varies the message
randomizer, while the core seed remains the repeated PRF input, and the
section already notes random opt_rand does not prevent fault forgery.

Scope: this claims a guidance gap, not a break of any pinned target. No
pinned target was shown to mask the hash or to provide a
secret-dependent ineffectiveness oracle. The fix is one clarifying
sentence plus naming countermeasure classes for the ineffective case,
so the MUST is not read as discharged by duplication alone.
