"""Vector generator for TASK-000443 (fxmss_node), TASK-000444 (fxmss_sign) and TASK-000445 (fxmss_pubkey_from_sig).

Runs the R1 reference (impl/shrincs.py, the blob gen2.py cites, 414ed01c at 4a01ad55) on each input and records what
it does. Written for a network-off sandbox; run it from the directory that holds impl/ (python3 gen3b.py > gen3b.out).
Output, in order: JSON Lines between ==BEGIN <task>== / ==END <task>== markers for 443, 444 and 445; one input line per
vector the wallet or node harness can be given (==BEGIN probes==): <id>|<op>|<args...>; then the R1 self-checks
(==BEGIN checks==), one JSON object.

Where R1 stops on an entry assertion but an implementation without that check would go on, the row also carries
observed.r1_unchecked: R1's own function body run with the entry assertions left out (node_nochk / sign_nochk below).
It is a comparison value for such an implementation, not a spec value.

Cost in CPython: most vectors take milliseconds. Slow ones, seconds each: 443-u255-root and 444-u255-l0-i0 (255-256
WOTS+C leaves each), 444-err-forced-u3 and 444-b64-imax-forced (all 2**16 grinding counters), and the one full
shrincs_keygen in the checks (its 512-leaf XMSS tree). No vector needs a full keygen.
"""
import json, os, sys, traceback
sys.setrecursionlimit(1000)  # the depth-255 tree nests about 270 frames; no vector here recurses without bound
sys.path.insert(0, "impl")
import shrincs as S

H = lambda b: b.hex()
out = {"443": [], "444": [], "445": [], "probes": []}
RAW = {}  # vector id -> its byte result (or None), so later vectors can reuse a signature


def where(tb):
    name = "impl/shrincs.py" if os.path.basename(tb.filename) == "shrincs.py" else os.path.basename(tb.filename)
    return "%s:%d" % (name, tb.lineno)


def run(fn):
    try:
        r = fn()
    except AssertionError:
        tb = traceback.extract_tb(sys.exc_info()[2])[-1]
        return {"result": "AssertionError", "at": where(tb)}, None
    except RecursionError:
        return {"result": "RecursionError"}, None
    except Exception as e:  # recorded, not hidden
        tb = traceback.extract_tb(sys.exc_info()[2])[-1]
        return {"result": type(e).__name__, "detail": str(e)[:120], "at": where(tb)}, None
    if r is None:
        return {"result": "None"}, None
    if isinstance(r, S.Err):
        return {"result": "Err", "error": type(r.error).__name__}, r
    if isinstance(r, (bytes, bytearray)):
        return {"result": "bytes", "len": len(r), "hex": H(r)}, bytes(r)
    return {"result": repr(r)[:200]}, r


def add(task, vid, op, inp, expected, reason, fn, probe=None, extra=None, unchecked=None):
    obs, raw = run(fn)
    if extra and isinstance(raw, bytes):
        obs.update(extra(raw))
    row = {"format": "shrincs-vector/1", "id": vid, "task": task, "op": op, "input": inp,
           "expected": expected, "reason": reason, "observed": {"reference": obs}}
    if unchecked is not None:
        u, _ = run(unchecked)
        u["what"] = "R1 body with the entry assertions skipped (gen3b.py node_nochk/sign_nochk); not a spec value"
        row["observed"]["r1_unchecked"] = u
    out[task].append(row)
    RAW[vid] = raw
    for p in ([probe] if isinstance(probe, str) else probe or []):
        out["probes"].append(vid + "|" + p)
    return raw


def forced(fn):
    """Run fn with WOTS_C_CONSTANT_SUM above the largest possible sum, 32 * 15 = 480, then restore it."""
    def call():
        old = S.WOTS_C_CONSTANT_SUM
        S.WOTS_C_CONSTANT_SUM = 481
        try:
            return fn()
        finally:
            S.WOTS_C_CONSTANT_SUM = old
    return call


def got(vid):  # an earlier vector's byte result, or None
    r = RAW.get(vid)
    return r if isinstance(r, bytes) else None


def sl(s, *a):  # a slice that passes None through
    return None if s is None else s[slice(*a)]


def j(*parts):  # a concatenation that passes None through
    return None if any(p is None for p in parts) else b"".join(parts)


def flip(s):  # the last byte with its low bit flipped
    return None if s is None else s[:-1] + bytes([s[-1] ^ 1])


SEED = bytes(range(48))
SK, PK = SEED[0:16], SEED[32:48]  # pk_seed 202122..2f, as in TVS-000003..6
DIG = bytes(range(32))            # TVS-000005's digest: lowest counters 1 at (254, 1), 17 at (0, 0), 71 at (255, 0)
SIB = bytes(range(0x40, 0x50))    # a stand-in authentication node
U, B = S.FXMSS_SHAPE_UNBALANCED, S.FXMSS_SHAPE_BALANCED
WSIZE = 2 + S.WOTS_C_CHAINS_SIZE  # 514, the WOTS+C part of an FXMSS signature
ENTRY = "SHRINCS.md:512-518 (entry assertions are normative for callers; an implementation need not check them at run time)"
TOOL = "SHRINCS.md:494-495 (UInt8 is [0, 2**8), UInt64 is [0, 2**64)); Python-only: the node and wallet types cannot hold this value"
INERT = "SHRINCS.md:486-488 (annotations are inert in R1)"


def node_nochk(i, h, shape, depth, sk=SK, pk=PK):
    """impl/shrincs.py:1239-1258, the body of fxmss_node, with its entry assertions (:1231-1237) left out."""
    if S.FXMSS_HEIGHT - h == depth or (shape == U and i == 1):
        return S.wots_c_pubkey_gen(sk, pk, h, i, shape, depth)
    left = node_nochk(i << 1, h - 1, shape, depth, sk, pk)
    right = node_nochk((i << 1) + 1, h - 1, shape, depth, sk, pk)
    return S.H(pk, S.FxmssTree(h, i), left + right)


def sign_nochk(i, h, shape, depth, dig=DIG):
    """impl/shrincs.py:1299-1316, the body of fxmss_sign, with its entry assertions (:1289-1297) left out."""
    sig = S.wots_c_sign(dig, SK, PK, h, i, shape, depth)
    if isinstance(sig, S.Err):
        return sig
    return sig + b"".join(node_nochk((i >> lv) ^ 1, h + lv, shape, depth) for lv in range(S.FXMSS_HEIGHT - h))


# ============ TASK-000443: fxmss_node (impl/shrincs.py:1206-1258, assertions :1231, :1232, :1233, :1235, :1237) ============
R1231 = "impl/shrincs.py:1231; SHRINCS.md:2337-2338, :2354, :2204-2208 (tree_shape is FXMSS_SHAPE_UNBALANCED = 0 or FXMSS_SHAPE_BALANCED = 1; 2..255 are reserved)"
R1232 = "impl/shrincs.py:1232; SHRINCS.md:2335, :2355 (the node depth, FXMSS_HEIGHT - node_height, is at most tree_depth)"
R1233 = "impl/shrincs.py:1233; SHRINCS.md:2334, :2356 (node_index is below 2**(FXMSS_HEIGHT - node_height))"
R1235 = "impl/shrincs.py:1234-1235; SHRINCS.md:2357-2358, :2272, :2312 (a balanced tree_depth is at most FXMSS_INDEX_BITS = 64)"
R1237 = "impl/shrincs.py:1236-1237; SHRINCS.md:2359-2360 (an unbalanced node index is 0 or 1)"
LEAF = "impl/shrincs.py:1241-1245; SHRINCS.md:2364-2368 (a node at depth tree_depth, or an unbalanced right child, is a WOTS+C leaf)"
INNER = "impl/shrincs.py:1247-1258; SHRINCS.md:2370-2381 (an inner node hashes its two children)"
RKEY = "impl/shrincs.py:1726 (shrincs_keygen's call, the root); SHRINCS.md:3063"


def XN(vid, i, h, shape, depth, expected, reason, probe=True, sk=SK, pk=PK, unchecked=None):
    return add("443", vid, "fxmss_node",
               {"sk_seed": H(sk), "node_index": i, "node_height": h, "pk_seed": H(pk), "tree_shape": shape,
                "tree_depth": depth}, expected, reason, lambda: S.fxmss_node(sk, i, h, pk, shape, depth),
               probe=("fxmssnode|%s|%s|%d|%d|%d|%d" % (H(sk), H(pk), i, h, shape, depth)) if probe else None,
               unchecked=unchecked)

# (a) :1231 tree_shape (the wallet's shape is a bool and the node has no fxmss_node: no probes)
XN("443-shape2", 0, 255, 2, 3, "AssertionError at :1231 (2, the first reserved shape, just outside)", R1231 + "; " + ENTRY, probe=False)
XN("443-shape255", 0, 255, 255, 3, "AssertionError at :1231 (the largest UInt8 shape)", R1231, probe=False)
XN("443-shape256", 0, 255, 256, 3, "AssertionError at :1231, not :44 (out of UInt8; the shape check runs before any address is built)",
   R1231 + "; " + TOOL, probe=False)
# (b) :1232 node depth at most tree_depth
XN("443-u3-h251-i0", 0, 251, U, 3, "AssertionError at :1232 (node depth 4 > tree_depth 3, just outside)", R1232 + "; " + ENTRY)
XN("443-b3-h251-i0", 0, 251, B, 3, "AssertionError at :1232 (balanced, node depth 4 > 3)", R1232,
   probe=False)  # no probe: without :1232 a balanced subtree never reaches a leaf (see notes)
XN("443-u3-h252-i0", 0, 252, U, 3, "16 bytes: the bottom-left leaf, wots_c_pubkey_gen(sk, pk, 252, 0, 0, 3) (node depth 3 == tree_depth, just inside)",
   R1232 + "; " + LEAF)
XN("443-u255-h0-i0", 0, 0, U, 255, "16 bytes: leaf (0, 0), the deepest position (node depth 255 == tree_depth 255, the largest UInt8; just inside)",
   R1232 + "; " + LEAF)
XN("443-u255-hneg1", 0, -1, U, 255, "AssertionError at :1232 (node depth 256 > 255; node_height -1 is out of UInt8)", R1232 + "; " + TOOL, probe=False)
XN("443-d0-u", 0, 255, U, 0, "16 bytes: at depth 0 the root is itself a WOTS+C leaf, wots_c_pubkey_gen(sk, pk, 255, 0, 0, 0); "
   "no entry assertion rejects depth 0 (shrincs_keygen does, :1716-1717)", R1232 + "; " + LEAF + "; SHRINCS.md:2313-2315 (a depth-0 tree has no stateful signatures)")
XN("443-d0-b", 0, 255, B, 0, "16 bytes: wots_c_pubkey_gen(sk, pk, 255, 0, 1, 0); differs from 443-d0-u through the shape byte of the WotsCPrf address (:347-352)",
   R1232 + "; SHRINCS.md:2313-2315, :2306")
# (c) :1233 node_index below 2**(node depth)
XN("443-u3-h255-i1", 1, 255, U, 3, "AssertionError at :1233 (one node at the root height; :1233 fires before :1237, which index 1 would pass)",
   R1233, unchecked=lambda: node_nochk(1, 255, U, 3))
XN("443-b3-h255-i1", 1, 255, B, 3, "AssertionError at :1233 (one node at the root height)", R1233, unchecked=lambda: node_nochk(1, 255, B, 3))
XN("443-b3-h252-i8", 8, 252, B, 3, "AssertionError at :1233 (8 == 2**3, just outside)", R1233, unchecked=lambda: node_nochk(8, 252, B, 3))
XN("443-b3-h252-i7", 7, 252, B, 3, "16 bytes: the last leaf, wots_c_pubkey_gen(sk, pk, 252, 7, 1, 3) (7 == 2**3 - 1, just inside)", R1233 + "; " + LEAF)
XN("443-u3-h254-i2", 2, 254, U, 3, "AssertionError at :1233 (2 == 2**1, just outside; fires before :1237)", R1233,
   unchecked=lambda: node_nochk(2, 254, U, 3))
XN("443-u3-h254-i1", 1, 254, U, 3, "16 bytes: the shallowest unbalanced leaf, wots_c_pubkey_gen(sk, pk, 254, 1, 0, 3) (1 == 2**1 - 1, just inside)",
   R1233 + "; " + LEAF)
XN("443-b64-h191-i2p64", 2**64, 191, B, 64, "AssertionError at :1233 (2**64 at node depth 64; out of UInt64, caught by :1233)", R1233 + "; " + TOOL, probe=False)
XN("443-b64-h191-imax", 2**64 - 1, 191, B, 64, "16 bytes: the last leaf of a depth-64 balanced tree, wots_c_pubkey_gen(sk, pk, 191, 2**64 - 1, 1, 64) "
   "(just inside :1233 and :1235)", R1233 + "; " + R1235 + "; " + LEAF)
XN("443-b64-h192-ilast", 2**63 - 1, 192, B, 64, "16 bytes: H over the last two leaves (2**64 - 2, 2**64 - 1) at address FxmssTree(192, 2**63 - 1)",
   R1233 + "; " + INNER)
# (d) :1235 balanced tree_depth at most 64
XN("443-b65-h190-i0", 0, 190, B, 65, "AssertionError at :1235 (balanced depth 65 > 64, just outside; :1232 and :1233 pass)", R1235,
   unchecked=lambda: S.wots_c_pubkey_gen(SK, PK, 190, 0, B, 65))
XN("443-b65-root", 0, 255, B, 65, "AssertionError at :1235 (before any of the 2**65 leaves is computed)", R1235,
   probe=False)  # no probe: an implementation without :1235 would compute 2**65 leaves
XN("443-b255-root", 0, 255, B, 255, "AssertionError at :1235 (the largest UInt8 depth)", R1235, probe=False)  # no probe: same reason
XN("443-u65-h190-i1", 1, 190, U, 65, "16 bytes: :1235 binds only the balanced shape; the unbalanced leaf at depth 65, wots_c_pubkey_gen(sk, pk, 190, 1, 0, 65)",
   R1235 + "; " + LEAF)
# (e) :1237 unbalanced index 0 or 1
XN("443-u3-h253-i2", 2, 253, U, 3, "AssertionError at :1237 (2 < 2**2 passes :1233; just outside {0, 1})", R1237, unchecked=lambda: node_nochk(2, 253, U, 3))
XN("443-u3-h253-i3", 3, 253, U, 3, "AssertionError at :1237", R1237, unchecked=lambda: node_nochk(3, 253, U, 3))
XN("443-u3-h253-i1", 1, 253, U, 3, "16 bytes: a right child on the spine is a leaf, wots_c_pubkey_gen(sk, pk, 253, 1, 0, 3) (just inside)", R1237 + "; " + LEAF)
XN("443-u3-h253-i0", 0, 253, U, 3, "16 bytes: a spine node, H(pk, FxmssTree(253, 0), leaf (252, 0) + leaf (252, 1)) (just inside; see checks)", R1237 + "; " + INNER)
XN("443-u255-h190-i2p64", 2**64, 190, U, 255, "AssertionError at :1237 (2**64 < 2**65 passes :1233; out of UInt64, caught by :1237)", R1237 + "; " + TOOL, probe=False)
XN("443-u255-h190-i1", 1, 190, U, 255, "16 bytes: the unbalanced leaf at depth 65, deeper than FXMSS_INDEX_BITS", R1237 + "; " + LEAF)
XN("443-u3-h253-ineg1", -1, 253, U, 3, "AssertionError at :1237 (-1 passes :1233, which has no lower bound)", R1237 + "; " + TOOL, probe=False)
# roots, as shrincs_keygen computes them
XN("443-u3-root", 0, 255, U, 3, "16 bytes: sf_root of shrincs_keygen(SEED, 0003) (4 leaves; see checks)", RKEY)
XN("443-b1-root", 0, 255, B, 1, "16 bytes: sf_root for structure 0101 (2 leaves)", RKEY)
XN("443-b3-root", 0, 255, B, 3, "16 bytes: sf_root for structure 0103 (8 leaves)", RKEY)
XN("443-u255-root", 0, 255, U, 255, "16 bytes: sf_root for structure 00ff (256 leaves, 256 nested calls; slow, about 1-3 s)", RKEY + "; " + R1232)
# out of type: where R1 stops when no entry assertion applies
XN("443-h256", 0, 256, U, 3, "AssertionError at :1233, raised in the recursive call for the right child (1, 255): the top call passes all five "
   "assertions (node depth -1; 0 < 2**-1), and its left child (0, 255) computes the real root first", TOOL, probe=False)
XN("443-depth256-h0-i0", 0, 0, U, 256, "AssertionError at :44: (0, 0) is not a leaf at depth 256, so it recurses to height -1, whose leaf address "
   "cannot encode the height", TOOL, probe=False)
XN("443-depth256-h0-i1", 1, 0, U, 256, "16 bytes, no check fires: depth 256 fits the WotsCPrf word, (0 << 24) + (256 << 16) == (1 << 24) + (0 << 16), "
   "so the result equals wots_c_pubkey_gen(sk, pk, 0, 1, 1, 0) (see checks)", "impl/shrincs.py:347-352; " + TOOL, probe=False)
XN("443-b3-h252-ineg1", -1, 252, B, 3, "AssertionError at :44 (to_bytes of index -1 in the leaf's PRF address; :1233 has no lower bound and :1237 "
   "binds only the unbalanced shape)", TOOL, probe=False)
XN("443-pkseed-15", 1, 254, U, 3, "16 bytes: no length check in R1 (pk_seed is Bytes[16])", INERT + "; Python-only", probe=False, pk=PK[:15])

# ============ TASK-000444: fxmss_sign (impl/shrincs.py:1260-1316, assertions :1289, :1290, :1291, :1293, :1295, :1297; Err :1305) ============
R1289 = "impl/shrincs.py:1289; SHRINCS.md:2400-2401, :2418 (tree_shape is 0 or 1)"
R1290 = "impl/shrincs.py:1290; SHRINCS.md:2398, :2419 (FXMSS_HEIGHT - tree_depth <= leaf_height < FXMSS_HEIGHT: a leaf depth from 1 to tree_depth)"
R1291 = "impl/shrincs.py:1291; SHRINCS.md:2396-2397, :2420 (leaf_index below 2**(leaf depth))"
R1293 = "impl/shrincs.py:1292-1293; SHRINCS.md:2421-2422 (a balanced tree_depth is at most FXMSS_INDEX_BITS = 64)"
R1295 = "impl/shrincs.py:1294-1295; SHRINCS.md:2423-2424 (an unbalanced leaf_index is 0 or 1)"
R1297 = "impl/shrincs.py:1296-1297; SHRINCS.md:2425-2426 (the position is a leaf: at depth tree_depth, or an unbalanced right child)"
ROUT = ("impl/shrincs.py:1284-1285, :1299-1316; SHRINCS.md:2403-2404, :434-435 (2 + 16 * (WOTS_C_CHAIN_COUNT + FXMSS_HEIGHT - leaf_height) bytes, "
        "from FXMSS_SIGNATURE_SIZE_MIN = 530 to FXMSS_SIGNATURE_SIZE_MAX = 4594)")
RERR = "impl/shrincs.py:1301-1305, :944-946, :880; SHRINCS.md:2449-2450, :3343-3354"
SIGX = lambda r: {"counter": int.from_bytes(r[:2], "big"), "auth_nodes": (len(r) - WSIZE) // 16}


def XS(vid, i, h, shape, depth, expected, reason, probe=True, dig=DIG, force=False, unchecked=None):
    inp = {"message_digest": H(dig), "sk_seed": H(SK), "leaf_index": i, "leaf_height": h, "pk_seed": H(PK),
           "tree_shape": shape, "tree_depth": depth}
    fn = lambda: S.fxmss_sign(dig, SK, i, h, PK, shape, depth)
    if force:
        inp["WOTS_C_CONSTANT_SUM"] = 481
        fn = forced(fn)
    return add("444", vid, "fxmss_sign", inp, expected, reason, fn,
               probe=("fxmsssign|%s|%s|%s|%d|%d|%d|%d" % (H(dig), H(SK), H(PK), i, h, shape, depth)) if probe else None,
               extra=SIGX, unchecked=unchecked)

# inside (their outputs are reused by TASK-000445)
XS("444-u3-l254-i1", 1, 254, U, 3, "530 bytes = FXMSS_SIGNATURE_SIZE_MIN: counter 0x0001 (the lowest counter at (254, 1), TVS-000005 437-ok-h254-i1), "
   "32 chain nodes, 1 auth node (leaf_height 254, just inside the upper bound of :1290)", ROUT + "; " + R1290)
XS("444-u3-l253-i1", 1, 253, U, 3, "546 bytes: 2 auth nodes", ROUT)
XS("444-u3-l252-i0", 0, 252, U, 3, "562 bytes: 3 auth nodes (leaf depth 3 == tree_depth, just inside the lower bound of :1290; see checks)", ROUT + "; " + R1290)
XS("444-u3-l252-i1", 1, 252, U, 3, "562 bytes: the bottom-right leaf, 3 auth nodes", ROUT + "; " + R1297)
XS("444-b1-l254-i0", 0, 254, B, 1, "530 bytes: balanced depth 1, the smallest tree", ROUT)
XS("444-b3-l252-i7", 7, 252, B, 3, "562 bytes: 3 auth nodes (7 == 2**3 - 1, just inside :1291)", ROUT + "; " + R1291)
XS("444-u255-l0-i0", 0, 0, U, 255, "4594 bytes = FXMSS_SIGNATURE_SIZE_MAX: counter 0x0011 (the lowest counter at (0, 0), TVS-000005 437-ok-h0-i0), "
   "255 auth nodes (tree_depth 255 = FXMSS_HEIGHT, just inside :1290); slow, about 1-3 s", ROUT + "; " + R1290)
# the Err path, forced (the real constant makes it practically unreachable)
XS("444-err-forced-u3", 1, 254, U, 3, "Err(WotsCGrindExhausted), returned at :1305 after all 2**16 counters (WOTS_C_CONSTANT_SUM set to 481, above the "
   "largest sum 32 * 15 = 480, for this call only); no auth node is computed; slow, a few seconds", RERR, probe=False, force=True)
XS("444-b64-imax-forced", 2**64 - 1, 191, B, 64, "Err(WotsCGrindExhausted) at :1305, so all six entry assertions pass at balanced depth 64 (the largest "
   ":1293 allows) and leaf_index 2**64 - 1 (the largest :1291 allows at depth 64, and above the 2**32 the docstring states, :1277-1278); the "
   "2**64 - 1 leaf auth path is never reached; constant forced as in 444-err-forced-u3; slow, a few seconds",
   R1291 + "; " + R1293 + "; " + RERR, probe=False, force=True)
# :1289 tree_shape
XS("444-shape2", 1, 254, 2, 3, "AssertionError at :1289 (2, just outside)", R1289 + "; " + ENTRY, probe=False)
XS("444-shape255", 1, 254, 255, 3, "AssertionError at :1289", R1289, probe=False)
XS("444-shape256", 1, 254, 256, 3, "AssertionError at :1289, not :44 (out of UInt8)", R1289 + "; " + TOOL, probe=False)
# :1290 leaf depth in [1, tree_depth]
XS("444-u3-l255-i0", 0, 255, U, 3, "AssertionError at :1290 (leaf_height 255 is the root: leaf_height < FXMSS_HEIGHT fails, just outside)", R1290,
   unchecked=lambda: sign_nochk(0, 255, U, 3))
XS("444-u0-l255-i0", 0, 255, U, 0, "AssertionError at :1290 (depth 0: 255 <= 255 holds, 255 < 255 fails)", R1290 + "; SHRINCS.md:2313-2315",
   unchecked=lambda: sign_nochk(0, 255, U, 0))
XS("444-b0-l255-i0", 0, 255, B, 0, "AssertionError at :1290 (as 444-u0-l255-i0, balanced)", R1290 + "; SHRINCS.md:2313-2315",
   unchecked=lambda: sign_nochk(0, 255, B, 0))
XS("444-u3-l251-i0", 0, 251, U, 3, "AssertionError at :1290 (leaf depth 4 > tree_depth 3, just outside the lower bound)", R1290,
   unchecked=lambda: sign_nochk(0, 251, U, 3))
XS("444-u3-l256-i1", 1, 256, U, 3, "AssertionError at :1290 (256 < 255 fails; leaf_height out of UInt8)", R1290 + "; " + TOOL, probe=False)
XS("444-u255-lneg1-i0", 0, -1, U, 255, "AssertionError at :1290 (0 <= -1 fails; leaf_height out of UInt8)", R1290 + "; " + TOOL, probe=False)
# :1291 leaf_index below 2**(leaf depth)
XS("444-u3-l254-i2", 2, 254, U, 3, "AssertionError at :1291 (2 == 2**1, just outside; fires before :1295)", R1291, unchecked=lambda: sign_nochk(2, 254, U, 3))
XS("444-b3-l252-i8", 8, 252, B, 3, "AssertionError at :1291 (8 == 2**3, just outside)", R1291, unchecked=lambda: sign_nochk(8, 252, B, 3))
XS("444-b32-l223-i2p32", 2**32, 223, B, 32, "AssertionError at :1291 (2**32 at leaf depth 32; the docstring's 'less than 2**32', :1277-1278, "
   "coincides with :1291 only at this depth)", R1291, probe=False)  # no probe: without :1291 the auth path is 2**32 - 1 leaves
XS("444-b64-l191-i2p64", 2**64, 191, B, 64, "AssertionError at :1291 (2**64 at leaf depth 64; out of UInt64, caught by :1291)", R1291 + "; " + TOOL, probe=False)
# :1293 balanced tree_depth at most 64
XS("444-b65-l190-i0", 0, 190, B, 65, "AssertionError at :1293 (balanced depth 65 > 64, just outside; :1290 and :1291 pass)", R1293,
   probe=False)  # no probe: without :1293 the auth path is 2**65 - 1 leaves
XS("444-b255-l0-i0", 0, 0, B, 255, "AssertionError at :1293 (the largest UInt8 depth)", R1293, probe=False)  # no probe: same reason
# :1295 unbalanced leaf_index 0 or 1
XS("444-u3-l253-i2", 2, 253, U, 3, "AssertionError at :1295 (2 < 2**2 passes :1291; just outside {0, 1})", R1295, unchecked=lambda: sign_nochk(2, 253, U, 3))
XS("444-u3-l252-i3", 3, 252, U, 3, "AssertionError at :1295 (a bottom-level position outside the unbalanced tree; :1297 would pass, leaf depth 3 == tree_depth)",
   R1295, unchecked=lambda: sign_nochk(3, 252, U, 3))
XS("444-u255-l190-i2p64", 2**64, 190, U, 255, "AssertionError at :1295 (2**64 < 2**65 passes :1291; out of UInt64, caught by :1295)", R1295 + "; " + TOOL, probe=False)
# :1297 the position is a leaf
XS("444-u3-l253-i0", 0, 253, U, 3, "AssertionError at :1297 (a spine node, not a leaf, just outside)", R1297, unchecked=lambda: sign_nochk(0, 253, U, 3))
XS("444-u3-l254-i0", 0, 254, U, 3, "AssertionError at :1297 (the spine node at depth 1)", R1297, unchecked=lambda: sign_nochk(0, 254, U, 3))
XS("444-b3-l253-i1", 1, 253, B, 3, "AssertionError at :1297 (an inner node; the index-1 exemption is for the unbalanced shape only)", R1297,
   unchecked=lambda: sign_nochk(1, 253, B, 3))
# out of type: where R1 stops when every entry assertion passes
XS("444-u256-l0-i1", 1, 0, U, 256, "AssertionError at :44: all six entry assertions pass (255 - 256 <= 0; unbalanced index 1), the WOTS+C part is "
   "made, and the first auth node, fxmss_node(.., 0, 0, .., 0, 256), recurses to height -1, whose leaf address cannot encode the height",
   "impl/shrincs.py:1308-1314; " + TOOL, probe=False)
XS("444-b3-l252-ineg1", -1, 252, B, 3, "AssertionError at :44 (to_bytes of index -1 in the grinding address, the first hash of "
   "wots_c_grind_to_constant_sum; :1291 has no lower bound and :1295 binds only the unbalanced shape)", TOOL, probe=False)
XS("444-digest-31", 1, 254, U, 3, "530 bytes: no length check in R1 (message_digest is Bytes[32]); H_grind hashes the 31 bytes given",
   INERT + "; Python-only (the wallet takes &[u8; 32]; the node has no signer)", probe=False, dig=DIG[:31])

# ============ TASK-000445: fxmss_pubkey_from_sig (impl/shrincs.py:1318-1369, assertion :1347; None :1356-1357) ============
R1347 = ("impl/shrincs.py:1346-1347; SHRINCS.md:2463-2465, :2484-2485 (len(signature) == 2 + WOTS_C_CHAINS_SIZE + 16 * (FXMSS_HEIGHT - leaf_height))")
RIDX = "impl/shrincs.py:1341-1342; SHRINCS.md:2471-2472 (defined for every leaf_index; shrincs_verify range-checks it first, impl/shrincs.py:1949-1951)"
RNONE = "impl/shrincs.py:1353-1357, :983-988; SHRINCS.md:2491-2495"
RROOT = "impl/shrincs.py:1349-1369; SHRINCS.md:2487-2507"


def XP(vid, i, h, sig, expected, reason, probe=True, dig=DIG, pk=PK):
    if sig is None:
        out["445"].append({"format": "shrincs-vector/1", "id": vid, "task": "445", "op": "fxmss_pubkey_from_sig",
                           "skipped": "the signature this vector reuses was not produced (see the 444 rows)"})
        return None
    inp = {"leaf_index": i, "leaf_height": h, "signature": H(sig), "signature_len": len(sig), "message_digest": H(dig), "pk_seed": H(pk)}
    return add("445", vid, "fxmss_pubkey_from_sig", inp, expected, reason, lambda: S.fxmss_pubkey_from_sig(i, h, sig, dig, pk),
               probe=("fxmsspk|%d|%d|%s|%s|%s" % (i, h, H(sig), H(dig), H(pk))) if probe else None)


s254, s253, s252 = got("444-u3-l254-i1"), got("444-u3-l253-i1"), got("444-u3-l252-i0")
sb1, sb3, s0, s31 = got("444-b1-l254-i0"), got("444-b3-l252-i7"), got("444-u255-l0-i0"), got("444-digest-31")
w = S.wots_c_sign(DIG, SK, PK, 255, 0, U, 0)                # a depth-0 "signature": the WOTS+C part alone, 514 bytes
w255 = w if isinstance(w, bytes) else None
w = S.wots_c_sign(DIG, SK, PK, 254, 2, U, 1)                # a WOTS+C signature at (254, 2), out of range at depth 1
w2 = j(w, SIB) if isinstance(w, bytes) else None
w = S.wots_c_sign(DIG, SK, PK, 254, 2**64 - 1, U, 1)        # and at (254, 2**64 - 1)
wmax = j(w, SIB) if isinstance(w, bytes) else None

# inside: the length :1347 requires, signatures from TASK-000444
XP("445-u3-l254-i1", 1, 254, s254, "16 bytes: the U3 root (443-u3-root); 530 bytes is exactly the length :1347 requires at leaf_height 254", R1347 + "; " + RROOT)
XP("445-u3-l253-i1", 1, 253, s253, "16 bytes: the U3 root (546 bytes, exact at leaf_height 253)", R1347 + "; " + RROOT)
XP("445-u3-l252-i0", 0, 252, s252, "16 bytes: the U3 root (562 bytes)", R1347 + "; " + RROOT)
XP("445-b1-l254-i0", 0, 254, sb1, "16 bytes: the B1 root (443-b1-root)", R1347 + "; " + RROOT)
XP("445-b3-l252-i7", 7, 252, sb3, "16 bytes: the B3 root (443-b3-root)", R1347 + "; " + RROOT)
XP("445-u255-l0-i0", 0, 0, s0, "16 bytes: the U255 root (443-u255-root); 4594 bytes = FXMSS_SIGNATURE_SIZE_MAX", R1347 + "; " + RROOT)
XP("445-l255-514", 0, 255, w255, "16 bytes: the depth-0 root of 443-d0-u. :1347 asks for 514 bytes at leaf_height 255 (no auth node), below the "
   "Bytes[530:4594] annotation, and nothing else checks it. Input: wots_c_sign(digest, sk, pk, 255, 0, 0, 0), counter 0x0047 (TVS-000005 437-ok-h255-i0)",
   R1347 + "; impl/shrincs.py:1321; SHRINCS.md:2480 (annotation), :2313-2315")
# leaf_index: no check in the function
XP("445-l254-i2", 2, 254, w2, "16 bytes: H(pk, FxmssTree(255, 1), wots_c_pubkey_gen(sk, pk, 254, 2, 0, 1) + SIB) (see checks); index 2 is out of range "
   "at leaf depth 1 and nothing here checks it", RIDX)
XP("445-l254-imax", 2**64 - 1, 254, wmax, "16 bytes: H(pk, FxmssTree(255, 2**63 - 1), SIB + wots_c_pubkey_gen(sk, pk, 254, 2**64 - 1, 0, 1)) (see checks); "
   "the largest UInt64 index", RIDX)
# the None path, and a wrong auth node
XP("445-u3-counter0", 1, 254, j(bytes(2), sl(s254, 2, None)), "None (:1356-1357): counter 0 is below the lowest constant-sum counter at (254, 1), "
   "which is 1 (444-u3-l254-i1), so wots_c_map_digest returns None (see checks)", RNONE)
XP("445-u3-badsib", 0, 252, flip(s252), "16 bytes, not the U3 root: the last auth node has one bit flipped; the function returns what it recomputes "
   "and leaves the comparison to its caller (:1966-1970)", RROOT)
XP("445-digest-31", 1, 254, s31, "16 bytes: the U3 root; message_digest has no length check, and 444-digest-31 signed the same 31 bytes",
   INERT + "; the wallet cannot take 31 bytes (&[u8; 32]); the node's Grind asserts 32 (src/crypto/shrincs.cpp:146)", dig=DIG[:31])
# :1347 just outside
XP("445-len-529", 1, 254, sl(s254, None, -1), "AssertionError at :1347 (529 bytes at leaf_height 254, which needs 530; just outside)", R1347 + "; " + ENTRY)
XP("445-len-531", 1, 254, j(s254, b"\x00"), "AssertionError at :1347 (531 bytes; just outside)", R1347)
XP("445-len-546", 1, 254, j(s254, bytes(16)), "AssertionError at :1347 (an extra 16-byte node after a valid signature)", R1347)
XP("445-len-514-h254", 1, 254, sl(s254, 514), "AssertionError at :1347 (the auth node is missing)", R1347)
XP("445-empty", 1, 254, b"", "AssertionError at :1347 (empty signature)", R1347)
XP("445-s253-at-h254", 1, 254, s253, "AssertionError at :1347: the 546 bytes 445-u3-l253-i1 accepts at leaf_height 253 are rejected at 254", R1347)
XP("445-len-4593-h0", 0, 0, sl(s0, None, -1), "AssertionError at :1347 (4593 bytes at leaf_height 0, which needs 4594)", R1347)
XP("445-len-4595-h0", 0, 0, j(s0, b"\x00"), "AssertionError at :1347 (4595 bytes, above FXMSS_SIGNATURE_SIZE_MAX)", R1347)
XP("445-s0-at-h1", 0, 1, s0, "AssertionError at :1347 (4594 bytes at leaf_height 1, which needs 4578)", R1347)
# out of type
XP("445-h256-498", 0, 256, sl(s254, 498), "AssertionError at :44: :1347 asks for 498 bytes at leaf_height 256 and passes; the first hash of "
   "wots_c_pubkey_from_sig cannot encode height 256 in its grinding address", R1347 + "; " + TOOL, probe=False)
XP("445-h256-514", 0, 256, sl(s254, 514), "AssertionError at :1347 (leaf_height 256 needs 498 bytes)", R1347 + "; " + TOOL, probe=False)
XP("445-hneg1-4610", 0, -1, j(s0, bytes(16)), "AssertionError at :44: :1347 asks for 4610 bytes at leaf_height -1 and passes; the grinding address "
   "cannot encode height -1", R1347 + "; " + TOOL, probe=False)
XP("445-ineg1", -1, 254, s254, "AssertionError at :44 (to_bytes of index -1 in the grinding address; no check on leaf_index)", RIDX + "; " + TOOL, probe=False)
XP("445-i2p64", 2**64, 254, s254, "AssertionError at :44 (to_bytes of index 2**64 in the grinding address)", RIDX + "; " + TOOL, probe=False)

for name in ("443", "444", "445"):
    print("==BEGIN %s==" % name)
    for row in out[name]:
        print(json.dumps(row, separators=(",", ":")))
    print("==END %s==" % name)
print("==BEGIN probes==")
for line in out["probes"]:
    print(line)
print("==END probes==")
sys.stdout.flush()


# ============ R1 self-checks ============
def chk(fn):
    try:
        return bool(fn())
    except Exception as e:  # recorded, not hidden
        return "error: %s %s" % (type(e).__name__, str(e)[:80])


KP = []
def kp():  # the one full keygen (its 512-leaf XMSS tree takes a few seconds)
    if not KP:
        KP.append(S.shrincs_keygen(SEED, b"\x00\x03"))
    return KP[0]


def sign_tail():  # shrincs_sign's stateful path ends with fxmss_sign's output
    sk, pk = kp()
    msg = b"shrincs-vector/1 TASK-000444"
    sig = S.shrincs_sign(msg, b"", sk, 0, None)  # state_ctr 0 on U3 selects leaf (1, 254)
    if not (sig[0] == 254 and sig[17] == 1 and len(sig) == S.SHRINCS_SF_SIGNATURE_SIZE_MIN):
        return False
    dig = S.H_msg_sf(sig[1:17], PK, pk[32:48], 254, 1, b"\x00\x00" + pk[16:32] + msg)
    return sig[18:] == S.fxmss_sign(dig, SK, 1, 254, PK, U, 3) and S.shrincs_verify(msg, sig, b"", pk)


checks = {
    "443-u3-root-is-keygen-sf_root": chk(lambda: RAW["443-u3-root"] == kp()[1][32:48]),
    "443-u3-root-split": chk(lambda: RAW["443-u3-root"] == S.H(PK, S.FxmssTree(255, 0), S.fxmss_node(SK, 0, 254, PK, U, 3) + RAW["443-u3-h254-i1"])),
    "443-u3-spine-253": chk(lambda: RAW["443-u3-h253-i0"] == S.H(PK, S.FxmssTree(253, 0), RAW["443-u3-h252-i0"] + S.fxmss_node(SK, 1, 252, PK, U, 3))),
    "443-b3-leaf-is-wots_c_pubkey_gen": chk(lambda: RAW["443-b3-h252-i7"] == S.wots_c_pubkey_gen(SK, PK, 252, 7, B, 3)),
    "443-b64-last-leaf": chk(lambda: RAW["443-b64-h191-imax"] == S.wots_c_pubkey_gen(SK, PK, 191, 2**64 - 1, B, 64)),
    "443-d0-root-is-wots-leaf": chk(lambda: RAW["443-d0-u"] == S.wots_c_pubkey_gen(SK, PK, 255, 0, U, 0)),
    "443-d0-shapes-differ": chk(lambda: RAW["443-d0-u"] is not None and RAW["443-d0-u"] != RAW["443-d0-b"]),
    "443-depth256-prf-alias": chk(lambda: RAW["443-depth256-h0-i1"] == S.wots_c_pubkey_gen(SK, PK, 0, 1, B, 0)),
    "444-wots-prefix": chk(lambda: RAW["444-u3-l254-i1"][:WSIZE] == S.wots_c_sign(DIG, SK, PK, 254, 1, U, 3)),
    "444-auth-path-u3-l252-i0": chk(lambda: all(RAW["444-u3-l252-i0"][WSIZE + 16 * k: WSIZE + 16 * (k + 1)] == S.fxmss_node(SK, (0 >> k) ^ 1, 252 + k, PK, U, 3)
                                                for k in range(3))),
    "444-counter-is-lowest-254-1": chk(lambda: int.from_bytes(RAW["444-u3-l254-i1"][:2], "big") == S.wots_c_grind_to_constant_sum(PK, DIG, 254, 1)[0]),
    "444-counter-is-lowest-0-0": chk(lambda: int.from_bytes(RAW["444-u255-l0-i0"][:2], "big") == S.wots_c_grind_to_constant_sum(PK, DIG, 0, 0)[0]),
    "444-shrincs_sign-tail-is-fxmss_sign": chk(sign_tail),
    "445-counter0-not-constant-sum": chk(lambda: S.wots_c_map_digest(PK, DIG, 254, 1, 0) is None),
    "445-l254-i2-composition": chk(lambda: RAW["445-l254-i2"] == S.H(PK, S.FxmssTree(255, 1), S.wots_c_pubkey_gen(SK, PK, 254, 2, U, 1) + SIB)),
    "445-l254-imax-composition": chk(lambda: RAW["445-l254-imax"] == S.H(PK, S.FxmssTree(255, 2**63 - 1),
                                                                          SIB + S.wots_c_pubkey_gen(SK, PK, 254, 2**64 - 1, U, 1))),
    "445-u3-badsib-is-not-root": chk(lambda: RAW["445-u3-badsib"] is not None and RAW["445-u3-badsib"] != RAW["443-u3-root"]),
    "constant-restored": chk(lambda: S.WOTS_C_CONSTANT_SUM == 240),
}
for v, root in (("445-u3-l254-i1", "443-u3-root"), ("445-u3-l253-i1", "443-u3-root"), ("445-u3-l252-i0", "443-u3-root"),
                ("445-b1-l254-i0", "443-b1-root"), ("445-b3-l252-i7", "443-b3-root"), ("445-u255-l0-i0", "443-u255-root"),
                ("445-digest-31", "443-u3-root"), ("445-l255-514", "443-d0-u")):
    checks[v + "-is-" + root[4:]] = chk(lambda v=v, root=root: RAW[v] is not None and RAW[v] == RAW[root])
print("==BEGIN checks==")
print(json.dumps(checks))
print("==END checks==")
