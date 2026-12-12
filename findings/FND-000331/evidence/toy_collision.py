"""Toy model (own code, standard library only): 24-bit nodes, 16-leaf tree, pruning = each leaf is real or a
PRF-derived surrogate. Shows that the pruned-leaf SET alone gives many roots at ~1 hash call per root, and that
two independent keys then collide at the birthday rate. Counts H calls only (leaf generation is a one-time cost).
Not a SHRINCS implementation."""
import hashlib, itertools
NB = 3  # 24-bit nodes
calls = 0
def h(tag, a, b=b""):
    global calls
    calls += 1
    return hashlib.sha256(tag + a + b).digest()[:NB]
def leaves(seed):
    real = [hashlib.sha256(b"real" + seed + bytes([i])).digest()[:NB] for i in range(16)]
    surr = [hashlib.sha256(b"surr" + seed + bytes([i])).digest()[:NB] for i in range(16)]
    return real, surr
def roots(seed):
    real, surr = leaves(seed)
    def go(lo, hi, lvl):
        if hi - lo == 1:
            return {real[lo], surr[lo]}
        mid = (lo + hi) // 2
        L, R = go(lo, mid, lvl - 1), go(mid, hi, lvl - 1)
        return {h(b"n%d" % lvl, a, b) for a in L for b in R}
    return go(0, 16, 4)
calls = 0
U = roots(b"user-seed")
cu = calls
calls = 0
A = roots(b"attacker-seed")
ca = calls
common = U & A
print("user variants:", len(U), "hash calls:", cu, "-> %.2f per variant" % (cu / len(U)))
print("attacker variants:", len(A), "hash calls:", ca, "-> %.2f per variant" % (ca / len(A)))
print("colliding roots (user pruned set vs attacker pruned set), 24-bit nodes:", len(common),
      "(expected about %.0f)" % (len(U) * len(A) / 2 ** 24))
