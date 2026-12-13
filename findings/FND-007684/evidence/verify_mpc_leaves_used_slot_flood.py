#!/usr/bin/env python3
"""Clean-room verifier for SHRINCS-MPC post-LeavesUsed Agreement slot flooding.

Models the exact 4-node Agreement + Node::run + Op::encode pipeline at
PIN-R1-impl-mpc (pGerhart/SHRINCS-MPC @ 431a01456b2376fb9bb0082ba7da2b19af1822e0):
  - node/src/http.rs L91-114, L135 (no pre-queue check for LeavesUsed, KeyExists,
    depth bounds, or ctx.len() <= 255)
  - node/src/lib.rs L119-136 (Event::Local pushes unconditionally onto FIFO agree.queue)
  - node/src/agreement.rs L66-132 (each queued op consumes a full 4-party PROPOSE +
    ECHO consensus slot across all 4 nodes before the next queued op can propose)
  - node/src/service.rs L73-80, L131-192, L238-267 (Error::LeavesUsed, Error::KeyExists,
    Error::Depth, and Error::BadRequest are non-fatal and rejected only AFTER consensus)
  - node/src/op.rs L42-57 (Op::encode word length for PROPOSE wire amplification)
"""

from collections import deque
from dataclasses import dataclass, field
from typing import Deque, List, Optional, Tuple


@dataclass
class Op:
    kind: str  # "keygen", "sign", "sign_stateless"
    msg_len: int = 0
    ctx_len: int = 0
    depth: int = 1
    balanced: bool = True

    def encoded_words(self) -> int:
        """Exact mirror of node/src/op.rs L42-57."""
        if self.kind == "keygen":
            return 3
        msg_words = 1 + (self.msg_len + 7) // 8
        ctx_words = 1 + (self.ctx_len + 7) // 8
        return 2 + msg_words + ctx_words


@dataclass
class ClusterMetrics:
    slots_executed: int = 0
    propose_msgs_sent: int = 0
    echo_msgs_sent: int = 0
    propose_wire_bytes: int = 0
    wasted_slots_for_doomed_ops: int = 0
    emergency_stateless_slot: Optional[int] = None
    rejected_before_queue: int = 0


def simulate_cluster(*, pre_queue_validate: bool, flood_count: int = 50, flood_msg_bytes: int = 32768) -> ClusterMetrics:
    """Simulate 4-node Agreement FIFO queue after stateful key exhaustion."""
    capacity = 2  # balanced(1)
    has_key = True
    used_leaves = 2  # Already exhausted (LeavesUsed)!
    slot = 2  # Slots 0..1 already consumed

    queue: Deque[Tuple[Op, str]] = deque()
    m = ClusterMetrics()

    def submit_http(op: Op, label: str) -> None:
        if pre_queue_validate:
            if op.kind == "sign" and (not has_key or used_leaves >= capacity or op.ctx_len > 255):
                m.rejected_before_queue += 1
                return
            if op.kind == "keygen" and has_key:
                m.rejected_before_queue += 1
                return
            if op.kind == "sign_stateless" and (not has_key or op.ctx_len > 255):
                m.rejected_before_queue += 1
                return
        queue.append((op, label))

    # 1. Flood 50 post-exhaustion POST /sign calls + 1 invalid POST /keygen + 1 oversized-ctx POST /sign
    for i in range(flood_count):
        submit_http(Op("sign", msg_len=flood_msg_bytes, ctx_len=0), f"flood_sign_{i}")
    submit_http(Op("keygen", depth=0, balanced=True), "flood_keygen_after_setup")
    submit_http(Op("sign", msg_len=32, ctx_len=256), "flood_oversized_ctx")

    # 2. Honest operator submits emergency POST /sign_stateless recovery spend
    submit_http(Op("sign_stateless", msg_len=32, ctx_len=0), "emergency_stateless")

    # 3. Drain FIFO Agreement queue (node/src/agreement.rs L66-132)
    while queue:
        op, label = queue.popleft()
        # PROPOSE: node 0 sends [PROPOSE, slot, Op::encode(Some(op))] to 3 peers;
        # peers 1..3 each send [PROPOSE, slot, 0] (3 words) to 3 peers (12 PROPOSE msgs total).
        propose_words_node0 = 2 + op.encoded_words()
        propose_words_others = 3
        m.propose_msgs_sent += 4 * 3
        m.propose_wire_bytes += (3 * propose_words_node0 + 9 * propose_words_others) * 8
        # ECHO: all 4 nodes send [ECHO, slot, d0..d3] (6 words) to 3 peers (12 ECHO msgs total).
        m.echo_msgs_sent += 4 * 3
        m.slots_executed += 1

        # Execute Node::run on all 4 nodes (node/src/service.rs L238-267)
        if op.kind == "sign":
            # Rejected as Error::LeavesUsed (L137) or Error::BadRequest (L133), non-fatal (L264)
            m.wasted_slots_for_doomed_ops += 1
        elif op.kind == "keygen":
            # Rejected as Error::KeyExists (L75), non-fatal (L264)
            m.wasted_slots_for_doomed_ops += 1
        elif op.kind == "sign_stateless":
            m.emergency_stateless_slot = slot
        slot += 1

    return m


def main() -> None:
    base = simulate_cluster(pre_queue_validate=False, flood_count=50, flood_msg_bytes=32768)
    print("=== BASELINE (PIN-R1-impl-mpc @ 431a0145) ===")
    print(f"  slots_executed               : {base.slots_executed}")
    print(f"  wasted_slots_for_doomed_ops  : {base.wasted_slots_for_doomed_ops}")
    print(f"  emergency_stateless_slot     : {base.emergency_stateless_slot} (delayed by {base.wasted_slots_for_doomed_ops} wasted WAN consensus slots)")
    print(f"  control_msgs_sent (4 nodes)  : {base.propose_msgs_sent + base.echo_msgs_sent} ({base.propose_msgs_sent} PROPOSE + {base.echo_msgs_sent} ECHO)")
    print(f"  propose_wire_bytes_broadcast : {base.propose_wire_bytes:,d} bytes ({base.propose_wire_bytes / (1024*1024):.2f} MiB)")

    assert base.wasted_slots_for_doomed_ops == 52
    assert base.slots_executed == 53
    assert base.emergency_stateless_slot == 54
    assert base.propose_msgs_sent == 53 * 12
    assert base.echo_msgs_sent == 53 * 12

    # Also compute per-request amplification at max 32 KiB msg (from 64 KiB hex inside MAX_HEAD=128 KiB)
    one_flood_words = 2 + Op("sign", msg_len=32768, ctx_len=0).encoded_words()
    one_flood_bytes_3peers = 3 * one_flood_words * 8
    print(f"  single rejected 32 KiB /sign : {one_flood_words} u64 words -> {one_flood_bytes_3peers:,d} bytes broadcast to 3 peers")

    fixed = simulate_cluster(pre_queue_validate=True, flood_count=50, flood_msg_bytes=32768)
    print("\n=== FIXED (local pre-queue admission check before Agreement) ===")
    print(f"  rejected_before_queue        : {fixed.rejected_before_queue}")
    print(f"  slots_executed               : {fixed.slots_executed}")
    print(f"  wasted_slots_for_doomed_ops  : {fixed.wasted_slots_for_doomed_ops}")
    print(f"  emergency_stateless_slot     : {fixed.emergency_stateless_slot} (immediate, 0 wasted slots)")

    assert fixed.rejected_before_queue == 52
    assert fixed.wasted_slots_for_doomed_ops == 0
    assert fixed.slots_executed == 1
    assert fixed.emergency_stateless_slot == 2

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
