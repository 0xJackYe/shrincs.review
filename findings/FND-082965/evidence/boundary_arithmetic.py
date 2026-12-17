#!/usr/bin/env python3
"""Boundary arithmetic for FND-082965 (TASK-920247): decaf448 scalar rejection vectors.

Self-contained stdlib big-integer checks. No upstream code is executed.
Run: python3 boundary_arithmetic.py
"""

# Group order from draft-irtf-cfrg-ristretto255-decaf448.md lines 591-592
# (cfrg/draft-irtf-cfrg-ristretto255 @ fa5a0f4d4233, blob b6bd9231)
L = 2**446 - 13818066809895115352007386748515426880336692474882178609894547503885
R = 2**446 - L  # the draft's l = 2^446 - <constant>, so r = that constant

def le56(x: int) -> str:
    """56-byte little-endian hex encoding."""
    return x.to_bytes(56, "little").hex()

def top_byte_ok(x: int) -> bool:
    """Does x pass a 'most significant byte < 0x40' (i.e. s < 2^446) check?"""
    return x.to_bytes(56, "little")[55] < 0x40

print("l =", L)
print("r = 2^446 - l =", R)
print("l + r == 2^446:", L + R == 2**446)
print("4r < l:", 4 * R < L)
print()

BOUNDARIES = [
    ("l", L),
    ("l - 1", L - 1),
    ("2^446 - 1", 2**446 - 1),
    ("2^446", 2**446),
    ("2^448 - 1", 2**448 - 1),
]
print("boundary values: reduction mod l, LE encoding, top-byte check")
for name, s in BOUNDARIES:
    print(f"  s = {name}:")
    print(f"    s mod l      = {s % L}")
    print(f"    LE hex       = {le56(s)}")
    print(f"    passes top-byte<0x40 check: {top_byte_ok(s)}")
print()

print("alias identities")
print("  2^448 - 1 == (4r - 1) + 4l:", 2**448 - 1 == (4 * R - 1) + 4 * L)
print("  2^446 - 1 == (r - 1) + l:  ", 2**446 - 1 == (R - 1) + L)
print("  l == 0 + l:                 ", L == 0 + L)
print()

print("counts")
noncanon = 2**448 - L
print("  non-canonical 56-byte strings: 2^448 - l =", noncanon)
print("  == 3l + 4r:", noncanon == 3 * L + 4 * R)
print("  fraction of 2^448:", noncanon / 2**448, "(slightly above 3/4; excess r/2^448 ~=", R / 2**448, ")")
print("  canonical strings: l =", L, " fraction:", L / 2**448)
print()

print("alias multiplicity (2^448 = 4l + 4r)")
print("  2^448 == 4l + 4r:", 2**448 == 4 * L + 4 * R)
print("  k=3 alias always fits: 3l + (l-1) < 2^448:", 3 * L + (L - 1) < 2**448)
print("  k=4 alias fits iff s < 2^448 - 4l =", 2**448 - 4 * L, "(== 4r:", 2**448 - 4 * L == 4 * R, ")")
print("  residues with 5 encodings: [0, 4r), count =", 4 * R)
print("  largest 5-alias residue 4r-1; its 5th alias (4r-1)+4l == 2^448-1:",
      (4 * R - 1) + 4 * L == 2**448 - 1)
print("  4r ~=", 4 * R, "~ 2^", __import__("math").log2(4 * R))
print()

print("parser variants on the three proposed vectors (l, 2^446-1, 2^448-1)")
vectors = {"l": L, "2^446 - 1": 2**446 - 1, "2^448 - 1": 2**448 - 1}
def strict(s):    return s < L
def reducing(s):  return True  # accepts everything, uses s mod l
def topbyte(s):   return top_byte_ok(s)
def offbyone(s):  return s <= L
def nocheck(s):   return True
for pname, fn in [("strict (s < l)", strict), ("reducing (s mod l)", reducing),
                  ("top-byte (s < 2^446)", topbyte), ("off-by-one (s <= l)", offbyone),
                  ("no check", nocheck)]:
    results = {v: fn(s) for v, s in vectors.items()}
    fails = [v for v, ok in results.items() if ok]  # vectors the parser wrongly ACCEPTS
    print(f"  {pname:24s} accepts: {fails if fails else 'nothing (passes conformance)'}")
print()
print("reducing-parser values for the three vectors:")
print("  l        -> 0")
print("  2^446-1  -> r-1 =", R - 1)
print("  2^448-1  -> 4r-1 =", 4 * R - 1)