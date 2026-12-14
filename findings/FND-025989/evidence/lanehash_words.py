"""Clean-room model of the one-block layout LaneHash<N, Words> builds in
jonasnick/shrincs-bench verifier/shrincs_verify.cpp at 13dd66d1 (lines 226-243),
compared with SHA-256 of the same bytes. Written from the structure described in
the finding; no upstream code is copied or run. Python 3 standard library only."""
import hashlib, os, struct

K = [int(x, 16) for x in """428a2f98 71374491 b5c0fbcf e9b5dba5 3956c25b 59f111f1 923f82a4 ab1c5ed5
d807aa98 12835b01 243185be 550c7dc3 72be5d74 80deb1fe 9bdc06a7 c19bf174 e49b69c1 efbe4786 0fc19dc6 240ca1cc
2de92c6f 4a7484aa 5cb0a9dc 76f988da 983e5152 a831c66d b00327c8 bf597fc7 c6e00bf3 d5a79147 06ca6351 14292967
27b70a85 2e1b2138 4d2c6dfc 53380d13 650a7354 766a0abb 81c2c92e 92722c85 a2bfe8a1 a81a664b c24b8b70 c76c51a3
d192e819 d6990624 f40e3585 106aa070 19a4c116 1e376c08 2748774c 34b0bcb5 391c0cb3 4ed8aa4a 5b9cca4f 682e6ff3
748f82ee 78a5636f 84c87814 8cc70208 90befffa a4506ceb bef9a3f7 c67178f2""".split()]
IV = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]
M32 = 0xffffffff
ror = lambda x, n: ((x >> n) | (x << (32 - n))) & M32

def compress(state, words):
    w = list(words)
    for t in range(16, 64):
        s0 = ror(w[t-15], 7) ^ ror(w[t-15], 18) ^ (w[t-15] >> 3)
        s1 = ror(w[t-2], 17) ^ ror(w[t-2], 19) ^ (w[t-2] >> 10)
        w.append((w[t-16] + s0 + w[t-7] + s1) & M32)
    a, b, c, d, e, f, g, h = state
    for t in range(64):
        t1 = (h + (ror(e, 6) ^ ror(e, 11) ^ ror(e, 25)) + ((e & f) ^ (~e & g)) + K[t] + w[t]) & M32
        t2 = ((ror(a, 2) ^ ror(a, 13) ^ ror(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) & M32
        a, b, c, d, e, f, g, h = (t1 + t2) & M32, a, b, c, (d + t1) & M32, e, f, g
    return [(x + y) & M32 for x, y in zip(state, (a, b, c, d, e, f, g, h))]

def be_words(b): return list(struct.unpack(">%dI" % (len(b) // 4), b))

def lane_hash(seed, adrs, vals, words):
    """The single block LaneHash builds, then one compression after the seed midstate."""
    mid = compress(IV, be_words(seed + bytes(48)))
    val = be_words(vals)
    blk = [None] * 16
    blk[0:3] = be_words(adrs[0:12])
    w1lo = adrs[12] << 24 | adrs[13] << 16
    word2, word3 = struct.unpack(">II", adrs[14:22])
    blk[3] = w1lo | word2 >> 16
    blk[4] = (word2 << 16 | word3 >> 16) & M32
    blk[5] = ((word3 << 16) & M32) | val[0] >> 16
    if 5 + words > 15:
        return None  # the C++ would write past the 16-word block array
    for j in range(1, words):
        blk[5 + j] = ((val[j-1] << 16) & M32) | val[j] >> 16
    blk[5 + words] = ((val[words-1] << 16) & M32) | 0x8000
    for j in range(6 + words, 15):
        blk[j] = 0
    blk[15] = (64 + 22 + 4 * words) * 8  # for Words = 10 this overwrites the word just written
    return b"".join(struct.pack(">I", x) for x in compress(mid, blk))[:16]

def reference(seed, adrs, vals):
    return hashlib.sha256(seed + bytes(48) + adrs + vals).digest()[:16]

for words in range(4, 13):
    agree = 0
    out = None
    for _ in range(200):
        seed, adrs, vals = os.urandom(16), os.urandom(22), os.urandom(4 * words)
        out = lane_hash(seed, adrs, vals, words)
        if out is None:
            break
        agree += out == reference(seed, adrs, vals)
    msg = 22 + 4 * words
    note = "writes past the block array" if out is None else f"{agree}/200 match SHA-256"
    print(f"Words={words:2d} message={msg} bytes after the midstate: {note}")
