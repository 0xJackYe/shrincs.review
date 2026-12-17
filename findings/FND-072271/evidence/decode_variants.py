import re, sys
t = open(sys.argv[1]).read()
p = 2**448 - 2**224 - 1
D = (-39081) % p
SMD = 98944233647732219769177004876929019128417576295529901074099889598043702116001257856802131563896515373927712232092845883226922417596214
ISMD = 315019913931389607337177038330951043522456072897266928557328499619017160722351061360252776265186336876723201881398623946864393857820716
neg = lambda x: x % p % 2 == 1
ab = lambda x: (-x) % p if neg(x) else x % p
def srm1(u, v):
    r = u * pow(u * v % p, (p - 3) // 4, p) % p
    return (v * r * r - u) % p == 0, ab(r)
def decode(b, skip=()):
    if len(b) != 56: return None
    s = int.from_bytes(b, 'little')
    if s >= p:
        if 'canon' not in skip: return None
        s %= p
    if neg(s) and 'neg' not in skip: return None
    ss = s * s % p; u1 = (1 + ss) % p; u2 = (u1 * u1 - 4 * D * ss) % p
    ws, inv = srm1(1, u2 * u1 * u1 % p)
    if not ws and 'square' not in skip: return None
    return 'ok'
def blocks(sec_start, sec_end):
    blk = t[t.index(sec_start):t.index(sec_end, t.index(sec_start))]
    out, sec, buf = {}, None, []
    for L in blk.splitlines():
        if L.startswith('# '): sec = L[2:].strip(); continue
        h = L.replace(' ', '').strip()
        if re.fullmatch(r'[0-9a-f]{56}', h):
            buf.append(h)
            if len(buf) == 2: out.setdefault(sec, []).append(bytes.fromhex(''.join(buf))); buf = []
    return out
gen = t[t.index('# Test vectors for decaf448'):t.index('{#invalid448}')]
B = re.findall(r'B\[\s*\d+\]:\s*((?:[0-9a-f]{8}\s*){14})', gen)
valid = [bytes.fromhex(re.sub(r'\s', '', x)) for x in B]
print('valid multiples parsed', len(valid), 'decode ok', sum(decode(b) == 'ok' for b in valid))
inv = blocks('{#invalid448}', '## Group elements from uniform')
for sec, vs in inv.items():
    res = {k: sum(decode(b, (k,)) == 'ok' for b in vs) for k in ('canon', 'neg', 'square')}
    print(sec, len(vs), 'full-decode-accepts', sum(decode(b) == 'ok' for b in vs), 'accepted-if-skipping', res)
print('--- non-canonical vectors after reduction mod p')
for b in inv['Non-canonical field encodings.']:
    s = int.from_bytes(b, 'little'); r = s % p
    ss = r * r % p; u1 = (1 + ss) % p; u2 = (u1 * u1 - 4 * D * ss) % p
    ws, _ = srm1(1, u2 * u1 * u1 % p)
    print('s-p =', hex(s - p)[:20], '... bits', (s - p).bit_length(), 'reduced odd', neg(r), 'square', ws, 'also: (p-r) square/odd', neg((p - r) % p))
print('--- variant: no >= p check, parity of the reduced value (reduce first)')
for r in (0,):
    b = (p + r).to_bytes(56, 'little')
    print('p+%d' % r, b.hex()[:16] + '...' + b.hex()[-16:], 'full', decode(b), 'skip canon (reduce-first)', decode(b, ('canon',)), 'raw LSB odd', b[0] & 1)
cnt = 0; ex = []
import random
random.seed(1)
for _ in range(4000):
    r = random.randrange(0, 2**224, 2)
    b = (p + r).to_bytes(56, 'little')
    if decode(b, ('canon',)) == 'ok':
        cnt += 1
        if len(ex) < 1: ex.append(b.hex())
print('even r < 2^224 sampled 4000: accepted by reduce-first decoder without >= p check:', cnt, 'example', ex[0][:24] + '...' if ex else None)
print('length rule: all invalid vectors are 56 bytes; no wrong-length vector present')
print('--- variant: no >= p check, parity of the raw integer, then reduce')
def decode_raw_parity(b):
    s = int.from_bytes(b, 'little')
    if s % 2 == 1: return None
    s %= p
    ss = s * s % p; u1 = (1 + ss) % p; u2 = (u1 * u1 - 4 * D * ss) % p
    ws, _ = srm1(1, u2 * u1 * u1 % p)
    return 'ok' if ws else None
nc = inv['Non-canonical field encodings.']
print('non-canonical vectors accepted by raw-parity decoder:', sum(decode_raw_parity(b) == 'ok' for b in nc), 'of', len(nc))
print('p+0 accepted by raw-parity decoder:', decode_raw_parity((p).to_bytes(56, 'little')))
