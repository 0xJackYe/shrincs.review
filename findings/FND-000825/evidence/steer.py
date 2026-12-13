# Written for FND-000825. Shows that if the XOF that replaces PRF_msg_sl (SHRINCS.md R1 L1228-1229)
# does not absorb the message, a signer in the deterministic variant (opt_rand = pk_seed, L1092,
# L2862-2863) that grinds randomizers for hypertree pruning lets a chosen-message adversary predict,
# and so choose, the FORS instance and FORS indices of every signature it requests.
# H_msg_sl and slh_dsa_digest_message follow R1 L1169-1172 and L2803-2817. Standard library only.
# Keys are random test values generated here and never leave this script.
import hashlib, hmac, os, collections

FORS_DIGEST_SIZE, TREE_BYTES, LEAF_BYTES, TREE_BITS, LEAF_BITS = 17, 5, 2, 36, 9
G = 4  # pruning: keep 2^(45-G) of the 2^45 FORS instances (here: tree_index divisible by 2^G)

def sha(b): return hashlib.sha256(b).digest()
def H_msg_sl(R, pk_seed, sl_root, M): return sha(R + pk_seed + sha(R + pk_seed + sl_root + M) + bytes(4))
def digest_message(R, pk_seed, sl_root, M):
    d = H_msg_sl(R, pk_seed, sl_root, M)
    fors = d[:FORS_DIGEST_SIZE]
    tree = int.from_bytes(d[17:22], 'big') % 2**TREE_BITS
    leaf = int.from_bytes(d[22:24], 'big') % 2**LEAF_BITS
    return fors, tree, leaf
def kept(tree): return tree % 2**G == 0

def xof_blocks(key, data):  # MGF1-SHA-256 style stream of 16-byte randomizers, keyed through HMAC
    j = 0
    while True:
        yield hmac.new(key, data + j.to_bytes(4, 'big'), hashlib.sha256).digest()[:16]
        j += 1

sk_prf, pk_seed, sl_root = os.urandom(16), os.urandom(16), os.urandom(16)
ctx = b''
def wrap(m): return bytes([0, len(ctx)]) + ctx + m  # contextualized message, as slh_dsa_sign builds it

def sign_select(M, absorb_message):
    opt_rand = pk_seed  # deterministic variant
    stream = xof_blocks(sk_prf, opt_rand + (wrap(M) if absorb_message else b''))
    for R in stream:
        fors, tree, leaf = digest_message(R, pk_seed, sl_root, wrap(M))
        if kept(tree):
            return R, tree, leaf, fors

for absorb in (False, True):
    # 1. The adversary asks for signatures on 1024 random messages and records the randomizers
    #    (R is the first 16 bytes of every signature).
    observed = []
    for _ in range(1024):
        M = os.urandom(32)
        observed.append((M, sign_select(M, absorb)[0]))
    seen = collections.Counter(R for _, R in observed)
    # The first randomizer of the stream is the R that the signer used for every observed
    # message whose digest under that R is kept (first hit). Test each candidate against that.
    def is_first(R):
        return all(Ri == R for (M, Ri) in observed if kept(digest_message(R, pk_seed, sl_root, wrap(M))[1]))
    firsts = [R for R in seen if is_first(R)]
    R_guess = max(firsts, key=lambda R: seen[R]) if firsts else seen.most_common(1)[0][0]
    count = seen[R_guess]
    # 2. Steering: for chosen messages, predict instance and FORS digest from R_guess alone,
    #    keeping only messages whose prediction lands in the kept set (2^G tries each).
    hits = tries = 0
    for _ in range(40):
        while True:
            M = os.urandom(32)
            f, t, l = digest_message(R_guess, pk_seed, sl_root, wrap(M))
            if kept(t): break
        R, tree, leaf, fors = sign_select(M, absorb)
        tries += 1
        hits += (R, tree, leaf, fors) == (R_guess, t, l, f)
    print(f"XOF absorbs message: {absorb!s:5}  distinct R in 1024 signatures: {len(seen):4d}  "
          f"R_1 identified: {bool(firsts)!s:5} (seen {count:2d}x)  signer's choice predicted exactly: {hits}/{tries}")
