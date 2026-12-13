# Own model for the question about key_spend_sighash in starius/flockroot. It runs no flockroot or rust-bitcoin code.
# It builds the byte strings that BIP-341 hashes for a key spend with SIGHASH_DEFAULT and counts and times
# the SHA-256 work in two ways: shared hashes computed once per transaction, or again for every input.
import hashlib, os, time, sys

def sha(b): return hashlib.sha256(b).digest()
def cs(n):
    if n < 253: return bytes([n])
    if n <= 0xFFFF: return b"\xfd" + n.to_bytes(2, "little")
    return b"\xfe" + n.to_bytes(4, "little")

TAG = sha(b"TapSighash")
FTAG = sha(b"Flockroot/Sighash")

def build(n_v2, n_other=0, other_spk_len=0, n_outputs=1):
    """Byte strings hashed for one transaction: n_v2 inputs spending 34-byte witness-v2 scripts,
    n_other inputs spending scripts of other_spk_len bytes."""
    n = n_v2 + n_other
    rnd = os.urandom
    prevouts = b"".join(rnd(32) + (i % 4).to_bytes(4, "little") for i in range(n))            # 36 bytes each
    sequences = bytes(4 * n)                                                                   # 4 bytes each
    amounts = (100000).to_bytes(8, "little") * n                                               # 8 bytes each
    spk_v2 = b"".join(cs(34) + b"\x52\x20" + rnd(32) for _ in range(n_v2))                     # 35 bytes each
    spk_other = b"".join(cs(other_spk_len) + bytes(other_spk_len) for _ in range(n_other))
    outputs = b"".join((90000).to_bytes(8, "little") + cs(1) + b"\x51" for _ in range(n_outputs))  # 10 bytes each
    return n, prevouts, amounts, spk_v2 + spk_other, sequences, outputs

def shared(parts):
    _, prevouts, amounts, spks, sequences, outputs = parts
    return sha(prevouts), sha(amounts), sha(spks), sha(sequences), sha(outputs)

def final(sh, index, tweak):
    msg = (b"\x00" + b"\x00" + (2).to_bytes(4, "little") + bytes(4) + sh[0] + sh[1] + sh[2] + sh[3] + sh[4]
           + b"\x00" + index.to_bytes(4, "little"))
    d = sha(TAG + TAG + msg)
    return sha(FTAG + FTAG + b"\x02" + d + tweak)

def run(parts, n_signed, fresh, limit=None):
    """Digest of all n_signed witness-v2 inputs. fresh=True recomputes the shared hashes for every input."""
    tweak = bytes(32); acc = hashlib.sha256(); t0 = time.perf_counter()
    todo = n_signed if limit is None else min(limit, n_signed)
    sh = None if fresh else shared(parts)
    for i in range(todo):
        if fresh: sh = shared(parts)
        acc.update(final(sh, i, tweak))
    return acc.hexdigest(), time.perf_counter() - t0, todo

def shared_bytes(parts): return sum(len(x) for x in parts[1:])

def tx_weight(n_v2, n_other=0, n_outputs=1, proof_bytes=0):
    n = n_v2 + n_other
    base = 4 + len(cs(n)) + 41 * n + len(cs(n_outputs)) + 10 * n_outputs + 4
    wit = 2 + n_v2 * (1 + 1 + 96) + n_other * 1
    if proof_bytes: wit += len(cs(proof_bytes)) + proof_bytes
    return 4 * base + wit

BLOCK = 4_000_000
OVERHEAD = 1_200   # assumed: 80-byte header, transaction count, a small coinbase with the witness commitment

print("== Part 1: bytes hashed per input and per transaction (one transaction, N witness-v2 inputs, one 10-byte output)")
for n in (1, 100, 1000, 10303):
    p = build(n)
    print("  N = %6d: shared hash input %9d bytes (= 83 N + 10); once per transaction %12d bytes; once per input %16d bytes; weight %9d" % (
        n, shared_bytes(p), shared_bytes(p), n * shared_bytes(p), tx_weight(n)))

print("== Part 2: both ways give the same digests; time grows with N or with N squared (this machine, hashlib)")
for n in (500, 1000, 2000, 4000, 8000):
    p = build(n)
    d1, t1, _ = run(p, n, fresh=False); d2, t2, _ = run(p, n, fresh=True)
    print("  N = %5d: same digests %s | once per transaction %.4f s | once per input %.3f s | GB hashed once per input %.3f" % (
        n, d1 == d2, t1, t2, n * shared_bytes(p) / 1e9))

print("== Part 3: the largest block shapes under the 4,000,000 weight limit")
budget = BLOCK - OVERHEAD
n_max = max(n for n in range(15000, 15400) if tx_weight(n) <= budget)
p = build(n_max)
d1, t1, _ = run(p, n_max, fresh=False); d2, t2, _ = run(p, n_max, fresh=True)
gb = n_max * shared_bytes(p) / 1e9
print("  no proof carrier: N = %d inputs, weight %d; once per input hashes %.2f GB in %.1f s (%.2f GB/s); once per transaction %.4f s; same digests %s" % (
    n_max, tx_weight(n_max), gb, t2, gb / t2, t1, d1 == d2))
rate = gb / t2
for proof in (453_781, 600_000):
    n_p = max(n for n in range(10000, 15400) if tx_weight(n, proof_bytes=proof) <= budget)
    print("  with a %d-byte proof carrier in one witness: N = %d inputs; once per input %.2f GB, about %.1f s at the measured rate" % (
        proof, n_p, n_p * (83 * n_p + 10) / 1e9, n_p * (83 * n_p + 10) / 1e9 / rate))
print("  the documented block: 10,303 transactions with one input each: once per input = once per transaction = %d bytes in total" % (10303 * 93))

print("== Part 4: inputs that are not witness-v2 still feed the shared hashes; their spent scripts come from the prevout table")
best = None
for L in (34, 520, 10_000):
    top = (0, 0, 0)
    for n_v2 in range(500, 15300, 50):
        rest = budget - tx_weight(n_v2)
        if rest < 0: break
        k = rest // 165
        work = n_v2 * (83 * (n_v2 + k) + 10 + k * (len(cs(L)) + L - 35))
        if work > top[0]: top = (work, n_v2, k)
    print("  other inputs spend %5d-byte scripts: worst split %5d witness-v2 inputs + %5d other inputs; weight %d; once per input %.1f GB, about %.0f s at the measured rate; once per transaction %.3f GB" % (
        L, top[1], top[2], tx_weight(top[1], top[2]), top[0] / 1e9, top[0] / 1e9 / rate, top[0] / top[1] / 1e9))
    if L == 10_000: best = top
# spot check of Part 4 on a reduced run: 200 of the witness-v2 inputs of the worst shape, measured
p = build(best[1], best[2], 10_000)
d2, t2, done = run(p, best[1], fresh=True, limit=200)
print("  measured on that shape: %d of %d inputs took %.1f s, so all inputs about %.0f s (%.1f min)" % (done, best[1], t2, t2 / done * best[1], t2 / done * best[1] / 60))
