#!/usr/bin/env python3
"""Clean-room scalar-boundary and top-bit-masking probe for the finding.

No contributor code is imported or executed.  Values are computed directly
from the Decaf448 scalar order l and compared with the four entries in the
pinned invalid_sks are zero, l, l+1 and 56*0xff.
"""
l = 2**446 - 13818066809895115352007386748515426880336692474882178609894547503885
MASK446 = (1 << 446) - 1


def le56(x):
    return x.to_bytes(56, "little").hex()


def mask_top2(x):
    # A defective validator that clears bits 446 and 447 (the two top bits of
    # the 56-byte little-endian encoding) before range checking:
    return x & MASK446


cases = [
    ("scalar_zero", 0),
    ("scalar_l", l),
    ("scalar_l_plus_1", l + 1),
    ("all_ff / 2^448-1", (1 << 448) - 1),
    ("2^446 (required by util L229)", 1 << 446),
    ("2^446 + 1 (top-bit mask probe)", (1 << 446) + 1),
    ("2^447 + 1 (top-bit mask probe)", (1 << 447) + 1),
]
print("l =", l)
print("l < 2^446:", l < (1 << 446), " 2^446-1 > l:", MASK446 > l)
print(f"{'name':34} {'raw>=l':>6} {'masked':>8} {'masked<l':>8} {'masked valid':>12}")
for name, x in cases:
    m = mask_top2(x)
    raw_ge_l = x >= l
    m_lt_l = m < l
    valid = (0 < m < l)
    print(f"{name:34} {str(raw_ge_l):>6} {m:>8} {str(m_lt_l):>8} {str(valid):>12}  le56={le56(x)}")
assert not (mask_top2(l) < l) and not (mask_top2(l + 1) < l)
assert not (mask_top2((1 << 448) - 1) < l)
assert mask_top2((1 << 446) + 1) == 1 and 0 < mask_top2((1 << 446) + 1) < l
assert mask_top2((1 << 447) + 1) == 1 and 0 < mask_top2((1 << 447) + 1) < l
print("All assertions passed; no contributor code executed.")
