#!/usr/bin/env python3
"""Clean-room verifier for SHRINCS-MPC TCP-disconnect stateful leaf burn.

Models the exact HTTP -> Event::Local -> Agreement -> Node::sign -> respond
pipeline at PIN-R1-impl-mpc (pGerhart/SHRINCS-MPC @ 431a01456b2376fb9bb0082ba7da2b19af1822e0):
  - node/src/http.rs L39-49 (respond ignores write!() BrokenPipe errors),
    L133-151 (serve sends Event::Local, blocks on answer.recv() without monitoring
    peer TCP close/RST)
  - node/src/lib.rs L131 (Event::Local pushed to agree.queue unconditionally)
  - node/src/agreement.rs L66-124 (propose/progress runs Node::sign across all 4
    peers without checking if client is still connected)
  - node/src/service.rs L131-165 (Node::sign writes self.journal, calls sync_all,
    inserts state into self.used with no signature caching or idempotency lookup)

Uses POSIX AF_UNIX socketpairs (no network access needed) to prove:
  1. Closing the client socket immediately after sending POST /sign (before
     Agreement/MPC executes) still journals and burns a stateful FXMSS leaf on
     all four nodes, while respond() silently swallows BrokenPipe and discards
     the signature permanently.
  2. Retrying the exact same (msg, ctx) burns a SECOND finite stateful leaf
     because self.used stores only state -> tag and has no idempotency cache.
  3. Pre-proposal peer-liveness checking + idempotency caching prevents both
     wasted leaf burns.
"""

import queue
import select
import socket
import threading
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class MockNode:
    capacity: int = 8
    used: Dict[int, str] = field(default_factory=dict)
    journal: List[str] = field(default_factory=list)
    idempotency_cache: Dict[str, Tuple[int, str]] = field(default_factory=dict)

    def sign(self, msg_hex: str, ctx_hex: str, *, use_idempotency: bool = False) -> str:
        tag = f"{msg_hex}:{ctx_hex}"
        if use_idempotency and tag in self.idempotency_cache:
            leaf, sig = self.idempotency_cache[tag]
            return f'{{"ok":true,"leaf":{leaf},"sig":"{sig}"}}'
        state = len(self.used)
        if state >= self.capacity:
            return '{"ok":false,"error":"all stateful leaves used"}'
        # Mirror service.rs L138-141: journal + sync_all + self.used.insert BEFORE MPC
        self.journal.append(f"pk {state} {tag}")
        self.used[state] = tag
        # Simulate MPC signing latency
        time.sleep(0.05)
        sig = f"sig_leaf_{state}_{msg_hex[:8]}"
        if use_idempotency:
            self.idempotency_cache[tag] = (state, sig)
        return f'{{"ok":true,"leaf":{state},"sig":"{sig}"}}'


def socket_peer_closed(conn: socket.socket) -> bool:
    """Non-blocking peek to detect client EOF/RST before burning a leaf."""
    r, _, _ = select.select([conn], [], [], 0.0)
    if not r:
        return False
    try:
        data = conn.recv(1, socket.MSG_PEEK)
        return len(data) == 0
    except OSError:
        return True


def run_simulation(*, check_disconnect_before_propose: bool, use_idempotency: bool) -> dict:
    node = MockNode(capacity=8)
    inbox: "queue.Queue[Optional[Tuple[str, str, queue.Queue, socket.socket]]]" = queue.Queue()
    write_errors = 0
    skipped_disconnected = 0

    def event_loop() -> None:
        nonlocal skipped_disconnected
        while True:
            item = inbox.get()
            if item is None:
                return
            msg_hex, ctx_hex, reply_q, conn = item
            # Small scheduling/batching delay before slot proposal
            time.sleep(0.03)
            if check_disconnect_before_propose and socket_peer_closed(conn):
                skipped_disconnected += 1
                reply_q.put('{"ok":false,"error":"client disconnected"}')
                continue
            out = node.sign(msg_hex, ctx_hex, use_idempotency=use_idempotency)
            reply_q.put(out)

    loop_t = threading.Thread(target=event_loop, daemon=True)
    loop_t.start()

    def serve_one(server_conn: socket.socket) -> None:
        nonlocal write_errors
        try:
            head = server_conn.recv(4096).decode("utf-8", errors="replace")
            line = head.splitlines()[0]
            url = line.split(" ")[1]
            q = dict(kv.split("=", 1) for kv in url.split("?", 1)[1].split("&"))
            reply_q: "queue.Queue[str]" = queue.Queue()
            inbox.put((q["msg"], q["ctx"], reply_q, server_conn))
            # Mirror http.rs L143-145: blocks blindly on answer.recv()
            body = reply_q.get()
            # Mirror http.rs L40-44: let _ = write!(conn, ...); silently discards BrokenPipe!
            try:
                server_conn.sendall(
                    f"HTTP/1.1 200 OK\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n{body}".encode()
                )
            except (BrokenPipeError, ConnectionResetError, OSError):
                write_errors += 1
        finally:
            server_conn.close()

    # Step 1: Client sends POST /sign and IMMEDIATELY closes socket (simulating TCP RST/FIN)
    c1, s1 = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    t1 = threading.Thread(target=serve_one, args=(s1,))
    t1.start()
    c1.sendall(b"POST /sign?msg=deadbeef01&ctx= HTTP/1.1\r\nHost: node\r\n\r\n")
    c1.close()  # Immediate disconnect BEFORE Agreement/MPC executes!
    t1.join()

    leaves_after_disconnect = len(node.used)

    # Step 2: Client retries the EXACT same (msg, ctx) and stays connected
    c2, s2 = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    t2 = threading.Thread(target=serve_one, args=(s2,))
    t2.start()
    c2.sendall(b"POST /sign?msg=deadbeef01&ctx= HTTP/1.1\r\nHost: node\r\n\r\n")
    reply2 = c2.recv(4096).decode("utf-8", errors="replace")
    c2.close()
    t2.join()

    inbox.put(None)
    loop_t.join()

    return {
        "leaves_after_disconnect": leaves_after_disconnect,
        "leaves_after_retry": len(node.used),
        "journal_entries": len(node.journal),
        "write_errors_discarded": write_errors,
        "skipped_disconnected": skipped_disconnected,
        "retry_reply": reply2.splitlines()[-1] if reply2 else "",
    }


def main() -> None:
    base = run_simulation(check_disconnect_before_propose=False, use_idempotency=False)
    print("=== BASELINE (PIN-R1-impl-mpc @ 431a0145) ===")
    for k, v in base.items():
        print(f"  {k}: {v}")
    assert base["leaves_after_disconnect"] == 1, "Disconnected request should still burn leaf 0"
    assert base["write_errors_discarded"] == 1, "http::respond should silently hit BrokenPipe"
    assert base["leaves_after_retry"] == 2, "Retrying exact same (msg, ctx) burns leaf 1 too"
    assert '"leaf":1' in base["retry_reply"]

    fixed = run_simulation(check_disconnect_before_propose=True, use_idempotency=True)
    print("\n=== FIXED (pre-proposal disconnect check + idempotency cache) ===")
    for k, v in fixed.items():
        print(f"  {k}: {v}")
    assert fixed["leaves_after_disconnect"] == 0
    assert fixed["skipped_disconnected"] == 1
    assert fixed["leaves_after_retry"] == 1
    assert '"leaf":0' in fixed["retry_reply"]

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
