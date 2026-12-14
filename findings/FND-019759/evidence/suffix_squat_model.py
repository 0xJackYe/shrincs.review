"""
Clean-room combinatorial and algebraic transcript verification for
pGerhart/SHRINCS-MPC multi-seat suffix squatting ({2, 3} and {1, 2, 3}).

Standard library arithmetic, RFC 8439 ChaCha12 stream derivation, and SHA-256
only; no upstream code is executed and no network connections are opened.
"""

import hashlib
import os
import struct


def chacha12_block(key32: bytes, counter64: int, stream64: int = 0) -> bytes:
    """RFC 8439 / rand_chacha 12-round ChaCha block (64-bit little-endian counter + 64-bit stream)."""
    assert len(key32) == 32
    state = list(
        struct.unpack("<4I8I2Q", b"expand 32-byte k" + key32 + struct.pack("<2Q", counter64, stream64))
    )
    # Re-unpack last 16 bytes as four uint32 words
    state = list(struct.unpack("<16I", b"expand 32-byte k" + key32 + struct.pack("<2Q", counter64, stream64)))
    working = list(state)

    def rotl32(v: int, c: int) -> int:
        return ((v << c) & 0xFFFFFFFF) | (v >> (32 - c))

    def qr(a: int, b: int, c: int, d: int):
        working[a] = (working[a] + working[b]) & 0xFFFFFFFF
        working[d] = rotl32(working[d] ^ working[a], 16)
        working[c] = (working[c] + working[d]) & 0xFFFFFFFF
        working[b] = rotl32(working[b] ^ working[c], 12)
        working[a] = (working[a] + working[b]) & 0xFFFFFFFF
        working[d] = rotl32(working[d] ^ working[a], 8)
        working[c] = (working[c] + working[d]) & 0xFFFFFFFF
        working[b] = rotl32(working[b] ^ working[c], 7)

    for _ in range(6):  # 6 double-rounds = 12 rounds
        qr(0, 4, 8, 12)
        qr(1, 5, 9, 13)
        qr(2, 6, 10, 14)
        qr(3, 7, 11, 15)
        qr(0, 5, 10, 15)
        qr(1, 6, 11, 12)
        qr(2, 7, 8, 13)
        qr(3, 4, 9, 14)

    out = [(working[i] + state[i]) & 0xFFFFFFFF for i in range(16)]
    return struct.pack("<16I", *out)


class ChaCha12Stream:
    """Matches rand_chacha::ChaCha12Rng::from_seed word stream (next_u32)."""

    def __init__(self, seed32: bytes):
        self.seed = seed32
        self.block_idx = 0
        self.words = []
        self.pos = 0

    def next_u32(self) -> int:
        if self.pos >= len(self.words):
            blk = chacha12_block(self.seed, self.block_idx, 0)
            self.block_idx += 1
            self.words = list(struct.unpack("<16I", blk))
            self.pos = 0
        val = self.words[self.pos]
        self.pos += 1
        return val


def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def confirm_tag(my_id: int, peer_id: int, keys: dict) -> bytes:
    """Exact SHA-256 tag from node/src/net.rs confirm_keys (L308-320)."""
    h = hashlib.sha256()
    for m in range(4):
        if m != my_id and m != peer_id:
            h.update(bytes([m]))
            h.update(keys[m])
    return h.digest()


def verify_dial_dag_closed_subsets():
    """
    Exhaustively checks all 14 non-empty proper subsets S of {0, 1, 2, 3}
    under Hub::connect (party p dials q iff p > q).
    Proves S receives zero incoming dials from H = {0,1,2,3} \\ S iff S is a
    suffix {3}, {2, 3}, or {1, 2, 3}.
    """
    closed = []
    for mask in range(1, 15):
        s_set = {i for i in range(4) if (mask >> i) & 1}
        h_set = {0, 1, 2, 3} - s_set
        # Honest h in H dials s in S iff h > s
        incoming_from_honest = [(h, s) for h in h_set for s in s_set if h > s]
        if not incoming_from_honest:
            closed.append(sorted(s_set))
    assert closed == [[3], [2, 3], [1, 2, 3]], f"Unexpected closed subsets: {closed}"
    return closed


def verify_variant_a_two_seat_key_recovery():
    """
    Models Variant A: Honest Node 0 and Honest Node 1 + single off-path host
    controlling virtual seats {2, 3}.
    Verifies all 12 pairwise confirm_keys tags pass and the attacker recovers
    100% of {K_0, K_1, K_2, K_3} and all joint random_secret bits (pk_seed, sk_prf, sk_seed).
    """
    rng_seed = hashlib.sha256(b"shrincs-mpc-variant-a").digest()
    prng = ChaCha12Stream(rng_seed)

    def rand32() -> bytes:
        return struct.pack("<8I", *[prng.next_u32() for _ in range(8)])

    # Each party i samples contributions c[i][m] for m != i (net.rs L264-272)
    contrib = {i: {m: rand32() for m in range(4) if m != i} for i in range(4)}

    # Each party i XORs received contributions for m not in {i, p} (net.rs L274-302)
    held_keys = {i: {} for i in range(4)}
    for i in range(4):
        for m in range(4):
            if m == i:
                continue
            val = contrib[i][m]
            for p in range(4):
                if p != i and p != m:
                    val = xor_bytes(val, contrib[p][m])
            held_keys[i][m] = val

    # Verify all 12 directed confirm_keys SHA-256 tags match (net.rs L308-338)
    tag_checks = 0
    for i in range(4):
        for p in range(4):
            if p != i:
                assert confirm_tag(i, p, held_keys[i]) == confirm_tag(p, i, held_keys[p])
                tag_checks += 1
    assert tag_checks == 12

    # Honest Node 0 and Honest Node 1 agree on every shared key
    for m in (2, 3):
        assert held_keys[0][m] == held_keys[1][m]

    # Single off-path attacker holds union of virtual seat 2 and virtual seat 3
    attacker_keys = {}
    attacker_keys.update(held_keys[2])  # {0, 1, 3}
    attacker_keys.update(held_keys[3])  # {0, 1, 2}
    assert set(attacker_keys.keys()) == {0, 1, 2, 3}
    assert attacker_keys[0] == held_keys[1][0]
    assert attacker_keys[1] == held_keys[0][1]
    assert attacker_keys[2] == held_keys[0][2] == held_keys[1][2]
    assert attacker_keys[3] == held_keys[0][3] == held_keys[1][3]

    # Step Party::random_secret(1) for coin (pk_seed), sk_prf, and sk_seed (party.rs L421-431)
    honest_streams = {
        0: {m: ChaCha12Stream(held_keys[0][m]) for m in held_keys[0]},
        1: {m: ChaCha12Stream(held_keys[1][m]) for m in held_keys[1]},
    }
    attacker_streams = {m: ChaCha12Stream(attacker_keys[m]) for m in range(4)}

    def sample_joint_128_honest_xor():
        # True secret bit b = s_0[b] ^ s_1[b] ^ s_2[b] ^ s_3[b]
        # Node 0 holds {1, 2, 3}, Node 1 holds {0}; together they define the honest secret
        bits = []
        for _ in range(128):
            b1 = honest_streams[0][1].next_u32() & 1
            b2 = honest_streams[0][2].next_u32() & 1
            b3 = honest_streams[0][3].next_u32() & 1
            b0 = honest_streams[1][0].next_u32() & 1
            # Advance Node 1's streams 2 and 3 to stay in sync
            assert (honest_streams[1][2].next_u32() & 1) == b2
            assert (honest_streams[1][3].next_u32() & 1) == b3
            bits.append(b0 ^ b1 ^ b2 ^ b3)
        return bits

    def sample_joint_128_attacker():
        bits = []
        for _ in range(128):
            b0 = attacker_streams[0].next_u32() & 1
            b1 = attacker_streams[1].next_u32() & 1
            b2 = attacker_streams[2].next_u32() & 1
            b3 = attacker_streams[3].next_u32() & 1
            bits.append(b0 ^ b1 ^ b2 ^ b3)
        return bits

    for label in ("pk_seed", "sk_prf", "sk_seed_lane0"):
        assert sample_joint_128_honest_xor() == sample_joint_128_attacker(), f"mismatch on {label}"


def verify_variant_b_three_seat_key_planting():
    """
    Models Variant B: Honest Node 0 alone + single off-path host claiming {1, 2, 3}.
    Because Node 0 sends c[0][1..3] before calling recv() (net.rs L274-302),
    verifies the rushing attacker forces (K_0, K_1, K_2, K_3) to four arbitrary
    predetermined 32-byte target seeds (T_0, T_1, T_2, T_3) while passing confirm_keys.
    """
    c0 = {m: hashlib.sha256(f"node0-{m}".encode()).digest() for m in (1, 2, 3)}
    targets = {m: hashlib.sha256(f"planted-target-{m}".encode()).digest() for m in range(4)}
    zero32 = b"\x00" * 32

    # Node 0 computes K_m = c0[m] ^ msg_from_p1(m) ^ msg_from_p2(m) for m in {1, 2, 3}:
    #   m = 1: K_1 = c0[1] ^ c2[1] ^ c3[1] -> set c2[1] = T_1 ^ c0[1], c3[1] = 0
    #   m = 2: K_2 = c0[2] ^ c1[2] ^ c3[2] -> set c1[2] = T_2 ^ c0[2], c3[2] = 0
    #   m = 3: K_3 = c0[3] ^ c1[3] ^ c2[3] -> set c1[3] = T_3 ^ c0[3], c2[3] = 0
    msg_to_0 = {
        1: (xor_bytes(targets[2], c0[2]), xor_bytes(targets[3], c0[3])),  # shares m=2, m=3
        2: (xor_bytes(targets[1], c0[1]), zero32),                        # shares m=1, m=3
        3: (zero32, zero32),                                              # shares m=1, m=2
    }

    node0_keys = {
        1: xor_bytes(c0[1], xor_bytes(msg_to_0[2][0], msg_to_0[3][0])),
        2: xor_bytes(c0[2], xor_bytes(msg_to_0[1][0], msg_to_0[3][1])),
        3: xor_bytes(c0[3], xor_bytes(msg_to_0[1][1], msg_to_0[2][1])),
    }
    assert node0_keys == {1: targets[1], 2: targets[2], 3: targets[3]}

    # Attacker also sets K_0 = T_0 freely among virtual seats {1, 2, 3} since Node 0 does not hold K_0
    for p in (1, 2, 3):
        virt_keys = {m: targets[m] for m in range(4) if m != p}
        assert confirm_tag(0, p, node0_keys) == confirm_tag(p, 0, virt_keys)


def main():
    closed = verify_dial_dag_closed_subsets()
    print(f"Dial-DAG subsets with 0 incoming dials from honest prefix: {closed}")
    verify_variant_a_two_seat_key_recovery()
    print("Variant A (seats {2, 3} vs honest {0, 1}): PASS (12/12 confirm_keys tags, 100% sk_prf/sk_seed recovery)")
    verify_variant_b_three_seat_key_planting()
    print("Variant B (seats {1, 2, 3} vs honest {0}): PASS (arbitrary predetermined K_0..K_3 planted, confirm_keys OK)")


if __name__ == "__main__":
    main()
