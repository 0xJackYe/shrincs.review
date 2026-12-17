#!/usr/bin/env python3
"""Line-by-line model of OpenSSL crypto/ec/curve448/curve448.c recode_wnaf (L545-603) and of the
control flow at the start of ossl_curve448_base_double_scalarmul_non_secret (L637-675), at
openssl/openssl ab056904134ab9f6e6b624426531e3331ce46e5e. Written for this finding; it runs no OpenSSL code.
Constants: C448_SCALAR_BITS = 446 (point_448.h L41), 64-bit limbs (B_OVER_16 = 4),
C448_WNAF_FIXED_TABLE_BITS = 5, C448_WNAF_VAR_TABLE_BITS = 3 (curve448.c L23-24)."""
SCALAR_BITS = 446
L = 2**446 - 13818066809895115352007386748515426880336692474882178609894547503885
def recode_wnaf(scalar, table_bits):
    limb = [(scalar >> (64 * i)) & (2**64 - 1) for i in range(7)]
    table_size = SCALAR_BITS // (table_bits + 1) + 3
    control = [None] * table_size
    position = table_size - 1
    current = limb[0] & 0xFFFF
    mask = (1 << (table_bits + 1)) - 1
    B_OVER_16 = 4
    control[position] = (-1, 0); position -= 1
    for w in range(1, (SCALAR_BITS - 1) // 16 + 3):
        if w < (SCALAR_BITS - 1) // 16 + 1:
            current += ((limb[w // B_OVER_16] >> (16 * (w % B_OVER_16))) & 0xFFFFFFFF) << 16 & 0xFFFFFFFF
        while current & 0xFFFF:
            cur32 = current & 0xFFFFFFFF
            pos = (cur32 & -cur32).bit_length() - 1
            odd = cur32 >> pos
            delta = odd & mask
            if odd & (1 << (table_bits + 1)): delta -= 1 << (table_bits + 1)
            current -= delta * (1 << pos)
            control[position] = (pos + 16 * (w - 1), delta); position -= 1
        current >>= 16
    assert current == 0
    position += 1
    n = table_size - position
    out = control[position:position + n]
    return out, n - 1
def digits_value(ctrl):
    return sum(a << p for p, a in ctrl if p >= 0)
def base_double_scalarmul_non_secret_start(scalar1, scalar2):
    control_pre, _ = recode_wnaf(scalar1, 5)
    control_var, _ = recode_wnaf(scalar2, 3)
    i = control_var[0][0]
    if i < 0:
        return 'early return: combo = identity (scalar1 never used)', control_pre, control_var
    return 'continues into the main loop', control_pre, control_var
for s1, s2 in ((1, 0), (12345, 0), (L - 1, 0), (1, 1), (0, 1)):
    verdict, cp, cv = base_double_scalarmul_non_secret_start(s1, s2)
    print(f'scalar1={s1 if s1 < 2**20 else "l-1"} scalar2={s2}: control_pre[0]={cp[0]} control_var[0]={cv[0]} -> {verdict}')
    print(f'   recoded digits reproduce the scalars: scalar1 {digits_value(cp) == s1}, scalar2 {digits_value(cv) == s2}; expected combo = {s1 if s1 < 2**20 else "l-1"}*B + {s2}*base2')
