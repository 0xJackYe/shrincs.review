#!/usr/bin/env python3
"""Own model (stdlib only) of the last opening in a four-party replicated-XOR signer
whose parties each pick the lanes to open from their own plaintext copy of the FORS
roots. Written for FND-004483. No upstream code is imported or executed.

Part A: one honest party (P0) computes a corrupted FORS root, so it selects WOTS-TW
chain values for a different 16-byte message. Every party sends its copies of the
missing share to every peer before any check (the send-then-check order of
open_raw). The malicious party (P3) combines what it receives with its own three
shares and recovers chain values for both messages on the same WOTS-TW key.

Part B: exact probability that a random 16-byte message can be signed with the
values P3 now holds (every digit, checksum digits included, at least the smaller of
the two revealed digits), over many honest/corrupted message pairs.

Hash functions are stand-ins (SHA-256 with a tag), not SHRINCS's tweakable hashes;
the share algebra and the digit/checksum map follow the WOTS-TW message map
(32 message digits of 4 bits, checksum 32*15 - sum written as 3 digits).
"""
import hashlib
import math
import os
import random
import statistics

W, L1, L2 = 16, 32, 3
L = L1 + L2


def h(tag, *parts):
    d = hashlib.sha256(tag.encode())
    for p in parts:
        d.update(p)
    return d.digest()[:16]


def digits(msg16):
    m = []
    for byte in msg16:
        m += [byte >> 4, byte & 15]
    c = L1 * (W - 1) - sum(m)
    return m + [(c >> 8) & 15, (c >> 4) & 15, c & 15]


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def share4(v, rng):
    s = [rng.randbytes(16) for _ in range(3)]
    s.append(xor(xor(xor(v, s[0]), s[1]), s[2]))
    return s  # party m holds every share except s[m]


def part_a(trials, rng):
    ok = 0
    aborted_honest = 0
    for _ in range(trials):
        seed = rng.randbytes(16)
        # chain values v[c][b] = F^b(PRF(c)), b = 0..15, and the public tips v[c][15]
        v = []
        for c in range(L):
            x = h("prf", seed, bytes([c]))
            row = [x]
            for b in range(1, W):
                x = h("F", bytes([c, b]), x)
                row.append(x)
            v.append(row)
        tips = [v[c][W - 1] for c in range(L)]
        shares = [[share4(v[c][b], rng) for b in range(W)] for c in range(L)]
        # honest FORS roots -> fors_pubkey; P0's copy has one flipped bit in one root
        roots = [rng.randbytes(16) for _ in range(10)]
        bad = list(roots)
        i = rng.randrange(10)
        bad[i] = bytes([bad[i][0] ^ (1 << rng.randrange(8))]) + bad[i][1:]
        pk_honest = h("T_k", *roots)
        pk_p0 = h("T_k", *bad)
        d = digits(pk_honest)
        d0 = digits(pk_p0)
        sel = {0: d0, 1: d, 2: d, 3: d}  # P3 is malicious but its own selection does not matter
        # open_raw: party p sends share `to` of its own selection to every peer `to`, first
        inbox = {to: {} for to in range(4)}
        for p in range(4):
            for to in range(4):
                if to != p:
                    inbox[to][p] = [shares[c][sel[p][c]][to] for c in range(L)]
        # honest P1 compares its three copies -> CopiesDiffer (after everything was sent)
        if any(inbox[1][0][c] != inbox[1][2][c] for c in range(L)):
            aborted_honest += 1
        # P3 reconstructs: missing share 3 from P1 (honest lanes) and from P0 (P0's lanes)
        got_d, got_d0 = [], []
        for c in range(L):
            own = lambda b: xor(xor(shares[c][b][0], shares[c][b][1]), shares[c][b][2])
            got_d.append(xor(inbox[3][1][c], own(d[c])))
            # P3 does not know d0; it tries each depth and checks against the public tip
            found = None
            for b in range(W):
                cand = xor(inbox[3][0][c], own(b))
                x = cand
                for s in range(b + 1, W):
                    x = h("F", bytes([c, s]), x)
                if x == tips[c]:
                    found = (b, cand)
                    break
            got_d0.append(found)
        good = all(got_d[c] == v[c][d[c]] for c in range(L)) and all(
            got_d0[c] is not None and got_d0[c][0] == d0[c] and got_d0[c][1] == v[c][d0[c]] for c in range(L)
        )
        ok += good and d != d0
    return ok, aborted_honest


def forge_prob(mins):
    """P(random 16-byte message has every digit >= mins), checksum digits included."""
    dist = {0: 1}
    for c in range(L1):
        nd = {}
        for s, n in dist.items():
            for e in range(mins[c], W):
                nd[s + e] = nd.get(s + e, 0) + n
        dist = nd
    good = 0
    for s, n in dist.items():
        cs = L1 * (W - 1) - s
        cd = [(cs >> 8) & 15, (cs >> 4) & 15, cs & 15]
        if all(cd[k] >= mins[L1 + k] for k in range(L2)):
            good += n
    return good / W ** L1


def part_b(pairs, rng):
    bits = []
    for _ in range(pairs):
        a = digits(rng.randbytes(16))
        b = digits(rng.randbytes(16))
        p = forge_prob([min(x, y) for x, y in zip(a, b)])
        bits.append(-math.log2(p) if p > 0 else float("inf"))
    one = []
    for _ in range(200):
        a = digits(rng.randbytes(16))
        p = forge_prob(a)
        one.append(-math.log2(p))
    return bits, one


if __name__ == "__main__":
    rng = random.Random(int.from_bytes(os.urandom(8), "big") if os.environ.get("RANDOM") else 4483)
    ok, ab = part_a(200, rng)
    print(f"Part A: 200 runs with one flipped bit in P0's copy of one FORS root")
    print(f"  P0's selection differs and P3 recovers both chain-value sets exactly: {ok}/200")
    print(f"  honest P1 sees CopiesDiffer only after every share was sent:         {ab}/200")
    bits, one = part_b(2000, rng)
    fin = sorted(x for x in bits if x != float("inf"))
    print("Part B: work to find a signable message, log2(1/p)")
    print(f"  one honest signature only (200 keys): median {statistics.median(one):.2f}")
    print(f"  honest + one other message (2000 pairs): median {statistics.median(fin):.2f}, "
          f"10th pct {fin[len(fin)//10]:.2f}, 90th pct {fin[9*len(fin)//10]:.2f}, "
          f"infinite {len(bits)-len(fin)}")
