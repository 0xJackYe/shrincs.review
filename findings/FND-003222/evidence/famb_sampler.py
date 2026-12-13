#!/usr/bin/env python3
"""Family-B PORS+FP index sampling for SHRINCS-B and SHRINCS-L: when does the
spec's pors_digest_to_indices (9-pors.tex L57-81) return, and when does the
code (shrincs-c pors_fp.c pors_msg_to_indices, xof_block_idx from constants.h)?

Standard library only; written from the spec text and parameter table. Nothing
from the pinned repositories is executed. The KAT files are read as data.
The digest is the full 32-byte SHA-256 output, as in the implementations and
their KATs (Section 5 says n = 16 bytes; see FND-001676).
Usage: python3 -I famb_sampler.py SHRINCS-B_pass.rsp SHRINCS-L_pass.rsp
"""
import hashlib, math, random, sys

N, T, B, K, M_MAX, MARGIN, OFFSET = 16, 9245141, 24, 6, 91, 7, 16   # B and L share these (4-params.tex)
SL_H_MSG, PORS_XOF = 0x0F, 0x0A
C = 256 // B                                                  # 10 candidates per block (9-pors L65)
N_EXP = ((1 << B) * K + T - 1) // T                           # roundup(2^b k / t) = 11
MIN_BLK = (N_EXP + C - 1) // C                                # 9-pors L66: 2
SPEC_RETURN_BLK = MIN_BLK - 1                                 # 9-pors L79: returns only at blk == 1
XOF_OFFSET_BITS = (N_EXP + MARGIN) * B + OFFSET               # 448
CODE_MIN_BLK = (XOF_OFFSET_BITS + 32 + 255) >> 8              # constants.h xof_block_idx: 2
MASK = (1 << B) - 1


def adrs(typ):
    return bytes(16) + typ.to_bytes(4, "big") + bytes(12)


def sample(seed, digest):
    """Draw candidates in XOF order. Returns (indices in draw order, block in
    which the k-th index arrived)."""
    base = seed + bytes(48) + adrs(PORS_XOF) + digest
    out = []
    blk = 0
    while True:
        v = int.from_bytes(hashlib.sha256(base + blk.to_bytes(4, "big")).digest(), "big")
        for i in range(C):
            if len(out) == K:
                break
            c = (v >> (256 - (i + 1) * B)) & MASK
            if c < T and c not in out:
                out.append(c)
        if len(out) == K:
            return out, blk
        blk += 1


def spec_outcome(fill_blk):
    # 9-pors L79: return only when |indices| == k at blk == min_blk - 1. The
    # indices stay full afterwards, but blk only grows, so a later fill never
    # meets the test and the loop runs to 2^32 - 1, then "abort with error" (L81).
    return "return" if fill_blk <= SPEC_RETURN_BLK else "abort"


def code_outcome(fill_blk):
    # pors_fp.c L70: return when blk >= xof_block_idx and |indices| == K.
    return f"return at blk {max(fill_blk, CODE_MIN_BLK)}"


def octopus_size(idx):                                        # 9-pors.tex pors_octopus, as in FND-001676
    s = T - (1 << (B - 1))
    idx = sorted(idx)
    I = [i for i in idx if i < 2 * s]
    P = [i - s for i in idx if i >= 2 * s]
    A = 0
    for _ in range(B):
        nxt, i = [], 0
        while i < len(I):
            if i + 1 < len(I) and I[i + 1] == I[i] ^ 1:
                step = 2
            else:
                A += 1
                step = 1
            nxt.append(I[i] >> 1)
            i += step
        I = sorted(nxt + P)
        P = []
        if len(I) == 1 and I[0] == 0:
            break
    return A


def kats(path):
    rec, out = {}, []
    for line in open(path):
        if "=" in line and not line.startswith("#"):
            k, v = [x.strip() for x in line.split("=", 1)]
            rec[k] = v
            if k == "result":
                out.append(rec)
                rec = {}
    return out


def main(paths):
    p = T / (1 << B)
    two_blocks = C * MIN_BLK
    binom = sum(math.comb(two_blocks, x) * p**x * (1 - p) ** (two_blocks - x) for x in range(K))
    # Distinct-index recurrence: with j indices accepted, the next candidate is
    # accepted with probability (t - j) / 2^b. Propagate over the 20 candidates.
    state = [1.0] + [0.0] * K
    for _ in range(two_blocks):
        nxt = [0.0] * (K + 1)
        for j in range(K + 1):
            if j == K:
                nxt[K] += state[K]
                continue
            a = (T - j) / (1 << B)
            nxt[j] += state[j] * (1 - a)
            nxt[j + 1] += state[j] * a
        state = nxt
    late = 1 - state[K]
    print(f"parameters: t={T} b={B} k={K} c={C} min_blk={MIN_BLK} -> spec returns only at blk {SPEC_RETURN_BLK};"
          f" code xof_block_idx={CODE_MIN_BLK}")
    print(f"P(6th index after the first {two_blocks} candidates): distinct-index recurrence {late:.9f};"
          f" binomial approximation {binom:.9f}")

    for path in paths:
        for k in kats(path):
            if "stateless" not in k.get("label", ""):
                continue
            pk, sig, msg = bytes.fromhex(k["pk"]), bytes.fromhex(k["sig"]), bytes.fromhex(k["msg"])
            seed, root, r = pk[:16], pk[16:], sig[N:N + 32]
            d = hashlib.sha256(seed + bytes(48) + adrs(SL_H_MSG) + r + root + msg).digest()
            idx, fb = sample(seed, d)
            print(f"KAT {k['label']}: k-th index in blk {fb}: spec {spec_outcome(fb)}, code {code_outcome(fb)},"
                  f" |A| = {octopus_size(idx)}")

    rng = random.Random(7)
    seed = bytes(range(16))
    n = 1000000
    nlate, example = 0, None
    sizes = {False: [], True: []}
    for _ in range(n):
        d = rng.randbytes(32)
        idx, fb = sample(seed, d)
        is_late = fb > SPEC_RETURN_BLK
        nlate += is_late
        sizes[is_late].append(octopus_size(idx))
        if is_late and example is None:
            example = (d, idx, fb)
    print(f"Monte Carlo, {n} random digests: k-th index after blk {SPEC_RETURN_BLK} in {nlate}"
          f" ({nlate / n:.6f}); the spec aborts on these, the code returns")
    for g in (False, True):
        s = sizes[g]
        print(f"  |A| for {'late' if g else 'on-time'} digests: n={len(s)} mean={sum(s)/len(s):.2f}"
              f" min={min(s)} share<=105={sum(x <= 105 for x in s)/len(s):.4f}"
              f" share<=110={sum(x <= 110 for x in s)/len(s):.4f}")
    d, idx, fb = example
    print(f"example digest {d.hex()} (PK.seed {seed.hex()}): k-th index in blk {fb};"
          f" indices {sorted(idx)}; |A| = {octopus_size(idx)}; spec {spec_outcome(fb)}, code {code_outcome(fb)}")

    trials = 2526130                                  # a-grinding-complexity.tex: expected PORS+FP iterations for B/L
    q = 1 / trials                                     # P(|A| <= m_max), as the appendix models it
    # Per sampler call: abort with probability `late`; otherwise succeed with probability q
    # (the late class is independent of the index set under the uniform model).
    succ = (1 - late) * q
    print(f"spec-literal signer: sampler calls before the first abort ~ {1 / late:.0f};"
          f" P(grinding success before the first abort) = {succ / (late + succ):.3g}"
          f" (appendix's {trials} expected iterations)")


if __name__ == "__main__":
    main(sys.argv[1:])
