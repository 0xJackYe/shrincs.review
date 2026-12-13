#!/usr/bin/env python3
"""Clean-room OS file-descriptor reference-count verifier for pGerhart/SHRINCS-MPC
Party::hang_up_on (ff4/src/party.rs L198-203) + spawn_link (node/src/net.rs L188-244)
+ node::run exit sleep (node/src/lib.rs L143).

Demonstrates exact POSIX/Rust TcpStream::try_clone() + close() semantics:
  - In spawn_link (net.rs L189, L207), `w = s.try_clone()?` duplicates the socket fd
    for the writer thread while `r = s` stays blocked in `read_exact` (no read timeout,
    net.rs L91).
  - When Party::hang_up_on clears `self.tx`, the writer thread drops `w` without calling
    `shutdown(Shutdown::Both)`. Because `r` still references the open socket description,
    the kernel refcount stays > 0 and sends NO TCP FIN/EOF to the peer.
  - Conversely, calling `shutdown(SHUT_RDWR)` before exiting immediately delivers EOF
    to the peer and unblocks the local reader thread.
"""

import select
import socket
import threading
import time


def test_clone_drop_without_shutdown(sleep_ms: int = 500) -> dict:
    """Model actual SHRINCS-MPC: writer drops dup'd socket without shutdown()."""
    p0_r, p1_sock = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    p0_w = p0_r.dup()  # exact equivalent of TcpStream::try_clone() (net.rs L189)

    reader_exited = threading.Event()

    def p0_reader() -> None:
        try:
            _ = p0_r.recv(8)
        except OSError:
            pass
        reader_exited.set()

    rt = threading.Thread(target=p0_reader, daemon=True)
    rt.start()

    # Simulate Party::hang_up_on dropping self.tx -> writer thread exits and closes p0_w
    t0 = time.monotonic()
    p0_w.close()

    # Poll peer socket across node::run's 500 ms sleep (lib.rs L143)
    ready, _, _ = select.select([p1_sock], [], [], sleep_ms / 1000.0)
    elapsed_ms = (time.monotonic() - t0) * 1000.0
    peer_saw_eof_during_sleep = len(ready) > 0
    reader_still_blocked = not reader_exited.is_set()

    p0_r.close()
    p1_sock.close()
    rt.join(timeout=1.0)
    return {
        "mode": "unpatched_drop_dup_only",
        "sleep_ms": sleep_ms,
        "elapsed_ms": round(elapsed_ms, 1),
        "peer_saw_eof_during_sleep": peer_saw_eof_during_sleep,
        "local_reader_still_blocked": reader_still_blocked,
    }


def test_clone_drop_with_shutdown() -> dict:
    """Model fix: writer calls shutdown(SHUT_RDWR) before exiting."""
    p0_r, p1_sock = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    p0_w = p0_r.dup()

    reader_exited = threading.Event()

    def p0_reader() -> None:
        try:
            _ = p0_r.recv(8)
        except OSError:
            pass
        reader_exited.set()

    rt = threading.Thread(target=p0_reader, daemon=True)
    rt.start()

    t0 = time.monotonic()
    p0_w.shutdown(socket.SHUT_RDWR)
    p0_w.close()

    ready, _, _ = select.select([p1_sock], [], [], 0.5)
    elapsed_ms = (time.monotonic() - t0) * 1000.0
    eof_bytes = p1_sock.recv(8) if ready else b"NO_EOF"
    rt.join(timeout=1.0)
    p0_r.close()
    p1_sock.close()
    return {
        "mode": "patched_shutdown_both",
        "elapsed_ms": round(elapsed_ms, 2),
        "peer_saw_eof_immediately": len(ready) > 0 and eof_bytes == b"",
        "local_reader_exited": reader_exited.is_set(),
    }


def main() -> None:
    unpatched = test_clone_drop_without_shutdown(sleep_ms=500)
    patched = test_clone_drop_with_shutdown()
    print("Unpatched (Party::hang_up_on + spawn_link):", unpatched)
    print("Patched   (shutdown(SHUT_RDWR) on exit):   ", patched)
    assert unpatched["peer_saw_eof_during_sleep"] is False
    assert unpatched["local_reader_still_blocked"] is True
    assert patched["peer_saw_eof_immediately"] is True
    assert patched["local_reader_exited"] is True
    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
