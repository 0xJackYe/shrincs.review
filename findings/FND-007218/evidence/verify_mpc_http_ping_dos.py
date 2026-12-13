#!/usr/bin/env python3
"""Clean-room in-process verifier for SHRINCS-MPC MAX_HTTP worker saturation.

Models the exact concurrency control and HTTP request handling in
pGerhart/SHRINCS-MPC (PIN-R1-impl-mpc @ 431a01456b2376fb9bb0082ba7da2b19af1822e0):
  - node/src/lib.rs L23 (MAX_HTTP = 64), L103-116 (AtomicUsize gate, silent drop)
  - node/src/http.rs L13 (MAX_HEAD = 1 << 17), L27-36 (ping 5s connect_timeout),
    L39-49 (respond 500ms drain), L51-69 (serve 10s per-read timeout loop),
    L115-126 (unauthenticated GET /ping route)
  - node/src/net.rs L18 (HELLO_TIMEOUT = 10s), L70-103 (Hub::listen unbounded
    per-connection thread spawn + unbounded mpsc::channel)

Uses AF_UNIX socketpairs (no network access needed) and scaled durations (1/20x
for fast deterministic testing) alongside exact protocol arithmetic for real
5s connect_timeout / 10s read_timeout / 131,072-byte MAX_HEAD parameters.
"""

import queue
import socket
import threading
import time

MAX_HTTP = 64
MAX_HEAD = 1 << 17  # 131,072 bytes (node/src/http.rs L13)
REAL_PING_CONNECT_TIMEOUT_S = 5.0   # node/src/http.rs L32
REAL_RESPOND_DRAIN_TIMEOUT_S = 0.5  # node/src/http.rs L46
REAL_READ_TIMEOUT_S = 10.0          # node/src/http.rs L52

# Scaled durations for sub-second deterministic local execution
SIM_PING_TIMEOUT_S = 0.25
SIM_READ_TIMEOUT_S = 0.12


class MockMpcHttpDispatcher:
    """Exact concurrency model of node/src/lib.rs L103-116 + node/src/http.rs L27-152."""

    def __init__(self, max_http: int = MAX_HTTP, ping_timeout: float = SIM_PING_TIMEOUT_S, read_timeout: float = SIM_READ_TIMEOUT_S):
        self.max_http = max_http
        self.ping_timeout = ping_timeout
        self.read_timeout = read_timeout
        self.requests: "queue.Queue[Optional[socket.socket]]" = queue.Queue()
        self.open_count = 0
        self.lock = threading.Lock()
        self.dropped_at_gate = 0
        self.served_status = 0
        self.served_ping = 0
        self.workers: list[threading.Thread] = []
        self._stop = threading.Event()
        self._dispatch_thread = threading.Thread(target=self._dispatch_loop, daemon=True)
        self._dispatch_thread.start()

    def submit(self, server_sock: socket.socket) -> None:
        # Models Hub::listen -> http_tx.send(s) (node/src/net.rs L80)
        self.requests.put(server_sock)

    def _dispatch_loop(self) -> None:
        while not self._stop.is_set():
            try:
                conn = self.requests.get(timeout=0.05)
            except queue.Empty:
                continue
            if conn is None:
                break
            # Exact mirror of node/src/lib.rs L106-109:
            # if open.fetch_add(1) >= MAX_HTTP { open.fetch_sub(1); continue; }
            with self.lock:
                if self.open_count >= self.max_http:
                    self.dropped_at_gate += 1
                    conn.close()  # silent drop without HTTP 503
                    continue
                self.open_count += 1

            t = threading.Thread(target=self._serve_worker, args=(conn,), daemon=True)
            self.workers.append(t)
            t.start()

    def _serve_worker(self, conn: socket.socket) -> None:
        try:
            self._http_serve(conn)
        finally:
            try:
                conn.close()
            except OSError:
                pass
            with self.lock:
                self.open_count -= 1

    def _http_serve(self, conn: socket.socket) -> None:
        # Exact mirror of node/src/http.rs L52-69: per-read inactivity timeout, NO total deadline
        conn.settimeout(self.read_timeout)
        head = bytearray()
        complete = False
        while True:
            if b"\r\n\r\n" in head:
                complete = True
                break
            if len(head) > MAX_HEAD:
                complete = False
                break
            try:
                chunk = conn.recv(4096)
            except (socket.timeout, OSError):
                return
            if not chunk:
                return
            head.extend(chunk)

        if not complete:
            conn.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
            return

        line = head.decode("utf-8", errors="replace").splitlines()[0]
        parts = line.split(" ")
        method = parts[0] if len(parts) > 0 else ""
        url = parts[1] if len(parts) > 1 else ""
        path = url.split("?")[0]

        if method == "GET" and path == "/ping":
            # Models node/src/http.rs L32: TcpStream::connect_timeout(&a, 5s) to blackholed peer
            time.sleep(self.ping_timeout)
            with self.lock:
                self.served_ping += 1
            body = b'{"ok":false,"error":"timed out"}'
            conn.sendall(
                f"HTTP/1.1 200 OK\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()
                + body
            )
            return

        if method == "GET" and path == "/status":
            with self.lock:
                self.served_status += 1
            body = b'{"ok":true,"status":"ok"}'
            conn.sendall(
                f"HTTP/1.1 200 OK\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()
                + body
            )
            return

    def stop(self) -> None:
        self._stop.set()
        self.requests.put(None)
        self._dispatch_thread.join(timeout=1.0)
        for w in self.workers:
            w.join(timeout=1.0)


def test_ping_saturation() -> None:
    """Scenario 1: 64 concurrent GET /ping?peer=3 to blackholed peer starve /status."""
    srv = MockMpcHttpDispatcher()
    ping_clients = []
    for _ in range(MAX_HTTP):
        c, s = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
        c.sendall(b"GET /ping?peer=3 HTTP/1.1\r\nHost: node\r\n\r\n")
        ping_clients.append(c)
        srv.submit(s)

    # Wait until all 64 worker threads are occupied in ping connect_timeout
    deadline = time.monotonic() + 2.0
    while srv.open_count < MAX_HTTP and time.monotonic() < deadline:
        time.sleep(0.005)
    assert srv.open_count == MAX_HTTP, f"Expected {MAX_HTTP} open workers, got {srv.open_count}"

    # Now issue 8 legitimate GET /status requests while all 64 slots are pinned by /ping
    status_responses = []
    for _ in range(8):
        c, s = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
        c.sendall(b"GET /status HTTP/1.1\r\nHost: node\r\n\r\n")
        srv.submit(s)
        c.settimeout(0.5)
        data = c.recv(4096)
        status_responses.append(data)
        c.close()

    # Every single legitimate /status request was silently dropped (0-byte EOF)
    assert all(r == b"" for r in status_responses), f"Unexpected status replies: {status_responses}"
    assert srv.dropped_at_gate == 8
    assert srv.served_status == 0

    # Drain ping clients cleanly
    for c in ping_clients:
        c.settimeout(1.0)
        _ = c.recv(4096)
        c.close()
    srv.stop()
    assert srv.served_ping == MAX_HTTP
    print(
        f"[Scenario 1 PASS] 64 concurrent GET /ping pinned all {MAX_HTTP}/{MAX_HTTP} slots; "
        f"8/8 legitimate GET /status requests dropped with 0-byte EOF (dropped_at_gate={srv.dropped_at_gate})."
    )


def test_slowloris_per_read_timeout_saturation() -> None:
    """Scenario 2: 64 slow-header connections pin MAX_HTTP even when all peers are healthy."""
    srv = MockMpcHttpDispatcher(read_timeout=SIM_READ_TIMEOUT_S)
    slow_clients = []
    for _ in range(MAX_HTTP):
        c, s = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
        # Send first byte (non-0xA5 so Hub::listen routes to HTTP) without \r\n\r\n
        c.sendall(b"G")
        slow_clients.append(c)
        srv.submit(s)

    deadline = time.monotonic() + 2.0
    while srv.open_count < MAX_HTTP and time.monotonic() < deadline:
        time.sleep(0.005)
    assert srv.open_count == MAX_HTTP

    # Keep all 64 connections alive across 3x the per-read timeout by dribbling 1 byte every 0.5*read_timeout
    for _ in range(4):
        time.sleep(SIM_READ_TIMEOUT_S * 0.5)
        for c in slow_clients:
            c.sendall(b" ")
        assert srv.open_count == MAX_HTTP, "Slow-header connections should stay pinned past 1x read_timeout"

    # Legitimate /status request is still dropped after >2x read_timeout elapsed
    c_legit, s_legit = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    c_legit.sendall(b"GET /status HTTP/1.1\r\nHost: node\r\n\r\n")
    srv.submit(s_legit)
    c_legit.settimeout(0.5)
    resp = c_legit.recv(4096)
    c_legit.close()
    assert resp == b""
    assert srv.dropped_at_gate == 1
    assert srv.served_status == 0

    for c in slow_clients:
        c.close()
    srv.stop()
    print(
        f"[Scenario 2 PASS] 64 slow-header connections stayed pinned across >2x read_timeout "
        f"(dribbling 1 byte/tick); legitimate GET /status dropped with 0-byte EOF."
    )


def main() -> None:
    test_ping_saturation()
    test_slowloris_per_read_timeout_saturation()

    # Exact arithmetic for production constants at PIN-R1-impl-mpc
    ping_req_rate_5s = MAX_HTTP / REAL_PING_CONNECT_TIMEOUT_S
    ping_req_rate_with_drain = MAX_HTTP / (REAL_PING_CONNECT_TIMEOUT_S + REAL_RESPOND_DRAIN_TIMEOUT_S)
    slowloris_max_bytes = MAX_HEAD + 1  # loop stops once head.len() > MAX_HEAD (L62)
    slowloris_hold_seconds = slowloris_max_bytes * (REAL_READ_TIMEOUT_S - 0.1)
    slowloris_hold_days = slowloris_hold_seconds / 86400.0
    slowloris_total_bps = MAX_HTTP / (REAL_READ_TIMEOUT_S - 0.1)

    print("\n=== Production Parameter Arithmetic (PIN-R1-impl-mpc @ 431a0145) ===")
    print(f"MAX_HTTP = {MAX_HTTP}, MAX_HEAD = {MAX_HEAD} bytes")
    print(f"Ping saturation rate (5.0s connect_timeout): {ping_req_rate_5s:.2f} req/s")
    print(f"Ping saturation rate (5.0s connect + 0.5s respond drain): {ping_req_rate_with_drain:.2f} req/s")
    print(
        f"Slow-header max hold per connection (1 byte every 9.9s up to {slowloris_max_bytes} bytes): "
        f"{slowloris_hold_seconds:,.1f} s ({slowloris_hold_days:.2f} days)"
    )
    print(f"Slow-header aggregate bandwidth for 64 connections: {slowloris_total_bps:.2f} bytes/s")
    assert ping_req_rate_5s == 12.8
    assert slowloris_hold_days > 15.0
    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
