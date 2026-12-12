"""Vector generator for TASK-000446 (fors_node), TASK-000447 (shrincs_keygen), TASK-000448 (shrincs_sf_leaf_select),
TASK-000449 (shrincs_sign) and TASK-000450 (shrincs_verify).

Runs the R1 reference (impl/shrincs.py, blob 414ed01c at 4a01ad55) on each input and records what it does.
Written for a network-off sandbox: run it from the directory that holds impl/ (python3 -I gen3c.py > gen3c.out).
Output: JSON Lines between ==BEGIN <name>== / ==END <name>== markers (meta, then 446 to 450), then one input line per
vector for the wallet and node harnesses (==BEGIN probes==): <id>|<op>|<args...>, then R1 self-checks
(==BEGIN checks==). The expected strings were written by reading the code, before any run; the checks block lists
under "as-read-mismatches" every vector whose R1 result differs from that reading (an empty list means none).
For shrincs_verify rows, observed.reference.decided_at is a generator trace that mirrors R1's guard order
(impl/shrincs.py:1917-1970) and names the line that decides the result; R1 itself returns only a bool.
Slow in CPython: 449-u3-none and 449-u3-c4 (one full stateless signature each, about 15-25 s); every successful
shrincs_keygen rebuilds the 512-leaf sl_root tree (about 3-5 s: 447-u-d1, -b-d1, -u-d3, -b-d8, -u-d255, -seed-49,
-seed-47); the 446 self-checks build all ten FORS roots and one FORS signature (about 5 s). 447-b-d64 is recorded, not
run (2**64 leaves). Everything else takes well under 2 s.
"""
import hashlib, json, sys, traceback
sys.setrecursionlimit(600)
sys.path.insert(0, "impl")
import shrincs as S

H = lambda b: b.hex()
TASKS = ("446", "447", "448", "449", "450")
out = {t: [] for t in TASKS}
out["meta"], out["probes"] = [], []
RAW = [None]     # what the last run() returned, for the vectors that reuse it
WANT = {}        # the expected outcome of each vector in machine-checkable form (see matches())
MISSING = []     # prerequisites that did not come out as read (reported in the checks block)


def site(frame):
    f = frame.filename.replace("\\", "/")
    return ("impl/shrincs.py:%d" if f.endswith("/shrincs.py") else "gen3c.py:%d") % frame.lineno


def summary(r):
    if isinstance(r, S.Err):
        return {"result": "Err", "error": type(r.error).__name__}
    if r is None:
        return {"result": "None"}
    if isinstance(r, bool):
        return {"result": r}
    if isinstance(r, (bytes, bytearray)):
        d = {"result": "bytes", "len": len(r)}
        if len(r) > 64:  # a signature: its indicator byte and a digest first, the bytes last
            d["indicator"] = r[0]
            d["sha256"] = hashlib.sha256(bytes(r)).hexdigest()
        d["hex"] = H(r)
        return d
    if isinstance(r, tuple) and len(r) == 2 and all(isinstance(x, (bytes, bytearray)) for x in r):
        # sf_structure sits just before the 16-byte sf_root (impl/shrincs.py:1728), so read it from the end: a short seed
        # (447-seed-47) shifts it to bytes 63:65, and r[0][64:66] would report a depth byte and an sf_root byte instead
        return {"result": "keys", "seckey_len": len(r[0]), "pubkey_len": len(r[1]), "sf_structure": H(r[0][-18:-16]),
                "pubkey": H(r[1]), "seckey": H(r[0])}
    if isinstance(r, tuple) and len(r) == 2 and all(type(x) is int for x in r):
        return {"result": "leaf", "leaf_index": r[0], "leaf_height": r[1]}
    return {"result": repr(r)[:200]}


def run(fn):
    RAW[0] = None
    try:
        r = fn()
    except AssertionError:
        return {"result": "AssertionError", "at": site(traceback.extract_tb(sys.exc_info()[2])[-1])}
    except RecursionError:
        return {"result": "RecursionError"}
    except Exception as e:  # recorded, not hidden
        return {"result": type(e).__name__, "detail": str(e)[:120], "at": site(traceback.extract_tb(sys.exc_info()[2])[-1])}
    RAW[0] = r
    return summary(r)


def add(task, vid, op, inp, expected, reason, fn, probe=None, extra=None, skip=None, want=None):
    if skip:
        RAW[0] = None
        obs = {"result": "not run", "why": skip}
    else:
        obs = run(fn)
    if extra:
        obs.update(extra)
    if want is not None:
        WANT[vid] = want
    out[task].append({"format": "shrincs-vector/1", "id": vid, "task": task, "op": op, "input": inp,
                      "expected": expected, "reason": reason, "observed": {"reference": obs}})
    for p in ([probe] if isinstance(probe, str) else probe or []):
        out["probes"].append(vid + "|" + p)
    return obs


def matches(obs, w):
    k, r = w[0], obs.get("result")
    if k == "assert":
        return r == "AssertionError" and obs.get("at") == "impl/shrincs.py:%d" % w[1]
    if k == "exc":
        return r == w[1] and obs.get("at") == "impl/shrincs.py:%d" % w[2]
    if k == "err":
        return r == "Err" and obs.get("error") == w[1]
    if k == "bytes":
        return r == "bytes" and obs.get("len") == w[1] and (len(w) < 3 or obs.get("indicator") == w[2])
    if k == "keys":
        return r == "keys" and obs.get("seckey_len") == w[1] and obs.get("pubkey_len") == w[2]
    if k == "leaf":
        return r == "leaf" and obs.get("leaf_index") == w[1] and obs.get("leaf_height") == w[2]
    if k == "none":
        return r == "None"
    if k == "bool":
        return r is w[1] and (len(w) < 3 or w[2] is None or (":" + w[2]) in obs.get("decided_at", ""))
    if k == "recursion":
        return r == "RecursionError"
    if k == "notrun":
        return r == "not run"
    return False


def got(name, r, kind=bytes):
    if kind is tuple:
        if isinstance(r, tuple) and len(r) == 2 and all(isinstance(x, (bytes, bytearray)) for x in r):
            return bytes(r[0]), bytes(r[1])
        MISSING.append(name)
        return bytes(82), bytes(48)
    if isinstance(r, (bytes, bytearray)):
        return bytes(r)
    MISSING.append(name)
    return b""


SEED = bytes(range(48))                       # the test seed every wallet harness key uses (bytes 00..2f)
SK, PRFK, PK = SEED[0:16], SEED[16:32], SEED[32:48]
SPEC = "SHRINCS.md:512-518 (entry assertions are normative for callers; an implementation need not check them at run time)"
TYPES = "SHRINCS.md:494-495, :536 (UInt8/UInt32/UInt64 ranges; to_bytes needs 0 <= x < 2**(8*n), the check at impl/shrincs.py:44)"
INERT = "SHRINCS.md:486, :488, :517-518 (Bytes[n] annotations are inert in R1, which reads whatever it is given)"
PYONLY = "; Python-only: the node and wallet types cannot hold this input"

# ============ TASK-000446: fors_node (impl/shrincs.py:1406-1460, assertions :1440, :1441) ============
R446 = ("impl/shrincs.py:1440-1441; SHRINCS.md:2600-2602, :2628-2629 (node_height at most SPHX_FORS_HEIGHT = 13; "
        "node_index below SPHX_FORS_COUNT * 2**(13 - node_height) = 10 * 2**(13 - node_height)); " + SPEC)


def FN(vid, i, h, addr, expected, reason, want, probe=True, sk=SK, pk=PK):
    layer, tree, kp = addr
    return add("446", vid, "fors_node", {"sk_seed": H(sk), "node_index": i, "node_height": h, "pk_seed": H(pk),
               "layer": layer, "tree_address": tree, "keypair_index": kp}, expected, reason,
               lambda: S.fors_node(sk, i, h, pk, layer, tree, kp), want=want,
               probe=("forsnode|%s|%s|%d|%d|%d|%d|%d" % (H(sk), H(pk), layer, tree, kp, h, i)) if probe else None)


A0 = (0, 0, 0)
# just outside each bound (no probe: the wallet has no fors_node, and an assembled probe has no bound to test)
FN("446-h14-i0", 0, 14, A0, "AssertionError at :1440 (height 14 > SPHX_FORS_HEIGHT = 13, just outside)", R446, ("assert", 1440), probe=False)
FN("446-h2p32m1-i0", 0, 2**32 - 1, A0, "AssertionError at :1440 (height 2**32 - 1, the largest UInt32)", R446, ("assert", 1440), probe=False)
FN("446-h2p32-i0", 0, 2**32, A0, "AssertionError at :1440 (height 2**32 is outside UInt32; the tighter bound fires first)",
   R446 + "; " + TYPES + PYONLY, ("assert", 1440), probe=False)
FN("446-h13-i10", 10, 13, A0, "AssertionError at :1441 (index 10 at height 13: there are 10 roots, 0..9)", R446, ("assert", 1441), probe=False)
FN("446-h12-i20", 20, 12, A0, "AssertionError at :1441 (index 20 at height 12: 10 * 2 nodes, just outside)", R446, ("assert", 1441), probe=False)
FN("446-h1-i40960", 40960, 1, A0, "AssertionError at :1441 (index 40960 at height 1: 10 * 2**12 nodes, just outside)", R446, ("assert", 1441), probe=False)
FN("446-h0-i81920", 81920, 0, A0, "AssertionError at :1441 (leaf 81920 of 10 * 2**13; it would be leaf 0 of an eleventh tree)",
   R446, ("assert", 1441), probe=False)
FN("446-h13-i2p32m1", 2**32 - 1, 13, A0, "AssertionError at :1441 (index 2**32 - 1, the largest UInt32, at height 13)", R446, ("assert", 1441), probe=False)
FN("446-h0-i2p32", 2**32, 0, A0, "AssertionError at :1441 (index 2**32 is outside UInt32; :1441 fires before any to_bytes)",
   R446 + PYONLY, ("assert", 1441), probe=False)
# just inside
FN("446-h0-i0", 0, 0, A0, "16 bytes: leaf 0, F over fors_sk_gen at forest index 0 (:1443-1448); the lower edges of both bounds",
   R446 + " (lower edges, inside)", ("bytes", 16))
FN("446-h0-i81919", 81919, 0, A0, "16 bytes: the last leaf (tree 9, leaf 8191), just inside :1441 at height 0", R446, ("bytes", 16))
FN("446-h0-i8192", 8192, 0, A0, "16 bytes: leaf 0 of tree 1 (forest-wide index 1 * 2**13 + 0)",
   "SHRINCS.md:2612-2614 (node l of tree t at height h has index t * 2**(13 - h) + l); impl/shrincs.py:1491", ("bytes", 16))
FN("446-h1-i40959", 40959, 1, A0, "16 bytes: just inside at height 1 (H over leaves 81918 and 81919)", R446, ("bytes", 16))
FN("446-h12-i19", 19, 12, A0, "16 bytes: just inside at height 12, the right child of tree 9's root (4096 leaves)", R446, ("bytes", 16))
FN("446-h13-i0", 0, 13, A0, "16 bytes: the root of tree 0 (8192 leaves); height 13 is just inside :1440", R446, ("bytes", 16))
FN("446-h13-i9", 9, 13, A0, "16 bytes: the root of tree 9, the last index at height 13 (just inside :1441)", R446, ("bytes", 16))
FN("446-h13-i9-callermax", 9, 13, (0, 2**36 - 1, 511),
   "16 bytes: root of tree 9 at the largest tree_address (2**36 - 1) and keypair_index (511) a caller passes; layer is always 0",
   "impl/shrincs.py:1489-1498 (fors_sign, the only caller, passes sibling indexes inside the bound), :1587-1588, :1635 "
   "(slh_dsa_sign passes layer 0, tree_index below 2**36, leaf_index below 2**9); SHRINCS.md:2815-2816", ("bytes", 16))
FN("446-h0-i0-typemax", 0, 0, (255, 2**64 - 1, 2**32 - 1),
   "16 bytes: layer 255, tree_address 2**64 - 1 and keypair_index 2**32 - 1 are inside their UInt types although no caller passes them",
   TYPES, ("bytes", 16))
# out of type (Python-only)
FN("446-h0-ineg1", -1, 0, A0, "AssertionError at :44, not :1441: -1 passes the upper bound (there is no lower bound) and "
   "to_bytes of the ForsPrf index word fails", TYPES + PYONLY, ("assert", 44), probe=False)
FN("446-hneg1", 0, -1, A0, "RecursionError: height -1 passes :1440 and :1441 (no lower bounds) and the recursion at "
   ":1450-1457 never reaches height 0", TYPES + "; Python-only, interpreter-dependent, no cross-implementation expectation",
   ("recursion",), probe=False)
FN("446-layer256", 0, 0, (256, 0, 0), "AssertionError at :44 (layer 256 is outside UInt8)", TYPES + PYONLY, ("assert", 44), probe=False)
FN("446-tree2p64", 0, 0, (0, 2**64, 0), "AssertionError at :44 (tree_address 2**64 is outside UInt64)", TYPES + PYONLY, ("assert", 44), probe=False)
FN("446-kp2p32", 0, 0, (0, 0, 2**32), "AssertionError at :44 (keypair_index 2**32 is outside UInt32)", TYPES + PYONLY, ("assert", 44), probe=False)
FN("446-kpneg1", 0, 0, (0, 0, -1), "AssertionError at :44 (keypair_index -1)", TYPES + PYONLY, ("assert", 44), probe=False)
FN("446-skseed-15", 0, 0, A0, "no check in R1: 16 bytes from a 15-byte sk_seed (input is Bytes[16])",
   INERT + "; Python-only (the wallet's Node is [u8; 16])", ("bytes", 16), probe=False, sk=SK[:15])

# ============ TASK-000447: shrincs_keygen (impl/shrincs.py:1688-1730; no assertion in its body; Err at :1715, :1717, :1719) ============
R447 = ("impl/shrincs.py:1713-1719; SHRINCS.md:3036-3037, :3050-3056 (Err(InvalidFxmssStructure()) for an unknown shape, "
        "a depth of 0, or a balanced depth above BXMSS_MAX_DEPTH = 64)")
R447S = "SHRINCS.md:2204-2211 (shape flags 0 and 1; 2..255 reserved), :2243-2245, :2272-2274, :2312-2315 (depth 0 refused)"
R447OK = "impl/shrincs.py:1721-1730; SHRINCS.md:3033-3034, :3058-3067 (an 82-byte secret key and a 48-byte public key)"
ERR_S = ("err", "InvalidFxmssStructure")
KEYS, STRUCT = {}, {}


def KG(vid, seed, st, expected, reason, want, probe=None, skip=None):
    # probe line: keygen|<sf_structure hex>|<R1 public key hex, or the expected error / wallet note>
    obs = add("447", vid, "shrincs_keygen", {"seed": H(seed), "sf_structure": H(st)}, expected, reason,
              lambda: S.shrincs_keygen(seed, st), want=want, skip=skip)
    if probe:
        r = RAW[0]
        res = H(r[1]) if probe == "ok" and isinstance(r, tuple) else probe if probe != "ok" else obs["result"]
        out["probes"].append(vid + "|keygen|%s|%s" % (H(st), res))
    return obs


KG("447-shape2-d3", SEED, b"\x02\x03", "Err(InvalidFxmssStructure) from :1715 (shape 2 is reserved)", R447 + "; " + R447S, ERR_S,
   probe="Err InvalidFxmssStructure")
KG("447-shape255-d3", SEED, b"\xff\x03", "Err(InvalidFxmssStructure) from :1715 (the largest shape byte)", R447 + "; " + R447S, ERR_S,
   probe="Err InvalidFxmssStructure")
KG("447-shape2-d0", SEED, b"\x02\x00", "Err(InvalidFxmssStructure) from :1715 (the shape is checked before the depth; same error)",
   R447 + "; " + R447S, ERR_S, probe="Err InvalidFxmssStructure")
KG("447-u-d0", SEED, b"\x00\x00", "Err(InvalidFxmssStructure) from :1717 (unbalanced depth 0)", R447 + "; " + R447S, ERR_S,
   probe="Err InvalidFxmssStructure")
KG("447-b-d0", SEED, b"\x01\x00", "Err(InvalidFxmssStructure) from :1717 (balanced depth 0, refused before the depth-64 check)",
   R447 + "; " + R447S, ERR_S, probe="Err InvalidFxmssStructure")
KG("447-b-d65", SEED, b"\x01\x41", "Err(InvalidFxmssStructure) from :1719 (balanced depth 65, just outside BXMSS_MAX_DEPTH)",
   R447, ERR_S, probe="Err InvalidFxmssStructure")
KG("447-b-d255", SEED, b"\x01\xff", "Err(InvalidFxmssStructure) from :1719 (the largest depth byte)", R447, ERR_S,
   probe="Err InvalidFxmssStructure")
KG("447-b-d64", SEED, b"\x01\x40", "not run in R1: depth 64 is inside the bound, so keygen would compute 2**64 WOTS+C public keys",
   R447 + "; SHRINCS.md:3039-3044 (implementations should reject a depth they cannot afford to compute)", ("notrun",),
   skip="2**64 WOTS+C public keys; 448-b-d64-c0 and 449-b64-c2p64 show (1, 64) passing the bound", probe="TreeTooLarge in the wallet")
KG("447-u-d1", SEED, b"\x00\x01", "(82-byte seckey, 48-byte pubkey): unbalanced depth 1, the smallest depth (2 leaves; just inside :1716)",
   R447 + "; " + R447OK, ("keys", 82, 48), probe="ok")
KEYS["U1"], STRUCT["U1"] = got("U1", RAW[0], tuple), b"\x00\x01"
KG("447-b-d1", SEED, b"\x01\x01", "(82, 48): balanced depth 1 (2 leaves)", R447 + "; " + R447OK, ("keys", 82, 48), probe="ok")
KEYS["B1"], STRUCT["B1"] = got("B1", RAW[0], tuple), b"\x01\x01"
KG("447-u-d3", SEED, b"\x00\x03", "(82, 48): unbalanced depth 3 (4 leaves), the key TASK-000449 and -450 sign and verify with",
   R447OK, ("keys", 82, 48), probe="ok")
KEYS["U3"], STRUCT["U3"] = got("U3", RAW[0], tuple), b"\x00\x03"
KG("447-b-d8", SEED, b"\x01\x08", "(82, 48): balanced depth 8 (256 leaves)", R447OK, ("keys", 82, 48), probe="ok")
KEYS["B8"], STRUCT["B8"] = got("B8", RAW[0], tuple), b"\x01\x08"
KG("447-u-d255", SEED, b"\x00\xff", "(82, 48): unbalanced depth 255, the largest depth byte (256 leaves; UXMSS has no depth bound but 0)",
   R447OK + "; SHRINCS.md:2243-2245", ("keys", 82, 48), probe="ok")
KEYS["U255"], STRUCT["U255"] = got("U255", RAW[0], tuple), b"\x00\xff"
KG("447-seed-49", SEED + b"\xff", b"\x00\x03", "(82, 48), equal to 447-u-d3: the 49th seed byte is never read (:1721-1723)",
   INERT + "; Python-only (the wallet takes &[u8; 48])", ("keys", 82, 48))
K49 = got("seed-49", RAW[0], tuple)
KG("447-seed-47", SEED[:47], b"\x00\x03", "(81-byte seckey, 47-byte pubkey): pk_seed is read as 15 bytes, no length check",
   INERT + "; Python-only (the wallet takes &[u8; 48])", ("keys", 81, 47))
K47 = got("seed-47", RAW[0], tuple)
KG("447-st-0", SEED, b"", "ValueError at :1713 (an empty sf_structure does not unpack into shape and depth)",
   "SHRINCS.md:488, :540 (Bytes[2]; a, b = x assigns two elements); Python-only (the wallet takes [u8; 2])", ("exc", "ValueError", 1713))
KG("447-st-1", SEED, b"\x00", "ValueError at :1713 (1 byte does not unpack into two values)",
   "SHRINCS.md:488, :540; Python-only (the wallet takes [u8; 2])", ("exc", "ValueError", 1713))
KG("447-st-3", SEED, b"\x00\x03\x00", "ValueError at :1713 (3 bytes do not unpack into two values)",
   "SHRINCS.md:488, :540; Python-only (the wallet takes [u8; 2])", ("exc", "ValueError", 1713))
# what the three Err checks keep from happening: keygen's call fxmss_node(.., 0, 255, .., shape, depth) at :1726
R447H = "impl/shrincs.py:1726, :1231-1237; SHRINCS.md:2354-2360, :3063"
add("447", "447-h-fxmss-shape2", "fxmss_node", {"sk_seed": H(SK), "node_index": 0, "node_height": 255, "pk_seed": H(PK),
    "tree_shape": 2, "tree_depth": 3}, "AssertionError at :1231: the call :1726 would make if :1714-1715 did not return first", R447H,
    lambda: S.fxmss_node(SK, 0, 255, PK, 2, 3), want=("assert", 1231))
add("447", "447-h-fxmss-b65", "fxmss_node", {"sk_seed": H(SK), "node_index": 0, "node_height": 255, "pk_seed": H(PK),
    "tree_shape": 1, "tree_depth": 65}, "AssertionError at :1235 (balanced depth 65 > FXMSS_INDEX_BITS): the call :1718-1719 keeps from happening",
    R447H, lambda: S.fxmss_node(SK, 0, 255, PK, 1, 65), want=("assert", 1235))
add("447", "447-h-fxmss-d0", "fxmss_node", {"sk_seed": H(SK), "node_index": 0, "node_height": 255, "pk_seed": H(PK),
    "tree_shape": 0, "tree_depth": 0}, "16 bytes: with depth 0 the root itself is a WOTS+C leaf (:1242-1245); no assertion refuses "
    "depth 0, only keygen's :1716-1717 (and sign's :1847-1848, leaf selection's :1769)",
    R447H + "; SHRINCS.md:2313-2315", lambda: S.fxmss_node(SK, 0, 255, PK, 0, 0), want=("bytes", 16),
    probe="fxmssnode|%s|%s|0|255|0|0" % (H(SK), H(PK)))

SK_U3, PK_U3 = KEYS["U3"]
SK_U255, PK_U255 = KEYS["U255"]
SK_B8, PK_B8 = KEYS["B8"]
for name, (sk, pk) in KEYS.items():
    out["meta"].append({"key": name, "seed": H(SEED), "sf_structure": H(sk[64:66]), "pubkey": H(pk),
                        "note": "keygen(seed bytes 00..2f, %s)" % ("Structure::balanced" if name[0] == "B" else "Structure::unbalanced")})

# ============ TASK-000448: shrincs_sf_leaf_select (impl/shrincs.py:1744-1785, assertions :1767, :1768, :1769) ============
R448 = ("impl/shrincs.py:1767-1769; SHRINCS.md:3097, :3116-3118 (sf_structure must be a valid structure: shape 0 or 1, "
        "a balanced depth at most BXMSS_MAX_DEPTH = 64, depth not 0); " + SPEC)
R448O = ("impl/shrincs.py:1771-1785; SHRINCS.md:3098-3106, :3120-3134 (UXMSS depth d has d + 1 leaves, BXMSS depth d has 2**d, "
         "every UInt64 counter at d = 64; None for a None counter or one past the last leaf)")


def LS(vid, st, ctr, expected, reason, want, probe=True):
    return add("448", vid, "shrincs_sf_leaf_select", {"sf_structure": H(st), "state_ctr": ctr}, expected, reason,
               lambda: S.shrincs_sf_leaf_select(st, ctr), want=want,
               probe=("leafsel|%s|%s" % (H(st), "none" if ctr is None else ctr)) if probe else None)


# just outside: each assertion, also with a None counter (the assertions run before the None return at :1771-1772)
LS("448-s2-d3-c0", b"\x02\x03", 0, "AssertionError at :1767 (shape 2)", R448, ("assert", 1767))
LS("448-s255-d3-c0", b"\xff\x03", 0, "AssertionError at :1767 (the largest shape byte)", R448, ("assert", 1767))
LS("448-s2-d0-c0", b"\x02\x00", 0, "AssertionError at :1767 (checked before :1769)", R448, ("assert", 1767))
LS("448-s2-d3-none", b"\x02\x03", None, "AssertionError at :1767: the assertions run before the None return at :1771-1772", R448, ("assert", 1767))
LS("448-b-d65-c0", b"\x01\x41", 0, "AssertionError at :1768 (balanced depth 65, just outside)", R448, ("assert", 1768))
LS("448-b-d255-c0", b"\x01\xff", 0, "AssertionError at :1768 (the largest depth byte)", R448, ("assert", 1768))
LS("448-b-d65-none", b"\x01\x41", None, "AssertionError at :1768 (before the None return)", R448, ("assert", 1768))
LS("448-u-d0-c0", b"\x00\x00", 0, "AssertionError at :1769 (unbalanced depth 0)", R448 + "; SHRINCS.md:3104-3106", ("assert", 1769))
LS("448-b-d0-c0", b"\x01\x00", 0, "AssertionError at :1769 (balanced depth 0 passes :1768)", R448, ("assert", 1769))
LS("448-u-d0-none", b"\x00\x00", None, "AssertionError at :1769 (before the None return)", R448, ("assert", 1769))
# just inside, and the output range around the last leaf
LS("448-b-d64-c0", b"\x01\x40", 0, "(0, 191): balanced depth 64 is just inside :1768", R448 + "; " + R448O, ("leaf", 0, 191))
LS("448-b-d64-cmax", b"\x01\x40", 2**64 - 1, "(2**64 - 1, 191): at depth 64 every UInt64 counter selects a leaf (:1781, first disjunct)",
   R448O, ("leaf", 2**64 - 1, 191))
LS("448-b-d64-none", b"\x01\x40", None, "None (:1771-1772)", R448O, ("none",))
LS("448-b-d63-c2p63m1", b"\x01\x3f", 2**63 - 1, "(2**63 - 1, 192): the last leaf at depth 63", R448O, ("leaf", 2**63 - 1, 192))
LS("448-b-d63-c2p63", b"\x01\x3f", 2**63, "None: 2**63 is just past the 2**63 leaves (:1785)", R448O, ("none",))
LS("448-b-d1-c0", b"\x01\x01", 0, "(0, 254): the lowest depth, just inside :1769", R448 + "; " + R448O, ("leaf", 0, 254))
LS("448-b-d1-c1", b"\x01\x01", 1, "(1, 254): the last of 2 leaves", R448O, ("leaf", 1, 254))
LS("448-b-d1-c2", b"\x01\x01", 2, "None (just past the last leaf)", R448O, ("none",))
LS("448-b-d8-c255", b"\x01\x08", 255, "(255, 247): the last leaf (449-b8-c255 signs with it)", R448O, ("leaf", 255, 247))
LS("448-b-d8-c256", b"\x01\x08", 256, "None (just past the last leaf)", R448O, ("none",))
LS("448-u-d1-c0", b"\x00\x01", 0, "(1, 254): the right child of the root", R448O, ("leaf", 1, 254))
LS("448-u-d1-c1", b"\x00\x01", 1, "(0, 254): the last leaf, state_ctr == depth (:1775-1776)", R448O, ("leaf", 0, 254))
LS("448-u-d1-c2", b"\x00\x01", 2, "None (just past the last leaf)", R448O, ("none",))
LS("448-u-d3-c2", b"\x00\x03", 2, "(1, 252)", R448O, ("leaf", 1, 252))
LS("448-u-d3-c3", b"\x00\x03", 3, "(0, 252): the last leaf, at the same depth as the one before", R448O + "; SHRINCS.md:2239", ("leaf", 0, 252))
LS("448-u-d3-c4", b"\x00\x03", 4, "None (the signer goes stateless, 449-u3-c4)", R448O, ("none",))
LS("448-u-d3-none", b"\x00\x03", None, "None (:1771-1772)", R448O, ("none",))
LS("448-u-d255-c0", b"\x00\xff", 0, "(1, 254)", R448O, ("leaf", 1, 254))
LS("448-u-d255-c254", b"\x00\xff", 254, "(1, 0): height 0, depth 255", R448O, ("leaf", 1, 0))
LS("448-u-d255-c255", b"\x00\xff", 255, "(0, 0): the deepest leaf (449-u255-c255 signs with it)", R448O, ("leaf", 0, 0))
LS("448-u-d255-c256", b"\x00\xff", 256, "None (just past the 256 leaves)", R448O, ("none",))
LS("448-u-d255-cmax", b"\x00\xff", 2**64 - 1, "None (the largest UInt64 counter)", R448O, ("none",))
# out of type (Python-only)
LS("448-st-1", b"\x00", 0, "ValueError at :1765 (a 1-byte sf_structure does not unpack)",
   "SHRINCS.md:488, :540; Python-only (the wallet takes [u8; 2])", ("exc", "ValueError", 1765), probe=False)
LS("448-st-3", b"\x00\x03\x00", 0, "ValueError at :1765 (3 bytes do not unpack into two values)",
   "SHRINCS.md:488, :540; Python-only (the wallet takes [u8; 2])", ("exc", "ValueError", 1765), probe=False)
LS("448-u-d3-cneg1", b"\x00\x03", -1, "(1, 255): -1 < 3 takes :1777-1778 and gives height 255, the root height "
   "(shrincs_sign then fails at :1290, 449-u3-cneg1)", TYPES + PYONLY, ("leaf", 1, 255), probe=False)
LS("448-b-d8-cneg1", b"\x01\x08", -1, "(-1, 247): -1 < 2**8 at :1781 and the index is outside UInt64 "
   "(shrincs_sign then fails at :44, 449-b8-cneg1)", TYPES + PYONLY, ("leaf", -1, 247), probe=False)
LS("448-b-d64-c2p64", b"\x01\x40", 2**64, "(2**64, 191): at depth 64 an out-of-type counter passes straight through "
   "(shrincs_sign then fails at :44, 449-b64-c2p64)", TYPES + PYONLY, ("leaf", 2**64, 191), probe=False)
LS("448-u-d3-c2p64", b"\x00\x03", 2**64, "None (2**64 is past the 4 leaves)", TYPES + PYONLY, ("none",), probe=False)

# ============ TASK-000449: shrincs_sign (impl/shrincs.py:1787-1882; no assertion in its body; Err at :1835, :1846, :1848, :1850, :1876) ============
MSG = b"shrincs-vector/1 TASK-000449"
CTX255 = bytes([0xA5]) * 255
CTX256 = CTX255 + b"\x00"
R449C = ("impl/shrincs.py:1834-1835; SHRINCS.md:3149-3150, :3189-3190, :3345 (a ctx over 255 bytes returns Err(ContextTooLong()), "
         "checked first; it keeps to_bytes(len(ctx), 1) at :1864 and :1627 inside its range)")
R449S = ("impl/shrincs.py:1844-1850; SHRINCS.md:3199-3205, :3346, :2211, :2313-2315 (the structures keygen refuses are refused "
         "on both paths, before shrincs_sf_leaf_select's assertions at :1767-1769 could fire)")
R449O = ("impl/shrincs.py:1852-1882; SHRINCS.md:3156-3159 (a 5777-byte stateless signature, or a stateful one of 548..4619 bytes: "
         "1 + 16 + ceildiv(min(d, 64), 8) + 2 + 512 + 16 * d for leaf depth d)")
R449I = "impl/shrincs.py:1878-1880; SHRINCS.md:3233-3235 (the leaf index takes ceildiv(min(leaf_depth, FXMSS_INDEX_BITS), 8) bytes)"


def crafted(st):
    # SK_U3 with another structure: a key keygen cannot make; R1 does not check it against its seed (SHRINCS.md:2961-2963)
    return SK_U3[:64] + st + SK_U3[66:82]


def SG(vid, msg, ctx, key, ctr, expected, reason, want, opt=None, probe=True):
    name = key if isinstance(key, str) else None
    sk = KEYS[key][0] if name else key
    inp = {"message": H(msg), "ctx": H(ctx), "key": name or "crafted", "seckey": H(sk), "sf_structure": H(sk[64:66]),
           "state_ctr": ctr, "opt_rand": None if opt is None else H(opt)}
    obs = add("449", vid, "shrincs_sign", inp, expected, reason, lambda: S.shrincs_sign(msg, ctx, sk, ctr, opt), want=want)
    r = RAW[0]
    if probe:
        res = H(r) if isinstance(r, (bytes, bytearray)) else ("Err " + type(r.error).__name__) if isinstance(r, S.Err) else obs["result"]
        c = "none" if ctr is None else str(ctr)
        if name and opt is None and ctr is not None:
            line = "sign|%s|%s|%s|%s|%s" % (H(msg), H(ctx), name, c, res)
        elif name and opt is None:
            line = "signnone|%s|%s|%s|%s" % (H(msg), H(ctx), name, res)
        elif name:
            line = "signrand|%s|%s|%s|%s|%s|%s" % (H(msg), H(ctx), name, c, H(opt), res)
        else:
            line = "signsk|%s|%s|%s|%s|%s" % (H(msg), H(ctx), H(sk), c, res)
        out["probes"].append(vid + "|" + line)
    return r


# Err paths (cheap)
SG("449-ctx-256", MSG, CTX256, "U3", 0, "Err(ContextTooLong) from :1835 (ctx 256 bytes, just outside)", R449C, ("err", "ContextTooLong"))
SG("449-ctx-1000", MSG, bytes(1000), "U3", 0, "Err(ContextTooLong) from :1835",
   R449C + "; SHRINCS.md:493 (ctx is a bare bytes, bounded only by this check)", ("err", "ContextTooLong"))
s_u3_1_c255 = got("449-ctx-255", SG("449-ctx-255", MSG, CTX255, "U3", 1,
                  "564-byte stateful signature, indicator 253 (leaf (1, 253), depth 2): ctx 255 is just inside", R449C + "; " + R449O,
                  ("bytes", 564, 253)))
SG("449-ctx-256-badshape", MSG, CTX256, crafted(b"\x02\x03"), 0,
   "Err(ContextTooLong) from :1835: ctx is checked before the structure (:1844-1850)", R449C, ("err", "ContextTooLong"))
SG("449-shape2", MSG, b"", crafted(b"\x02\x03"), 0,
   "Err(InvalidFxmssStructure) from :1846, not the AssertionError at :1767 that leaf selection would raise", R449S, ERR_S)
SG("449-shape2-none", MSG, b"", crafted(b"\x02\x03"), None,
   "Err(InvalidFxmssStructure) from :1846: refused on the stateless path too", R449S, ERR_S)
SG("449-u-d0", MSG, b"", crafted(b"\x00\x00"), 0,
   "Err(InvalidFxmssStructure) from :1848, not the AssertionError at :1769", R449S, ERR_S)
SG("449-u-d0-none", MSG, b"", crafted(b"\x00\x00"), None,
   "Err(InvalidFxmssStructure) from :1848: no stateless signature either", R449S, ERR_S)
SG("449-b-d0", MSG, b"", crafted(b"\x01\x00"), 0, "Err(InvalidFxmssStructure) from :1848 (balanced depth 0)", R449S, ERR_S)
SG("449-b-d65", MSG, b"", crafted(b"\x01\x41"), 0,
   "Err(InvalidFxmssStructure) from :1850 (balanced depth 65, just outside), not the AssertionError at :1768", R449S, ERR_S)
SG("449-b64-c2p64", MSG, b"", crafted(b"\x01\x40"), 2**64,
   "AssertionError at :44 (to_bytes of leaf_index 2**64 in PRF_msg_sf, :605): structure (1, 64) passes :1849 (just inside) "
   "and leaf selection passes the out-of-type counter through (448-b-d64-c2p64)", TYPES + "; " + R449S + PYONLY,
   ("assert", 44), probe=False)
# stateful signatures (U3 costs a few thousand hashes; U255 and B8 about 131k each)
s_u3_0 = got("449-u3-c0", SG("449-u3-c0", MSG, b"", "U3", 0,
             "548-byte stateful signature (SHRINCS_SF_SIGNATURE_SIZE_MIN), indicator 254, index byte 01: leaf (1, 254)",
             R449O, ("bytes", 548, 254)))
s_u3_0_rand = got("449-u3-c0-optrand", SG("449-u3-c0-optrand", MSG, b"", "U3", 0,
                  "identical to 449-u3-c0: the stateful path never reads opt_rand",
                  "impl/shrincs.py:1859-1882 (opt_rand is read only at :1857); SHRINCS.md:3154-3155", ("bytes", 548, 254),
                  opt=bytes([0x11]) * 16))
s_u3_2_empty = got("449-u3-c2-empty", SG("449-u3-c2-empty", b"", b"", "U3", 2,
                   "580-byte stateful signature, indicator 252, index byte 01 (an empty message and an empty ctx are inside)",
                   R449O + "; SHRINCS.md:3005 (message is capped above only)", ("bytes", 580, 252)))
s_u3_3 = got("449-u3-c3", SG("449-u3-c3", MSG, b"", "U3", 3,
             "580-byte stateful signature, indicator 252, index byte 00: the last leaf (state_ctr == depth), the same length "
             "as the one before", R449O + "; SHRINCS.md:2239", ("bytes", 580, 252)))
s_u255_8 = got("449-u255-c8", SG("449-u255-c8", MSG, b"", "U255", 8,
               "677-byte stateful signature, indicator 246 (depth 9): the leaf index takes 2 bytes (00 01)", R449I, ("bytes", 677, 246)))
s_u255_64 = got("449-u255-c64", SG("449-u255-c64", MSG, b"", "U255", 64,
                "1579-byte stateful signature, indicator 190 (depth 65): the index field stays at 8 bytes past depth 64",
                R449I, ("bytes", 1579, 190)))
s_u255_255 = got("449-u255-c255", SG("449-u255-c255", MSG, b"", "U255", 255,
                 "4619-byte stateful signature (SHRINCS_SF_SIGNATURE_SIZE_MAX), indicator 0, index 0 in 8 bytes: the deepest leaf",
                 R449O, ("bytes", 4619, 0)))
s_b8_255 = got("449-b8-c255", SG("449-b8-c255", MSG, b"", "B8", 255,
               "660-byte stateful signature, indicator 247, index byte ff: the largest index fills the 1-byte field "
               "(to_bytes(255, 1) at :1880 is just inside)", R449I + "; impl/shrincs.py:44", ("bytes", 660, 247)))
# stateless signatures (slow: about 1.7 million hash calls each)
s_u3_none = got("449-u3-none", SG("449-u3-none", MSG, b"", "U3", None,
                "5777-byte stateless signature (SHRINCS_SL_SIGNATURE_SIZE), indicator 255; deterministic (opt_rand None "
                "uses pk_seed, :1629-1630)", R449O + "; impl/shrincs.py:1855-1857", ("bytes", 5777, 255)))
s_u3_c4 = got("449-u3-c4", SG("449-u3-c4", MSG, b"", "U3", 4,
              "identical to 449-u3-none: counter 4 is past the 4 leaves of UXMSS depth 3, so leaf selection returns None (:1785) "
              "and the signer goes stateless", "impl/shrincs.py:1774-1778, :1785, :1852-1857; SHRINCS.md:3104-3105, :3209-3212",
              ("bytes", 5777, 255)))


def forced_grind():
    old = S.WOTS_C_CONSTANT_SUM
    S.WOTS_C_CONSTANT_SUM = 481          # above the largest possible sum, 32 * 15 = 480
    try:
        return S.shrincs_sign(MSG, b"", SK_U3, 0, None)
    finally:
        S.WOTS_C_CONSTANT_SUM = old


add("449", "449-grind-exhausted-forced", "shrincs_sign",
    {"message": H(MSG), "ctx": "", "key": "U3", "seckey": H(SK_U3), "state_ctr": 0, "opt_rand": None, "WOTS_C_CONSTANT_SUM": 481},
    "Err(WotsCGrindExhausted) from :1876, propagated from :880 through :946 and :1305 after all 2**16 counters "
    "(the constant is overridden to 481 for this call only)",
    "impl/shrincs.py:1875-1876, :1304-1305, :945-946, :880; SHRINCS.md:3230-3231, :3347-3354", forced_grind,
    want=("err", "WotsCGrindExhausted"))
# out of type (Python-only)
SG("449-u3-cneg1", MSG, b"", "U3", -1, "AssertionError at :1290 in fxmss_sign: leaf selection gives (1, 255) (448-u-d3-cneg1) "
   "and 255 is not below FXMSS_HEIGHT", TYPES + PYONLY, ("assert", 1290), probe=False)
SG("449-b8-cneg1", MSG, b"", "B8", -1, "AssertionError at :44: leaf selection gives (-1, 247) and PRF_msg_sf's "
   "to_bytes(leaf_index, 8) (:605) fails", TYPES + PYONLY, ("assert", 44), probe=False)
SG("449-sk-64", MSG, b"", SK_U3[:64], 0, "ValueError at :1844 (sf_structure is read as 0 bytes and does not unpack)",
   INERT + "; SHRINCS.md:540; Python-only (the wallet takes [u8; 82])", ("exc", "ValueError", 1844), probe=False)
SG("449-sk-65", MSG, b"", SK_U3[:65], 0, "ValueError at :1844 (sf_structure is read as 1 byte)",
   INERT + "; SHRINCS.md:540; Python-only (the wallet takes [u8; 82])", ("exc", "ValueError", 1844), probe=False)
s_sk81 = got("449-sk-81", SG("449-sk-81", MSG, b"", SK_U3[:81], 0,
             "548-byte stateful signature: no length check; sf_root is read as 15 bytes. R and the authentication node equal "
             "449-u3-c0's (neither reads sf_root); the WOTS+C part signs a different digest",
             INERT + "; Python-only (the wallet takes [u8; 82])", ("bytes", 548, 254), probe=False))
# what the ctx check keeps from happening
add("449", "449-h-slhsign-ctx256", "slh_dsa_sign",
    {"message": H(SK_U3[66:82] + MSG), "ctx": H(CTX256), "sk_seed": H(SK), "sk_prf": H(PRFK), "pk_seed": H(PK),
     "sl_root": H(SK_U3[48:64]), "opt_rand": None},
    "AssertionError at :44 (to_bytes(len(ctx), 1) at :1627): the call :1857 would make if :1834-1835 did not return first",
    "impl/shrincs.py:1627, :1834-1835, :1857; SHRINCS.md:2851-2860 (slh_dsa_sign takes ctx: Bytes[:255])",
    lambda: S.slh_dsa_sign(SK_U3[66:82] + MSG, CTX256, SK, PRFK, PK, SK_U3[48:64], None), want=("assert", 44),
    probe="slhsign|%s|%s|%s|%s|%s|%s|%s" % (H(SK_U3[66:82]), H(MSG), H(CTX256), H(SK), H(PRFK), H(PK), H(SK_U3[48:64])))

# ============ TASK-000450: shrincs_verify (impl/shrincs.py:1884-1975; no assertion in its body) ============
SL_ROOT, SF_ROOT_U3 = PK_U3[16:32], PK_U3[32:48]
R450V = "impl/shrincs.py:1884-1970; SHRINCS.md:3247-3248 (true iff the signature is valid)"
R450C = ("impl/shrincs.py:1917-1918; SHRINCS.md:3267-3268, :3280-3281 (any ctx over 255 bytes is rejected; the check keeps "
         "to_bytes(len(ctx), 1) at :1961 and :1669 inside its range)")
R450P = "impl/shrincs.py:1920-1921; SHRINCS.md:3269-3270, :3283-3284 (any public key length other than 48 is rejected)"
R450E = "impl/shrincs.py:1927-1928; SHRINCS.md:3290-3291"
R450L = "impl/shrincs.py:1940-1941; SHRINCS.md:3263-3266, :3303-3304 (stateful lengths 548..4619)"
R450SL = ("impl/shrincs.py:1933-1935, :1671-1672; SHRINCS.md:3263-3264, :3296-3298, :2910-2911 (the stateless path accepts "
          "exactly 5777 bytes: the indicator and SPHX_SIGNATURE_SIZE = 5776)")
R450I = "impl/shrincs.py:1946-1951; SHRINCS.md:3309-3314 (leaf_index below 2**leaf_depth when leaf_depth < FXMSS_INDEX_BITS = 64)"
R450X = ("impl/shrincs.py:1956-1957, :1347; SHRINCS.md:3318-3320, :2485 (the exact FXMSS length for the indicator; the check "
         "keeps fxmss_pubkey_from_sig's entry assertion from failing, SHRINCS.md:512-518)")
R450W = "impl/shrincs.py:1966-1968, :983-988; SHRINCS.md:3329-3331"
R450R = "impl/shrincs.py:1970; SHRINCS.md:3333"


def trace_verify(msg, sig, ctx, pk):
    """The line of shrincs_verify that decides the result: mirrors impl/shrincs.py:1917-1970 in order (not R1 output)."""
    try:
        if len(ctx) > 255:
            return "impl/shrincs.py:1917-1918"
        if len(pk) != 48:
            return "impl/shrincs.py:1920-1921"
        if len(sig) == 0:
            return "impl/shrincs.py:1927-1928"
        ind = sig[0]
        if ind == S.FXMSS_HEIGHT:
            if len(sig) - 1 != S.SPHX_SIGNATURE_SIZE:
                return "impl/shrincs.py:1671-1672 (slh_dsa_verify length)"
            return "impl/shrincs.py:1683 (slh_dsa_verify root comparison)"
        if not S.SHRINCS_SF_SIGNATURE_SIZE_MIN <= len(sig) <= S.SHRINCS_SF_SIGNATURE_SIZE_MAX:
            return "impl/shrincs.py:1940-1941"
        depth = S.FXMSS_HEIGHT - ind
        w = S.ceildiv(min(depth, S.FXMSS_INDEX_BITS), 8)
        idx = S.from_bytes(sig[17:17 + w])
        if depth < S.FXMSS_INDEX_BITS and idx >= 2**depth:
            return "impl/shrincs.py:1950-1951"
        fx = sig[17 + w:]
        if len(fx) != 2 + S.WOTS_C_CHAINS_SIZE + depth * 16:
            return "impl/shrincs.py:1956-1957"
        bound = S.to_bytes(0, 1) + S.to_bytes(len(ctx), 1) + ctx + pk[16:32] + msg
        md = S.H_msg_sf(sig[1:17], pk[0:16], pk[32:48], ind, idx, bound)
        if S.wots_c_map_digest(pk[0:16], md, ind, idx, S.from_bytes(fx[0:2])) is None:
            return "impl/shrincs.py:1967-1968 (WOTS+C counter not constant-sum)"
        return "impl/shrincs.py:1970 (root comparison)"
    except Exception as e:  # recorded, not hidden
        return "trace failed: %s" % type(e).__name__


def VF(vid, msg, sig, ctx, pk, want, at, expected, reason, probe=True):
    inp = {"message": H(msg), "signature": H(sig), "signature_len": len(sig), "ctx": H(ctx), "pubkey": H(pk)}
    return add("450", vid, "shrincs_verify", inp, expected, reason, lambda: S.shrincs_verify(msg, sig, ctx, pk),
               extra={"decided_at": trace_verify(msg, sig, ctx, pk)}, want=("bool", want, at),
               probe=("verify|%s|%s|%s|%s|%s" % (H(msg), H(sig), H(ctx), H(pk), "true" if want else "false")) if probe else None)


def setb(s, i, v):
    b = bytearray(s)
    if 0 <= i < len(b):
        b[i] = v
    return bytes(b)


# valid signatures from TASK-000449 (inside every bound)
VF("450-sf-min", MSG, s_u3_0, b"", PK_U3, True, "1970", "true: 548 bytes = SHRINCS_SF_SIGNATURE_SIZE_MIN (:1940 just inside)", R450V + "; " + R450L)
VF("450-sf-max", MSG, s_u255_255, b"", PK_U255, True, "1970", "true: 4619 bytes = SHRINCS_SF_SIGNATURE_SIZE_MAX, indicator 0 (:1940 just inside)",
   R450V + "; " + R450L)
VF("450-sl", MSG, s_u3_none, b"", PK_U3, True, "1683", "true: a 5777-byte stateless signature (the one length slh_dsa_verify accepts)",
   R450V + "; " + R450SL)
VF("450-ctx-255", MSG, s_u3_1_c255, CTX255, PK_U3, True, "1970", "true: ctx 255 bytes is just inside :1917", R450V + "; " + R450C)
VF("450-empty-msg-ctx", b"", s_u3_2_empty, b"", PK_U3, True, "1970", "true: an empty message and an empty ctx", R450V + "; SHRINCS.md:3005")
VF("450-u3-last-leaf", MSG, s_u3_3, b"", PK_U3, True, "1970", "true: index 0 at depth 3 (the last UXMSS leaf)", R450V)
VF("450-b8-idx255", MSG, s_b8_255, b"", PK_B8, True, "1970", "true: index 255 = 2**8 - 1 passes :1950 just inside; a 1-byte field "
   "cannot hold 256, so at depth 8 the bound cannot be crossed", R450V + "; " + R450I)
VF("450-u255-d9", MSG, s_u255_8, b"", PK_U255, True, "1970", "true: a 2-byte index field (depth 9)", R450V + "; " + R450I)
VF("450-u255-d65", MSG, s_u255_64, b"", PK_U255, True, "1970", "true: depth 65 has no index bound (:1950 needs leaf_depth < 64)",
   R450V + "; " + R450I)
# ctx and public key
VF("450-ctx-256", MSG, s_u3_1_c255, CTX256, PK_U3, False, "1917", "false at :1917-1918 (ctx 256 bytes, just outside)", R450C)
VF("450-ctx-256-pk-47", MSG, s_u3_0, CTX256, PK_U3[:47], False, "1917", "false at :1917-1918: ctx is checked before the key length "
   "(the node checks the key first, cpp:337-338; both give false)", R450C + "; " + R450P)
VF("450-pk-0", MSG, s_u3_0, b"", b"", False, "1920", "false at :1920-1921 (an empty key)", R450P)
VF("450-pk-47", MSG, s_u3_0, b"", PK_U3[:47], False, "1920", "false at :1920-1921 (47 bytes, just below)", R450P)
VF("450-pk-49", MSG, s_u3_0, b"", PK_U3 + b"\x00", False, "1920", "false at :1920-1921 (49 bytes, just above)", R450P)
VF("450-pk-82-seckey", MSG, s_u3_0, b"", SK_U3, False, "1920", "false at :1920-1921: the 82-byte secret key passed as the public key", R450P)
# signature length against the indicator
VF("450-sig-empty", MSG, b"", b"", PK_U3, False, "1927", "false at :1927-1928", R450E)
VF("450-sig-1-00", MSG, b"\x00", b"", PK_U3, False, "1940", "false at :1940-1941 (1 byte, indicator 0)", R450L)
VF("450-sig-1-ff", MSG, b"\xff", b"", PK_U3, False, "1671", "false at :1671-1672 in slh_dsa_verify (indicator 255 and 0 bytes after it)", R450SL)
VF("450-sf-547", MSG, s_u3_0[:-1], b"", PK_U3, False, "1940", "false at :1940-1941 (547 bytes, just below SHRINCS_SF_SIGNATURE_SIZE_MIN)", R450L)
VF("450-sf-549", MSG, s_u3_0 + b"\x00", b"", PK_U3, False, "1956", "false at :1956-1957: 549 bytes pass :1940, but the FXMSS part is "
   "531 bytes, not 530 for depth 1 (the check keeps :1347 from firing, 450-h-fxmsspk-531)", R450X)
VF("450-sf-4618", MSG, s_u255_255[:-1], b"", PK_U255, False, "1956", "false at :1956-1957 (the FXMSS part is 4593 bytes, not 4594 for depth 255)", R450X)
VF("450-sf-4620", MSG, s_u255_255 + b"\x00", b"", PK_U255, False, "1940", "false at :1940-1941 (4620 bytes, just above SHRINCS_SF_SIGNATURE_SIZE_MAX)", R450L)
VF("450-sl-5776", MSG, s_u3_none[:-1], b"", PK_U3, False, "1671", "false at :1671-1672 in slh_dsa_verify (5775 bytes after the indicator, not 5776)", R450SL)
VF("450-sl-5778", MSG, s_u3_none + b"\x00", b"", PK_U3, False, "1671", "false at :1671-1672 in slh_dsa_verify (5777 bytes after the indicator)", R450SL)
VF("450-ind-254-to-253", MSG, setb(s_u3_0, 0, 253), b"", PK_U3, False, "1956", "false at :1956-1957: 548 bytes pass :1940 and index 1 < 4 "
   "passes :1950, but depth 2 needs a 546-byte FXMSS part, not 530", R450X)
VF("450-ind-254-to-255", MSG, setb(s_u3_0, 0, 255), b"", PK_U3, False, "1671", "false at :1671-1672: indicator 255 sends 547 bytes to slh_dsa_verify", R450SL)
VF("450-ind-0-to-1", MSG, setb(s_u255_255, 0, 1), b"", PK_U255, False, "1956", "false at :1956-1957: depth 254 needs 4578 bytes after the "
   "8-byte index, not 4594", R450X)
VF("450-sl-ind-255-to-0", MSG, setb(s_u3_none, 0, 0), b"", PK_U3, False, "1940", "false at :1940-1941 (5777 bytes is above "
   "SHRINCS_SF_SIGNATURE_SIZE_MAX)", R450L + "; SHRINCS.md:437 (the two signature shapes stay distinguishable by length)")
# leaf index bound
VF("450-idx-2-depth1", MSG, setb(s_u3_0, 17, 2), b"", PK_U3, False, "1950", "false at :1950-1951 (index 2 = 2**1, just outside)", R450I)
VF("450-idx-8-depth3", b"", setb(s_u3_2_empty, 17, 8), b"", PK_U3, False, "1950", "false at :1950-1951 (index 8 = 2**3, just outside)", R450I)
VF("450-idx-7-depth3", b"", setb(s_u3_2_empty, 17, 7), b"", PK_U3, False, None, "false, not at :1950 (7 < 2**3 is inside the bound): "
   "the index enters H_msg_sf and every WOTS+C address, so :1967 or :1970 rejects it (decided_at records which)", R450I + "; " + R450W)
# the WOTS+C counter and the root
BOUND0 = S.to_bytes(0, 1) + S.to_bytes(0, 1) + SL_ROOT + MSG           # 449-u3-c0's bound message (ctx b"")
MD0 = S.H_msg_sf(s_u3_0[1:17], PK, SF_ROOT_U3, 254, 1, BOUND0)
FX0 = s_u3_0[18:]                                                       # counter (2) + chains (512) + one authentication node
C0 = S.from_bytes(s_u3_0[18:20])
if C0 > 0:
    CBAD = C0 - 1
    WHY = "counter %d is below %d, the lowest counter that gives the constant sum (the signer takes the lowest, :875-878)" % (CBAD, C0)
else:
    CBAD = next((c for c in range(1, 2**16) if S.wots_c_map_digest(PK, MD0, 254, 1, c) is None), 1)
    WHY = "counter %d does not give the constant sum (the signer's counter is 0; the generator searched upward)" % CBAD
VF("450-counter-none", MSG, s_u3_0[:18] + S.to_bytes(CBAD, 2) + s_u3_0[20:], b"", PK_U3, False, "1967",
   "false at :1967-1968: wots_c_pubkey_from_sig returns None because " + WHY, R450W)
VF("450-auth-flip", MSG, setb(s_u3_0, 547, s_u3_0[547] ^ 1 if len(s_u3_0) > 547 else 0), b"", PK_U3, False, "1970",
   "false at :1970: the WOTS+C part and counter are intact; the flipped authentication node gives a root other than sf_root", R450R)
VF("450-sl-other-sfroot", MSG, s_u3_none, b"", PK_U255, False, "1683", "false at :1683 (slh_dsa_verify): PK_U255 has the same pk_seed "
   "and sl_root as PK_U3 but another sf_root, and a stateless signature is bound to sf_root (:1857, :1935)",
   "impl/shrincs.py:1857, :1935; SHRINCS.md:3212, :3298")
# what the guards keep from happening in the helpers
R450H = "impl/shrincs.py:1347; SHRINCS.md:2463-2465, :2485"


def FP(vid, idx, h, sig, expected, reason, want):
    return add("450", vid, "fxmss_pubkey_from_sig", {"leaf_index": idx, "leaf_height": h, "signature": H(sig), "signature_len": len(sig),
               "message_digest": H(MD0), "pk_seed": H(PK)}, expected, reason, lambda: S.fxmss_pubkey_from_sig(idx, h, sig, MD0, PK),
               want=want, probe="fxmsspk|%d|%d|%s|%s|%s" % (idx, h, H(sig), H(MD0), H(PK)))


FP("450-h-fxmsspk-530", 1, 254, FX0, "16 bytes equal to PK_U3's sf_root: 530 bytes is the exact length for depth 1 (:1347 just inside)",
   R450H, ("bytes", 16))
FP("450-h-fxmsspk-531", 1, 254, FX0 + b"\x00", "AssertionError at :1347 (531 bytes for depth 1): the call 450-sf-549 would make if "
   ":1956 did not return first", R450H + "; impl/shrincs.py:1956-1957", ("assert", 1347))
FP("450-h-fxmsspk-h253", 1, 253, FX0, "AssertionError at :1347 (depth 2 needs 546 bytes): the call 450-ind-254-to-253 would make if "
   ":1956 did not return first", R450H + "; impl/shrincs.py:1956-1957", ("assert", 1347))
add("450", "450-h-slhverify-ctx256", "slh_dsa_verify", {"message": H(SF_ROOT_U3 + MSG), "signature": H(s_u3_none[1:]), "ctx": H(CTX256),
    "pk_seed": H(PK), "sl_root": H(SL_ROOT)},
    "AssertionError at :44 (to_bytes(len(ctx), 1) at :1669): the call :1935 would make if :1917-1918 did not return first",
    "impl/shrincs.py:1669, :1917-1918, :1935; SHRINCS.md:2901-2908 (slh_dsa_verify takes ctx: Bytes[:255])",
    lambda: S.slh_dsa_verify(SF_ROOT_U3 + MSG, s_u3_none[1:], CTX256, PK, SL_ROOT), want=("assert", 44),
    probe="slhverify|%s|%s|%s|%s|%s|%s" % (H(SF_ROOT_U3), H(MSG), H(s_u3_none[1:]), H(CTX256), H(PK), H(SL_ROOT)))
Z16, ZHT = bytes(16), bytes(S.HYPERTREE_SIGNATURE_SIZE)


def HT(vid, tree, leaf, expected, reason, want):
    return add("450", vid, "hypertree_verify", {"message": H(Z16), "signature": H(ZHT), "pk_seed": H(PK), "tree_index": tree,
               "leaf_index": leaf, "sl_root": H(SL_ROOT)}, expected, reason,
               lambda: S.hypertree_verify(Z16, ZHT, PK, tree, leaf, SL_ROOT), want=want,
               probe="htverify|%s|%s|%s|%d|%d|%s" % (H(Z16), H(ZHT), H(PK), tree, leaf, H(SL_ROOT)))


HT("450-h-htverify-tree2p36", 2**36, 0, "AssertionError at :1192 (tree_index 2**36): slh_dsa_digest_message reduces it modulo 2**36 "
   "first (:1587), so verification never passes it", "impl/shrincs.py:1192, :1587; SHRINCS.md:2156, :2815", ("assert", 1192))
HT("450-h-htverify-leaf512", 0, 512, "AssertionError at :1193 (leaf_index 512): reduced modulo 2**9 first (:1588)",
   "impl/shrincs.py:1193, :1588; SHRINCS.md:2157, :2816", ("assert", 1193))
HT("450-h-htverify-max-inside", 2**36 - 1, 511, "false at :1201: both indexes just inside; the zero signature gives a root other than sl_root",
   "impl/shrincs.py:1192-1201; SHRINCS.md:2156-2157", ("bool", False))

# ============ output ============
for name in ("meta",) + TASKS:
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
chk = {}


def CK(name, fn):
    try:
        chk[name] = bool(fn())
    except Exception as e:  # recorded, not hidden
        chk[name] = "error: %s %s" % (type(e).__name__, str(e)[:80])


OBS = {row["id"]: row["observed"]["reference"] for t in TASKS for row in out[t]}
hexof = lambda vid: bytes.fromhex(OBS.get(vid, {}).get("hex", ""))
# 446: the FORS roots against fors_sign / fors_pubkey_from_sig, tree boundaries and the leaf formula
try:
    ROOTS = [S.fors_node(SK, t, 13, PK, 0, 0, 0) for t in range(S.SPHX_FORS_COUNT)]
    MD17 = bytes(range(100, 100 + S.FORS_DIGEST_SIZE))
    FSIG = S.fors_sign(MD17, SK, PK, 0, 0, 0)
    IDX = S.base_2b(MD17, S.SPHX_FORS_HEIGHT, S.SPHX_FORS_COUNT)
except Exception as e:  # recorded, not hidden
    ROOTS, MD17, FSIG, IDX = [], b"", b"", []
    print("446 check setup failed: %r" % (e,), file=sys.stderr)
CK("446-roots-equal-vectors", lambda: ROOTS[0] == hexof("446-h13-i0") and ROOTS[9] == hexof("446-h13-i9"))
CK("446-fors-pubkey-is-T_k-of-the-ten-roots",
   lambda: S.fors_pubkey_from_sig(FSIG, MD17, PK, 0, 0, 0) == S.T_k(PK, S.ForsRoots(0, 0, 0), b"".join(ROOTS)))
CK("446-fors_sign-auth-tree0-level0", lambda: FSIG[16:32] == S.fors_node(SK, IDX[0] ^ 1, 0, PK, 0, 0, 0))
CK("446-fors_sign-auth-tree9-level12",
   lambda: FSIG[9 * 224 + 208:9 * 224 + 224] == S.fors_node(SK, ((9 * 2**13 + IDX[9]) >> 12) ^ 1, 12, PK, 0, 0, 0))
CK("446-root9-from-its-children", lambda: ROOTS[9] == S.H(PK, S.ForsTree(0, 0, 0, 13, 9),
   S.fors_node(SK, 18, 12, PK, 0, 0, 0) + hexof("446-h12-i19")))
CK("446-root1-from-its-children (tree boundary)", lambda: ROOTS[1] == S.H(PK, S.ForsTree(0, 0, 0, 13, 1),
   S.fors_node(SK, 2, 12, PK, 0, 0, 0) + S.fors_node(SK, 3, 12, PK, 0, 0, 0)))
CK("446-last-leaf", lambda: hexof("446-h0-i81919") == S.F(PK, S.ForsTree(0, 0, 0, 0, 81919), S.fors_sk_gen(SK, PK, 0, 0, 0, 81919)))
CK("446-h1-from-leaves", lambda: hexof("446-h1-i40959") == S.H(PK, S.ForsTree(0, 0, 0, 1, 40959),
   S.fors_node(SK, 81918, 0, PK, 0, 0, 0) + hexof("446-h0-i81919")))
# 447
CK("447-pubkey-from-seckey", lambda: all(S.shrincs_pubkey_from_seckey(sk) == pk for sk, pk in KEYS.values()))
CK("447-one-seed-one-pk_seed-and-sl_root", lambda: len({pk[:32] for _, pk in KEYS.values()}) == 1)
CK("447-structure-bytes-stored", lambda: all(KEYS[n][0][64:66] == st for n, st in STRUCT.items()))
CK("447-seed49-equals-u3", lambda: K49 == (SK_U3, PK_U3))
CK("447-seed47-lengths", lambda: len(K47[0]) == 81 and len(K47[1]) == 47)
CK("447-seed47-structure-at-63 (row reports 0003)", lambda: K47[0][63:65] == b"\x00\x03"
   and OBS.get("447-seed-47", {}).get("sf_structure") == "0003")
CK("447-u1-sf_root", lambda: KEYS["U1"][1][32:48] == S.H(PK, S.FxmssTree(255, 0),
   S.wots_c_pubkey_gen(SK, PK, 254, 0, 0, 1) + S.wots_c_pubkey_gen(SK, PK, 254, 1, 0, 1)))
CK("447-b1-sf_root", lambda: KEYS["B1"][1][32:48] == S.H(PK, S.FxmssTree(255, 0),
   S.wots_c_pubkey_gen(SK, PK, 254, 0, 1, 1) + S.wots_c_pubkey_gen(SK, PK, 254, 1, 1, 1)))
CK("447-u1-b1-differ (shape is in the WOTS+C PRF address)", lambda: KEYS["U1"][1][32:48] != KEYS["B1"][1][32:48])
CK("447-depth0-root-is-one-leaf", lambda: hexof("447-h-fxmss-d0") == S.wots_c_pubkey_gen(SK, PK, 255, 0, 0, 0))


# 448: bijections and every selected leaf meets fxmss_sign's entry assertions (:1289-1297)
def fx_ok(st, idx, h):
    shape, depth = st
    return (shape in (0, 1) and 255 - depth <= h < 255 and idx < 2**(255 - h) and (shape != 1 or depth <= 64)
            and (shape == 1 or idx in (0, 1)) and (255 - h == depth or (shape == 0 and idx == 1)))


CK("448-u3-bijection", lambda: [S.shrincs_sf_leaf_select(b"\x00\x03", c) for c in range(5)] == [(1, 254), (1, 253), (1, 252), (0, 252), None])
CK("448-b4-bijection", lambda: [S.shrincs_sf_leaf_select(b"\x01\x04", c) for c in range(17)] == [(c, 251) for c in range(16)] + [None])
CK("448-u255-256-distinct-leaves", lambda: len({S.shrincs_sf_leaf_select(b"\x00\xff", c) for c in range(256)}) == 256
   and S.shrincs_sf_leaf_select(b"\x00\xff", 256) is None)
CK("448-selected-leaves-meet-fxmss_sign-assertions", lambda: all(
    fx_ok(st, *S.shrincs_sf_leaf_select(st, c)) for st, cs in [(b"\x00\x01", range(2)), (b"\x01\x01", range(2)), (b"\x00\x03", range(4)),
    (b"\x01\x04", range(16)), (b"\x01\x08", (0, 255)), (b"\x00\xff", range(256)), (b"\x01\x40", (0, 2**64 - 1))] for c in cs))


# 449
def sf_len(st, ctr):
    idx, h = S.shrincs_sf_leaf_select(st, ctr)
    d = S.FXMSS_HEIGHT - h
    return 1 + 16 + S.ceildiv(min(d, S.FXMSS_INDEX_BITS), 8) + 2 + S.WOTS_C_CHAINS_SIZE + 16 * d


STATEFUL = [(s_u3_0, b"\x00\x03", 0), (s_u3_1_c255, b"\x00\x03", 1), (s_u3_2_empty, b"\x00\x03", 2), (s_u3_3, b"\x00\x03", 3),
            (s_u255_8, b"\x00\xff", 8), (s_u255_64, b"\x00\xff", 64), (s_u255_255, b"\x00\xff", 255), (s_b8_255, b"\x01\x08", 255)]
CK("449-stateful-lengths", lambda: all(len(s) == sf_len(st, c) for s, st, c in STATEFUL))
CK("449-stateful-headers", lambda: all(s[0] == S.shrincs_sf_leaf_select(st, c)[1] and
   S.from_bytes(s[17:17 + S.ceildiv(min(255 - s[0], 64), 8)]) == S.shrincs_sf_leaf_select(st, c)[0] for s, st, c in STATEFUL))
CK("449-optrand-ignored-on-the-stateful-path", lambda: s_u3_0_rand == s_u3_0 and len(s_u3_0) == 548)
CK("449-c4-equals-none", lambda: s_u3_c4 == s_u3_none and len(s_u3_none) == S.SHRINCS_SL_SIGNATURE_SIZE)
CK("449-sk81-shares-R-and-auth-node", lambda: s_sk81[1:17] == s_u3_0[1:17] and s_sk81[-16:] == s_u3_0[-16:] and s_sk81 != s_u3_0)
VALID = [(MSG, s_u3_0, b"", PK_U3), (MSG, s_u3_1_c255, CTX255, PK_U3), (b"", s_u3_2_empty, b"", PK_U3), (MSG, s_u3_3, b"", PK_U3),
         (MSG, s_u255_8, b"", PK_U255), (MSG, s_u255_64, b"", PK_U255), (MSG, s_u255_255, b"", PK_U255), (MSG, s_b8_255, b"", PK_B8),
         (MSG, s_u3_none, b"", PK_U3)]
CK("449-every-signature-verifies", lambda: all(S.shrincs_verify(m, s, c, pk) for m, s, c, pk in VALID))


# 450
def trace_consistent():
    early = ("1917", "1920", "1927", "1671", "1940", "1950", "1956", "1967")
    for row in out["450"]:
        if row["op"] != "shrincs_verify":
            continue
        o = row["observed"]["reference"]
        d = o.get("decided_at", "")
        if "trace failed" in d or (any(":" + k in d for k in early) and o.get("result") is not False):
            return False
    return True


CK("450-decided_at-consistent-with-R1", trace_consistent)
CK("450-counter-none", lambda: S.wots_c_map_digest(PK, MD0, 254, 1, CBAD) is None and S.wots_c_map_digest(PK, MD0, 254, 1, C0) is not None)
CK("450-fxmsspk-is-sf_root", lambda: hexof("450-h-fxmsspk-530") == SF_ROOT_U3)
chk["prerequisites-missing"] = MISSING
chk["as-read-mismatches"] = [vid for vid, w in WANT.items() if not matches(OBS.get(vid, {}), w)]
chk["counts"] = {t: len(out[t]) for t in TASKS}
print("==BEGIN checks==")
print(json.dumps(chk))
print("==END checks==")
