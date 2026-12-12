"""Cost model for TASK-001005 (own arithmetic, standard library only).

Inputs are the R1 table values in SHRINCS.md (lines 136-145, 380-383) and the leaf/node formulas.
Unit: SHA-256 compressions.
"""
from math import log2

# --- 1. Calibrate per-leaf and per-tree costs against the spec's own table -----------------
SF_LEAF = 521            # WOTS+C leaf: 32 PRF + 32*15 F + 9 for T_sf over 512 bytes (+22 ADRS +pk_seed block)
SL_LEAF = 570            # WOTS-TW leaf: 35 PRF + 35*15 F + 10 for T_l over 560 bytes
TOP_TREE = 512 * SL_LEAF + 511          # stateless key generation: only the layer-4 tree (spec L3059)
assert TOP_TREE == 292351

table = {  # name: (total keygen compressions in spec, stateful leaves, stateful internal nodes)
    "UXMSS-31":  (309054, 32, 31),
    "UXMSS-255": (425982, 256, 255),
    "BXMSS-5":   (309054, 32, 31),
    "BXMSS-8":   (425982, 256, 255),
    "BXMSS-10":  (826878, 1024, 1023),
    "BXMSS-12":  (2430462, 4096, 4095),
    "BXMSS-16":  (34502142, 65536, 65535),
    "BXMSS-20":  (547649022, 2**20, 2**20 - 1),
}
for name, (total, leaves, inner) in table.items():
    model = TOP_TREE + leaves * SF_LEAF + inner
    assert model == total, (name, model, total)
print("calibration: 8/8 spec rows reproduce exactly (SL_LEAF=570, SF_LEAF=521, top tree=%d)" % TOP_TREE)
print("stateful-only UXMSS-255 = %d (spec L383: 133631)" % (256 * SF_LEAF + 255))

# --- 2. Shape / structure variants a spec-conforming keygen can reach --------------------
uxmss = list(range(1, 256))
bxmss = list(range(1, 65))
V_normative = len(uxmss) + len(bxmss)
print("\nnormative sf_structure values accepted by shrincs_keygen:", V_normative, "= 2^%.2f" % log2(V_normative))
print("all (shape,depth) labels expressible in 2 bytes: 65536 = 2^16 (254 reserved shape bytes x 256 depths + the 319 above, minus invalid)")
def sf_cost(shape, d):
    leaves = d + 1 if shape == "U" else 2 ** d
    return leaves * SF_LEAF + leaves - 1
tot_u = sum(sf_cost("U", d) for d in uxmss)
tot_b20 = sum(sf_cost("B", d) for d in range(1, 21))
print("cost to enumerate all UXMSS roots: %.3g compressions (2^%.1f)" % (tot_u, log2(tot_u)))
print("cost to enumerate BXMSS depth<=20: %.3g (2^%.1f); depth 40 alone: 2^%.1f; depth 64 alone: 2^%.1f" % (
    tot_b20, log2(tot_b20), log2(sf_cost("B", 40)), log2(sf_cost("B", 64))))
# leaf secrets are domain separated by (shape, depth) in WotsCPrf, so no work is shared between structures.

# --- 3. Collision work with V free variants on the user's side -----------------------------
# The attacker's own side is free, so the work to match a 128-bit root is about 2^128 / V pairs;
# each pair costs at least one compression on the side that is built from precomputed leaves.
def pair_work_bits(V_bits):
    return 128 - V_bits
for label, vb in [("normative sf structures", log2(V_normative)), ("all 2-byte labels", 16.0)]:
    print("V = %-24s 2^%.1f -> about 2^%.1f pair evaluations" % (label, vb, pair_work_bits(vb)))

# --- 4. Pruned top tree: cost per extra root variant ---------------------------------------
# After the one-time leaf cost, a variant root costs a path re-hash (9) when one leaf flips,
# and ~1 when variants are formed as products of cached subtree-root sets.
print("\none-time cost to hold all 512 real leaves: %d" % (512 * SL_LEAF))
print("flip one leaf (real<->surrogate) and re-hash to the root: 1 to 10 compressions (9 path hashes, +1 if the surrogate is not cached)")
print("product of cached sets: |A|*|B| roots from |A|+|B| work -> ~1 compression per root once |A|,|B| are large")
for per in (1, 9):
    for sides, tag in ((2, "both sides"),):
        work = sides * 2 ** 64 * per
        print("balanced collision, 2^64 variants per side at %d compressions each: 2^%.1f" % (per, log2(work)))
# GRV-000057's asymmetric estimate 2*2^64*sqrt(c_h*c_p) for a grindable 16-byte root:
for ch in (1, 9, 10):
    for cp in (1, 9):
        print("GRV-000057 formula, c_h=%d c_p=%d: 2^%.2f" % (ch, cp, log2(2 * 2 ** 64 * (ch * cp) ** 0.5)))
# feasibility: the honest side depends on the user's seed, so nothing can be precomputed
YEAR = 365.25 * 86400
for lo_hi in (2 ** 65, 2 ** 68.2):
    print("%.2g compressions: %.0f GPU-years at 2e10/s; %.2g years on a hardware wallet at 1e6/s" % (
        lo_hi, lo_hi / 2e10 / YEAR, lo_hi / 1e6 / YEAR))
# a distinguished-point search (van Oorschot-Wiener) needs about 2^65 function evaluations plus a small factor;
# the asker's range 2^65 .. 2^68 matches per in {1..8}.

# --- 5. Leakage by rejection sampling ---------------------------------------------------------
# generator grinds until a public function of the root equals k bits of sk_seed:  2^k * c compressions.
# ASSUMES the observer knows the generator's mask schedule (which leaves are pruned in each trial).
# observer then searches the remaining 128-k bits; each candidate costs at least one full re-derivation of the root
# under the (known) strategy. Cheapest candidate check: one real leaf + 511 surrogates.
CAND = 1 * SL_LEAF + 511 * 1 + 511      # 1 real leaf, 511 PRF surrogates, 511 hashes
print("\ncandidate check, maximal pruning (1 real leaf): %d compressions (2^%.1f)" % (CAND, log2(CAND)))
best = None
for k in range(0, 129):
    for c in (1, 9):
        gen = k + log2(c) if k else log2(c)
        obs = 128 - k + log2(CAND)
        tot = log2(2 ** gen + 2 ** obs)
        if best is None or tot < best[0]:
            best = (tot, k, c, gen, obs)
print("cheapest combined leak+search: total 2^%.1f at k=%d bits leaked (generator 2^%.1f, observer 2^%.1f)" % (best[0], best[1], best[3], best[4]))
for k in (16, 32, 40, 50, 64):
    print("  k=%2d bits leaked: generator ~2^%d..2^%.1f, observer 2^%.1f" % (k, k, k + log2(9), 128 - k + log2(CAND)))
