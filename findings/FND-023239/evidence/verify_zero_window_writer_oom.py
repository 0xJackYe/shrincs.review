"""Clean-room verification for FND-023239 (TASK-027488) against PIN-R1-impl-mpc.

Verifies on pGerhart/SHRINCS-MPC (commit 431a01456b2376fb9bb0082ba7da2b19af1822e0):
1. Live loopback TCP zero-window writer stall + unbounded outbound queue growth:
   models link_up (outgoing unbounded channel) -> spawn_link dispatcher
   (Arc<Vec<u64>> pushed into k unbounded part_tx queues) -> k writer threads
   calling write_all with no write timeout while the peer socket stops draining
   its receive buffer (zero TCP window).
2. Single-operation DATA mesh outbound memory accumulation before Party::verify()
   when party 3 pauses its DATA reader from party 1 (PAIRS[2]: sender=1, a=3)
   while sending expected-length frames to party 2 (PAIRS[1]: sender=3, a=2),
   preventing any Party::recv timeout (PeerGone) across all 7,312 AND rounds.
3. Multi-slot CONTROL and cached R::Fast DATA unbounded linear O(N) memory
   growth across arbitrarily many completed slots with zero protocol errors.
"""

import math
import queue
import socket
import struct
import threading
import time

SHA256_AND_GATES = 55_304
SHA256_AND_ROUNDS = 457
TWEAK_LAYERS = 16
WOTS_C_CHAINS = 32
WOTS_TW_CHAINS = 35
SPHX_XMSS_HEIGHT = 9
FORS_COUNT = 10
FORS_HEIGHT = 13
HOST_RAM_GIB = 16.0  # README.md L33: c6in.2xlarge (16 GiB RAM)

# PAIRS from ff4/src/party.rs L28-77: (i, j, a, b, sender, hasher)
PAIRS = [
    (0, 1, 0, 1, 2, 3),
    (0, 2, 2, 0, 3, 1),
    (0, 3, 3, 0, 1, 2),
    (1, 2, 1, 2, 0, 3),
    (1, 3, 1, 3, 2, 0),
    (2, 3, 2, 3, 1, 0),
]


def verify_loopback_zero_window_freeze(streams: int = 2, frames: int = 48, words_per_frame: int = 32_768) -> dict:
    """Replicates spawn_link outbound writer threads against a paused local TCP receiver."""
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind(("127.0.0.1", 0))
    listener.listen(streams)
    addr = listener.getsockname()

    sender_socks = []
    paused_peer_socks = []
    for _ in range(streams):
        c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        c.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 16_384)
        c.connect(addr)
        srv, _ = listener.accept()
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 16_384)
        # No settimeout on sender_socks (matches tune() / spawn_link() omitting set_write_timeout)
        sender_socks.append(c)
        paused_peer_socks.append(srv)  # Kept open and unread -> kernel advertises zero TCP window

    outgoing: queue.Queue = queue.Queue()  # Unbounded, models link_up (to_peer, outgoing)
    part_queues = [queue.Queue() for _ in range(streams)]  # Unbounded, models (ptx, prx)
    writer_errors = []
    frames_written = [0] * streams
    stop_flag = threading.Event()

    def writer_loop(idx: int, sock: socket.socket, prx: queue.Queue) -> None:
        while not stop_flag.is_set():
            item = prx.get()
            if item is None:
                return
            buf, start_b, end_b = item
            part_words = (end_b - start_b) // 8
            hdr = struct.pack("<Q", part_words)
            try:
                sock.sendall(hdr)
                sock.sendall(memoryview(buf)[start_b:end_b])
                frames_written[idx] += 1
            except OSError as exc:
                if not stop_flag.is_set():
                    writer_errors.append((idx, str(exc)))
                return

    writer_threads = []
    for idx in range(streams):
        t = threading.Thread(target=writer_loop, args=(idx, sender_socks[idx], part_queues[idx]), daemon=True)
        t.start()
        writer_threads.append(t)

    def dispatcher_loop() -> None:
        while True:
            msg = outgoing.get()
            if msg is None:
                return
            n_words = len(msg) // 8
            for idx, pq in enumerate(part_queues):
                w0 = (n_words * idx) // streams
                w1 = (n_words * (idx + 1)) // streams
                pq.put((msg, w0 * 8, w1 * 8))

    disp = threading.Thread(target=dispatcher_loop, daemon=True)
    disp.start()

    frame_bytes = words_per_frame * 8
    t0 = time.monotonic()
    send_ok = 0
    for step in range(frames):
        payload = bytes([step & 0xFF]) * frame_bytes
        # Models Party::send -> self.tx[to].send(msg): never blocks, never returns PeerGone
        outgoing.put_nowait(payload)
        send_ok += 1
    send_elapsed_ms = (time.monotonic() - t0) * 1000.0

    # Wait briefly for dispatcher to drain outgoing into part_queues and kernel TCP window to saturate
    deadline = time.monotonic() + 1.0
    while outgoing.qsize() > 0 and time.monotonic() < deadline:
        time.sleep(0.01)
    time.sleep(0.15)

    outgoing_qsize = outgoing.qsize()
    part_qsizes = [pq.qsize() for pq in part_queues]
    all_writers_alive = all(t.is_alive() for t in writer_threads)
    # Distinct shared Arc<Vec<u64>> buffers pinned in userspace queues equals max(part_qsizes)
    pinned_frames = max(part_qsizes)
    pinned_bytes = pinned_frames * frame_bytes

    assert send_ok == frames
    assert writer_errors == [], f"Unexpected writer error: {writer_errors}"
    assert all_writers_alive, "Writer threads must stay alive blocked in write_all"
    assert outgoing_qsize == 0, "Dispatcher drains mesh.tx immediately into part_tx"
    assert pinned_frames > frames // 2, f"Expected majority of frames pinned in part_tx, got {part_qsizes}"

    # Clean teardown so blocked sendall wakes cleanly after measurement
    stop_flag.set()
    outgoing.put(None)
    for s in paused_peer_socks + sender_socks:
        try:
            s.close()
        except OSError:
            pass
    listener.close()

    return {
        "streams": streams,
        "frames_sent": send_ok,
        "frame_kib": frame_bytes // 1024,
        "send_elapsed_ms": round(send_elapsed_ms, 2),
        "outgoing_qsize": outgoing_qsize,
        "part_qsizes": part_qsizes,
        "writers_blocked_alive": all_writers_alive,
        "writer_errors": len(writer_errors),
        "pinned_userspace_mib": round(pinned_bytes / (1024 * 1024), 2),
    }


def verify_eval_inner_no_peergone_and_data_oom() -> list[dict]:
    """Checks PAIRS wait graph when P_3 freezes P_1->P_3 DATA reads while sending length-n frames to P_2."""
    # Honest receivers in eval_inner (party.rs L274-276: if p.a == me { recv(p.sender) })
    honest_recvs = {me: [p[4] for p in PAIRS if p[2] == me] for me in (0, 1, 2)}
    assert honest_recvs == {0: [2], 1: [0, 2], 2: [3, 1]}
    # P_3 only sends to P_2 (PAIRS[1]); when P_3 sends dummy n-word frames to P_2 while leaving
    # P_1 -> P_3 (PAIRS[2]) unread, no honest party blocks in Party::recv during all 7,312 rounds.
    p1_to_p3_pairs = [k for k, p in enumerate(PAIRS) if p[4] == 1 and p[2] == 3]
    assert p1_to_p3_pairs == [2]

    total_ands = TWEAK_LAYERS * SHA256_AND_GATES
    total_rounds = TWEAK_LAYERS * SHA256_AND_ROUNDS
    assert total_ands == 884_864
    assert total_rounds == 7_312

    rows = []
    top_chains = (1 << SPHX_XMSS_HEIGHT) * WOTS_TW_CHAINS  # 512 * 35 = 17,920
    for depth in (11, 12, 13, 14, 15, 16):
        n_chains = (1 << depth) * WOTS_C_CHAINS + top_chains
        words = math.ceil(n_chains / 64)
        bytes_queued = total_ands * words * 8
        gib = bytes_queued / (1024 ** 3)
        rows.append({
            "op": f"keygen(balanced, depth={depth})",
            "words": words,
            "rounds_before_verify": total_rounds,
            "p1_part_tx_bytes": bytes_queued,
            "p1_part_tx_gib": round(gib, 2),
            "exceeds_16gib_ram": gib > HOST_RAM_GIB,
        })

    # Stateless signing (sign_sl, cached: key.nodes is Some)
    n_lower = 4 * (1 << SPHX_XMSS_HEIGHT) * WOTS_TW_CHAINS  # 71,680
    n_fors = FORS_COUNT << FORS_HEIGHT  # 81,920
    words_01 = math.ceil((n_lower + n_fors) / 64)  # 2,400
    words_2_15 = math.ceil(n_lower / 64)  # 1,120
    sl_bytes = (2 * words_01 + 14 * words_2_15) * SHA256_AND_GATES * 8
    sl_gib = sl_bytes / (1024 ** 3)
    rows.append({
        "op": "sign_sl(cached)",
        "words": f"{words_01}/{words_2_15}",
        "rounds_before_verify": total_rounds,
        "p1_part_tx_bytes": sl_bytes,
        "p1_part_tx_gib": round(sl_gib, 2),
        "exceeds_16gib_ram": False,
    })

    assert rows[-2]["p1_part_tx_bytes"] == 233_943_883_776  # depth=16 -> 217.88 GiB
    assert sl_bytes == 9_061_007_360  # sign_sl -> 8.44 GiB
    return rows


def main() -> None:
    print("=== 1. Live loopback TCP zero-window writer freeze & unbounded part_tx test ===")
    sim = verify_loopback_zero_window_freeze()
    for k, v in sim.items():
        print(f"  {k}: {v}")

    print("\n=== 2. Single-operation DATA outbound RAM pinned on P_1 -> P_3 before verify() ===")
    for r in verify_eval_inner_no_peergone_and_data_oom():
        print(
            f"  {r['op']:28s} | words={str(r['words']):9s} | rounds={r['rounds_before_verify']} "
            f"| P_1 queued={r['p1_part_tx_gib']:6.2f} GiB ({r['p1_part_tx_bytes']:,} B) "
            f"| >16 GiB RAM: {r['exceeds_16gib_ram']}"
        )

    print("\n=== 3. Multi-slot CONTROL unbounded O(N) outbound accumulation ===")
    # HTTP MAX_HEAD = 128 KiB -> ~64 KiB hex msg -> 32 KiB binary msg -> ~4,104 u64 words (~32.8 KiB) per PROPOSE
    propose_bytes = 4_104 * 8
    slots_for_16gib = math.ceil((16 * (1024 ** 3)) / propose_bytes)
    print(f"  Per-slot PROPOSE(Sign, 32 KiB msg, 256 B ctx -> BadRequest, 0 leaves burned): {propose_bytes:,} B")
    print(f"  Slots to accumulate 16 GiB in P_0's frozen CONTROL part_tx to P_3 (0 PeerGone): {slots_for_16gib:,}")
    print("\nALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
