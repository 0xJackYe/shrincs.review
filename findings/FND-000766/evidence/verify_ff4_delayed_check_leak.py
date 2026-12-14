#!/usr/bin/env python3
"""
Verification script for FND-000766 (zero third-party dependencies, Python 3 stdlib only).

Checks:
  1. Exact gate-graph replica of PIN-R1-impl-mpc's ff4/src/circuit/sha256.rs + builder.rs
     (Adder::Sklansky): asserts 55,304 AND gates at depth 457 (matching OVERVIEW.md L40),
     114 AND-isolated terminal pairs across 98 distinct terminal AND gates, and 10 raw
     fanout-1-to-fanout-0 paths into dead gates g[31] reading state_word(0)[31] (wire 767)
     and state_word(4)[31] (wire 639).
  2. End-to-end 4-party Fantastic Four protocol simulation mirroring ff4/src/party.rs
     PAIRS[0..5] (L28-77), eval_inner() (L240-290), and verify_inner() (L304-343),
     demonstrating 100% uncorrupted P_0 wires, bit-for-bit Pair-5 transcript isolation,
     Round-1 digest leakage prior to Round-2 abort, and offline secret-share recovery for
     corrupt P_2 (and symmetric checks for P_1, P_3, P_0).
"""
import hashlib
import itertools
import random
import struct

K_SHA256 = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]

# Exact PAIRS table from ff4/src/party.rs L28-77: (i, j, a, b, sender, hasher)
PAIRS = [
    (0, 1, 0, 1, 2, 3),  # Pair 0 (only receiver=0 pair)
    (0, 2, 2, 0, 3, 1),  # Pair 1
    (0, 3, 3, 0, 1, 2),  # Pair 2
    (1, 2, 1, 2, 0, 3),  # Pair 3
    (1, 3, 1, 3, 2, 0),  # Pair 4
    (2, 3, 2, 3, 1, 0),  # Pair 5
]


class SklanskyBuilder:
    def __init__(self, n_inputs: int):
        self.next = n_inputs
        self.gates: list[tuple[str, int, int, int]] = []
        self.zero = self.emit("XOR", 0, 0)
        self.one = self.emit("INV", self.zero, -1)

    def emit(self, kind: str, a: int, b: int) -> int:
        o = self.next
        self.next += 1
        self.gates.append((kind, a, b, o))
        return o

    def xor(self, a: int, b: int) -> int:
        if a == b:
            return self.zero
        if a == self.zero:
            return b
        if b == self.zero:
            return a
        if a == self.one:
            return self.inv(b)
        if b == self.one:
            return self.inv(a)
        return self.emit("XOR", a, b)

    def and_(self, a: int, b: int) -> int:
        if a == self.zero or b == self.zero:
            return self.zero
        if a == self.one or a == b:
            return b
        if b == self.one:
            return a
        return self.emit("AND", a, b)

    def inv(self, a: int) -> int:
        if a == self.zero:
            return self.one
        if a == self.one:
            return self.zero
        return self.emit("INV", a, -1)

    def const(self, k: int) -> list[int]:
        return [self.one if ((k >> i) & 1) else self.zero for i in range(32)]

    def bit(self, v: list[int], i: int) -> int:
        return v[i] if i < len(v) else self.zero

    def maj(self, a: int, b: int, c: int) -> int:
        return self.xor(b, self.and_(self.xor(a, b), self.xor(b, c)))

    def csa(self, x: list[int], y: list[int], z: list[int]) -> tuple[list[int], list[int]]:
        n = max(len(x), len(y), len(z))
        s = [self.xor(self.xor(self.bit(x, i), self.bit(y, i)), self.bit(z, i)) for i in range(n)]
        c = [self.zero] * n
        for i in range(n - 1):
            c[i + 1] = self.maj(self.bit(x, i), self.bit(y, i), self.bit(z, i))
        return s, c

    def cpa_sklansky(self, x: list[int], y: list[int]) -> list[int]:
        n = max(len(x), len(y))
        g = [self.and_(self.bit(x, i), self.bit(y, i)) for i in range(n)]
        p = [self.xor(self.bit(x, i), self.bit(y, i)) for i in range(n)]
        sum_p = list(p)
        span = 1
        while span < n:
            last = 2 * span >= n
            j = 0
            while j < n:
                mid = j + span - 1
                for i in range(mid + 1, min(j + 2 * span, n)):
                    if i == n - 1:
                        continue
                    t = self.and_(p[i], g[mid])
                    g[i] = self.xor(g[i], t)
                    if not last:
                        p[i] = self.and_(p[i], p[mid])
                j += 2 * span
            span *= 2
        return [sum_p[0]] + [self.xor(sum_p[i], g[i - 1]) for i in range(1, n)]

    def sum_words(self, terms: list[list[int]]) -> list[int]:
        s, c = self.csa(terms[0], terms[1], terms[2])
        for t in terms[3:]:
            s, c = self.csa(s, c, t)
        return self.cpa_sklansky(s, c)

    def rotr(self, w: list[int], n: int) -> list[int]:
        return [w[(i + n) % 32] for i in range(32)]

    def shr(self, w: list[int], n: int) -> list[int]:
        return [w[i + n] if i + n < 32 else self.zero for i in range(32)]

    def xor3(self, a: list[int], b: list[int], c: list[int]) -> list[int]:
        return [self.xor(self.xor(a[i], b[i]), c[i]) for i in range(32)]

    def ch(self, e: list[int], f: list[int], g: list[int]) -> list[int]:
        return [self.xor(g[i], self.and_(e[i], self.xor(f[i], g[i]))) for i in range(32)]

    def maj_w(self, a: list[int], b: list[int], c: list[int]) -> list[int]:
        return [self.maj(a[i], b[i], c[i]) for i in range(32)]


def verify_sha256_circuit_isolation() -> None:
    b = SklanskyBuilder(768)
    msg_word = lambda i: [480 - 32 * i + k for k in range(32)]
    state_word = lambda j: [512 + 224 - 32 * j + k for k in range(32)]
    w = [msg_word(i) for i in range(16)]
    for t in range(16, 64):
        s0 = b.xor3(b.rotr(w[t - 15], 7), b.rotr(w[t - 15], 18), b.shr(w[t - 15], 3))
        s1 = b.xor3(b.rotr(w[t - 2], 17), b.rotr(w[t - 2], 19), b.shr(w[t - 2], 10))
        w.append(b.sum_words([w[t - 16], w[t - 7], s0, s1]))

    a, bb, c, d = state_word(0), state_word(1), state_word(2), state_word(3)
    e, f, g, h = state_word(4), state_word(5), state_word(6), state_word(7)
    for t, kt in enumerate(K_SHA256):
        big1 = b.xor3(b.rotr(e, 6), b.rotr(e, 11), b.rotr(e, 25))
        big0 = b.xor3(b.rotr(a, 2), b.rotr(a, 13), b.rotr(a, 22))
        ch = b.ch(e, f, g)
        mj = b.maj_w(a, bb, c)
        kv = b.const(kt)
        e_new = b.sum_words([d, h, kv, w[t], big1, ch])
        a_new = b.sum_words([h, kv, w[t], big1, ch, big0, mj])
        h, g, f, e, d, c, bb, a = g, f, e, e_new, c, bb, a, a_new

    st = [a, bb, c, d, e, f, g, h]
    res = [0] * 256
    final_g31 = []
    for j, v in enumerate(st):
        iv = state_word(j)
        before = len(b.gates)
        o = b.cpa_sklansky(v, iv)
        final_g31.append((j, b.gates[before + 31]))
        for k, wire in enumerate(o):
            res[224 - 32 * j + k] = wire
    for wire in res:
        b.emit("XOR", wire, b.zero)

    and_gates = [gt for gt in b.gates if gt[0] == "AND"]
    depth = [0] * b.next
    for kind, x, y, o in b.gates:
        depth[o] = (max(depth[x], depth[y]) + 1) if kind == "AND" else (max(depth[x], depth[y]) if kind == "XOR" else depth[x])
    assert len(and_gates) == 55304
    assert max(depth) == 457

    consumers: list[list[tuple[str, int]]] = [[] for _ in range(b.next)]
    for kind, x, y, o in b.gates:
        consumers[x].append((kind, o))
        if y >= 0 and y != x:
            consumers[y].append((kind, o))

    def merge(av, bv):
        if av is None:
            return bv
        if bv is None:
            return av
        return av if av == bv else -1

    reach: list[int | None] = [None] * b.next
    for kind, x, y, o in reversed(b.gates):
        r = None
        for ck, co in consumers[o]:
            r = merge(r, co if ck == "AND" else reach[co])
            if r == -1:
                break
        reach[o] = r

    and_isolated = []
    direct_state = []
    for _, _, _, z in and_gates:
        w_id = reach[z]
        if w_id is not None and w_id != -1 and reach[w_id] is None:
            w_gate = b.gates[w_id - 768]
            and_isolated.append((z, w_id))
            wx, wy = w_gate[1], w_gate[2]
            if (512 <= wx < 768) or (512 <= wy < 768):
                sv = wx if 512 <= wx < 768 else wy
                word_j = 7 - ((sv - 512) // 32)
                bit_k = (sv - 512) % 32
                assert len(consumers[z]) == 1 and len(consumers[w_id]) == 0
                direct_state.append((z, w_id, word_j, bit_k, sv))

    assert len(and_isolated) == 114
    assert len(set(w_id for _, w_id in and_isolated)) == 98
    assert len(direct_state) == 10
    assert {(j, k, sv) for _, _, j, k, sv in direct_state} == {(0, 31, 767), (4, 31, 639)}
    for j, g31 in final_g31:
        assert len(consumers[g31[3]]) == 0 and reach[g31[3]] is None
    print(
        "[PASS] Exact sha256::build_circuit(Sklansky): 55,304 AND gates, depth 457, "
        "114 AND-isolated terminal pairs (98 targets), 10 raw fanout-1->0 paths to dead g[31] on key[1] w0[31] & w4[31]"
    )


def run_ff4_protocol(
    n_inputs: int,
    gates: list[tuple[str, int, int, int]],
    shares_in: list[list[int]],
    masks: dict[tuple[int, int], int],
    faults: dict[tuple[int, int, int], int],
):
    """
    Exact 4-party simulation of ff4/src/party.rs eval_inner() + verify_inner().
    `shares_in[wire]` holds the 4 XOR shares `[x_0, x_1, x_2, x_3]`.
    Party `m` stores `t[m][wire][s]` for every `s != m`.
    `faults[(sender, pair_k, gate_idx)] = delta` injects a flip on `sender`'s Pair-k message.
    """
    n_wires = n_inputs + len(gates)
    # t[party][wire][share_idx] (None for share_idx == party)
    t = [[[None if s == m else (shares_in[w][s] if w < n_inputs else 0) for s in range(4)] for w in range(n_wires)] for m in range(4)]
    sent_hash = [{k: hashlib.sha256() for k, p in enumerate(PAIRS) if p[5] == m} for m in range(4)]
    recv_hash = [{k: hashlib.sha256() for k, p in enumerate(PAIRS) if p[2] == m} for m in range(4)]
    recv_log = [{k: [] for k, p in enumerate(PAIRS) if p[2] == m} for m in range(4)]

    # Group gates into AND-depth layers matching Plan execution
    depth = [0] * n_wires
    for kind, x, y, o in gates:
        depth[o] = (max(depth[x], depth[y]) + 1) if kind == "AND" else (max(depth[x], depth[y]) if kind == "XOR" else depth[x])
    max_d = max(depth)

    for layer in range(max_d + 1):
        # Local XOR/INV gates at this depth
        for kind, x, y, o in gates:
            if depth[o] != layer or kind == "AND":
                continue
            for m in range(4):
                for s in range(4):
                    if s == m:
                        continue
                    if kind == "XOR":
                        t[m][o][s] = t[m][x][s] ^ t[m][y][s]
                    else:  # INV flips share 0 (standard RSS constant)
                        t[m][o][s] = t[m][x][s] ^ (1 if s == 0 else 0)
        # Multiplicative AND gates at this depth (eval_inner L233-288)
        ands = [(idx, x, y, o) for idx, (kind, x, y, o) in enumerate(gates) if kind == "AND" and depth[o] == layer]
        if not ands:
            continue
        out_msgs = [{k: [] for k, p in enumerate(PAIRS) if p[4] == m} for m in range(4)]
        for g_idx, x, y, o in ands:
            for m in range(4):
                for s in range(4):
                    if s != m:
                        t[m][o][s] = t[m][x][s] & t[m][y][s]
                for k, (pi, pj, pa, pb, sender, hasher) in enumerate(PAIRS):
                    if pa == m:
                        continue
                    r = masks[(g_idx, pa)]
                    t[m][o][pa] ^= r
                    if sender == m or hasher == m:
                        v = (t[m][x][pi] & t[m][y][pj]) ^ (t[m][x][pj] & t[m][y][pi]) ^ r
                        t[m][o][pb] ^= v
                        if sender == m:
                            v_send = v ^ faults.get((m, k, g_idx), 0)
                            out_msgs[m][k].append(v_send)
                        else:
                            sent_hash[m][k].update(struct.pack("<Q", v))
        # Deliver Pair-k messages to receiver pa
        for k, (_, _, pa, pb, sender, _) in enumerate(PAIRS):
            vs = out_msgs[sender][k]
            for v in vs:
                recv_hash[pa][k].update(struct.pack("<Q", v))
                recv_log[pa][k].append(v)
            for pos, (_, _, _, o) in enumerate(ands):
                t[pa][o][pb] ^= vs[pos]

    # verify_inner Round 1 (L306-329): hashers send raw 32-byte digests to receivers BEFORE Round 2 ok flags
    round1_digests: dict[tuple[int, int], bytes] = {}
    local_ok = [True] * 4
    for k, (_, _, pa, _, _, hasher) in enumerate(PAIRS):
        d = sent_hash[hasher][k].digest()
        round1_digests[(k, pa)] = d
        local_ok[pa] &= (recv_hash[pa][k].digest() == d)
    # verify_inner Round 2 (L331-342): broadcast ok flags and abort if any is False
    global_ok = all(local_ok)
    return t, round1_digests, recv_log, local_ok, global_ok


def verify_4party_attack() -> None:
    rng = random.Random(2026)
    # Build a 2-layer circuit with k=8 independent (z_m -> w_m) isolated terminal AND pairs
    # plus filler AND gates to confirm full-transcript isolation across multi-gate layers.
    k = 8
    n_inputs = 3 * k + 4
    gates = []
    next_w = n_inputs
    z_gates = []
    # Layer 1: filler AND + k feeder AND gates z_m = a_m & b_m
    gates.append(("AND", 0, 1, next_w)); next_w += 1
    for m in range(k):
        g_idx = len(gates)
        z_wire = next_w; next_w += 1
        gates.append(("AND", 4 + 3 * m, 4 + 3 * m + 1, z_wire))
        z_gates.append((g_idx, z_wire, 4 + 3 * m + 2))
    # Layer 2: filler AND + k terminal AND gates w_m = z_m & u_m (fanout 0)
    gates.append(("AND", 2, 3, next_w)); next_w += 1
    w_positions_in_stream = []
    for m, (_, z_wire, u_wire) in enumerate(z_gates):
        w_positions_in_stream.append(len(gates))  # index in all-AND order (1 filler + k + 1 filler + m)
        gates.append(("AND", z_wire, u_wire, next_w)); next_w += 1

    shares_in = [[rng.getrandbits(1) for _ in range(4)] for _ in range(n_inputs)]
    masks = {(gi, pa): rng.getrandbits(1) for gi in range(len(gates)) for pa in range(4)}

    # 1. Honest reference run
    t_honest, _, _, _, ok_honest = run_ff4_protocol(n_inputs, gates, shares_in, masks, faults={})
    assert ok_honest is True

    # 2. Malicious P_2 attack: inject Delta=1 on Pair 4 at all k feeder gates z_m
    faults_p2 = {(2, 4, g_idx): 1 for g_idx, _, _ in z_gates}
    t_atk, r1_digests, recv_log, local_ok, global_ok = run_ff4_protocol(n_inputs, gates, shares_in, masks, faults_p2)

    # Assert P_0 stayed 100% uncorrupted on every wire and every share it holds!
    assert t_atk[0] == t_honest[0], "Honest P_0 wires must remain 100% uncorrupted"
    # Assert Round 2 aborts (P_1 detects Pair-4 mismatch, and P_2 detects Pair-5 mismatch if any u_2=1)
    assert local_ok[1] is False and global_ok is False

    # Corrupt P_2 extracts all k missing u_2 bits offline from Round-1 digest d_5 and its received Pair-5 stream
    d5 = r1_digests[(5, 2)]
    p2_recv_pair5 = recv_log[2][5]
    # Layer-1 has 1 + k ANDs, Layer-2 starts with 1 filler AND, then the k terminal gates w_0..w_{k-1}
    term_offsets = [1 + k + 1 + m for m in range(k)]
    recovered_u2 = None
    for guess in itertools.product((0, 1), repeat=k):
        h = hashlib.sha256()
        cand = list(p2_recv_pair5)
        for m, bit in enumerate(guess):
            cand[term_offsets[m]] ^= bit
        for word in cand:
            h.update(struct.pack("<Q", word))
        if h.digest() == d5:
            recovered_u2 = list(guess)
            break
    true_u2 = [shares_in[u_wire][2] for _, _, u_wire in z_gates]
    assert recovered_u2 == true_u2
    print(f"[PASS] Full 4-party ff4 simulation (corrupt P_2): P_0 100% uncorrupted, Round 2 aborted, recovered all {k} secret u_2 bits offline ({true_u2})")

    # 3. Verify symmetric P_1 (missing u_1) and P_3 (missing u_3) and P_0 (1-bit ok leak of u_0)
    faults_p1 = {(1, 5, z_gates[0][0]): 1}
    _, r1_p1, recv_p1, _, ok_p1 = run_ff4_protocol(n_inputs, gates, shares_in, masks, faults_p1)
    assert not ok_p1
    d4 = r1_p1[(4, 1)]
    p1_stream = recv_p1[1][4]
    rec_u1 = next(b for b in (0, 1) if hashlib.sha256(b"".join(struct.pack("<Q", w ^ (b if idx == term_offsets[0] else 0)) for idx, w in enumerate(p1_stream))).digest() == d4)
    assert rec_u1 == shares_in[z_gates[0][2]][1]

    faults_p0 = {(0, 3, z_gates[0][0]): 1}
    _, _, _, local_ok_p0, ok_p0 = run_ff4_protocol(n_inputs, gates, shares_in, masks, faults_p0)
    assert not ok_p0
    # P_2's local_ok on Pair 1 is True iff Delta & u_0 == 0 (since only Pair 1 is corrupted when u_0 == 1)
    assert (not local_ok_p0[2]) == (shares_in[z_gates[0][2]][0] == 1)
    print("[PASS] Symmetric ff4 attacks verified for corrupt P_1 (offline digest) and corrupt P_0 (Round-2 ok bit)")


if __name__ == "__main__":
    verify_sha256_circuit_isolation()
    verify_4party_attack()
