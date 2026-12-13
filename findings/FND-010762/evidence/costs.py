# Arithmetic for FND-010762. Standard library only; reads no files, runs no upstream code.
# Parameters: BlockstreamResearch/shrincs-specification 85e77944, shrincs_spec/content/4-params.tex
# (n = 16 bytes; SHRINCS-B32: t = 109571, k = 11, hsl = 32, budget 2^32; SHRINCS-B/L budget 2^20;
# hsf = 141 / 189 / 210 for B / L / B32).
from math import comb, exp, log2, pi

t, k = 109_571, 11
DIGEST_BITS = 8 * 16  # H_msg_pors and H_msg output n = 16 bytes


def grover(space_bits, targets_bits):
    """Expected Grover iterations to hit one of 2^targets marked items in 2^space items."""
    return log2(pi / 4) + (space_bits - targets_bits) / 2


print("1. Replaying a signed 16-byte digest for a new message (multi-target second preimage)")
for name, q in (("SHRINCS-B32 stateless, 2^32 signatures", 32), ("SHRINCS-B/L stateless, 2^20 signatures", 20)):
    print(f"   {name}: classical 2^{DIGEST_BITS - q:.2f}, Grover 2^{grover(DIGEST_BITS, q):.2f}")
for name, hsf in (("B", 141), ("L", 189), ("B32", 210)):
    q = log2(hsf + 1)
    print(f"   SHRINCS-{name} stateful, {hsf + 1} signatures: classical 2^{DIGEST_BITS - q:.2f}, Grover 2^{grover(DIGEST_BITS, q):.2f}")
print(f"   R1 for comparison (24-byte index prefix, 2^40 signatures): classical 2^{192 - 40}, Grover 2^{grover(192, 40):.2f}")
print(f"   With a 32-byte H_msg_pors (B32, 2^32 signatures): classical 2^{256 - 32}, Grover 2^{grover(256, 32):.2f}")

print("2. PORS+FP subset cover, the route the question asks about (upper bound, forced pruning ignored)")
lc = log2(comb(t, k))


def eps(lam, rmax=200):
    # loads per PORS+FP instance ~ Poisson(lam); |union of r revealed sets| <= 11 r
    s, p = 0.0, exp(-lam)
    for r in range(rmax):
        if r:
            p *= lam / r
        s += p * comb(min(k * r, t), k)
    return s / comb(t, k)


print(f"   log2 C(t, k) = {lc:.2f}")
for q in (20, 30, 32, 34, 36):
    e = eps(2 ** q / 2 ** 32)
    print(f"   2^{q} signatures: per-query success <= 2^{log2(e):.2f}; classical 2^{-log2(e):.2f}; Grover 2^{log2(pi / 4) - log2(e) / 2:.2f}")
