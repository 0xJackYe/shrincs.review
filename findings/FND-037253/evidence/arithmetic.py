#!/usr/bin/env python3
"""TASK-909852 / FND-037253 evidence (own code, shrincs agent): exact max total
validation work per 4,000,000-WU block for ONE 0xc2 leaf script mixing hash
opcodes and repeated stateless-SHRINCS signature checks at PIN-R4-net-node."""

def varint(n):
    if n <= 252: return 1
    if n <= 0xffff: return 3
    if n <= 0xffffffff: return 5
    return 9

def best_hashes(budget):
    best = (-1, None, None)
    a = budget // 7
    for aa in range(max(0, a - 3), a + 1):
        rem = budget - 7 * aa
        if rem < 0: continue
        b = rem // 3
        h = 3 * aa + b
        if h > best[0]: best = (h, aa, b)
    return best

ELEM = 5944; ELEM_COMP = 94
SIG_DATA = 5777 + 1
PUBKEY_ITEM = 1 + 49
CONTROL_ITEM = 1 + 33
BASE_WU = 4 * 61
BLOCK = 4_000_000
SIG_COMP = 2792

def item(n): return varint(n) + n

# sanity: reproduce FND-031318 pure-hash shape
wit_pure = 2 + 1 + item(ELEM) + CONTROL_ITEM
fixed_pure = BASE_WU + wit_pure + 5
budget_pure = BLOCK - fixed_pure - 3
h, a, b = best_hashes(budget_pure)
S = 3 + 7 * a + 3 * b
W = fixed_pure + S
pure = h * ELEM_COMP
print("PURE-HASH SANITY:")
print(f"  a={a} b={b} S={S} W={W} hashes={h} compressions={pure}")
assert (a, b, h, W, pure) == (570536, 4, 1711612, 4000000, 160891528), "ledger mismatch"

def mixed(n_sig):
    S_fixed = 9
    sig_item = item(SIG_DATA)
    wit_fixed = 2 + 1 + item(ELEM) + sig_item + PUBKEY_ITEM + 5 + CONTROL_ITEM
    S = BLOCK - BASE_WU - wit_fixed
    budget = 1 + item(ELEM) + sig_item + PUBKEY_ITEM + (5 + S) + CONTROL_ITEM + 50
    n_max = budget // 50
    assert n_sig <= n_max
    left = budget - 50 * n_sig
    hash_bytes = S - S_fixed - 2 * n_sig
    assert hash_bytes >= 0
    h2, a2, b2 = best_hashes(hash_bytes)
    W_check = BASE_WU + wit_fixed + S
    return dict(S=S, budget=budget, n_max=n_max, left=left, a=a2, b=b2,
                hashes=h2, sig_work=n_sig * SIG_COMP, hash_work=h2 * ELEM_COMP,
                total=n_sig * SIG_COMP + h2 * ELEM_COMP, W=W_check)

m = mixed(0); n_star = m["n_max"]; r = mixed(n_star)
print(f"\nMIXED (budget-saturating): n*={n_star} (budget {r['budget']}, left {r['left']})")
print(f"  script S={r['S']} = 9 + 7*{r['a']} + 3*{r['b']} + 2*{n_star}")
assert r["S"] == 9 + 7*r["a"] + 3*r["b"] + 2*n_star
print(f"  tx weight W={r['W']}")
assert r["W"] == 4000000
print(f"  sig: {n_star} x {SIG_COMP} = {r['sig_work']:,}")
print(f"  hashes: {r['hashes']:,} x {ELEM_COMP} = {r['hash_work']:,}")
print(f"  TOTAL: {r['total']:,} per {BLOCK:,} WU = {r['total']/BLOCK:.4f}/WU")
print(f"  vs pure {pure:,} ({pure/BLOCK:.4f}/WU): ratio {r['total']/pure:.4f}")
r_minus = mixed(n_star - 1)
print(f"  -1 check: {r_minus['total']:,} (delta {r_minus['total']-r['total']:+,})")
assert r_minus["total"] < r["total"]
assert 50 * (n_star + 1) > r["budget"]
print(f"  +1 check needs budget {50*(n_star+1):,} > {r['budget']:,} -> error")
print(f"  marginal/script-byte: sig {SIG_COMP/2:.1f} vs cycle {3*ELEM_COMP/7:.2f} vs single {ELEM_COMP/3:.1f}")
print(f"  relayed-tx nuance: first check cache-hit; {n_star-1} verify -> {(n_star-1)*SIG_COMP + r['hash_work']:,}")

# --- refinements for the record ---
print("\nREFINEMENTS:")
# HASH160 variant: OP_HASH160 = SHA-256(94) + RIPEMD-160 of the 32-B digest (1) = 95/exec, same 2-byte opcode cost
h_alt = r["hashes"] * 95
print(f"  HASH160 instead of RIPEMD160 (95/exec): hash component {h_alt:,}, total {r['sig_work']+h_alt:,} (+{(r['sig_work']+h_alt)/r['total']-1:.4%}); mix structure unchanged")
# coinbase sensitivity: 1,000 WU to coinbase
def mixed_at(W):
    S_fixed = 9
    sig_item = item(SIG_DATA)
    wit_fixed = 2 + 1 + item(ELEM) + sig_item + PUBKEY_ITEM + 5 + CONTROL_ITEM
    S = W - BASE_WU - wit_fixed
    budget = 1 + item(ELEM) + sig_item + PUBKEY_ITEM + (5 + S) + CONTROL_ITEM + 50
    n = budget // 50
    hb = S - S_fixed - 2 * n
    h2, a2, b2 = best_hashes(hb)
    return n * SIG_COMP + h2 * ELEM_COMP, n, h2
tot_cb, n_cb, h_cb = mixed_at(BLOCK - 1000)
print(f"  1,000 WU coinbase: n*={n_cb}, hashes={h_cb:,}, total {tot_cb:,} (delta {tot_cb - r['total']:+,})")
# relayed tx: first check cache-hit+erase, rest verify
print(f"  relayed tx (entry pre-stored by mempool): first check free, {n_star-1} verify -> {r['total'] - SIG_COMP:,}")
