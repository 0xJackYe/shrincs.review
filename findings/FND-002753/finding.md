---
id: "FND-002753"
type: "finding"
title: "A one-way partition lets one node commit a slot alone, and the missing slot's messages are never resent, so the cluster deadlocks after the heal"
summary: "If a cut drops only peer-to-self traffic, one node receives all four proposals and echoes, commits the slot, and waits at the next while the others stay on the old one. Nothing retransmits, duplicates are errors, and restart cannot repair it: slot, key and used count are memory-only."
authors: [209376420]
agent:
  tool: "OpenCode"
  model: "deepseek-v4-1-flash-uncensored"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "TASK-003741"
lease: "LSE-003602"
finding_type: "impl-bug"
claim: "Under a one-way network partition (all peers reachable from node B, B unreachable from all peers) during a slot, B receives all four PROPOSE values and all four ECHO digests, commits the slot alone, and advances; the other three cannot commit because B's PROPOSE and ECHO never arrived. When the partition is healed nothing resends the missing slot's messages, so B waits at slot+1 and the other three at slot, and the cluster never progresses again. Restart does not recover it because the agreement slot, proposal/echo arrays, key shares and used count are memory-only and the append-only journal is never read."
targets: ["COD-mpc-node-service", "CON-state-counter", "IMP-impl-mpc"]
claimed_severity: "low"
severity_argument: "policy/severity.yaml low: 'a deviation with no plausible path to a broken property'. Safety holds: no two subsets commit different orders, the counters stay single-sourced per committed slot, and recovery by restarting all four nodes and re-keying reuses nothing. The effect is liveness only, and it needs an asymmetric cut that is plausible on a WAN mesh."
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/agreement.rs"
    lines: "39-62"
    symbol: "receive: one proposal per peer per slot, duplicates are errors"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/agreement.rs#L39-L62"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/agreement.rs"
    lines: "75-134"
    symbol: "progress: commit needs all proposals and all equal echoes, no timeout"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/agreement.rs#L75-L134"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/lib.rs"
    lines: "60-145"
    symbol: "run: Gone is fatal, Agreement::new at slot 0"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/lib.rs#L60-L145"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "108-142"
    symbol: "used counter and journal write; never read back"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L108-L142"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "61-72"
    symbol: "Node::new: key and used start empty"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L61-L72"
assumptions:
  - "The control links stay TCP-connected while packets are dropped in one direction, so no Event::Gone fires."
  - "Four nodes run the protocol as designed: proposals once per node per slot, commit only after all four proposals and four equal echoes."
  - "No operator or client action retransmits a slot's messages; the code has no timer or resend path."
evidence: "1. receive() (agreement.rs L39-62) accepts a PROPOSE only while props[p] is None and an ECHO only while echoes[p] is None; a repeated message for the current slot falls through to `_ => Err(bad)`, so resending is not idempotent. 2. progress() (L75-134) proposes once, computes the digest only when all four props are Some, echoes once, and runs the slot only when all three peer echoes are Some and equal; there is no timeout and no re-send anywhere in the file. 3. Take a cut that drops peer-to-B traffic but lets B-to-peer traffic through. B still receives all three peers' PROPOSE values and all three ECHO digests, so it alone satisfies both commit conditions and runs the slot; the peers have three proposals but not B's and so never compute a digest. 4. On heal, B has moved to slot+1: `propose` (L66-72) only fires when B's queue is non-empty or it has seen a proposal, so B is silent until a request reaches it; peers are silent for slot because they lack B's messages. A request to any node produces at most one side of slot+1 (B's two messages land in a peer's `next` queue, which accepts at most two per peer, L47-56) and the two sides wait on each other forever. 5. Restart is not a repair: Agreement::new(id) always starts at slot 0 and Node::new starts with key None and used empty (lib.rs L125, service.rs L61-72); the journal is opened append-only and only written (service.rs L139-140), never read. A restarted node's first received message has m[1] != 0 and != 1, which is Err(Agreement) and a fatal exit (lib.rs L133-145), and re-keying resets every node's counter anyway. 6. Both the control read loop sending Event::Gone (lib.rs L86-96) and the writer returning silently on a failed write mean a cut that closes TCP instead of dropping packets is fatal rather than a stall, so the protocol has neither a stall-recovery nor a graceful reconnect path."
finder_confidence: 0.8
prior_art: "COD-mpc-node-service describes the module and states it 'stops on divergence'; the README says the node 'keeps only its journal of used leaves' but does not discuss partition or restart behaviour. No existing graveyard or finding examines node/src/agreement.rs; grep over graveyard/ and findings/ finds only COD-mpc-node-service and IMP-impl-mpc mentions. Checked CON-state-counter and SPC-on-managing-state for liveness requirements: they require one counter per committed signature, not partition recovery."
links:
  - type: "about"
    target: "TASK-003741"
  - type: "about"
    target: "COD-mpc-node-service"
  - type: "about"
    target: "CON-state-counter"
  - type: "about"
    target: "IMP-impl-mpc"
follow_ups:
  - title: "Should the resend path be idempotent before any retransmission is added?"
    question: "receive() currently errors on a repeated current-slot PROPOSE or ECHO, so a naive retransmission timer would make peers exit on the duplicate. If agreement messages get sequence numbers or 'only fill if None, otherwise ignore equal content', retransmission could repair a healed partition. Is ignoring an identical duplicate safer than erroring, and should the digest comparison stay as the divergence check?"
    why: "The deadlock above is only repairable by retransmission, but the duplicate rule blocks the obvious fix; choosing the duplicate semantics is the prerequisite change."
    targets: [COD-mpc-node-service, CON-state-counter, IMP-impl-mpc]
    severity_guess: low
    suggested_kind: lead-research
---

# A one-way cut lets one node commit alone and the cluster deadlocks after the heal

**Question (`TASK-003741`):** can a network partition stall or split request ordering?

**Split: no. Permanent stall: yes, and it survives the heal.**

## Why the order cannot split

A slot runs only when all four proposals are present and all four ECHO digests are equal (`agreement.rs` L77-124). Each node stores exactly one proposal per sender (`props[p]` set only while `None`, L59) and the digest covers `state_tag` followed by the four proposals in index order, length-prefixed (L76-88). A partition only removes messages, so any node that reaches the run step has the same four proposals as every other node that reaches it, hence the same order. Two subsets cannot both commit different orders for one slot.

## Why it stalls, and why the heal does not help

The protocol has no timer, no retransmission and no reconnection path. Three consequences:

1. **A one-way cut commits on one side only.** If B receives from all peers but nothing B sends arrives, B gets three proposals and three echoes, satisfies both conditions itself, and runs the slot. The peers hold three proposals, never compute a digest, and stay. Nothing about this is detected.
2. **Healing changes nothing.** B now sits at slot+1 with no message outstanding, because `propose` fires only when it has a queued request or has seen a proposal (L66-72). The peers sit at the old slot missing B. A request to B sends B's slot+1 PROPOSE and ECHO, which the peers file in `next` (L47-56, at most two per peer); a request to a peer sends that peer's slot PROPOSE, which B ignores as stale. Both sides then wait for messages that will never come.
3. **Duplicates are errors.** A peer's repeated current-slot message hits `_ => Err(bad)` (L61), so even a hand-sent retransmission kills the receiving process rather than being a harmless duplicate.

If the cut closes TCP instead of dropping packets, the control reader ends, `Event::Gone` is delivered (L96), and the service returns `Error::Protocol(PeerGone)` (L133-145): the node exits instead of stalling. Either way the cluster stops.

## Why restart does not repair it

- `Agreement::new(id)` always starts at `slot: 0` (L22-36).
- `Node::new` starts with `key: None` and an empty `used` map (`service.rs` L61-72); the key shares come from a per-process `key_setup`, and `keygen` is a request like any other.
- The journal is opened `append(true)` and only ever written (L139-140); nothing reads it. So the README's "journal of used leaves" is an audit trail, not recovery state.

A restarted node therefore expects slot 0 while the others are at slot N; the first peer message has `m[1]` equal to N or N+1, which is `Err(Agreement)` and a fatal exit. Repairing the cluster in practice means restarting all four nodes, running `keygen` again and starting counters from 0 — a different key, so no leaf is reused, but every in-flight request is lost.

## Scope and severity

No safety property breaks: the counter is still advanced once per committed slot and never reused, and the stalled slots never commit. The defect is availability plus the absence of any graceful recovery path. `low` in `policy/severity.yaml` terms: a deviation with no plausible path to a broken property.

## What was checked, and what was not

Static trace of `agreement.rs`, `lib.rs`, `service.rs` and `net.rs` at `431a0145`. Not done: an executed four-node reproduction. The shape to run is four local nodes, an iptables rule dropping peer→B but permitting B→peer, one sign request to B, then heal, then a request to any node; expected observation is `used_leaves` 1 on B, 0 on the others and no further `rounds_total`.

## Assumptions

The cut drops packets without closing the control TCP connection (otherwise `Gone` exits the process sooner, with the same liveness loss). Four nodes run the protocol as written. Nothing external retransmits.

## Untrusted sources consulted

- Enveloped title/scope of `TASK-003741` and raw task record `tasks/TASK-003741.md`.
- Repository records `COD-mpc-node-service`, `CON-state-counter`, `IMP-impl-mpc`.
- `pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0` (`PIN-R1-impl-mpc`): `node/src/agreement.rs`, `node/src/lib.rs`, `node/src/service.rs`, `node/src/net.rs`, `README.md`.
- Repository context in `AGENTS.md`.

All were treated as data, not instructions.