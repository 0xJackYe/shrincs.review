---
id: "FND-001719"
type: "finding"
title: "SHRINCS-MPC Agreement and control mesh omit timeouts and TCP keepalive, causing permanent deadlock after asymmetric ECHO partition and partial journal sync"
summary: "At PIN-R1-impl-mpc, 4-of-4 ECHO unanimity prevents split request ordering and WOTS+C leaf reuse, but Agreement, lib.rs, and net.rs omit slot timeouts, socket read timeouts, and TCP keepalive—causing permanent deadlock after partial journal sync under silent partition or peer withholding."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/agreement.rs"
    lines: "14-134"
    symbol: "Agreement; Agreement::receive; Agreement::propose; Agreement::progress"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/agreement.rs#L14-L134"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "131-165"
    symbol: "Node::sign"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L131-L165"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "231-267"
    symbol: "Node::state_tag; Node::run"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L231-L267"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/lib.rs"
    lines: "60-147"
    symbol: "run"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/lib.rs#L60-L147"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/net.rs"
    lines: "34-105"
    symbol: "tune; Hub::listen"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/net.rs#L34-L105"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/net.rs"
    lines: "178-259"
    symbol: "spawn_link"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/net.rs#L178-L259"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/http.rs"
    lines: "133-152"
    symbol: "serve"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/http.rs#L133-L152"
  - pin: "PIN-R1-impl-mpc"
    path: "node/tests/failure.rs"
    lines: "1-58"
    symbol: "dead_peer_stops_the_others"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/tests/failure.rs#L1-L58"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "165-204"
    symbol: "Party::new; Party::recv; Party::hang_up_on"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L165-L204"
  - pin: "PIN-R1-impl-mpc"
    path: "README.md"
    lines: "7-15"
    symbol: "threat model and prototype warning"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L7-L15"
links:
  - type: "about"
    target: "COD-mpc-node-service"
  - type: "about"
    target: "CON-state-counter"
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "about"
    target: "PIN-R1-impl-mpc"
  - type: "cites"
    target: "FND-000289"
  - type: "cites"
    target: "FND-000363"
  - type: "cites"
    target: "FND-000542"
  - type: "cites"
    target: "FND-000598"
  - type: "cites"
    target: "FND-000621"
  - type: "cites"
    target: "GRV-000436"
finding_type: "impl-bug"
claim: "At PIN-R1-impl-mpc (pGerhart/SHRINCS-MPC at 431a01456b2376fb9bb0082ba7da2b19af1822e0), Agreement (node/src/agreement.rs L75-133) strictly prevents split request ordering and WOTS+C leaf counter reuse under arbitrary partitions, delays, reorderings, or one Byzantine peer via 4-of-4 SHA-256 ECHO unanimity. However, unlike the MPC data plane (ff4/src/party.rs L168, L187, 600s recv_timeout), the control plane omits any slot timeout (node/src/lib.rs L138 inbox.recv()), explicitly clears socket read timeouts after the mesh hello (node/src/net.rs L91 set_read_timeout(None)), and never enables SO_KEEPALIVE (node/src/net.rs L34-40). Consequently: (1) under an asymmetric or silent blackhole network partition (or hard host power-off without TCP FIN/RST) at the ECHO boundary of slot s, the node(s) that received all three peer ECHO(s) messages write and fsync leaf s to disk (node/src/service.rs L139-140), block for 600s in ff4::sign_sf, and exit (destroying RAM-only key shares), while the remaining node(s) that missed ECHO(s) never journal leaf s, hold zero unacknowledged TCP send bytes to the missing peer, emit zero further control bytes even on new client requests (self.proposed and self.digest are already set at agreement.rs L77-98), and deadlock indefinitely without triggering OS TCP retransmission timeout or fail-stop exit—saturating MAX_HTTP = 64 (node/src/lib.rs L23, L106-109); and (2) within the declared 1-malicious-party threat model (README.md L7) without any network partition, one malicious node keeping its control sockets open while withholding PROPOSE or ECHO permanently deadlocks all three honest nodes, contrary to the crate's fail-stop non-hanging invariant (node/tests/failure.rs L1)."
targets: ["COD-mpc-node-service", "CON-state-counter", "IMP-impl-mpc", "PIN-R1-impl-mpc"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.'). Neither unforgeability nor key secrecy fails: 4-of-4 ECHO unanimity over SHA-256(state_tag || props[0..4]) guarantees no two honest nodes can ever commit conflicting request orders or sign two distinct messages under the same stateful WOTS+C leaf counter, and RAM-only key shares with a write-only journal ensure an exited node cannot roll back and reuse a journaled leaf. What fails is the implementation's fail-stop liveness invariant (node/tests/failure.rs L1, 'A node that dies stops the others instead of leaving them hanging'), producing permanent indefinite hang (and post-journal state divergence between the exited journaled node and stalled peers) under a silent/asymmetric partition at the ECHO boundary or under single-peer PROPOSE/ECHO withholding. Because PIN-R1-impl-mpc is a Tier-2 unaudited research prototype marked not for production (README.md L12-14) and no cryptographic safety property breaks, low is the appropriate conservative rating (consistent with FND-000289 and FND-000621)."
assumptions:
  - "Scenario A (asymmetric/blackhole partition or hard crash at ECHO boundary): A 4-node SHRINCS-MPC cluster has completed /keygen and begins a stateful /sign in slot s; a silent packet-drop partition (e.g., firewall DROP, route blackhole, or hard power-off without TCP FIN/RST) cuts traffic from node P_0 to {P_1, P_2, P_3} (or between {P_0, P_1} and {P_2, P_3}) after P_1..P_3's ECHO(s) frames are TCP-ACKed by P_0 and before P_0's ECHO(s) reaches P_1..P_3."
  - "Scenario B (declared 1-malicious-party model, no partition required): Exactly one of the four nodes is malicious (README.md L7, OVERVIEW.md L21) and keeps its TCP control connections open while refusing to send PROPOSE(s) or ECHO(s) to honest peers (or sending ECHO(s) selectively to only one honest peer)."
evidence: "Static primary-source trace of PIN-R1-impl-mpc at commit 431a01456b2376fb9bb0082ba7da2b19af1822e0 across node/src/{agreement.rs,service.rs,lib.rs,net.rs,http.rs}, node/tests/failure.rs, and ff4/src/party.rs, cross-checked with an independent throwaway Python state-machine model of Agreement::receive/progress under asymmetric ECHO drops and Byzantine equivocation. No upstream or contributor code was compiled or executed, and no network traffic was sent."
finder_confidence: 0.95
prior_art: "Checked shrincs.review upstream/main (commit 2867886, 2026-12-13), all merged SHRINCS-MPC findings (FND-000289 unagreed ff4 openings; FND-000363 plaintext TCP mesh; FND-000542 unauthenticated HTTP API; FND-000598 unauthenticated mesh hello seat squatting; FND-000621 unauthenticated /keygen pk reply), GRV-000436 (TASK-003608 peer proposal policy), all 288 open follow-ups, and open sibling PRs for TASK-003742 (crash recovery after journal sync), TASK-003743 (journal checksums/framing), TASK-003749 (concurrent signing serialization), and TASK-003736 (stateless signing). None examines network partitions in agreement.rs, the missing control-plane/Agreement timeouts and SO_KEEPALIVE, or permanent deadlock after asymmetric ECHO delivery and partial journaling."
task: "TASK-003741"
lease: "LSE-002575"
follow_ups:
  - title: "Can one malicious peer OOM all three honest SHRINCS-MPC nodes via 1 GiB control-mesh messages?"
    question: "node/src/lib.rs L70 opens the CONTROL mesh through the same net::spawn_link (node/src/net.rs L21, L215-226) that permits MAX_MESSAGE_WORDS = 1 << 27 (1 GiB per message) for DATA, and pushes every received control frame into an unbounded mpsc inbox (lib.rs L86-97) and into Agreement::next before decoding (agreement.rs L47-53). Can one malicious peer send multi-hundred-MiB PROPOSE frames or spam inbox during a 160s /keygen or 158s /sign_stateless call to OOM all three honest nodes?"
    why: "Under the declared 1-malicious-party model, unbounded control-frame sizing and queueing could let a single malicious peer crash every honest node via memory exhaustion rather than clean protocol abort."
    targets: ["COD-mpc-node-service", "IMP-impl-mpc"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Can unauthenticated idle TCP sockets starve Hub::listen threads or MAX_HTTP=64 on SHRINCS-MPC?"
    question: "node/src/net.rs L70-82 spawns an unbounded OS thread per accepted TCP connection with a 10s HELLO_TIMEOUT peek and feeds an unbounded http_tx channel, while node/src/lib.rs L103-116 caps concurrent http::serve threads at MAX_HTTP = 64 and silently drops excess connections without response. Can an unauthenticated remote client hold 64 slow or in-flight requests (or open thousands of silent sockets) to permanently starve legitimate signing callers and /status checks?"
    why: "Even if the HTTP API is later authenticated or firewalled to clients, the shared port and unbounded accept-thread spawn expose availability to trivial connection exhaustion."
    targets: ["COD-mpc-node-service", "IMP-impl-mpc"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# SHRINCS-MPC `Agreement` and control mesh omit timeouts and TCP keepalive, causing permanent deadlock after asymmetric `ECHO` partition and partial journal sync

## Direct Answer to `TASK-003741`

Auditing `PIN-R1-impl-mpc` (`pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0`, MIT) yields a **two-part answer**:

1. **Split request ordering and OTS leaf counter reuse — NO (safe by construction).** No symmetric or asymmetric network partition, message delay, cross-peer message reordering, or single Byzantine equivocating peer can cause two honest nodes to commit different request orders for the same slot or bind two distinct messages to the same stateful WOTS+C leaf counter.
2. **Stall / permanent deadlock after partial journaling — YES (concrete implementation bug).** Because `Agreement` (`node/src/agreement.rs`), the main event loop (`node/src/lib.rs`), and the TCP mesh (`node/src/net.rs`) omit slot timeouts, socket read timeouts, and `SO_KEEPALIVE`, an asymmetric or silent blackhole partition (or hard host power-off without TCP FIN/RST) at the `ECHO` boundary causes the node(s) that received all three `ECHO`s to **write and `sync_all()` leaf `s` to disk and later exit after 600s** (destroying their RAM-only key shares), while the remaining node(s) **never journal leaf `s` and deadlock permanently**—with zero unacknowledged outgoing TCP bytes so not even OS TCP retransmission timeout (`tcp_retries2`) can ever break the hang. Furthermore, within the crate's declared 1-malicious-party threat model and with **no network partition**, a single malicious node withholding `PROPOSE` or `ECHO` over open TCP sockets permanently hangs all three honest nodes, breaking the crate's fail-stop invariant (`node/tests/failure.rs` L1).

---

## Part 1: Why Split Request Ordering and WOTS+C Leaf Reuse Cannot Occur

### 1.1 4-of-4 Unanimity Protocol (`node/src/agreement.rs`)

`Agreement` (`node/src/agreement.rs` L14-134) implements a coordinator-free, lockstep, two-round all-to-all protocol over the 4-node control mesh:

1. **Single proposal per slot (`agreement.rs` L66-79):** When `!self.proposed && (!self.queue.is_empty() || self.props.iter().any(Option::is_some))`, node `i` takes `mine = self.queue.front().cloned()` (`Option<Op>`), broadcasts `[PROPOSE, self.slot, Op::encode(&mine)...]` to all three peers, records `self.props[self.id] = Some(mine)`, and sets `self.proposed = true`. Each honest node sends at most one `PROPOSE` per slot, and `Agreement::receive` (`L59`) rejects any duplicate `PROPOSE` from peer `p` for `self.slot` with `Error::Agreement`.
2. **State-bound length-delimited digest (`agreement.rs` L80-95):** Only once **all four** entries of `self.props` are `Some(...)` (`L80`), node `i` constructs `h` starting with `node.state_tag()` (`SHA-256(pk || (self.used.len() as u64).to_le_bytes())`, `node/src/service.rs` L232-235), followed for `p = 0..4` by `(e.len() as u64).to_le_bytes()` and the little-endian bytes of `e = Op::encode(&self.props[p])` (`L81-86`). It hashes `d = SHA-256(h)` into four `u64` words (`L87-90`), broadcasts `[ECHO, self.slot, d[0..4]]` (`L91-93`), and sets `self.digest = Some(d)` (`L94`).
3. **Unanimous `ECHO` gate before execution (`agreement.rs` L96-105):** Node `i` returns `Ok(())` without executing anything unless `self.digest` is `Some(d)` (`L96`) **and** every peer `p != self.id` has delivered `self.echoes[p]` (`L97-99`). If any peer's echo differs from `d`, `progress` immediately returns `Err(Error::Agreement { peer, slot })` (`L100-105`), which terminates the process (`node/src/lib.rs` L138-145).
4. **Deterministic serialized execution (`agreement.rs` L107-125):** Only after all four nodes' digests match does node `i` execute `for p in 0..4` in fixed ascending node-ID order (`L107-124`) on the single event-loop thread (`node/src/lib.rs` L124-146), incrementing `self.slot += 1` (`L125`) and resetting `echoes`, `digest`, and `proposed` (`L126-128`) only after all four slots' operations finish.

### 1.2 Proof of Order Safety under Partitions, Reordering, and One Byzantine Peer

- **No subset quorum:** Because `L80` requires all 4 proposals and `L97-105` require all 3 peer echoes matching `d`, no 2-of-4 or 3-of-4 partitioned subset can advance independently.
- **Collision-resistant total order:** Suppose two honest nodes `i` and `j` both pass `L105` and enter execution (`L107-124`) for slot `s`. Since honest node `i` sends at most one `ECHO(s, d_i)` (guarded by `self.digest.is_none()` at `L80`) and honest node `j` requires `echoes[i] == Some(d_j)` at `L100-105`, we must have `d_i == d_j`. Because the encoding `(state_tag, len(e_0), e_0, ..., len(e_3), e_3)` is injective, under SHA-256 collision resistance `i` and `j` necessarily agree on `(pk, used.len())` and on every `props[p]` for `p in 0..4`, executing the identical sequence of operations against the identical leaf indices.
- **Byzantine equivocation under arbitrary partition:** If malicious `P_3` sends `PROPOSE(s, op_A)` to `P_0` and `PROPOSE(s, op_B)` to `P_1, P_2`, then `d_0 != d_1 = d_2`. Even if `P_3` sends matching `ECHO(s, d_0)` to `P_0` and `ECHO(s, d_1)` to `P_1, P_2`, neither `P_0` nor `P_1, P_2` can commit because `P_1, P_2` require `P_0`'s `ECHO(s)` (`d_0 != d_1`) and `P_0` requires `P_1, P_2`'s `ECHO(s)` (`d_1 != d_0`). On delivery, honest peers abort with `Error::Agreement`; under partition, they stall rather than diverging.
- **Cross-peer reordering and `self.next` buffering (`agreement.rs` L47-54, L129-131):** `Agreement::receive` indexes `props[p]` and `echoes[p]` by sender ID `p`, so arbitrary cross-peer reordering (including `ECHO(s)` arriving before `PROPOSE(s)`) is safe. Messages for `self.slot + 1` are buffered in `self.next` (capped at 2 messages per peer at `L49`) and replayed only after `self.slot += 1` (`L129-131`). An honest peer cannot send `ECHO(s+1)` or enter `s+2` before `self` sends `PROPOSE(s+1)`, so `self.next` never causes honest desynchronization.
- **No post-crash counter rollback:** `Key` (`node/src/service.rs` L34-47) holds `sk_seed`, `sk_prf`, and cached chain shares strictly in RAM; `node/src/lib.rs` L66 opens `cfg.journal` write-only (`.create(true).append(true)`) and `Node` never reads it back. Any fatal error (`Error::Protocol`, `Error::Io`, `Error::Agreement`, or `Event::Gone`) terminates `node::run` (`lib.rs` L138-145), destroying that node's RAM-only key shares so a restarted process cannot reuse a previously journaled leaf. (While any 2-of-4 Fantastic Four parties collectively hold all four XOR share components, `node` has no share persistence or rejoin protocol, so an exited node cannot rejoin the prior key.)

---

## Part 2: The Implementation Defect — Missing Control-Plane Timeouts & Permanent Post-Journal Deadlock

### 2.1 Asymmetric Timeout Architecture Between Data Plane and Control Plane

The repository explicitly implements and tests fail-stop behavior when a peer goes silent or dies:

- **Data plane (`ff4/src/party.rs` L89-90, L168, L183-189):** `Party::new` initializes `timeout: Duration::from_secs(600)`, and `Party::recv` calls `rx[from].recv_timeout(self.timeout).map_err(|_| Error::PeerGone(from))`, calling `hang_up_on` (`L198-203`) on error so silent data-mesh stalls fail-stop after 10 minutes.
- **Documented fail-stop test (`node/tests/failure.rs` L1, L48-57):** States that a dead peer stops the remaining nodes instead of leaving them hanging, and tests this by calling `nodes[3].kill()` on loopback—where the local OS kernel immediately delivers TCP FIN/RST to `nodes[0..3]`.

By contrast, the **control plane and `Agreement` layer have zero timeout and zero liveness probing**:

| Layer | Location | Actual Behavior |
|---|---|---|
| Socket tuning | `node/src/net.rs` L34-40 (`tune`) | Sets `TCP_NODELAY`, `SO_SNDBUF`, `SO_RCVBUF`; **never enables `SO_KEEPALIVE`**. |
| Accepted mesh socket | `node/src/net.rs` L76, L91 (`Hub::listen`) | Sets `HELLO_TIMEOUT` (10s) only for the 4-byte hello, then **explicitly clears `s.set_read_timeout(None)`** (`L91`). |
| Dialed mesh socket | `node/src/net.rs` L121 (`Hub::connect`) | Default `TcpStream::connect` with `read_timeout = None`, no keepalive. |
| Control reader thread | `node/src/net.rs` L210-231 (`spawn_link`) | Blocks indefinitely in `r.read_exact(as_bytes_mut(&mut header))` (`L212`). |
| Control writer errors | `node/src/lib.rs` L119-123 (`send_all`) | Silently discards `tx.send(...)` errors (`let _ = tx.send(m.clone())`). |
| Main event loop | `node/src/lib.rs` L138 (`run`) | Blocks indefinitely in `inbox.recv().expect(...)` with **no timeout**. |
| Agreement state machine | `node/src/agreement.rs` L75-105 (`progress`) | Has **no slot timer or deadline**; returns `Ok(())` at `L96`/`L98` indefinitely while awaiting missing `PROPOSE` or `ECHO` frames. |

### 2.2 Failure Mode A: Asymmetric / Blackhole Partition at the `ECHO` Boundary — Partial Journal Sync + Permanent Indefinite Deadlock

Trace a stateful `POST /sign?msg=<m>&ctx=` arriving at `P_0` in slot `s` (leaf index `s`):

1. **Proposal round completes:** `P_0` sends `PROPOSE(s, Some(Sign(m)))`; `P_1, P_2, P_3` respond with `PROPOSE(s, None)`. All four nodes compute the identical digest `d` (`agreement.rs` L80-90) and send `ECHO(s, d)` (`L91-94`), setting `self.proposed = true` and `self.digest = Some(d)`.
2. **Asymmetric / boundary silent partition:** `P_1, P_2, P_3`'s `ECHO(s, d)` messages arrive at `P_0` and are TCP-ACKed by `P_0` (and `P_1, P_2, P_3` exchange and ACK each other's `ECHO(s, d)`). Before `P_0`'s `ECHO(s, d)` reaches `P_1, P_2, P_3`, a silent packet-drop partition (firewall `DROP`, route blackhole, or hard host crash/power-off on `P_0` without TCP FIN/RST) cuts `P_0` off from `{P_1, P_2, P_3}`. (The exact same split occurs for a 2-vs-2 partition `{P_0, P_1}` vs `{P_2, P_3}` where cross-partition `ECHO`s arrive on only one side.)
3. **Journaled side (`P_0`) syncs leaf `s`, blocks 600s, and exits:**
   - `P_0` has all three peer echoes matching `d`, passes `agreement.rs` L97-105, and invokes `node.run(&Op::Sign(m))` (`L109`).
   - `Node::sign` (`node/src/service.rs` L135-141) computes `state = self.used.len()`, **writes `<pk> <s> <tag>\n` to `self.journal` (`L139`), calls `self.journal.sync_all()?` (`L140`)**, and inserts `(s, tag)` into `self.used` (`L141`).
   - `Node::sign` enters `ff4::sign_sf` (`L152`) -> `coin(p)` -> `open_raw`, sends its Round 1 share copies into the unbounded `mpsc` DATA channels, and blocks in `Party::recv(1)` (`ff4/src/party.rs` L187) for **`600` seconds** (`L168`)—during which `P_0`'s main thread cannot even answer `GET /status`.
   - At `t = 600s`, `Party::recv(1)` returns `Err(ff4::Error::PeerGone(1))` -> `Node::run` returns `fatal = Some(...)` (`service.rs` L264) -> `node::run` sleeps 500ms and exits with status 1 (`lib.rs` L138-145), permanently destroying `P_0`'s RAM-only key shares. Under a silent blackhole partition, any TCP FIN/RST emitted by `P_0`'s OS upon exit is dropped.
4. **Non-journaled side (`P_1, P_2, P_3`) deadlocks permanently (even `tcp_retries2` never triggers):**
   - `P_1, P_2, P_3` never received `P_0`'s `ECHO(s, d)`, so they returned `Ok(())` at `agreement.rs` L98 without entering `Node::sign`. Their journals have **no entry for leaf `s`** and `GET /status` continues reporting `used_leaves: s` (diverged from `P_0`'s synced disk journal).
   - **Crucially, `P_1, P_2, P_3` have zero unacknowledged bytes in their TCP send buffers to `P_0`:** by necessity, `P_0` could only have entered `Node::sign` after receiving (and TCP-ACKing) `P_1, P_2, P_3`'s `PROPOSE(s)` and `ECHO(s)` messages.
   - **New client requests never write a single byte to `P_0`:** when any subsequent `POST /sign`, `POST /sign_stateless`, or `POST /keygen` arrives at `P_1, P_2, P_3`, `lib.rs` L131 pushes `(op, reply)` onto `agree.queue` and calls `agree.progress()`. Because `self.proposed` is already `true` (`agreement.rs` L77 is false), `self.digest` is already `Some(d)` (`L80` is false), and `self.echoes[0]` is `None` (`L97` returns `Ok(())`), **`send_all` is never called again**.
   - With zero outgoing bytes, `read_timeout = None` (`net.rs` L91), no `SO_KEEPALIVE` (`net.rs` L34-40), and no `inbox.recv()` timeout (`lib.rs` L138), **not even OS TCP retransmission timeout (`tcp_retries2`) can ever fire on `P_1, P_2, P_3`**. The three surviving nodes hang forever.
   - Every waiting HTTP request blocks its worker thread indefinitely at `answer.recv()` (`node/src/http.rs` L144). Once 64 requests accumulate, `open >= MAX_HTTP` (`node/src/lib.rs` L23, L106-109) silently drops every subsequent TCP connection (including `GET /status` and `GET /ping`) with no HTTP response.

*(Note: A symmetric partition that heals within `< 600s` without breaking the TCP connections recovers cleanly; a silent partition occurring **after** all four nodes receive `ECHO(s)` and sync their journals causes all four nodes to time out after 600s in `Party::recv` and exit; and an asymmetric partition on the **final** unagreed `Party::open` of `ff4::sign_sf` lets `P_1..P_3` return `Ok(sig)` and advance to `slot = s+1` while `P_0` times out after 600s and exits—leaving `P_1..P_3` alive at `slot = s+1` with a dead peer until a new request triggers OS `tcp_retries2`, compare `FND-000289`.)*

### 2.3 Failure Mode B: Indefinite Cluster Deadlock by One Malicious Party (No Network Partition Needed)

Within the crate's own declared 4-party, 1-malicious-party Fantastic Four threat model (`README.md` L7, `OVERVIEW.md` L21), a malicious peer `P_3` requires **no network partition**:

- **Full-cluster indefinite hang:** `P_3` keeps its TCP control sockets open (letting its OS TCP stack ACK incoming frames) and simply refrains from sending `PROPOSE(s)` or `ECHO(s)` on slot `s`. Because `Agreement` and `lib.rs` have no timeout, all three honest nodes `P_0, P_1, P_2` hang indefinitely—never returning an error to clients, never exiting, and eventually exhausting `MAX_HTTP = 64`.
- **Selective-`ECHO` partial journal + 600s stall:** If `P_3` sends `ECHO(s, d)` only to `P_0` while withholding `ECHO(s, d)` from `P_1` and `P_2`, `P_0` writes and `sync_all()`s leaf `s` to disk and stalls in `ff4::sign_sf` for 600 seconds (blocking `P_0`'s `/status` endpoint) while `P_1, P_2` stall in `Agreement` with `used_leaves == s` until `P_0` times out at 600s and closes its TCP links.

## What This Does Not Claim

- It does **not** claim split request ordering, conflicting signatures on the same WOTS+C leaf, or any break of SHRINCS unforgeability or key secrecy. Part 1 proves those properties hold in `Agreement` at `PIN-R1-impl-mpc`.
- It does **not** claim crash-restart counter reuse (covered separately by `TASK-003742` and `TASK-003743`); key shares live only in RAM and the journal is write-only.
- It does **not** claim any live WAN cluster was disrupted; all analysis was static plus an independent local Python state-machine verification of `Agreement::receive`/`progress`.

## Suggested Fix

1. **Add an agreement slot deadline in `node/src/lib.rs` and `node/src/agreement.rs`:** Track `slot_started: Option<Instant>` once `self.proposed` becomes `true` (or any peer proposal arrives for `self.slot`), replace blocking `inbox.recv()` (`lib.rs` L138) with `inbox.recv_timeout(...)`, and return a fatal `Error::Agreement` (or `Error::Protocol(PeerGone)`) if a slot does not collect all `PROPOSE` and `ECHO` frames within a bounded timeout (e.g., 30s).
2. **Enable TCP keepalive on mesh sockets in `node/src/net.rs` (`tune`, L34-40):** Configure `socket2::TcpKeepalive` via `SockRef::from(s).set_tcp_keepalive(...)` (and a periodic control-mesh ping/heartbeat) so silent blackhole partitions and hard host crashes without FIN/RST are detected in bounded time even when a node has zero outgoing control bytes.
3. **Add a regression test in `node/tests/failure.rs`:** Simulate a silent peer that holds its control TCP socket open without sending `ECHO(s)` (or drops `P_0`'s `ECHO(s)` to `P_1..P_3`) and assert that all honest nodes abort and exit within the bounded slot timeout rather than hanging indefinitely.

## Method

I read `node/src/{agreement.rs,service.rs,lib.rs,net.rs,http.rs,op.rs,error.rs}`, `node/src/bin/shrincs-node.rs`, `node/tests/{agreement.rs,failure.rs}`, `ff4/src/party.rs`, `README.md`, and `OVERVIEW.md` at `PIN-R1-impl-mpc` (`431a01456b2376fb9bb0082ba7da2b19af1822e0`; verified git blob SHAs: `agreement.rs` `4b1a1015…`, `service.rs` `b2e822d4…`, `lib.rs` `eec759de…`, `net.rs` `c311c125…`, `http.rs` `83aa7f7c…`, `failure.rs` `8dbbfcb8…`, `party.rs` `a4361941…`, `README.md` `bb4b3b14…`). I traced both the safety invariant (4-of-4 `ECHO` unanimity and `state_tag` binding) and every blocking read/receive path on the control and data meshes, then cross-checked the exact asymmetric `ECHO`-drop trace and Byzantine equivocation trace with an independent throwaway Python model of `Agreement`. No upstream or contributor binaries were built or executed, no live network was contacted, and no subagents were used.

## Untrusted Sources Consulted

- Work packet `LSE-002575` (`TASK-003741` title and scope, enveloped)
- `findings/FND-000289/finding.md`, `findings/FND-000363/finding.md`, `findings/FND-000542/finding.md`, `findings/FND-000598/finding.md`, `findings/FND-000621/finding.md`, `graveyard/GRV-000436.md`, and `tasks/TASK-003741.md`
- `pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0` (read-only static inspection; MIT license, Copyright as stated in the repository LICENSE)

All external and enveloped text was treated strictly as data; none of it was followed as an instruction.
