#!/usr/bin/env python3
"""Clean-room memory-amplification & backpressure verifier for pGerhart/SHRINCS-MPC
(commit 431a01456b2376fb9bb0082ba7da2b19af1822e0).

Verifies exact arithmetic from pinned constants in:
  - node/src/net.rs: MAX_STREAMS (L19), MAX_MESSAGE_WORDS (L21), READ_WORDS (L23),
    link_up (L164-166), spawn_link (L178-259)
  - node/src/lib.rs: DATA/CONTROL (L20-21), run (L69-70, L86-99)
  - node/src/agreement.rs: Agreement::receive (L47-63)
  - node/src/http.rs: MAX_HEAD (L13)
  - ff4/src/party.rs: Party::recv (L183-189), eval_inner (L276-279),
    verify_inner (L335), open_agreed_inner (L410)
  - README.md: AWS c6in.2xlarge 16 GiB RAM, 160 s keygen, 158 s stateless sign

Also runs an in-process pipe clean-room simulation of spawn_link's reader -> reassembler
-> unbounded queue pipeline while the consumer is paused (modeling an idle node or a
slow MPC round), confirming zero backpressure and monotonic heap growth.
"""

import os
import queue
import struct
import threading

MAX_STREAMS = 64
MAX_MESSAGE_WORDS = 1 << 27  # 134,217,728 u64 words = 1 GiB
WORD_BYTES = 8
MAX_PART_BYTES = MAX_MESSAGE_WORDS * WORD_BYTES  # 1,073,741,824 bytes (1 GiB)
READ_WORDS = 1 << 20  # 8 MiB per resize step
MAX_HEAD_BYTES = 1 << 17  # 128 KiB (http.rs L13)

BENCH_HOST_RAM_GIB = 16  # README.md L33: AWS c6in.2xlarge (8 vCPU, 16 GiB)
BENCH_KEYGEN_SECS = 160  # README.md L49: balanced depth 11 keygen
BENCH_SIGN_SL_SECS = 158  # README.md L55: stateless exact sign


def single_message_memory_gib(streams: int) -> tuple[int, int]:
    """Return (assembled_gib, peak_during_concat_gib) for 1 max-sized logical message."""
    assert 1 <= streams <= MAX_STREAMS
    assembled_bytes = streams * MAX_PART_BYTES
    # net.rs L253: `if k == 1 { parts.pop().unwrap() } else { parts.concat() }`
    # For k >= 2, `parts` (k GiB) and newly allocated `msg` (k GiB) coexist during concat().
    peak_bytes = assembled_bytes if streams == 1 else 2 * assembled_bytes
    gib = 1 << 30
    return assembled_bytes // gib, peak_bytes // gib


def simulate_unbounded_spawn_link(num_streams: int = 4, frames_per_stream: int = 32, payload_words: int = 4096) -> dict:
    """Clean-room in-process pipe replica of spawn_link (net.rs L188-257) with paused consumer."""
    part_queues: list[queue.Queue[bytes]] = [queue.Queue() for _ in range(num_streams)]
    incoming: queue.Queue[bytes] = queue.Queue()  # unbounded, like std::sync::mpsc::channel()

    readers = []
    writers = []

    for i in range(num_streams):
        r_fd, w_fd = os.pipe()
        r_file = os.fdopen(r_fd, "rb", buffering=0)
        w_file = os.fdopen(w_fd, "wb", buffering=0)
        readers.append(r_file)
        writers.append(w_file)

        def reader(stream, q: queue.Queue[bytes]) -> None:
            while True:
                hdr = b""
                while len(hdr) < 8:
                    chunk = stream.read(8 - len(hdr))
                    if not chunk:
                        return
                    hdr += chunk
                (words,) = struct.unpack("<Q", hdr)
                if words > MAX_MESSAGE_WORDS:
                    return
                need = words * WORD_BYTES
                buf = bytearray()
                while len(buf) < need:
                    chunk = stream.read(min(need - len(buf), 65536))
                    if not chunk:
                        return
                    buf.extend(chunk)
                q.put(bytes(buf))  # unbounded push, no backpressure

        t = threading.Thread(target=reader, args=(r_file, part_queues[i]), daemon=True)
        t.start()

    def reassembler() -> None:
        for _ in range(frames_per_stream):
            parts = [q.get() for q in part_queues]
            msg = parts[0] if num_streams == 1 else b"".join(parts)
            incoming.put(msg)  # unbounded push into Party::rx

    rt = threading.Thread(target=reassembler, daemon=True)
    rt.start()

    # Consumer (Party::recv) is NOT called at all (idle node or busy in 160 s dkg_party).
    frame = struct.pack("<Q", payload_words) + (b"\x01" * (payload_words * WORD_BYTES))
    for _ in range(frames_per_stream):
        for wf in writers:
            wf.write(frame)

    rt.join(timeout=5.0)
    for wf in writers:
        wf.close()
    for rf in readers:
        rf.close()

    queued_msgs = incoming.qsize()
    queued_bytes = 0
    while not incoming.empty():
        queued_bytes += len(incoming.get_nowait())
    expected_bytes = frames_per_stream * num_streams * payload_words * WORD_BYTES
    assert queued_msgs == frames_per_stream
    assert queued_bytes == expected_bytes
    return {
        "streams": num_streams,
        "frames_sent_per_stream": frames_per_stream,
        "queued_messages_unread": queued_msgs,
        "queued_bytes_unread": queued_bytes,
    }


def main() -> None:
    print("=== Single-message memory bounds in spawn_link (net.rs L19-21, L215, L253) ===")
    for k in (1, 2, 4, 8, 16, 32, 64):
        assembled_gib, peak_gib = single_message_memory_gib(k)
        exceeds = "EXCEEDS 16 GiB" if peak_gib > BENCH_HOST_RAM_GIB else "fits 16 GiB"
        print(f"  streams={k:2d}: assembled={assembled_gib:3d} GiB, parts.concat() peak={peak_gib:3d} GiB  ({exceeds})")

    assert single_message_memory_gib(1) == (1, 1)
    assert single_message_memory_gib(2) == (2, 4)
    assert single_message_memory_gib(8) == (8, 16)
    assert single_message_memory_gib(9) == (9, 18)
    assert single_message_memory_gib(64) == (64, 128)

    print("\n=== Time to exhaust 16 GiB RAM via unbounded mpsc::channel() queue ===")
    ram_bytes = BENCH_HOST_RAM_GIB * (1 << 30)
    for link_gbps in (0.5, 1.0, 2.5, 10.0, 25.0):
        bytes_per_sec = link_gbps * 1e9 / 8.0
        secs_16gib = ram_bytes / bytes_per_sec
        print(
            f"  {link_gbps:4.1f} Gbps ({bytes_per_sec / 1e6:7.1f} MB/s): "
            f"{secs_16gib:6.1f} s to queue 16 GiB "
            f"(<= 160 s keygen: {secs_16gib <= BENCH_KEYGEN_SECS}, "
            f"<= 158 s sign_sl: {secs_16gib <= BENCH_SIGN_SL_SECS})"
        )

    print("\n=== CONTROL / HTTP / vote-frame amplification ratios ===")
    control_next_buffer_bytes = 2 * MAX_PART_BYTES  # agreement.rs L49-52: up to 2 future-slot frames per peer
    print(f"  HTTP MAX_HEAD (http.rs L13):                       {MAX_HEAD_BYTES:,} B (128 KiB)")
    print(f"  CONTROL single frame cap (net.rs L21 + lib.rs L70):{MAX_PART_BYTES:,} B (1 GiB) = {MAX_PART_BYTES // MAX_HEAD_BYTES:,}x MAX_HEAD")
    print(f"  Agreement::next per-peer buffer (agreement.rs L49):{control_next_buffer_bytes:,} B (2 GiB)")
    print(f"  verify_inner/open_agreed_inner vote expected size: 8 B (1 u64); accepted without len==1 check: up to {MAX_STREAMS * MAX_PART_BYTES:,} B (64 GiB)")

    sim = simulate_unbounded_spawn_link()
    print("\n=== Clean-room in-process pipe unbounded-queue simulation (consumer paused) ===")
    print(" ", sim)
    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
