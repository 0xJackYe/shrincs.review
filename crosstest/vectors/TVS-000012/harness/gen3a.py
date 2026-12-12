"""Vector generator for TASK-000439 (xmss_sign), TASK-000440 (xmss_pubkey_from_sig), TASK-000441 (hypertree_sign)
and TASK-000442 (hypertree_verify): the entry assertions of each, from both sides, and the out-of-type inputs behind them.

Runs the R1 reference (impl/shrincs.py, blob 414ed01c at 4a01ad55) on each input and records what it does.
Written for a network-off sandbox; run it from this directory, next to impl/ (python3 gen3a.py > gen3a.out).
Output: JSON Lines between ==BEGIN <name>== / ==END <name>== markers (meta, 439, 440, 441, 442), then one input
line per vector for the wallet and node harnesses (==BEGIN probes==): <id>|<op>|<args...>, then the R1 self-checks
(==BEGIN checks==).

"observed" holds "reference" (R1 as published). Where a vector is outside an entry assertion and the rest of the
computation is cheap (or, for 441-ti-2p36, five trees), it also holds "reference_unchecked": the same R1 code with the
entry assertions of these four functions removed (the bodies are copied below from impl/shrincs.py:1073-1082,
1112-1125, 1156-1164 and 1195-1201; xmss_node's :1028-1029 stay). That is what an implementation that does not check
them (SHRINCS.md:517-518) computes; neither the node nor the wallet crate checks these index bounds.

Cost: the unit is one XMSS tree (512 WOTS-TW leaves). xmss_sign is about one tree, hypertree_sign five. Slow vectors:
439-kp0, 439-kp511, 439-kp511-lmax-tmax, 439-msg15, 439-msg17 (one tree each); 441-ti0-li0, 441-timax-limax and the
unchecked half of 441-ti-2p36 (five trees each). The XMSS and hypertree signatures are cached and reused by the 440
and 442 vectors, which then take milliseconds. sl_root and the checks add three trees: about 23 trees in all.
"""
import json, os, sys, traceback
if not __debug__:
    sys.exit("gen3a.py: run without -O / PYTHONOPTIMIZE; R1's assertions are what these vectors record")
sys.setrecursionlimit(400)
sys.path.insert(0, "impl")
import shrincs as S

H = lambda b: b.hex()
out = {"meta": [], "439": [], "440": [], "441": [], "442": [], "probes": []}


def site(tb):
    name = os.path.basename(tb.filename)
    return "impl/shrincs.py:%d" % tb.lineno if name == "shrincs.py" else "%s:%d" % (name, tb.lineno)


def run(fn):
    try:
        r = fn()
    except AssertionError:
        tb = traceback.extract_tb(sys.exc_info()[2])[-1]
        return {"result": "AssertionError", "at": site(tb)}
    except RecursionError:
        return {"result": "RecursionError"}
    except Exception as e:  # recorded, not hidden
        tb = traceback.extract_tb(sys.exc_info()[2])[-1]
        return {"result": type(e).__name__, "detail": str(e)[:120], "at": site(tb)}
    if isinstance(r, S.Err):
        return {"result": "Err", "error": type(r.error).__name__}
    if isinstance(r, bool):
        return {"result": r}
    if isinstance(r, (bytes, bytearray)):
        return {"result": "bytes", "len": len(r), "hex": H(r)}
    return {"result": repr(r)[:200]}


def add(task, vid, op, inp, expected, reason, fn, probe=None, unchecked=None):
    obs = {"reference": run(fn)}
    if unchecked is not None:
        obs["reference_unchecked"] = run(unchecked)
    out[task].append({"format": "shrincs-vector/1", "id": vid, "task": task, "op": op, "input": inp,
                      "expected": expected, "reason": reason, "observed": obs})
    for p in ([probe] if isinstance(probe, str) else probe or []):
        out["probes"].append(vid + "|" + p)
    return obs["reference"]


# ---------------- parameters, key and message ----------------
XH, TI_BITS, LAYERS = S.SPHX_XMSS_HEIGHT, S.SPHX_TREE_INDEX_BITS, S.SPHX_LAYER_COUNT
WSIG, XSIG, HTSIG = S.WOTS_TW_CHAINS_SIZE, S.SPHX_XMSS_SIGNATURE_SIZE, S.HYPERTREE_SIGNATURE_SIZE
assert (XH, TI_BITS, LAYERS, WSIG, XSIG, HTSIG) == (9, 36, 5, 560, 704, 3520)  # the R1 parameter set
LB, TB = 2**XH, 2**TI_BITS          # 512 leaves per XMSS tree; 2**36 bottom-layer trees
U32, U64 = 2**32, 2**64
TOP = LAYERS - 1                    # layer 4: the top tree, whose root is sl_root (impl/shrincs.py:1725)

SEED = bytes(range(48))             # the key of TVS-000003..6: sk_seed = 00..0f, pk_seed = 20..2f
SK, PK = SEED[0:16], SEED[32:48]
MSG = bytes(range(0xA0, 0xAF)) + b"\x00"    # 16 bytes; the last byte is 0, so MSG[:15] gives the same chain indexes
MSG15, MSG17 = MSG[:15], MSG + b"\xab"

_cache = {}
def cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]

def SL():      return cached("SL", lambda: S.xmss_node(SK, 0, XH, PK, TOP, 0))        # sl_root, as keygen computes it (:1725)
def SIG0():    return cached("SIG0", lambda: S.xmss_sign(MSG, SK, 0, PK, 0, 0))
def SIG511():  return cached("SIG511", lambda: S.xmss_sign(MSG, SK, LB - 1, PK, TOP, 0))
def SIGLMAX(): return cached("SIGLMAX", lambda: S.xmss_sign(MSG, SK, LB - 1, PK, 255, U64 - 1))
def SIGM15():  return cached("SIGM15", lambda: S.xmss_sign(MSG15, SK, LB - 1, PK, TOP, 0))
def SIGM17():  return cached("SIGM17", lambda: S.xmss_sign(MSG17, SK, LB - 1, PK, TOP, 0))
def HT00():    return cached("HT00", lambda: S.hypertree_sign(MSG, SK, PK, 0, 0))
def HTMAX():   return cached("HTMAX", lambda: S.hypertree_sign(MSG, SK, PK, TB - 1, LB - 1))


# ---------------- R1 bodies with the entry assertions of the four functions removed ----------------
def xmss_sign_unchecked(message, sk_seed, keypair_index, pk_seed, layer, tree_address):        # :1073-1082 without :1071
    sig = S.wots_tw_sign(message, sk_seed, pk_seed, layer, tree_address, keypair_index)
    auth_path = [b''] * S.SPHX_XMSS_HEIGHT
    for j in range(S.SPHX_XMSS_HEIGHT):
        sibling_index = (keypair_index >> j) ^ 1
        auth_path[j] = S.xmss_node(sk_seed, sibling_index, j, pk_seed, layer, tree_address)
    return sig + S.concat(auth_path)

def xmss_pubkey_from_sig_unchecked(keypair_index, signature, message, pk_seed, layer, tree_address):  # :1112-1125 without :1110
    wots_sig = signature[0:S.WOTS_TW_CHAINS_SIZE]
    xmss_auth = signature[S.WOTS_TW_CHAINS_SIZE:S.SPHX_XMSS_SIGNATURE_SIZE]
    node = S.wots_tw_pubkey_from_sig(wots_sig, message, pk_seed, layer, tree_address, keypair_index)
    for k in range(S.SPHX_XMSS_HEIGHT):
        parent = S.XmssTree(layer, tree_address, k + 1, keypair_index >> (k + 1))
        sibling = xmss_auth[k * 16:(k + 1) * 16]
        if (keypair_index >> k) % 2 == 1:
            node = S.H(pk_seed, parent, sibling + node)
        else:
            node = S.H(pk_seed, parent, node + sibling)
    return node

def hypertree_sign_unchecked(message, sk_seed, pk_seed, tree_index, leaf_index):              # :1156-1164 without :1153-1154
    sig = [b''] * S.SPHX_LAYER_COUNT
    for j in range(S.SPHX_LAYER_COUNT):
        layer_sig = xmss_sign_unchecked(message, sk_seed, leaf_index, pk_seed, j, tree_index)
        message = xmss_pubkey_from_sig_unchecked(leaf_index, layer_sig, message, pk_seed, j, tree_index)
        leaf_index = tree_index % (2**S.SPHX_XMSS_HEIGHT)
        tree_index >>= S.SPHX_XMSS_HEIGHT
        sig[j] = layer_sig
    return S.concat(sig)

def hypertree_verify_unchecked(message, signature, pk_seed, tree_index, leaf_index, sl_root):  # :1195-1201 without :1192-1193
    for j in range(S.SPHX_LAYER_COUNT):
        layer_sig = signature[j * S.SPHX_XMSS_SIGNATURE_SIZE:(j + 1) * S.SPHX_XMSS_SIGNATURE_SIZE]
        message = xmss_pubkey_from_sig_unchecked(leaf_index, layer_sig, message, pk_seed, j, tree_index)
        leaf_index = tree_index % (2**S.SPHX_XMSS_HEIGHT)
        tree_index >>= S.SPHX_XMSS_HEIGHT
    return message == sl_root


NOCHK = "SHRINCS.md:512-518 (entry assertions are normative for callers; an implementation need not check them at run time)"
TYPES = ("impl/shrincs.py:44; SHRINCS.md:494-495 (UInt8, UInt32, UInt64 are [0, 2**8), [0, 2**32), [0, 2**64); no value "
         "is negative), :536 (to_bytes(x, n) needs 0 <= x < 2**(8*n)); Python-only: the node and wallet types cannot hold it")
INERT = "SHRINCS.md:486-488 (Bytes[n] is exactly n bytes; the annotations are inert in R1 and bind the caller)"

# ============ TASK-000439: xmss_sign (impl/shrincs.py:1044-1082, assertion :1071) ============
R439 = ("impl/shrincs.py:1060, :1071; SHRINCS.md:1981, :2001 (keypair_index is a UInt32 below 2**SPHX_XMSS_HEIGHT = 512); "
        + NOCHK)
def XS(vid, msg, kp, layer, tree, expected, reason, fn=None, probe=True, unchecked=False):
    inp = {"message": H(msg), "sk_seed": H(SK), "keypair_index": kp, "pk_seed": H(PK), "layer": layer,
           "tree_address": tree}
    return add("439", vid, "xmss_sign", inp, expected, reason,
               fn or (lambda: S.xmss_sign(msg, SK, kp, PK, layer, tree)),
               probe=("xmsssign|%s|%s|%d|%s|%d|%d" % (H(msg), H(SK), kp, H(PK), layer, tree)) if probe else None,
               unchecked=(lambda: xmss_sign_unchecked(msg, SK, kp, PK, layer, tree)) if unchecked else None)
XS("439-kp512", MSG, LB, 0, 0, "AssertionError at :1071 (keypair_index 512 = 2**9, just outside); unchecked body: "
   "AssertionError at :1029 (xmss_node, sibling index 513 at height 0)", R439, unchecked=True)
XS("439-kp-u32max", MSG, U32 - 1, 0, 0, "AssertionError at :1071 (largest UInt32); unchecked body: AssertionError at "
   ":1029 (sibling index 2**32 - 2 at height 0)", R439, unchecked=True)
XS("439-kp-2p32", MSG, U32, 0, 0, "AssertionError at :1071 (outside UInt32; the tighter bound catches it first)",
   R439 + "; " + TYPES, probe=False)
XS("439-kp-neg1", MSG, -1, 0, 0, "AssertionError at :44, not :1071 (-1 < 512 passes; to_bytes(-1, 4) packs "
   "keypair_index into the first WOTS-TW PRF address, :783, :298, :280)", TYPES, probe=False)
XS("439-layer256", MSG, 0, 256, 0, "AssertionError at :44 (to_bytes(256, 1): layer is the first address field packed, "
   ":277)", TYPES, probe=False)
XS("439-layer256-kp512", MSG, LB, 256, 0, "AssertionError at :1071: the entry assertion fires before any address is "
   "packed", R439 + "; " + TYPES, probe=False)
XS("439-tree2p64", MSG, 0, 0, U64, "AssertionError at :44 (to_bytes(2**64, 8), :278)", TYPES, probe=False)
XS("439-kp0", MSG, 0, 0, 0, "704 bytes: a 560-byte WOTS-TW signature and 9 auth nodes; equal to bytes 0..703 of "
   "441-ti0-li0 (layer 0, tree 0, leaf 0)", R439 + " (lower edge, inside)", fn=SIG0)
XS("439-kp511", MSG, LB - 1, TOP, 0, "704 bytes; 440-kp511-valid recovers sl_root from it (017bd5a6..., the 438-h9-i0 "
   "root of TVS-000006)", R439 + " (upper edge, inside; layer 4 tree 0 is the top tree, impl/shrincs.py:1725)", fn=SIG511)
XS("439-kp511-lmax-tmax", MSG, LB - 1, 255, U64 - 1, "704 bytes: layer 255 and tree 2**64 - 1 are inside UInt8 and "
   "UInt64 though no caller passes them; 440-lmax-tmax-valid recovers 92641572... (438-h9-i0-lmax of TVS-000006)",
   R439 + "; SHRINCS.md:494-495 (upper edges of UInt8 and UInt64)", fn=SIGLMAX)
XS("439-msg15", MSG15, LB - 1, TOP, 0, "no check in R1: 704 bytes equal to 439-kp511 (base_2b zero-fills the missing "
   "byte and MSG[15] is 0)", INERT + "; impl/shrincs.py:66-68, :88 (zero fill), :780", fn=SIGM15)
XS("439-msg17", MSG17, LB - 1, TOP, 0, "no check in R1: 704 bytes equal to 439-kp511 (base_2b reads only the first 128 "
   "bits)", INERT + "; impl/shrincs.py:66-67, :699 (32 groups of 4 bits)", fn=SIGM17)

# ============ TASK-000440: xmss_pubkey_from_sig (impl/shrincs.py:1084-1125, assertion :1110) ============
R440 = ("impl/shrincs.py:1097, :1110; SHRINCS.md:2024, :2046 (keypair_index is a UInt32 below 2**SPHX_XMSS_HEIGHT = 512); "
        + NOCHK)
def XP(vid, kp, sig, msg, layer, tree, expected, reason, pk=PK, probe=True, unchecked=False):
    inp = {"keypair_index": kp, "signature": H(sig), "message": H(msg), "pk_seed": H(pk), "layer": layer,
           "tree_address": tree}
    return add("440", vid, "xmss_pubkey_from_sig", inp, expected, reason,
               lambda: S.xmss_pubkey_from_sig(kp, sig, msg, pk, layer, tree),
               probe=("xmsspkfromsig|%d|%s|%s|%s|%d|%d" % (kp, H(sig), H(msg), H(pk), layer, tree)) if probe else None,
               unchecked=(lambda: xmss_pubkey_from_sig_unchecked(kp, sig, msg, pk, layer, tree)) if unchecked else None)
s511, s0, slmax = SIG511(), SIG0(), SIGLMAX()
XP("440-kp511-valid", LB - 1, s511, MSG, TOP, 0, "16 bytes = sl_root (017bd5a6...)", R440 + " (upper edge, inside)")
XP("440-kp0-valid", 0, s0, MSG, 0, 0, "16 bytes: the root of (layer 0, tree 0), which 441-ti0-li0 signs at layer 1",
   R440 + " (lower edge, inside)")
XP("440-kp510-wrong-leaf", LB - 2, s511, MSG, TOP, 0, "16 bytes, not sl_root: 510 is inside the bound but is not the "
   "signed leaf", R440 + " (inside: the root comparison of the caller, not the bound, rejects it)")
XP("440-kp512", LB, s511, MSG, TOP, 0, "AssertionError at :1110 (keypair_index 512, just outside); unchecked body: 16 "
   "bytes, not sl_root", R440, unchecked=True)
XP("440-kp-u32max", U32 - 1, s511, MSG, TOP, 0, "AssertionError at :1110 (largest UInt32); unchecked body: 16 bytes, "
   "not sl_root", R440, unchecked=True)
XP("440-kp-2p32", U32, s511, MSG, TOP, 0, "AssertionError at :1110 (outside UInt32; the tighter bound catches it first)",
   R440 + "; " + TYPES, probe=False)
XP("440-kp-neg1", -1, s511, MSG, TOP, 0, "AssertionError at :44, not :1110 (-1 < 512 passes; to_bytes(-1, 4) packs "
   "keypair_index into the first chain step's WotsTwHash address, :818, :648, :290-291)", TYPES, probe=False)
XP("440-layer256", LB - 1, s511, MSG, 256, 0, "AssertionError at :44 (to_bytes(256, 1) in the first chain step's "
   "address)", TYPES, probe=False)
XP("440-tree2p64", LB - 1, s511, MSG, TOP, U64, "AssertionError at :44 (to_bytes(2**64, 8) in the first chain step's "
   "address)", TYPES, probe=False)
XP("440-lmax-tmax-valid", LB - 1, slmax, MSG, 255, U64 - 1, "16 bytes = 92641572... (xmss_node(sk_seed, 0, 9, pk_seed, "
   "255, 2**64 - 1), 438-h9-i0-lmax of TVS-000006)", R440 + "; SHRINCS.md:494-495 (upper edges of UInt8 and UInt64)")
XP("440-sig703", LB - 1, s511[:XSIG - 1], MSG, TOP, 0, "no check in R1: 16 bytes, not sl_root (the last auth node is "
   "15 bytes, so H hashes 31)", INERT + "; SHRINCS.md:2025, :2048-2049; impl/shrincs.py:1112-1113, :1119")
XP("440-sig705", LB - 1, s511 + b"\x00", MSG, TOP, 0, "no check in R1: 16 bytes = sl_root (the slices at :1112-1113 "
   "never read byte 704)", INERT + "; SHRINCS.md:2025, :2048-2049")
XP("440-sig0", LB - 1, b"", MSG, TOP, 0, "no check in R1: 16 bytes, not sl_root (every chain value and every sibling "
   "is empty)", INERT + "; SHRINCS.md:2025; impl/shrincs.py:819, :1119")
XP("440-msg15", LB - 1, s511, MSG15, TOP, 0, "no check in R1: 16 bytes = sl_root (zero fill; MSG[15] is 0)",
   INERT + "; impl/shrincs.py:66-68, :88, :815")
XP("440-msg17", LB - 1, s511, MSG17, TOP, 0, "no check in R1: 16 bytes = sl_root (byte 16 is never read)",
   INERT + "; impl/shrincs.py:66-67, :699")
XP("440-pkseed15", LB - 1, s511, MSG, TOP, 0, "no check in R1: 16 bytes, not sl_root (every tweakable hash takes the "
   "15-byte seed)", INERT + "; impl/shrincs.py:414, :462, :478", pk=PK[:15])

# ============ TASK-000441: hypertree_sign (impl/shrincs.py:1130-1164, assertions :1153, :1154) ============
R441 = ("impl/shrincs.py:1144-1145, :1153-1154; SHRINCS.md:2094-2095, :2111-2112 (tree_index is a UInt64 below "
        "2**SPHX_TREE_INDEX_BITS = 2**36, leaf_index a UInt32 below 2**SPHX_XMSS_HEIGHT = 512); " + NOCHK)
def HS(vid, ti, li, expected, reason, fn=None, probe=True, unchecked=False):
    inp = {"message": H(MSG), "sk_seed": H(SK), "pk_seed": H(PK), "tree_index": ti, "leaf_index": li}
    return add("441", vid, "hypertree_sign", inp, expected, reason,
               fn or (lambda: S.hypertree_sign(MSG, SK, PK, ti, li)),
               probe=("htsign|%s|%s|%s|%d|%d" % (H(MSG), H(SK), H(PK), ti, li)) if probe else None,
               unchecked=(lambda: hypertree_sign_unchecked(MSG, SK, PK, ti, li)) if unchecked else None)
HS("441-ti-2p36", TB, 0, "AssertionError at :1153 (tree_index 2**36, just outside); unchecked body (slow, five trees): "
   "3520 bytes whose layer-4 tree is 1, not 0, so they do not verify under sl_root", R441, unchecked=True)
HS("441-ti-u64max", U64 - 1, 0, "AssertionError at :1153 (largest UInt64)", R441)
HS("441-ti-2p64", U64, 0, "AssertionError at :1153 (outside UInt64; the tighter bound catches it first)",
   R441 + "; " + TYPES, probe=False)
HS("441-li-512", 0, LB, "AssertionError at :1154 (leaf_index 512, just outside); unchecked body: AssertionError at "
   ":1029 (xmss_node, sibling 513, reached through xmss_sign without :1071)", R441, unchecked=True)
HS("441-li-u32max", 0, U32 - 1, "AssertionError at :1154 (largest UInt32); unchecked body: AssertionError at :1029",
   R441, unchecked=True)
HS("441-li-2p32", 0, U32, "AssertionError at :1154 (outside UInt32; the tighter bound catches it first)",
   R441 + "; " + TYPES, probe=False)
HS("441-both-out", TB, LB, "AssertionError at :1153 (tree_index is checked first); unchecked body: AssertionError at "
   ":1029", R441, unchecked=True)
HS("441-ti-neg1", -1, 0, "AssertionError at :44, not :1153 (-1 < 2**36 passes, so do :1154 and xmss_sign's :1071; "
   "to_bytes(-1, 8) packs tree_address into the first WOTS-TW PRF address)", TYPES, probe=False)
HS("441-li-neg1", 0, -1, "AssertionError at :44, not :1154 (-1 < 512 passes here and at xmss_sign :1071; "
   "to_bytes(-1, 4) packs keypair_index)", TYPES, probe=False)
HS("441-ti0-li0", 0, 0, "3520 bytes = 5 XMSS signatures of 704 bytes; bytes 0..703 equal 439-kp0; "
   "442-ti0-li0-valid verifies it (slow, five trees)", R441 + " (lower edges, inside)", fn=HT00)
HS("441-timax-limax", TB - 1, LB - 1, "3520 bytes; every layer signs with leaf 511 and layer 4 is tree 0 "
   "((2**36 - 1) >> 36 = 0), so its last 144 bytes equal those of 439-kp511; 442-timax-limax-valid verifies it "
   "(slow, five trees)", R441 + " (upper edges, inside); impl/shrincs.py:1160-1161", fn=HTMAX)

# ============ TASK-000442: hypertree_verify (impl/shrincs.py:1166-1201, assertions :1192, :1193) ============
R442 = ("impl/shrincs.py:1182-1183, :1192-1193; SHRINCS.md:2137-2138, :2156-2157 (tree_index below 2**36, leaf_index "
        "below 512); " + NOCHK)
def HV(vid, msg, sig, ti, li, root, expected, reason, probe=True, unchecked=False):
    inp = {"message": H(msg), "signature": H(sig), "pk_seed": H(PK), "tree_index": ti, "leaf_index": li,
           "sl_root": H(root)}
    return add("442", vid, "hypertree_verify", inp, expected, reason,
               lambda: S.hypertree_verify(msg, sig, PK, ti, li, root),
               probe=("htverify|%s|%s|%s|%d|%d|%s" % (H(msg), H(sig), H(PK), ti, li, H(root))) if probe else None,
               unchecked=(lambda: hypertree_verify_unchecked(msg, sig, PK, ti, li, root)) if unchecked else None)
ht00, htmax, sl = HT00(), HTMAX(), SL()
HV("442-ti0-li0-valid", MSG, ht00, 0, 0, sl, "true (the recovered root equals sl_root, :1201)",
   R442 + " (lower edges, inside)")
HV("442-timax-limax-valid", MSG, htmax, TB - 1, LB - 1, sl, "true", R442 + " (upper edges, inside)")
HV("442-ti-2p36", MSG, ht00, TB, 0, sl, "AssertionError at :1192 (tree_index 2**36, just outside); unchecked body: "
   "false (the five layers use trees 2**36 >> 9j, not 0)", R442, unchecked=True)
HV("442-ti-2p37m1", MSG, htmax, 2**37 - 1, LB - 1, sl, "AssertionError at :1192; unchecked body: false. Its low 36 "
   "bits are those of 442-timax-limax-valid, so only an implementation that reduced tree_index mod 2**36 would accept "
   "it", R442, unchecked=True)
HV("442-ti-u64max", MSG, htmax, U64 - 1, LB - 1, sl, "AssertionError at :1192 (largest UInt64); unchecked body: false",
   R442, unchecked=True)
HV("442-ti-2p64", MSG, ht00, U64, 0, sl, "AssertionError at :1192 (outside UInt64; the tighter bound catches it first)",
   R442 + "; " + TYPES, probe=False)
HV("442-li-512", MSG, ht00, 0, LB, sl, "AssertionError at :1193 (leaf_index 512, just outside); unchecked body: false "
   "(leaf 512's WOTS-TW addresses differ from leaf 0's; only an implementation that reduced leaf_index mod 512 would "
   "accept it)", R442, unchecked=True)
HV("442-li-u32max", MSG, htmax, TB - 1, U32 - 1, sl, "AssertionError at :1193 (largest UInt32); unchecked body: false "
   "(its low 9 bits are 511, the signed leaf; only a mod-512 reduction would accept it)", R442, unchecked=True)
HV("442-li-2p32", MSG, ht00, 0, U32, sl, "AssertionError at :1193 (outside UInt32; the tighter bound catches it first)",
   R442 + "; " + TYPES, probe=False)
HV("442-both-out", MSG, ht00, TB, LB, sl, "AssertionError at :1192 (tree_index is checked first); unchecked body: false",
   R442, unchecked=True)
HV("442-ti-neg1", MSG, ht00, -1, 0, sl, "AssertionError at :44, not :1192 (-1 < 2**36 passes, so do :1193 and :1110; "
   "to_bytes(-1, 8) packs tree_address into the first chain step's address)", TYPES, probe=False)
HV("442-li-neg1", MSG, ht00, 0, -1, sl, "AssertionError at :44, not :1193 (-1 < 512 passes here and at :1110; "
   "to_bytes(-1, 4) packs keypair_index)", TYPES, probe=False)
HV("442-wrong-ti", MSG, ht00, 1, 0, sl, "false (inside the bounds; the signature is for tree 0)",
   R442 + " (inside: the root comparison, :1201, rejects it)")
HV("442-wrong-li", MSG, htmax, TB - 1, LB - 2, sl, "false (inside the bounds; the signature is for leaf 511)",
   R442 + " (inside: the root comparison, :1201, rejects it)")
HV("442-sig3521", MSG, ht00 + b"\x00", 0, 0, sl, "no check in R1: true (the slices at :1196 never read byte 3520)",
   INERT + "; SHRINCS.md:2135, :2160; impl/shrincs.py:1195-1196")
HV("442-sig3519", MSG, ht00[:HTSIG - 1], 0, 0, sl, "no check in R1: false (the layer-4 slice is 703 bytes and its "
   "last auth node 15)", INERT + "; SHRINCS.md:2135, :2160; impl/shrincs.py:1196, :1119")
HV("442-sig7040", MSG, ht00 + ht00, 0, 0, sl, "no check in R1: true (only the first 5 * 704 bytes are read)",
   INERT + "; SHRINCS.md:2159-2160; impl/shrincs.py:1195-1196")
HV("442-sig0-msg-is-root", sl, b"", 0, 0, sl, "no check in R1: false (five layers over empty slices give a 16-byte "
   "value, not sl_root)", INERT + "; SHRINCS.md:2135, :2159-2165; impl/shrincs.py:1195-1201")
HV("442-msg15", MSG15, ht00, 0, 0, sl, "no check in R1: true (zero fill at layer 0; MSG[15] is 0)",
   INERT + "; impl/shrincs.py:66-68, :88")
HV("442-msg17", MSG17, ht00, 0, 0, sl, "no check in R1: true (byte 16 is never read)",
   INERT + "; impl/shrincs.py:66-67, :699")
HV("442-root15", MSG, ht00, 0, 0, sl[:15], "no check in R1: false (16 bytes never equal 15, :1201)",
   INERT + "; SHRINCS.md:2139")
HV("442-root17", MSG, ht00, 0, 0, sl + b"\x00", "no check in R1: false (:1201)", INERT + "; SHRINCS.md:2139")

out["meta"].append({"seed": H(SEED), "sk_seed": H(SK), "pk_seed": H(PK), "message": H(MSG), "sl_root": H(SL()),
                    "note": "sl_root = xmss_node(sk_seed, 0, 9, pk_seed, 4, 0), bytes 16..31 of the shrincs_keygen "
                            "public key; the hypertree vectors sign and verify under it"})

for name in ("meta", "439", "440", "441", "442"):
    print("==BEGIN %s==" % name)
    for row in out[name]:
        print(json.dumps(row, separators=(",", ":")))
    print("==END %s==" % name)
print("==BEGIN probes==")
for line in out["probes"]:
    print(line)
print("==END probes==")


# R1 self-checks: identities between the vectors, and ties to TVS-000006
def ck(fn):
    try:
        return bool(fn())
    except Exception as e:  # a check that raises is reported, not hidden
        return "%s: %s" % (type(e).__name__, str(e)[:80])

# Added in the confirmation pass (CHANGES.md): the impl/shrincs.py frames of an AssertionError, outermost first, so the
# ':44' rows can be tied to the address field the reasons name. A wanted entry may be a set or range of lines, for a
# call written over several lines.
def frames(fn):
    try:
        fn()
    except AssertionError:
        return [t.lineno for t in traceback.extract_tb(sys.exc_info()[2]) if os.path.basename(t.filename) == "shrincs.py"]
    return None

def frames_are(fn, *want):
    got = frames(fn)
    if got is None or len(got) != len(want) or not all(
            g in (w if isinstance(w, (set, range)) else {w}) for g, w in zip(got, want)):
        raise ValueError("shrincs.py frames %s" % got)
    return True

C818, S290 = range(818, 822), {290, 291}       # wots_tw_chain_iter( spans :818-821; self.pack( spans :290-291
def unchecked_441_ti_2p36():
    row = next(r for r in out["441"] if r["id"] == "441-ti-2p36")
    return bytes.fromhex(row["observed"]["reference_unchecked"]["hex"])
def R0(): return cached("R0", lambda: S.xmss_pubkey_from_sig(0, SIG0(), MSG, PK, 0, 0))
L4A0 = 4 * XSIG + WSIG                          # offset of the layer-4 auth node 0 in a hypertree signature

chk = {
    "sl_root-prefix-017bd5a6-as-TVS-000006-438-h9-i0": ck(lambda: H(SL()).startswith("017bd5a6")),
    "sl_root-is-keygen-pubkey-16-32": ck(lambda: SL() == S.shrincs_keygen(SEED, b"\x00\x03")[1][16:32]),
    "439-kp0-is-441-ti0-li0-layer0": ck(lambda: SIG0() == HT00()[0:XSIG]),
    "439-kp511-wots-part-is-wots_tw_sign": ck(lambda: SIG511()[:WSIG] == S.wots_tw_sign(MSG, SK, PK, TOP, 0, LB - 1)),
    "439-kp511-auth0-is-leaf510": ck(lambda: SIG511()[WSIG:WSIG + 16] == S.wots_tw_pubkey_gen(SK, PK, TOP, 0, LB - 2)),
    "439-kp511-wots-recovers-leaf511": ck(lambda: S.wots_tw_pubkey_from_sig(SIG511()[:WSIG], MSG, PK, TOP, 0, LB - 1)
                                          == S.wots_tw_pubkey_gen(SK, PK, TOP, 0, LB - 1)),
    "439-msg15-equals-439-kp511": ck(lambda: SIGM15() == SIG511()),
    "439-msg17-equals-439-kp511": ck(lambda: SIGM17() == SIG511()),
    "440-kp511-recovers-sl_root": ck(lambda: S.xmss_pubkey_from_sig(LB - 1, SIG511(), MSG, PK, TOP, 0) == SL()),
    "440-lmax-recovers-xmss_node-root": ck(lambda: S.xmss_pubkey_from_sig(LB - 1, SIGLMAX(), MSG, PK, 255, U64 - 1)
                                           == S.xmss_node(SK, 0, XH, PK, 255, U64 - 1)),
    "440-lmax-prefix-92641572-as-TVS-000006-438-h9-i0-lmax": ck(lambda: H(S.xmss_pubkey_from_sig(
        LB - 1, SIGLMAX(), MSG, PK, 255, U64 - 1)).startswith("92641572")),
    "441-ti0-li0-verifies": ck(lambda: S.hypertree_verify(MSG, HT00(), PK, 0, 0, SL()) is True),
    "441-timax-limax-verifies": ck(lambda: S.hypertree_verify(MSG, HTMAX(), PK, TB - 1, LB - 1, SL()) is True),
    "441-timax-limax-top-auth-is-439-kp511-auth": ck(lambda: HTMAX()[-16 * XH:] == SIG511()[-16 * XH:]),
    "unchecked-copies-agree-with-R1-inside-the-bounds": ck(lambda:
        xmss_pubkey_from_sig_unchecked(LB - 1, SIG511(), MSG, PK, TOP, 0)
        == S.xmss_pubkey_from_sig(LB - 1, SIG511(), MSG, PK, TOP, 0)
        and hypertree_verify_unchecked(MSG, HTMAX(), PK, TB - 1, LB - 1, SL()) is True
        and hypertree_verify_unchecked(MSG, HT00(), PK, 0, 0, SL()) is True
        and hypertree_verify_unchecked(MSG, HT00(), PK, 1, 0, SL()) is False),
    # ---- added in the confirmation pass (CHANGES.md) ----
    "439-kp-neg1-fires-packing-keypair_index-of-the-first-PRF-address": ck(lambda: frames_are(
        lambda: S.xmss_sign(MSG, SK, -1, PK, 0, 0), 1074, 783, 513, 298, 280, 44)),
    "439-layer256-fires-packing-layer-of-the-first-PRF-address": ck(lambda: frames_are(
        lambda: S.xmss_sign(MSG, SK, 0, PK, 256, 0), 1074, 783, 513, 298, 277, 44)),
    "439-tree2p64-fires-packing-tree_address-of-the-first-PRF-address": ck(lambda: frames_are(
        lambda: S.xmss_sign(MSG, SK, 0, PK, 0, U64), 1074, 783, 513, 298, 278, 44)),
    "440-kp-neg1-fires-packing-keypair_index-of-the-first-chain-step": ck(lambda: frames_are(
        lambda: S.xmss_pubkey_from_sig(-1, SIG511(), MSG, PK, TOP, 0), 1115, C818, 648, 462, S290, 280, 44)),
    "440-layer256-fires-packing-layer-of-the-first-chain-step": ck(lambda: frames_are(
        lambda: S.xmss_pubkey_from_sig(LB - 1, SIG511(), MSG, PK, 256, 0), 1115, C818, 648, 462, S290, 277, 44)),
    "440-tree2p64-fires-packing-tree_address-of-the-first-chain-step": ck(lambda: frames_are(
        lambda: S.xmss_pubkey_from_sig(LB - 1, SIG511(), MSG, PK, TOP, U64), 1115, C818, 648, 462, S290, 278, 44)),
    "441-ti-neg1-fires-packing-tree_address-of-the-first-PRF-address": ck(lambda: frames_are(
        lambda: S.hypertree_sign(MSG, SK, PK, -1, 0), 1158, 1074, 783, 513, 298, 278, 44)),
    "441-li-neg1-fires-packing-keypair_index-of-the-first-PRF-address": ck(lambda: frames_are(
        lambda: S.hypertree_sign(MSG, SK, PK, 0, -1), 1158, 1074, 783, 513, 298, 280, 44)),
    "442-ti-neg1-fires-packing-tree_address-of-the-first-chain-step": ck(lambda: frames_are(
        lambda: S.hypertree_verify(MSG, HT00(), PK, -1, 0, SL()), 1197, 1115, C818, 648, 462, S290, 278, 44)),
    "442-li-neg1-fires-packing-keypair_index-of-the-first-chain-step": ck(lambda: frames_are(
        lambda: S.hypertree_verify(MSG, HT00(), PK, 0, -1, SL()), 1197, 1115, C818, 648, 462, S290, 280, 44)),
    "440-kp0-valid-is-xmss_node-root-of-layer0-tree0": ck(lambda: R0() == S.xmss_node(SK, 0, XH, PK, 0, 0)),
    "440-kp0-valid-is-the-message-441-ti0-li0-signs-at-layer1": ck(lambda:
        S.wots_tw_pubkey_from_sig(HT00()[XSIG:XSIG + WSIG], R0(), PK, 1, 0, 0) == S.wots_tw_pubkey_gen(SK, PK, 1, 0, 0)),
    "441-timax-limax-signs-leaf-511-at-every-layer": ck(lambda: all(
        HTMAX()[j * XSIG + WSIG:j * XSIG + WSIG + 16] == S.wots_tw_pubkey_gen(SK, PK, j, (TB - 1) >> (XH * j), LB - 2)
        for j in range(LAYERS))),
    "441-ti-2p36-unchecked-layer4-auth0-is-leaf1-of-tree1-not-tree0": ck(lambda:
        unchecked_441_ti_2p36()[L4A0:L4A0 + 16] == S.wots_tw_pubkey_gen(SK, PK, TOP, 1, 1)
        and unchecked_441_ti_2p36()[L4A0:L4A0 + 16] != S.wots_tw_pubkey_gen(SK, PK, TOP, 0, 1)),
    "441-ti-2p36-unchecked-does-not-verify-under-sl_root": ck(lambda:
        hypertree_verify_unchecked(MSG, unchecked_441_ti_2p36(), PK, TB, 0, SL()) is False
        and S.hypertree_verify(MSG, unchecked_441_ti_2p36(), PK, 0, 0, SL()) is False),
    "441-ti-2p36-unchecked-verifies-unchecked-under-the-layer4-tree1-root": ck(lambda:
        hypertree_verify_unchecked(MSG, unchecked_441_ti_2p36(), PK, TB, 0, S.xmss_node(SK, 0, XH, PK, TOP, 1)) is True),
}
print("==BEGIN checks==")
print(json.dumps(chk))
print("==END checks==")
