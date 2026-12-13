"""Cost arithmetic for SHRINCS message binding (MBS) against a malicious signer.

Own analysis script (protocol A7). Reads nothing; every constant below is taken from
SHRINCS.md at PIN-R1-bip (commit 4a01ad55578d83931ffa4b29f6a8931691725a12), with the
line numbers given next to it. Exact integer DP for the digit distributions; logarithms in
floating point. Costs are counted in SHA-256 compressions with the pk_seed block cached,
as the spec itself assumes (H_grind note, lines 1016-1019).
"""
from fractions import Fraction
from math import log2, pi, sqrt, ceil

# ---- parameters (SHRINCS.md lines 399-461) ----
N_BITS = 128               # 16-byte outputs (line 413)
WOTS_C_CHAINS, WOTS_C_BITS, WOTS_C_SUM = 32, 4, 240   # lines 403-404, 433
TW_LEN1, TW_LEN2, TW_BITS, TW_CSUM_MAX = 32, 3, 4, 480  # lines 443-446
D, HP, A, K = 5, 9, 13, 10   # layers, XMSS height, FORS height, FORS count (lines 415-418)
TREE_INDEX_BITS = HP * (D - 1)  # 36 (line 455)


def sha256_blocks(nbytes: int) -> int:
    """Compressions for an input of nbytes (with 9+ bytes of padding)."""
    return ceil((nbytes + 9) / 64)


def digit_sum_dist(n_digits: int, base: int):
    dist = {0: 1}
    for _ in range(n_digits):
        nxt = {}
        for s, c in dist.items():
            for d in range(base):
                nxt[s + d] = nxt.get(s + d, 0) + c
        dist = nxt
    return dist


# ---- compressions per primitive call (pk_seed block cached where the spec pads it to 64 bytes) ----
# F, H, T_*: sha256(pk_seed + zeros(48) + ADRS(22) + payload) (lines 896-990): first 64-byte block cached.
C_F = sha256_blocks(22 + 16)             # 1
C_H = sha256_blocks(22 + 32)             # 1
C_TSL = sha256_blocks(22 + TW_LEN1 * 16 + TW_LEN2 * 16)  # T_sl over 560 bytes -> 10
C_TK = sha256_blocks(22 + K * 16)        # T_k over 160 bytes -> 3
C_GRIND = sha256_blocks(10 + 32 + 8 + 2)  # H_grind after cached block -> 1 (lines 1009-1019)
# H_msg_sl (lines 1170-1172): inner sha256(R+pk_seed+sl_root + (sf_root+0x00+len(ctx)+ctx+M)).
# The first 64 bytes (R, pk_seed, sl_root, sf_root) are fixed per signature and cacheable; a varying
# short message tail costs 1 compression. Outer sha256(R+pk_seed+inner+zeros(4)) = 68 bytes -> 2.
C_HMSG_SL = 1 + sha256_blocks(16 + 16 + 32 + 4)   # 3
# H_msg_sf (lines 1207-1209): inner over a cacheable prefix plus varying tail (1); outer 73 bytes -> 2.
C_HMSG_SF = 1 + sha256_blocks(16 + 16 + 32 + 9)   # 3

print("compressions per call: F=%d H=%d T_sl=%d T_k=%d H_grind=%d H_msg_sl=%d H_msg_sf=%d"
      % (C_F, C_H, C_TSL, C_TK, C_GRIND, C_HMSG_SL, C_HMSG_SF))

# ---- stateful: constant-sum density ----
cs = digit_sum_dist(WOTS_C_CHAINS, 2 ** WOTS_C_BITS)
p_valid = Fraction(cs[WOTS_C_SUM], 2 ** N_BITS)
lp = log2(p_valid)
print("\nWOTS+C: #vectors with sum 240 = 2^%.4f, p = 2^%.4f" % (log2(cs[WOTS_C_SUM]), lp))

# ---- stateless: expected F steps in one WOTS-TW verification (lines 1414-1420, 1580-1586) ----
tw = digit_sum_dist(TW_LEN1, 2 ** TW_BITS)
tot = sum(tw.values())
e_steps = Fraction(0)
for s, c in tw.items():
    csum = TW_CSUM_MAX - s
    cdig = [(csum >> (TW_BITS * i)) % 2 ** TW_BITS for i in range(TW_LEN2)]
    steps = (TW_LEN1 * 15 - s) + sum(15 - x for x in cdig)
    e_steps += Fraction(c * steps, tot)
e_steps = float(e_steps)
wots_tw_verify = e_steps * C_F + C_TSL
xmss_verify = wots_tw_verify + HP * C_H
fors_verify = K * (C_F + A * C_H) + C_TK
print("WOTS-TW verify: E[F steps] = %.3f, total %.1f compressions; XMSS layer %.1f; FORS %d"
      % (e_steps, wots_tw_verify, xmss_verify, fors_verify))


def rho_mean(space_log2: float) -> float:
    """log2 of the mean number of steps of a memoryless rho walk over a space of 2^space_log2."""
    return log2(sqrt(pi / 2)) + space_log2 / 2


print("\n=== Route table (malicious signer, one signature for two messages) ===")
rows = []

# Stateful (FND-000020 route): collide the 128-bit H_grind output on valid (sum-240) values.
sf_valid_space = N_BITS + lp
sf_cls_evals = rho_mean(sf_valid_space) - lp      # each valid step costs 1/p trials
sf_trial = C_HMSG_SF + C_GRIND
rows.append(("stateful, H_grind vector (FND-000020)", sf_cls_evals, sf_cls_evals + log2(sf_trial),
             sf_valid_space, -lp, sf_trial))

# Stateless direct (FND-000020 route): collide the 175 selected digest bits.
sl_bits = K * A + TREE_INDEX_BITS + HP
rows.append(("stateless, 175-bit digest (FND-000020)", rho_mean(sl_bits), rho_mean(sl_bits) + log2(C_HMSG_SL),
             sl_bits, 0.0, C_HMSG_SL))

# Stateless grafted at layer j: collide the 128-bit root of the layer-(j) XMSS tree, which the
# layer-(j+1) WOTS-TW key signs. Index bits that must agree: the layer-(j+1) tree address and keypair
# index = tree_index >> (HP*j), i.e. TREE_INDEX_BITS - HP*j bits (lines 2148-2166). j = 0..3.
# Below layer j, the shared signature bytes (FORS + layers 0..j) are arbitrary and fixed.
best = None
for j in range(0, D - 1):
    filt = TREE_INDEX_BITS - HP * j
    per_eval = fors_verify + (j + 1) * xmss_verify  # recompute FORS pk and layers 0..j roots
    filter_cost = (2 ** filt) * C_HMSG_SL           # expected H_msg_sl trials to hit the index value
    step = per_eval + filter_cost
    cls = rho_mean(N_BITS)
    rows.append(("stateless, grafted at layer-%d root (%d index bits filtered)" % (j, filt), cls,
                 cls + log2(step), N_BITS, filt, step))
    if best is None or cls + log2(step) < best[1]:
        best = (j, cls + log2(step), per_eval, filt)

for name, ev, comp, space, filt, step in rows:
    print("%-62s space 2^%-7.2f filter 2^%-5.2f step %8.1f comp | classical rho: 2^%.2f steps = 2^%.2f compressions"
          % (name, space, filt, step, ev, comp))

print("\ncheapest stateless graft: layer %d, %d filtered bits, 2^%.2f compressions classically" % (best[0], best[3], best[1]))

# ---- quantum query counts (leading order, constants omitted) ----
print("\n=== Quantum (leading order; evaluations of the collided function) ===")


def bht(nbits):   # Brassard-Hoyer-Tapp: 2^(n/3) queries, 2^(n/3) qRAM
    return nbits / 3


def cns(nbits):   # Chailloux-Naya-Plasencia-Schrottenloher: 2^(2n/5) queries, 2^(n/5) classical memory, no qRAM
    return 2 * nbits / 5


# Stateful: filter folded into the distinguished-point predicate (density p); the valid image has
# 2^(128+lp) points. BHT/CNS on the valid image, each element found with Grover cost 2^(-lp/2).
sf_bht = bht(N_BITS + lp) + (-lp) / 2
sf_cns = cns(N_BITS)  # CNS: u' = u + log(1/p) absorbs the filter (zero penalty while 2n/5 >= -lp)
print("stateful  BHT: 2^%.2f trials (qRAM 2^%.2f) = 2^%.2f compressions" % (sf_bht, bht(N_BITS + lp), sf_bht + log2(sf_trial)))
print("stateful  CNS: 2^%.2f trials, classical memory 2^%.2f, no qRAM = 2^%.2f compressions" % (sf_cns, N_BITS / 5, sf_cns + log2(sf_trial)))
print("stateless direct 175-bit BHT: 2^%.2f = 2^%.2f compressions; CNS: 2^%.2f = 2^%.2f compressions"
      % (bht(sl_bits), bht(sl_bits) + log2(C_HMSG_SL), cns(sl_bits), cns(sl_bits) + log2(C_HMSG_SL)))
j, _, per_eval, filt = best
# Grover-amplified filter: about (pi/4)*2^(filt/2) iterations, each computing and uncomputing H_msg_sl.
q_filter = (pi / 4) * 2 ** (filt / 2) * 2 * C_HMSG_SL
q_step = per_eval + q_filter
print("stateless graft layer %d: per filtered evaluation %.1f compressions (filter %.1f + root %.1f)" % (j, q_step, q_filter, per_eval))
print("stateless graft BHT: 2^%.2f evaluations (qRAM 2^%.2f) = 2^%.2f compressions" % (bht(N_BITS), bht(N_BITS), bht(N_BITS) + log2(q_step)))
print("stateless graft CNS: 2^%.2f evaluations, classical memory 2^%.2f, no qRAM = 2^%.2f compressions" % (cns(N_BITS), N_BITS / 5, cns(N_BITS) + log2(q_step)))
print("stateless graft, unfiltered 137-bit CNS: 2^%.2f evaluations = 2^%.2f compressions"
      % (cns(N_BITS + filt), cns(N_BITS + filt) + log2(per_eval + C_HMSG_SL)))
