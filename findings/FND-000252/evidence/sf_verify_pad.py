# Independent stateful-path SHRINCS verifier written from R1 SHRINCS.md (4a01ad5), stdlib only.
# The H_grind zero padding before the counter is a parameter, to compare zeros(8) (R1) with zeros(4)
# (draft a5891ec5, as used by chialisp-shrincs verify.clsp at 285fd6f3).
import csv, hashlib, sys

N, FXMSS_HEIGHT, FXMSS_INDEX_BITS = 16, 255, 64
WOTS_C_CHAINS, WOTS_C_SUM, CHAIN_MAX = 32, 240, 15
SF_WOTS_C_HASH, SF_WOTS_C_PK, SF_FXMSS_TREE, SF_WOTS_C_GRIND = 16, 17, 18, 22

def sha(*p): return hashlib.sha256(b"".join(p)).digest()
def adrs(h, idx, t, w1=0, w2=0, w3=0):
    return bytes([h]) + idx.to_bytes(8, "big") + bytes([t]) + w1.to_bytes(4, "big") + w2.to_bytes(4, "big") + w3.to_bytes(4, "big")
def th(seed, a, m): return sha(seed, bytes(48), a, m)[:16]
def nibbles(x, n): return [(x[i // 2] >> 4) if i % 2 == 0 else (x[i // 2] & 15) for i in range(n)]

def verify_sf(msg, sig, ctx, pk, grind_pad):
    seed, sl_root, sf_root = pk[:16], pk[16:32], pk[32:48]
    h = sig[0]; assert h < FXMSS_HEIGHT
    depth = FXMSS_HEIGHT - h
    isz = (min(depth, FXMSS_INDEX_BITS) + 7) // 8
    if len(sig) != 1 + 16 + isz + 2 + WOTS_C_CHAINS * N + depth * N: return "bad-length", None
    R = sig[1:17]; idx = int.from_bytes(sig[17:17 + isz], "big")
    if depth < FXMSS_INDEX_BITS and idx >= 2 ** depth: return "bad-index", None
    fx = sig[17 + isz:]
    leaf = bytes([h]) + idx.to_bytes(8, "big")
    bound = bytes([0, len(ctx)]) + ctx + sl_root + msg
    md = sha(R, seed, sha(R, seed, sf_root, leaf, bound), leaf)                      # H_msg_sf
    ctr = fx[:2]
    hashed = sha(seed, bytes(48), adrs(h, idx, SF_WOTS_C_GRIND)[:10], md, bytes(grind_pad), ctr)[:16]  # H_grind
    ind = nibbles(hashed, WOTS_C_CHAINS)
    s = sum(ind)
    if s != WOTS_C_SUM: return f"grind-sum {s} != 240", None
    tips = b""
    for i in range(WOTS_C_CHAINS):
        node = fx[2 + i * N: 2 + (i + 1) * N]
        for j in range(ind[i], CHAIN_MAX):
            node = th(seed, adrs(h, idx, SF_WOTS_C_HASH, 0, i, j), node)
        tips += node
    node = th(seed, adrs(h, idx, SF_WOTS_C_PK), tips)
    auth = fx[2 + WOTS_C_CHAINS * N:]
    for lvl in range(depth):
        anc = idx >> lvl
        sib = auth[lvl * N:(lvl + 1) * N]
        a = adrs(h + lvl + 1, anc >> 1, SF_FXMSS_TREE)
        node = th(seed, a, sib + node) if anc & 1 else th(seed, a, node + sib)
    return ("ACCEPT" if node == sf_root else "root-mismatch"), s

rows = list(csv.DictReader(open(sys.argv[1])))
for n, r in enumerate(rows, 1):
    sig = bytes.fromhex(r["signature"]); pk = bytes.fromhex(r["pubkey"])
    msg = bytes.fromhex(r["message"]); ctx = bytes.fromhex(r["ctx"])
    if sig[0] == FXMSS_HEIGHT:
        print(f"row {n}: stateless ({len(sig)} bytes), skipped"); continue
    depth = FXMSS_HEIGHT - sig[0]
    r8 = verify_sf(msg, sig, ctx, pk, 8); r4 = verify_sf(msg, sig, ctx, pk, 4)
    print(f"row {n}: stateful indicator {sig[0]} depth {depth} len {len(sig)} ctx {len(ctx)}B | zeros(8): {r8[0]} | zeros(4): {r4[0]}")
