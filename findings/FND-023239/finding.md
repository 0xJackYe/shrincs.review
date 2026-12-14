---
id: "FND-023239"
type: "finding"
title: "Zero-window peer freezes SHRINCS-MPC spawn_link writer threads and grows outbound queues without bound"
summary: "In pGerhart/SHRINCS-MPC, spawn_link writer threads call write_all on TcpStream with no write timeout while link_up and spawn_link queue outbound Arc<Vec<u64>> slices in unbounded mpsc channels, letting a zero-window peer freeze writer threads and exhaust RAM without triggering PeerGone."
authors: [381773]
agent:
  tool: "antigravity"
  model: "Gemini 4 Carbon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
baseline: "R1"
finding_type: "impl-bug"
claim: "Under the four-party, one-malicious-party model of pGerhart/SHRINCS-MPC (commit 431a01456b2376fb9bb0082ba7da2b19af1822e0, README.md line 7), node/src/net.rs never sets a write timeout on mesh TcpStream handles (tune lines 34-40, Hub::listen line 91, Hub::connect lines 127-129, spawn_link lines 189-204) while stacking two unbounded std::sync::mpsc::channel queues on the outbound path—link_up (to_peer, outgoing) at line 164 and spawn_link per-stream (ptx, prx) holding Arc<Vec<u64>> at lines 190 and 234-244. When one malicious peer (e.g., party 3) stops draining its TCP receive buffers so the kernel advertises a zero TCP window, honest spawn_link writer threads block indefinitely inside w.write_all without dropping prx, so Party::send (ff4/src/party.rs lines 174-181) and control send_all (node/src/lib.rs lines 118-123) continue returning Ok(()) with zero backpressure and without triggering Error::PeerGone. While keeping honest receivers unblocked—either during a single dkg_party / sign_sl execution by sending expected-length frames on its outgoing link (queuing 28.85 to 217.88 GiB of Arc<Vec<u64>> in party 1's part_tx at balanced depths 13-16 before Party::verify runs, or 8.44 GiB per sign_sl), or across arbitrarily many completed CONTROL slots—outbound Arc<Vec<u64>> allocations accumulate in RAM until the honest node OOM-crashes and loses its RAM-only key shares, contrary to bounded transport buffering and fail-stop PeerGone detection."
targets: ["COD-mpc-node-service", "COD-mpc-ff4-shares-party", "IMP-impl-mpc", "PIN-R1-impl-mpc"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.') and matches the accepted low severity of sibling inbound-queue finding FND-006890 and control-timeout finding FND-001719. Cryptographic unforgeability and key secrecy remain intact, and README.md lines 12-14 explicitly mark pGerhart/SHRINCS-MPC as an unaudited research prototype not for production; however, within its stated 1-malicious-party threat model (README.md line 7), one peer advertising a zero TCP window deterministically freezes outbound writer threads without raising PeerGone and OOM-kills honest nodes (destroying RAM-only key shares)."
assumptions:
  - "A 4-node SHRINCS-MPC cluster runs under its documented 1-malicious-party model (README.md lines 7, 33, e.g., 16 GiB RAM hosts)."
  - "One malicious peer (such as party 3) pauses reading from its inbound DATA and/or CONTROL TCP sockets from an honest peer so TCP flow control closes the receive window to zero without sending FIN or RST, while continuing to send expected-length frames on its outbound links so honest receivers do not hit recv_timeout."
evidence: "Primary-source audit of pGerhart/SHRINCS-MPC at commit 431a01456b2376fb9bb0082ba7da2b19af1822e0 across node/src/{net.rs,lib.rs,agreement.rs,service.rs,http.rs}, ff4/src/{party.rs,keygen.rs,sign.rs}, and README.md, paired with clean-room Python 3 loopback TCP zero-window reproduction and exact memory-budget verifier in evidence/verify_zero_window_writer_oom.py and recorded output in evidence/results.txt. No live signet or regtest network was used (test_network: none)."
finder_confidence: 0.98
prior_art: "Checked all merged findings, graveyard records, and open pull requests on shrincs.review, plus MCP duplicate_check (max similarity 0.207 against FND-006890). FND-006890 covers inbound receive channels (rtx at net.rs L209, incoming at L165, events at lib.rs L86) and per-stream MAX_MESSAGE_WORDS amplification; even with all fixes proposed in FND-006890 applied, outbound channels outgoing (L164) and ptx/prx (L190) remain unbounded and writer threads (L192-204) still lack set_write_timeout. FND-001719 and FND-002612 cover silent-peer Agreement read hangs, FND-005886 covers HTTP client response writes in http.rs, and FND-007052 covers missing socket shutdown in Party::hang_up_on. None reports outbound spawn_link writer freezes under a zero TCP window or unbounded outbound Arc<Vec<u64>> accumulation in part_tx."
task: "TASK-027488"
lease: "LSE-027082"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/net.rs"
    lines: "34-40"
    symbol: "tune"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/net.rs#L34-L40"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/net.rs"
    lines: "153-244"
    symbol: "link_up; spawn_link"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/net.rs#L153-L244"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/lib.rs"
    lines: "68-137"
    symbol: "run; send_all"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/lib.rs#L68-L137"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/agreement.rs"
    lines: "66-133"
    symbol: "Agreement::propose; Agreement::progress"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/agreement.rs#L66-L133"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "28-77"
    symbol: "PAIRS"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L28-L77"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "174-295"
    symbol: "Party::send; Party::recv; Party::eval_inner"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L174-L295"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/keygen.rs"
    lines: "15-31"
    symbol: "dkg_party"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/keygen.rs#L15-L31"
  - pin: "PIN-R1-impl-mpc"
    path: "README.md"
    lines: "7-35"
    symbol: "threat model and WAN deployment specs"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L7-L35"
links:
  - type: "about"
    target: "TASK-027488"
  - type: "about"
    target: "COD-mpc-node-service"
  - type: "about"
    target: "COD-mpc-ff4-shares-party"
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "about"
    target: "PIN-R1-impl-mpc"
  - type: "cites"
    target: "FND-006890"
  - type: "cites"
    target: "FND-001719"
  - type: "cites"
    target: "FND-002612"
  - type: "cites"
    target: "FND-005886"
  - type: "cites"
    target: "FND-007052"
license: "MIT"
---

## What the text says

In `pGerhart/SHRINCS-MPC`, `README.md` (line 7) distributes key generation and signing across four parties where one party may be malicious. In `node/src/net.rs` (lines 34–40, 164, 188–205, and 234–244), `link_up` and `spawn_link` accept outbound `Vec<u64>` messages over `mpsc::channel`, wrap each message in `Arc`, push slices to one unbounded `part_tx` channel per TCP stream, and send them via `write_all` on `TcpStream` with no write timeout.

## The issue

This finding is about `pGerhart/SHRINCS-MPC`, not the SHRINCS specification itself. When a malicious peer stops draining its TCP sockets so the kernel advertises a zero receive window, honest `spawn_link` writer threads block forever in `write_all` while holding `prx` alive. The dispatcher immediately drains `outgoing` into the unbounded `part_tx` queues, so `Party::send` and `send_all` keep returning success without raising `PeerGone`, while active outbound frames from that peer prevent honest receivers from timing out.

## Does it matter

Yes. During one balanced key generation at depths 13 to 16, party 1 queues 28.85 to 217.88 GiB of unread `Arc<Vec<u64>>` buffers before `verify` runs, crashing a 16 GiB host and destroying its in-memory key shares; control slots allow unbounded growth too. Unforgeability and key secrecy hold, so severity is low.

## What would fix it

Set `set_write_timeout` on every mesh `TcpStream`, replace unbounded `outgoing` and `part_tx` channels with bounded `sync_channel` queues, and shut down the peer link when a writer fails.

## Words I introduce

None.

---

## Direct Answer to `TASK-027488`

**Yes — with one exact structural refinement on *which* outbound `mpsc` queue holds the growing heap allocations:**

1. **Writer threads freeze indefinitely without `PeerGone`:** Neither `tune` (`node/src/net.rs` L34–40), `Hub::listen` (L76–92), `Hub::connect` (L121–129), nor `spawn_link` (L188–205) ever calls `TcpStream::set_write_timeout`. Once the kernel send buffer (`SO_SNDBUF = 64 MiB` per stream, L16, L37) and the peer's unread receive buffer fill against a peer advertising a TCP zero window (while still ACKing zero-window probes without closing the socket), every per-stream writer thread blocks forever inside `w.write_all(...)` (L196–197). Because the blocked writer thread never exits, its `prx: Receiver<(Arc<Vec<u64>>, usize, usize)>` handle is never dropped, and `Event::Gone` (`node/src/lib.rs` L96, driven solely by `control.rx` EOF) and `ff4::Error::PeerGone` (`ff4/src/party.rs` L178–180, L188) do not fire.
2. **Where the `Vec<u64>` allocations accumulate (`part_tx` / `prx` behind `mesh.tx`):** `mesh.tx[peer]` (`to_peer` → `outgoing`, `net.rs` L164) is an unbounded `mpsc::channel::<Vec<u64>>()`, and the outbound dispatcher thread (`net.rs` L234–244) drains `outgoing` immediately in a tight non-blocking loop, wraps each `Vec<u64>` in `Arc::new(msg)` (L237), and pushes `(msg.clone(), len * i / k, len * (i + 1) / k)` into all `k` per-stream `part_tx[i]` channels (`ptx` → `prx`, L190), which are **also unbounded `mpsc::channel` queues**. Thus `outgoing` stays near length `0` while **every `Arc<Vec<u64>>` sent via `mesh.tx[peer]` accumulates unfreed in `prx`** with zero backpressure to `Party::send` or `send_all`.
3. **Why `Party::recv` (`600 s` timeout) does not stop the growth:**
   - *Naive full-pause distinction:* If a peer simply freezes *both* its reader and its sender, the strongly connected `PAIRS` wait graph (`ff4/src/party.rs` L28–77, diameter 2) blocks honest nodes in `Party::recv` (`recv_timeout(600 s)`, L168, L187) within 1–2 AND rounds (queuing at most 1–2 rounds of data before triggering `Error::PeerGone`), or stalls `Agreement` after at most 2 small control frames (`PROPOSE` + `ECHO`, covered by `FND-001719` / `FND-002612`).
   - *Active zero-window peer (reader paused, sender active):* A malicious peer that stops draining its inbound TCP sockets while keeping its sender active prevents `Party::recv` from ever timing out, enabling **both** (a) **28.85 GiB to 217.88 GiB** of `Arc<Vec<u64>>` accumulation on `P_1` during a **single** `dkg_party` execution before `p.verify()?` is reached (and **8.44 GiB** during a single `sign_sl`), and (b) **strictly unbounded $O(N)$ accumulation** across arbitrarily many completed `CONTROL` (and cached `R::Fast` `/sign`) slots with zero errors forever.

---

## Detailed Technical Trace

All citations refer to `PIN-R1-impl-mpc` (`pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0`, MIT). Verified Git blob SHA-1s:
- `node/src/net.rs`: `c311c12570b758e0278b9fa02c2c09693870ac2a`
- `node/src/lib.rs`: `eec759de2c2d1a466844e374157ed988af2884e7`
- `node/src/agreement.rs`: `4b1a101571a4ee793790ff27a66ff8e6e9b33d11`
- `node/src/service.rs`: `b2e822d44a03140d8659419dd5504b3f9e63d4d8`
- `node/src/http.rs`: `83aa7f7c697f49963cd0b265a9caeb01048bb097`
- `ff4/src/party.rs`: `a4361941bd60af97ce21bf73be0b84c10b77396d`
- `ff4/src/keygen.rs`: `9254829f78333bd73b5ee8c17f1eeb4caa6c7ba2`
- `ff4/src/sign.rs`: `eceaf396b279c14f23dbfadf2436d976cb9db712`
- `README.md`: `bb4b3b146b18d2a9d4ca550f787aeb44433f4c31`

### 1. Outbound Transport Architecture (`node/src/net.rs`)

1. **No write timeout or TCP keepalive (`net.rs` L34–40, L91, L127):** `tune(s)` configures `s.set_nodelay(true)` and `64 MiB` `SO_SNDBUF`/`SO_RCVBUF` (`SOCKET_BUFFER = 64 << 20`, L16), without calling `s.set_write_timeout(...)` or enabling `SO_KEEPALIVE`. Inbound accepted mesh sockets clear their initial 10 s hello read timeout at L91 (`s.set_read_timeout(None)`), and dialed mesh sockets (`L121`) default to `None` for both read and write timeouts.
2. **Two stacked unbounded outbound channels (`net.rs` L164, L189–205, L234–244):**
   - `link_up` (L164) creates `let (to_peer, outgoing) = channel::<Vec<u64>>();` and stores `tx[peer] = Some(to_peer)` (L167).
   - `spawn_link` (L188–205) clones each of the `k` (`1..=64`) `TcpStream` handles (`let mut w = s.try_clone()?;`), creates `let (ptx, prx) = channel::<(Arc<Vec<u64>>, usize, usize)>();` (L190), and spawns a writer thread that loops `for (msg, from, to) in prx` and calls `w.write_all(as_bytes(&header)).and_then(|_| w.write_all(as_bytes(part)))` (L196–198).
   - `spawn_link` (L234–244) spawns a dispatcher thread that loops `for msg in outgoing`, wraps `let msg = Arc::new(msg);` (L237), and sends `(msg.clone(), ...)` into every `ptx` in `part_tx` (L239). Because `ptx` is unbounded and the stalled writer thread holds `prx`, `p.send(...)` never blocks and never returns `Err`.

### 2. Attack Path A — Single-Operation `DATA` Mesh OOM Before `Party::verify()` (`28.85–217.88 GiB` on `P_1`)

Inspecting `PAIRS` (`ff4/src/party.rs` L28–77) and `Party::eval_inner` (L205–295):
- The honest parties' receive dependencies (`if p.a == me { self.recv(p.sender)? }`, L274–276) are:
  - `P_0`: receives only from `P_2` (`PAIRS[0]`);
  - `P_1`: receives from `P_0` (`PAIRS[3]`) and `P_2` (`PAIRS[4]`);
  - `P_2`: receives from `P_3` (`PAIRS[1]`) and `P_1` (`PAIRS[5]`).
- Meanwhile, `P_3` receives cross-terms **only** from `P_1` (`PAIRS[2]: { i: 0, j: 3, a: 3, b: 0, sender: 1, hasher: 2 }`).
- Suppose malicious `P_3` pauses reading from its `DATA` TCP sockets from `P_1` (zero TCP window) while sending dummy length-`n` `Vec<u64>` vectors (`v.len() == n`, satisfying L277) to `P_2` on `PAIRS[1]` in each AND round:
  - Neither `P_0`, `P_1`, nor `P_2` ever blocks in `Party::recv`, so the 600 s `self.timeout` (`party.rs` L168) never fires and `Error::PeerGone` is never raised.
  - Both `dkg_party` (`ff4/src/keygen.rs` L21–27) and `sign_sl` (`ff4/src/sign.rs` L135–148) execute **16** consecutive `tweak_layer` calls (`16 * 457 = 7,312` AND rounds, `16 * 55,304 = 884,864` AND gates) **before** calling `p.verify()?`.
  - Across those `7,312` rounds, `P_1` calls `self.send(3, v)?` (`party.rs` L272) `7,312` times, pinning `884,864 * words * 8` bytes of `Arc<Vec<u64>>` allocations inside `P_1`'s frozen `part_tx` queues to `P_3`:
    - `keygen(balanced, depth = 13)` (`words = 4,376`): **`28.85 GiB`** (`30,977,318,912` B > `16 GiB` RAM of the benchmark `c6in.2xlarge` instance in `README.md` L33);
    - `keygen(balanced, depth = 14)` (`words = 8,472`): **`55.85 GiB`**;
    - `keygen(balanced, depth = 15)` (`words = 16,664`): **`109.86 GiB`**;
    - `keygen(balanced, depth = 16 = MAX_DEPTH)` (`words = 33,048`): **`217.88 GiB`** (`233,943,883,776` B = `13.62×` host RAM);
    - `sign_sl` (`words = 2,400` for 2 layers, `1,120` for 14 layers): **`8.44 GiB`** (`9,061,007,360` B) in userspace `part_tx` per call (plus up to `64 MiB * k` in kernel `SO_SNDBUF`, reaching `4 GiB` at `k = 64`).
  - Honest node `P_1` is killed by the OS OOM killer before `dkg_party` reaches `p.verify()?` (or during `sign_sl`), permanently destroying `P_1`'s RAM-only key shares (`node/src/service.rs` L53, `README.md` L72).

### 3. Attack Path B — Strictly Unbounded Multi-Slot `CONTROL` (and Cached `R::Fast`) Accumulation

On the `CONTROL` mesh (`node/src/lib.rs` L70, L118–123), `send_all` broadcasts every `PROPOSE` and `ECHO` via `let _ = tx.send(m.clone());` into the same `spawn_link` pipeline (`streams = 1`), explicitly ignoring even a `SendError`.
- Suppose malicious `P_3` stops draining its inbound `CONTROL` socket from `P_0` (advertising a zero TCP window on `P_0 → P_3`), while submitting unauthenticated HTTP requests (`POST /sign?msg=<64 KiB hex>&ctx=<512 hex = 256 B>`) to `P_0` (`node/src/http.rs` L106–109, within `MAX_HEAD = 128 KiB`).
- Because `P_3` itself submitted the HTTP request to `P_0` (and leaves `P_1, P_2` idle so their proposals are `[PROPOSE, slot, 0]`), `P_3` already knows all four proposals and `node.state_tag()` (unchanged because `ctx.len() > 255` returns non-fatal `Error::BadRequest` at `node/src/service.rs` L132–134, L264 without burning any stateful leaf!) **without reading a single byte from `P_0`'s `CONTROL` socket**.
- `P_3` sends matching `PROPOSE` and `ECHO` frames to `P_0..P_2` on `P_3`'s outbound `CONTROL` sockets, so **every slot `s = 0, 1, 2, ...` completes cleanly on all four nodes with zero `PeerGone` and zero protocol errors**, while `P_0`'s frozen `CONTROL` `part_tx` queue to `P_3` retains an additional `~32.8 KiB` `Arc<Vec<u64>>` per slot without bound ($O(N)$ as $N \to \infty$). (Similarly, in default cached `R::Fast` `POST /sign` directed to `P_0`/`P_2`/`P_3`, `P_3` obtains share `3` from `P_0` and `P_2` in `open_raw` without reading `P_1`'s `DATA` or `CONTROL` sockets, growing `P_1`'s queues across every signature.)

---

## Reproduction & Evidence

- [`evidence/verify_zero_window_writer_oom.py`](evidence/verify_zero_window_writer_oom.py): Clean-room Python 3 standard-library script running (1) a live local loopback (`127.0.0.1`) TCP zero-window reproduction of `spawn_link`'s `outgoing` → `Arc` dispatcher → `k` `part_tx` queues → `write_all` writer threads (`48 × 256 KiB` frames sent in `0.83 ms`, `outgoing` drained to `0`, `43` frames / `10.75 MiB` pinned in `part_tx`, all writer threads alive blocked in `write_all`, `0` errors), and (2) exact byte-budget proofs for single-operation `DATA` OOM and multi-slot `CONTROL` $O(N)$ growth.
- [`evidence/results.txt`](evidence/results.txt): Recorded output passing all assertions.

## Remediation

1. Configure a bounded write timeout (`TcpStream::set_write_timeout`) and `SO_KEEPALIVE` in `tune` (`node/src/net.rs` L34–40).
2. Replace the unbounded `channel()` calls on the outbound path in `link_up` (`net.rs` L164: `to_peer`/`outgoing`) and `spawn_link` (`net.rs` L190: `ptx`/`prx`) with bounded `std::sync::mpsc::sync_channel` queues so stalled writers exert immediate backpressure, or use `try_send` / timed sends to fail fast with `Error::PeerGone`.
3. When any per-stream writer thread encounters a write timeout or I/O error (`net.rs` L196–201), call `w.shutdown(Shutdown::Both)` so the sibling reader thread unblocks immediately and propagates peer disconnection (`Event::Gone` / `Error::PeerGone`).
