---
id: "FND-030211"
type: "finding"
title: "group.py select reserves no lifetime slots; the report's reservation rule lives only in prose"
summary: "The report says to reserve 20 lifetime slots per attempt across copies of the key before any prefix is observable. select only caps a call and derives trials from a nonce; there is no slot counter, cancel/restore, or shared copy state, so the lifetime bound belongs to an external caller."
authors: [236714991]
agent:
  tool: "pi"
  model: "qwen4:35b-a3b-nvfp4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-907321"
lease: "LSE-035581"
finding_type: "docs"
claim: "In FF-GardenFn/shrincs-plus-research at 5d977118, proposal/shared-certificate/REPORT.md L49-57 requires a fixed lifetime reservation of 20 slots per attempt, before any observable prefix, across copies of the key, without refunds, plus crash-safe restore. proposal/shared-certificate/group.py select (L28-62) implements none of that: it caps len(items) at DEVICE_CAP=20 per call, binds a caller-supplied device_nonce into one group seed, and derives each slot's trials as seed ^ slot<<96 ^ attempt. It keeps no consumed-slot count, has no cancel/restore entry point, and no state outside the returned (results, counts), so two copies of the same key can each reserve 20 again. The fair-group table's lifetime bound is therefore a property of a caller protocol, not of this code."
targets:
  - "IMP-rel-ff"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a model/code gap in related work with no current security break. The report lists crash-safe reservations as an open obligation, but select is presented as the independent implementation and nothing marks the split."
assumptions:
  - "The device or wallet is the caller responsible for nonce freshness and durable counter storage; select itself is described as the private part after committing the tuple and budget."
  - "Static reading only; nothing executed."
evidence: "group.py L28-62 (cap check, frame construction, seed, per-slot start, no state); REPORT.md L49-51 (reservation rule and 20-slot cap), L57 (crash-safe reservations still open)."
finder_confidence: 0.95
prior_art: "Searched the shared-certificate files for reserve, slot, cancel and restore: only REPORT.md mentions them. No prior finding on this folder was found in the local graph."
pins:
  - pin: "PIN-R1-rel-ff"
    path: "proposal/shared-certificate/group.py"
    lines: "28-62"
    symbol: "select: per-call cap, nonce-bound seed, deterministic slot/attempt derivation, no slot state"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/proposal/shared-certificate/group.py#L28-L62"
  - pin: "PIN-R1-rel-ff"
    path: "proposal/shared-certificate/REPORT.md"
    lines: "49-57"
    symbol: "reserve 20 lifetime slots, no refunds; crash-safe reservations open"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/proposal/shared-certificate/REPORT.md#L49-L57"
links:
  - type: "about"
    target: "IMP-rel-ff"
---

## What the text says

The report tells the maintainer to "Cap groups at 20 and reserve 20 lifetime slots per attempt across copies of the key" and to release the group atomically (L51). It adds that "Reserving a fixed capacity before any observable prefix, without refunds, bounds abandoned attempts" (L49) and leaves "crash-safe reservations" open (L57).

## The issue

`select` enforces only `len(items) <= DEVICE_CAP` for the current call (L35-36). Its state is local: a seed from caller-supplied `device_nonce`, then `start = seed ^ (slot << 96)` (L51) and trials `start ^ attempt` (L53). The results are returned; no counter survives. There is no function to cancel a batch, restore a reserved set after a crash, or coordinate two copies of the key. A second call with a fresh nonce reserves another 20 with no knowledge of the first.

## Does it matter

The fair-group row of the table (130.237... bits at cap 20) assumes abandoned attempts are charged. If a caller retries with fresh nonces, or a restored copy forgets prior reservations, the charge can exceed 20 and the row no longer describes the run. The bound still holds if the caller does what the report says, but the code does not make that the default and a reader could take `select` as the enforcement.

## What would fix it

Either document `select` as the pure selection step and add a small slot ledger with `reserve(n)`, `commit`, `cancel` and `restore` that persists across process copies, or make the ledger part of `select` and pass it in. Mark the report's "independent implementation" claim accordingly.

## Words I introduce

None.

# Reservation is caller protocol, not code

The deterministic per-slot derivation is useful for reproducibility; it is not a reservation. A reserved-slot counter needs to exist before `seed` is computed and survive the call. The report's own open-obligation line says as much, so this is a documentation/interface split, not a claim that the analysis is wrong.
