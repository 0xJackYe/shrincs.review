#!/usr/bin/env python3
"""Family-B SHRINCS.VerifyStateless step 13 (10-shrincs.tex L217-221) read
literally, against the pinned stateless pass KATs of shrincs-rs.

Standard library only; written from the spec text. Nothing from the pinned
repositories is executed; the KAT files are read as data. The PORS index and
Octopus code repeats FND-003222's evidence script. This is an isolated run of
steps 3-6 and 13 on implementation-compatible inputs: the full 32-byte digest
(with Section 5's 16 bytes, step 12 already fails; see FND-001676), sorted
indices, and no minimum-block rule in the sampler (see FND-003222).
Usage: python3 -I step13.py SHRINCS-B_pass.rsp SHRINCS-L_pass.rsp
"""
import hashlib, sys

N, R_SIZE, T, B, K, M_MAX = 16, 32, 9245141, 24, 6, 91      # B and L share these
SL_H_MSG, PORS_XOF = 0x0F, 0x0A
C = 256 // B
PORS_SIG_SIZE = R_SIZE + (K + M_MAX) * N                      # step 4: 1584


def adrs(typ):
    return bytes(16) + typ.to_bytes(4, "big") + bytes(12)


def indices(seed, digest):
    base = seed + bytes(48) + adrs(PORS_XOF) + digest
    out, blk = [], 0
    while len(out) < K:
        v = int.from_bytes(hashlib.sha256(base + blk.to_bytes(4, "big")).digest(), "big")
        for i in range(C):
            if len(out) == K:
                break
            c = (v >> (256 - (i + 1) * B)) & ((1 << B) - 1)
            if c < T and c not in out:
                out.append(c)
        blk += 1
    return sorted(out)


def octopus_size(idx):
    s = T - (1 << (B - 1))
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


def literal_step13(sig, a):
    """Steps 3-6 and 13 as written: offset is the position in sig after
    pors_sig; step 13 slices pors_sig with it and advances it."""
    offset = N                                   # step 3
    pors_sig = sig[offset:offset + PORS_SIG_SIZE]  # step 5
    offset += PORS_SIG_SIZE                      # step 6
    iterations = 0
    for _ in range(R_SIZE + K * N + a, PORS_SIG_SIZE + 1):   # step 13; "from .. to" is inclusive (6-wots+c.tex L98)
        iterations += 1
        pad_val = pors_sig[offset:offset + N]    # 13a
        if pad_val != bytes(N):                  # 13b
            return False, iterations, len(pad_val), offset
        offset += N                              # 13c
    return True, iterations, None, offset


def intended_tail(sig, a):
    pors_sig = sig[N:N + PORS_SIG_SIZE]
    start = R_SIZE + K * N + a * N
    return all(b == 0 for b in pors_sig[start:]), start, (M_MAX - a)


for path in sys.argv[1:]:
    for k in kats(path):
        if "stateless" not in k.get("label", ""):
            continue
        pk, sig, msg = bytes.fromhex(k["pk"]), bytes.fromhex(k["sig"]), bytes.fromhex(k["msg"])
        seed, root = pk[:16], pk[16:]
        r = sig[N:N + R_SIZE]
        d = hashlib.sha256(seed + bytes(48) + adrs(SL_H_MSG) + r + root + msg).digest()
        a = octopus_size(indices(seed, d))
        assert a <= M_MAX
        ok, it, plen, off = literal_step13(sig, a)
        tail_ok, start, slots = intended_tail(sig, a)
        last_nonzero = max(i for i, b in enumerate(sig[N:N + PORS_SIG_SIZE]) if b)
        print(f"{k['label']} (sig {len(sig)} bytes, KAT result {k['result']}): |A| = {a}")
        full = PORS_SIG_SIZE - (R_SIZE + K * N + a) + 1
        print(f"  literal step 13: loop from {R_SIZE + K * N + a} to {PORS_SIG_SIZE} would run {full} times;"
              f" first pad_val is pors_sig[{N + PORS_SIG_SIZE}:{N + PORS_SIG_SIZE + N}] -> {plen} bytes;"
              f" check {'passes' if ok else 'fails, verifier returns false'} at iteration {it}")
        print(f"  if 13b passed every time (hypothetical), offset would advance {N * full} bytes to"
              f" {N + PORS_SIG_SIZE + N * full} instead of {N + PORS_SIG_SIZE}, where layer 0 starts")
        span = f"bytes {start}..{PORS_SIG_SIZE - 1} of pors_sig" if slots else "empty tail"
        print(f"  intended check: {slots} unused node slots, {span}, all zero: {tail_ok}"
              f" (last non-zero byte of pors_sig at {last_nonzero})")
