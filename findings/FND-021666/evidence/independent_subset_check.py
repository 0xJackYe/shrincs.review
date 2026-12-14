#!/usr/bin/env python3
"""Independent check, written by the verifying agent (claude-opus-5-5) from the
pinned Go source of andrepatta/hashsig at da711b11, standard library only.
It shares no code with shrincs_fallback_model.py (claude-fable-5-2's model).
No repository code is imported or executed. The repository's known answers are
read as data from <pin checkout>/test-vectors/shrincs.json (path given as the
only argument); nothing from that file is copied here or printed.

It answers one question: when go/shrincs/fallback_test.go L93 hands the
verifier the (tampered) fallback signature together with "exhaust-test-0",
where does verification stop?  Steps:

 0. Recompute the sizes that decide which loop iteration falls back.
 1. Key generation (public key = PK.seed || composite root), checked against
    the repository's shrincs_pk known answer for seed 0x42*32.
 2. For seed 0xFB*32 (fallback_test.go L22), grind R exactly as
    sphincs.Sign does (sphincs.go L162-173) for "exhaust-test-233", and check
    the same grinding reproduces R of the repository's stateless known answer.
 3. With that R (the tamper at Body[2026] does not touch R, bytes 0..31),
    recompute the hypertree index and PORS+FP indices that the verifier's
    PKFromSig derives (sphincs.go L234-238) under the signed message and
    under "exhaust-test-0", and the size of the Octopus authentication set
    (pors.go L453-457).  The authentication set is computed here with a
    different formulation than the Go loop: all ancestors of the revealed
    leaves, then every sibling of such a node that is not itself an ancestor.
"""
import hashlib
import json
import struct
import sys

N = 16


# ---- internal/hash/adrs.go Bytes(): layer(1) tree(8) type(1) f1 f2 f3 (4 each)
def adrs(layer, tree, typ, f1=0, f2=0, f3=0):
    return struct.pack(">BQBIII", layer, tree, typ, f1, f2, f3)


WOTS_HASH, WOTS_PK, TREE, WOTS_PRF = 0, 1, 2, 5  # adrs.go L8-13


# ---- internal/hash/thash.go: F/H/Tl/PRF = SHA-256(PKSeed || ADRS || inputs)[:N]
def thash(pk_seed, a, *ins):
    h = hashlib.sha256(pk_seed + a)
    for x in ins:
        h.update(x)
    return h.digest()[:N]


def wots_genpk(pk_seed, sk_seed, layer, tree, kp, ell, w):
    """wotsc/wots.go L186-212 (secretFor + WOTSGenPK)."""
    ends = []
    for i in range(ell):
        x = thash(pk_seed, adrs(layer, tree, WOTS_PRF, kp, i, 0), sk_seed)
        for j in range(w - 1):  # chain(start=0, steps=w-1), SetHash(j)
            x = thash(pk_seed, adrs(layer, tree, WOTS_HASH, kp, i, j), x)
        ends.append(x)
    return thash(pk_seed, adrs(layer, tree, WOTS_PK, kp), *ends)


def uxmss_root(pk_seed, sk_stf):
    """xmss/unbalanced_xmss.go L95-127, NumLeaves=256, WOTS+C (n16,m9,w16): ell=18."""
    n = 256
    lv = [wots_genpk(pk_seed, sk_stf, 0, 0, i, 18, 16) for i in range(n)]
    s = thash(pk_seed, adrs(0, 0, TREE, 0, n - 1 - (n - 2), 0), lv[n - 2], lv[n - 1])
    for i in range(n - 3, -1, -1):
        s = thash(pk_seed, adrs(0, 0, TREE, 0, n - 1 - i, 0), lv[i], s)
    return s


def ht_root(pk_seed, sk_stl):
    """sphincs/hypertree.go L70-80 + xmss/xmss.go L74-96: layer D-1=4, tree 0,
    height 40/5=8, WOTS+C (n16,m16,w256): ell=16."""
    level = [wots_genpk(pk_seed, sk_stl, 4, 0, i, 16, 256) for i in range(256)]
    for h in range(1, 9):
        level = [thash(pk_seed, adrs(4, 0, TREE, 0, h, j), level[2 * j], level[2 * j + 1])
                 for j in range(len(level) // 2)]
    return level[0]


def keygen(seed):
    """shrincs.go L255-260 deriveMaterial, L300-335 buildCore, L370-385."""
    d = lambda tag: hashlib.sha256(seed + tag).digest()[:N]
    pk_seed = d(b"hashsig-shrincs-pkseed")
    sk_stf = d(b"hashsig-shrincs-stateful-seed")
    sk_stl = d(b"hashsig-shrincs-stateless-seed")
    sk_prf = d(b"hashsig-shrincs-stateless-prf")
    stf, stl = uxmss_root(pk_seed, sk_stf), ht_root(pk_seed, sk_stl)
    comp = hashlib.sha256(hashlib.sha256(stf + stl).digest()).digest()[:N]
    return pk_seed, comp, sk_prf


# ---- PORS+FP geometry: K=11, ALog2=14 -> t=180224, h=ceil(log2 t)=18 (pors.go L80-127)
K, T = 11, 11 << 14
PH = (T - 1).bit_length()
P = 1 << (PH - 1)
L = T - P
X = 2 * L
MMAX, HT_BITS = 118, 40


def coords(i):
    return (PH, i) if i < X else (PH - 1, i - L)


def subset(digest):
    """pors.go L165-197, MSB-first bit reading."""
    bits = "".join(format(b, "08b") for b in digest)
    tau = int(bits[:HT_BITS], 2)
    out, pos = [], HT_BITS
    while pos + PH <= len(bits) and len(out) < K:
        v = int(bits[pos:pos + PH], 2)
        pos += PH
        if v < T and v not in out:
            out.append(v)
    return (tau, sorted(out)) if len(out) == K else None


def auth_size(indices):
    anc = set()
    for i in indices:
        lv, pos = coords(i)
        while lv >= 0:
            anc.add((lv, pos))
            lv, pos = lv - 1, pos // 2
    return sum(1 for (lv, pos) in anc if lv >= 1 and (lv, pos ^ 1) not in anc)


def hmsg(r, pk_seed, root, msg):  # thash.go L129-136
    return hashlib.sha512(r + pk_seed + root + msg).digest()


def grind(sk_prf, pk_seed, root, msg):
    """sphincs.go L162-173: first counter with a valid subset and auth set <= MMax."""
    c = 0
    while True:
        r = hashlib.sha256(sk_prf + msg + struct.pack(">Q", c)).digest()[:2 * N]  # PRFmsgR, opt empty
        s = subset(hmsg(r, pk_seed, root, msg))
        if s is not None and auth_size(s[1]) <= MMAX:
            return r, c, s
        c += 1


def main(pin_dir):
    print("STEP 0  sizes (wots.go L86-118, unbalanced_xmss.go L67-81, sphincs.go L106-112, pors.go L144-146)")
    ux_wots = 18 * N + 4                        # n16 m9 w16: len1 = 72/4 = 18, 4-byte counter
    fb_wots = 16 * N + 4                        # n16 m16 w256: len1 = 128/8 = 16
    stateless = 2 * N + (K + MMAX) * N + 5 * (fb_wots + 8 * N) + N
    stateful = lambda q: ux_wots + (q + 1) * N + N    # AuthPathLen(q) = q+1 for q < 254
    last_stateful = max(q for q in range(256) if stateful(q) < stateless)
    print("  stateful body(q) = %d + 16q; stateless body = %d; stateful used for q = 0..%d"
          % (stateful(0), stateless, last_stateful))
    print("  -> fallback_test.go loop: iterations 0..%d stateful, iteration %d is the first fallback; the loop"
          " then stops (sawFallback and len(outcomes) = %d >= 2)" % (last_stateful, last_stateful + 1, last_stateful + 2))
    off = stateless // 2
    print("  Body[len/2] = byte %d: R is bytes 0..31, so the flip leaves R and the verifier's subset unchanged;"
          " it lies in PORS+FP auth slot %d" % (off, (off - 2 * N - K * N) // N))

    with open(pin_dir.rstrip("/") + "/test-vectors/shrincs.json") as f:
        cases = json.load(f)["cases"]
    kats = {c["kind"]: c for c in cases if c["kind"] in ("shrincs_pk", "shrincs_stateless_roundtrip")}
    assert sum(c["kind"] == "shrincs_stateless_roundtrip" for c in cases) == 1
    print("STEP 1  key generation vs repository known answer shrincs_pk (seed 0x42*32)")
    pk_seed, root, sk_prf = keygen(bytes.fromhex(kats["shrincs_pk"]["seed_hex"]))
    print("  public key matches:", (pk_seed + root).hex() == kats["shrincs_pk"]["expected_pk_hex"])
    kb = bytes.fromhex(kats["shrincs_stateless_roundtrip"]["expected_body_hex"])
    km = bytes.fromhex(kats["shrincs_stateless_roundtrip"]["msg_hex"])
    assert kats["shrincs_stateless_roundtrip"]["seed_hex"] == kats["shrincs_pk"]["seed_hex"]
    r, c, (tau, idx) = grind(sk_prf, pk_seed, root, km)
    print("  grinding reproduces R of shrincs_stateless_roundtrip:", r == kb[:2 * N],
          "(counter %d, auth set %d)" % (c, auth_size(idx)))

    print("STEP 2  seed 0xFB*32 (fallback_test.go L22), fallback signature over 'exhaust-test-%d'" % (last_stateful + 1))
    pk_seed, root, sk_prf = keygen(bytes([0xFB]) * 32)
    print("  public key:", (pk_seed + root).hex())
    signed = b"exhaust-test-%d" % (last_stateful + 1)
    r, c, (tau, idx) = grind(sk_prf, pk_seed, root, signed)
    print("  R = %s (grinding counter %d)" % (r.hex(), c))
    print("STEP 3  what the verifier derives from that R (sphincs.go L234-238, pors.go L453-457)")
    for msg in (signed, b"exhaust-test-0"):
        s = subset(hmsg(r, pk_seed, root, msg))
        if s is None:
            print("  %-18r hash-to-subset fails -> PKFromSig error (sphincs.go L235-236)" % msg.decode())
            continue
        a = auth_size(s[1])
        verdict = ("<= MMax: PORS+FP walk continues" if a <= MMAX
                   else "> MMax %d: PKFromSig error (pors.go L455-457), verifyStateless returns false at L689-690" % MMAX)
        print("  %-18r tau=%d indices=%s auth set=%d %s" % (msg.decode(), s[0], s[1], a, verdict))


if __name__ == "__main__":
    main(sys.argv[1])
