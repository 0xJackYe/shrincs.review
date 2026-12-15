# SPDX-License-Identifier: MIT
# Clean-room generator for SHRINCS stateful-verify edge vectors (shrincs-vector/1).
# Written from the SHRINCS specification text (SHRINCS.md); no upstream code is copied or run.
import hashlib, json, os, random, sys

N = 16
FXMSS_HEIGHT = 255
FXMSS_INDEX_BITS = 64
CHAINS = 32
W = 16
SUM = 240
T_WOTS_C_HASH, T_WOTS_C_PK, T_FXMSS_TREE, T_WOTS_C_GRIND = 16, 17, 18, 22

rng = random.Random(0x5343)  # fixed seed so the file is reproducible


def rb(n):
    return bytes(rng.getrandbits(8) for _ in range(n))


def sha(b):
    return hashlib.sha256(b).digest()


def adrs(height, index, typ, w1=0, w2=0, w3=0):
    return (bytes([height]) + index.to_bytes(8, 'big') + bytes([typ])
            + w1.to_bytes(4, 'big') + w2.to_bytes(4, 'big') + w3.to_bytes(4, 'big'))


def th(pk_seed, a, m):
    return sha(pk_seed + bytes(48) + a + m)[:N]


def h_grind(pk_seed, height, index, digest, counter):
    a = adrs(height, index, T_WOTS_C_GRIND)[:10]
    return sha(pk_seed + bytes(48) + a + digest + bytes(8) + counter.to_bytes(2, 'big'))[:N]


def nibbles(x):
    out = []
    for byte in x:
        out += [byte >> 4, byte & 15]
    return out


def chain(pk_seed, height, index, i, node, start, stop):
    for j in range(start, stop):
        node = th(pk_seed, adrs(height, index, T_WOTS_C_HASH, 0, i, j), node)
    return node


def h_msg_sf(R, pk_seed, sf_root, height, index, bound):
    leaf = bytes([height]) + index.to_bytes(8, 'big')
    return sha(R + pk_seed + sha(R + pk_seed + sf_root + leaf + bound) + leaf)


def bound_message(ctx, sl_root, msg, ctx_len_byte=None):
    lb = len(ctx) & 0xFF if ctx_len_byte is None else ctx_len_byte
    return bytes([0, lb]) + ctx + sl_root + msg


def make_stateful(depth, index, ctx=b'', msg=None, want_sum=True, ctx_len_byte=None):
    """Build a stateful signature and a public key that accept it under the
    specification. The leaf public key depends only on the chain secrets, so the
    root is fixed before the message is hashed; the authentication path is random
    (any 16-byte nodes form a valid path for the root they produce)."""
    height = FXMSS_HEIGHT - depth
    pk_seed, sl_root, R = rb(N), rb(N), rb(N)
    msg = rb(32) if msg is None else msg
    secrets = [rb(N) for _ in range(CHAINS)]
    auth = [rb(N) for _ in range(depth)]
    tips = [chain(pk_seed, height, index, i, secrets[i], 0, W - 1) for i in range(CHAINS)]
    leaf_pk = th(pk_seed, adrs(height, index, T_WOTS_C_PK), b''.join(tips))
    sf_root = climb(pk_seed, height, index, leaf_pk, auth)
    digest = h_msg_sf(R, pk_seed, sf_root, height, index, bound_message(ctx, sl_root, msg, ctx_len_byte))
    for counter in range(1 << 16):
        digits = nibbles(h_grind(pk_seed, height, index, digest, counter))
        if (sum(digits) == SUM) == want_sum:
            break
    else:
        raise RuntimeError('no counter')
    sig_chains = [chain(pk_seed, height, index, i, secrets[i], 0, digits[i]) for i in range(CHAINS)]
    width = (min(depth, FXMSS_INDEX_BITS) + 7) // 8
    sig = (bytes([height]) + R + index.to_bytes(width, 'big') + counter.to_bytes(2, 'big')
           + b''.join(sig_chains) + b''.join(auth))
    return dict(pubkey=pk_seed + sl_root + sf_root, sig=sig, msg=msg, ctx=ctx, counter=counter, digit_sum=sum(digits))


def climb(pk_seed, height, index, node, auth):
    for level, sib in enumerate(auth):
        anc = index >> level if level < 64 else 0
        parent = adrs(height + level + 1, anc >> 1, T_FXMSS_TREE)
        node = th(pk_seed, parent, sib + node if anc & 1 else node + sib)
    return node


def verify(msg, sig, ctx, pubkey):
    """Stateful path of shrincs_verify, written from the specification text. The
    stateless indicator (255) is out of this set's scope and returns None."""
    if len(ctx) > 255 or len(pubkey) != 48 or len(sig) == 0:
        return False
    pk_seed, sl_root, sf_root = pubkey[:16], pubkey[16:32], pubkey[32:]
    height = sig[0]
    if height == FXMSS_HEIGHT:
        return None
    if not 548 <= len(sig) <= 4619:
        return False
    depth = FXMSS_HEIGHT - height
    width = (min(depth, FXMSS_INDEX_BITS) + 7) // 8
    index = int.from_bytes(sig[17:17 + width], 'big')
    if depth < FXMSS_INDEX_BITS and index >= (1 << depth):
        return False
    fx = sig[17 + width:]
    if len(fx) != 2 + CHAINS * N + depth * N:
        return False
    digest = h_msg_sf(sig[1:17], pk_seed, sf_root, height, index, bound_message(ctx, sl_root, msg))
    counter = int.from_bytes(fx[:2], 'big')
    digits = nibbles(h_grind(pk_seed, height, index, digest, counter))
    if sum(digits) != SUM:
        return False
    tips = [chain(pk_seed, height, index, i, fx[2 + i * N:2 + (i + 1) * N], digits[i], W - 1) for i in range(CHAINS)]
    node = th(pk_seed, adrs(height, index, T_WOTS_C_PK), b''.join(tips))
    auth = [fx[2 + CHAINS * N + k * N:2 + CHAINS * N + (k + 1) * N] for k in range(depth)]
    return climb(pk_seed, height, index, node, auth) == sf_root


def vectors():
    out = []

    def add(vid, purpose, kills, msg, sig, ctx, pubkey):
        out.append(dict(id=vid, purpose=purpose, kills=kills, msg=msg, sig=sig, ctx=ctx, pubkey=pubkey))

    # Valid signatures at every boundary depth, lowest and highest encodable index.
    for d in (1, 7, 8, 9, 31, 32, 33, 63, 64, 65, 128, 255):
        hi = (1 << d) - 1 if d < 64 else (1 << 64) - 1
        for idx in (0, hi):
            v = make_stateful(d, idx)
            add(f'valid-d{d}-i{"max" if idx else "0"}', 'valid stateful signature at a boundary depth and index',
                ['ShiftRight' if d >= 65 else None, 'auth-path order'], v['msg'], v['sig'], v['ctx'], v['pubkey'])
    # Index bit 63 set below the top: shift 63 and 64 both reached.
    for d in (64, 65, 66):
        idx = (1 << 63) | 1
        v = make_stateful(d, idx)
        add(f'valid-d{d}-bit63', 'valid signature whose index has bit 63 set, so level 63 shifts by 63 and later levels by 64+',
            ['ShiftRight'], v['msg'], v['sig'], v['ctx'], v['pubkey'])
    # Range check: an index one past the tree, at depths whose width can encode it.
    for d in (1, 7, 9, 31, 33, 63):
        # Build a signature that is otherwise valid for index 2**d (the climb uses the
        # bits as given), so deleting the range check flips the result to accept.
        width = (min(d, 64) + 7) // 8
        if (1 << d) >= (1 << (8 * width)):
            continue
        v = make_stateful(d, 1 << d)
        add(f'reject-range-d{d}', 'index equal to 2**depth: otherwise valid, rejected only by the range check',
            ['leaf_index range check'], v['msg'], v['sig'], v['ctx'], v['pubkey'])
    # Digit sum: chains consistent with a digest whose digits do not sum to 240.
    for d in (1, 16):
        v = make_stateful(d, 0, want_sum=False)
        add(f'reject-sum-d{d}', 'counter whose digits sum to something other than 240, chains otherwise consistent',
            ['sum == 240'], v['msg'], v['sig'], v['ctx'], v['pubkey'])
    # Context length.
    for n in (0, 21, 255):
        ctx = rb(n)
        v = make_stateful(4, 3, ctx=ctx)
        add(f'valid-ctx{n}', 'valid signature with a context of this length', ['context binding'], v['msg'], v['sig'], ctx, v['pubkey'])
    ctx = rb(256)
    v = make_stateful(4, 3, ctx=ctx, ctx_len_byte=0)
    add('reject-ctx256', 'context of 256 bytes, signature built as a verifier without the length check would hash it (length byte 0)',
        ['ctx.size() > 255'], v['msg'], v['sig'], ctx, v['pubkey'])
    # Length checks around one valid signature.
    base = make_stateful(5, 9)
    s = base['sig']
    add('reject-len-plus1', 'valid signature with one extra trailing byte', ['exact length check'], base['msg'], s + b'\x00', b'', base['pubkey'])
    add('reject-len-minus1', 'valid signature with its last byte removed', ['exact length check'], base['msg'], s[:-1], b'', base['pubkey'])
    add('reject-empty', 'empty signature', ['empty check'], base['msg'], b'', b'', base['pubkey'])
    add('reject-pk47', 'public key one byte short', ['pubkey size'], base['msg'], s, b'', base['pubkey'][:47])
    add('reject-pk49', 'public key one byte long', ['pubkey size'], base['msg'], s, b'', base['pubkey'] + b'\x00')
    add('reject-indicator-other', 'valid depth-5 signature relabelled as depth 6 by its indicator byte',
        ['indicator/length coupling'], base['msg'], bytes([s[0] - 1]) + s[1:], b'', base['pubkey'])
    return out


if __name__ == '__main__':
    rows = []
    for v in vectors():
        res = verify(v['msg'], v['sig'], v['ctx'], v['pubkey'])
        rows.append({
            'format': 'shrincs-vector/1', 'id': 'TVS-000049/' + v['id'], 'function': 'shrincs_verify',
            'purpose': v['purpose'], 'mutants_killed': [k for k in v['kills'] if k],
            'input': {'message': v['msg'].hex(), 'signature': v['sig'].hex(), 'ctx': v['ctx'].hex(), 'pubkey': v['pubkey'].hex()},
            'expected': {'valid': res}})
    with open(sys.argv[1] if len(sys.argv) > 1 else 'vectors.jsonl', 'w') as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + '\n')
    print(len(rows), sum(r['expected']['valid'] for r in rows), 'valid')
