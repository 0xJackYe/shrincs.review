#!/usr/bin/env python3
"""Clean-room boundary coverage check for BP-WG/schnorr448 src/schnorr.zig.

Reads no contributor code and executes no contributor code. Constants and
test arrays below are transcribed from the pinned blob
23fa60ecdb375b0c8efcee25f505cf06657b0232 at commit
96710ea251eceb396934b4457f611421f7b0b9f8; the decoder model is my own
Python transcription of decaf448 src/scalar.zig L49-68 (submodule
af7a0c50c7006fb14a4b2c826fffaf4b6a1127c7, unpinned).
"""
import sys

L = (1 << 446) - 13818066809895115352007386748515426880336692474882178609894547503885

def le(n):
    return int(n).to_bytes(56, 'little')

def hx(s):
    return int.from_bytes(bytes.fromhex(s.replace(' ', '').replace('\n', '')), 'little')

# Lines 220-236 adapted for this evidence output (avoids long source quotes).
scalar_l_minus_1 = hx(
    'f24458ab92c27823558fc58d72c26c219036d6ae49db4ec4e923ca7c'
    'ffffffffffffffffffffffffffffffffffffffffffffffffffffff3f')
scalar_l = hx(
    'f34458ab92c27823558fc58d72c26c219036d6ae49db4ec4e923ca7c'
    'ffffffffffffffffffffffffffffffffffffffffffffffffffffff3f')
scalar_l_plus_1 = hx(
    'f44458ab92c27823558fc58d72c26c219036d6ae49db4ec4e923ca7c'
    'ffffffffffffffffffffffffffffffffffffffffffffffffffffff3f')
scalar_pow446 = hx(
    '00000000000000000000000000000000000000000000000000000000'
    '00000000000000000000000000000000000000000000000000000040')
all_ff = (1 << 448) - 1

print('l = 2^446 - c:', hex(L))
print('constants check:',
      scalar_l_minus_1 == L - 1,
      scalar_l == L,
      scalar_l_plus_1 == L + 1,
      scalar_pow446 == 1 << 446,
      all_ff == (1 << 448) - 1)
print('l byte55 =', le(L)[55], 'l+1 byte55 =', le(L + 1)[55])
print('2^446 byte55 =', le(1 << 446)[55], 'all_ff byte55 =', le(all_ff)[55])

pow446_m1 = (1 << 446) - 1
pow447 = 1 << 447
print('2^446 - 1 bytes:', le(pow446_m1).hex(), 'top byte', hex(le(pow446_m1)[55]))
print('2^447 bytes:    ', le(pow447).hex(), 'top byte', hex(le(pow447)[55]))
print('2^446 - 1 < l?', pow446_m1 < L, ' 2^447 < l?', pow447 < L)

sign_list = [
    ('zero', 0), ('l', L), ('l+1', L + 1), ('2^446', 1 << 446),
    ('all_ff', all_ff),
]
# verify list uses these fixed literals plus s+l derived from the test signature.
verify_fixed = [
    ('l', L), ('l+1', L + 1), ('2^446', 1 << 446), ('all_ff', all_ff),
]

for name, val in [('2^446-1', pow446_m1), ('2^447', pow447)]:
    print('{} in sign list: {}; in verify fixed list: {}'.format(
        name, any(v == val for _, v in sign_list),
        any(v == val for _, v in verify_fixed)))
print('note: s+l is in [l, 2l-2] and < 2^447, so it cannot equal 2^447.')

def correct(x):
    return None if x >= L else x

def mask_bits(x, mask):
    # clear selected bits of byte 55 (bits 440..447)
    top = (x >> 440) & 0xff
    return (x & ((1 << 440) - 1)) | ((top & mask) << 440)

def m_mask3f(x):
    y = mask_bits(x, 0x3f)
    return None if y >= L else y

def m_mask7f(x):
    y = mask_bits(x, 0x7f)
    return None if y >= L else y

def m_maskbf(x):
    y = mask_bits(x, 0xbf)
    return None if y >= L else y

def m_ignore_top_byte(x):
    y = x & ((1 << 440) - 1)
    return None if y >= L else y

def m_mod_l(x):
    return x % L

mutants = [
    ('mask3f', m_mask3f), ('mask7f', m_mask7f), ('maskbf', m_maskbf),
    ('ignore_top_byte', m_ignore_top_byte), ('mod_l', m_mod_l),
]

print('\nSign boundary test (L335-345) survival: sign returns InvalidSecretKey')
print('when the decoder rejects OR returns canonical zero (L71-73).')
for mname, fn in mutants:
    outcomes = []
    for name, val in sign_list:
        v = fn(val)
        outcome = 'InvalidSecretKey' if (v is None or v == 0) else 'ACCEPTED_NONZERO'
        outcomes.append(name + ':' + outcome)
    survives = all(o.endswith('InvalidSecretKey') for o in outcomes)
    print('  {:16s} survives={}  {}'.format(mname, survives, '; '.join(outcomes)))

print('\nVerify fixed rejection list (L470-481) survival: test expects InvalidSignature.')
for mname, fn in mutants:
    outcomes = []
    for name, val in verify_fixed:
        v = fn(val)
        # accepted v != signature scalar => VerificationFailed not InvalidSignature
        outcome = 'InvalidSignature' if v is None else 'WRONG_ERROR_OR_SUCCESS'
        outcomes.append(name + ':' + outcome)
    survives = all(o.endswith('InvalidSignature') for o in outcomes)
    print('  {:16s} survives_list={}  {}'.format(mname, survives, '; '.join(outcomes)))

print('\nVerify single-bit flip loop (L426-435) and explicit bit-447 flip (L437-440):')
print('flipping bit 446 or 447 of a valid scalar s (s<l<2^446) yields s+2^446 or s+2^447.')
for mname, fn in mutants:
    caught = False
    for bit in (446, 447):
        x = (L - 1) ^ (1 << bit)  # representative valid scalar with bit 0
        # use an arbitrary canonical signature scalar and flip the bit
        s_orig = L - 12345
        bad = s_orig ^ (1 << bit)
        if fn(bad) is not None:
            caught = True
    print('  {:16s} bit-446/447 flips caught={}'.format(mname, caught))

print('\nProposed additions (2^446-1, 2^447) against mutants:')
for extra_name, extra in [('2^446-1', pow446_m1), ('2^447', pow447)]:
    for path in ('sign', 'verify'):
        for mname, fn in mutants:
            v = fn(extra)
            if path == 'sign':
                # caught only if decoder accepts nonzero scalar
                caught = (v is not None and v != 0)
            else:
                caught = (v is not None)  # verify expects InvalidSignature, gets other error/success
            print('  {:8s} {:16s} {} caught={}'.format(extra_name, mname, path, caught))
