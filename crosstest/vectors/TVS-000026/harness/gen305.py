"""Vector generator for TASK-000305: the closure claim of SHRINCS.md:517 ("When the inputs of shrincs_keygen,
shrincs_sign and shrincs_verify meet their annotated types, no entry assertion in this specification fails"),
probed from the three public functions only.

Runs the R1 reference (impl/shrincs.py, blob 414ed01c at 4a01ad55, unchanged) on each input and records:
  - its result (bytes, bool, Err, or the exception and the impl/shrincs.py line it was raised at);
  - every entry assertion evaluated on the way, with the smallest margin seen ("margin": how far the asserted value
    is from making the assertion fail; 0 = at the bound and still holding; negative = fails), and the arguments at
    that minimum. Boolean assertions (shape and equality tests) are counted only;
  - every value-type annotation (UInt8..UInt64, Bytes[n], Bytes[a:b], Array[T, n]; SHRINCS.md:486-496, :556) of
    every argument and return value of every function called, including the fields of every ADRS packed. A value
    outside its annotation is a "violation". For the range annotations (UInt*, Bytes[a:b]) the ones whose upper end
    was reached exactly are listed ("upper_bound_reached").
The instrumentation wraps the module's functions (and Address.pack) from outside: each wrapper computes the margins,
then calls the original R1 function with the same arguments and returns its result. R1's own assertions still run
(the wrappers never catch anything). Every vector is also run once without the wrappers, and the two results must be
equal (the "instrumented result equals the plain result" lines of the checks block).

Written for a network-off sandbox; run it from this directory, next to impl/, with assertions on:
  python3 -I gen305.py > gen305.out
Output: JSON Lines between ==BEGIN <name>== / ==END <name>== markers (meta, keys, vectors, sweep, checks), then one
input line per vector and sweep case for the wallet and node harnesses (==BEGIN probes==):
  <id>|verify|<message>|<signature>|<ctx>|<pubkey>
  <id>|sign|<message>|<ctx>|<seckey>|<state_ctr or none>|<opt_rand or none>[|<R1 signature, sweep lines only>]
  <id>|keygen|<seed>|<sf_structure>
(all hex). The vector inputs are my own (MIT); no upstream vector row is used.
"""
import dataclasses, hashlib, json, os, random, sys, time, traceback, typing
if not __debug__:
    sys.exit("gen305.py: run without -O / PYTHONOPTIMIZE; R1's assertions are what these vectors record")
sys.setrecursionlimit(20000)
sys.path.insert(0, "impl")
import shrincs as S

T0 = time.time()
SMOKE = "--smoke" in sys.argv  # a quick trial of the harness: no stateless signing, a small sweep
H = lambda b: b.hex()
OUT = {"meta": [], "keys": [], "vectors": [], "sweep": [], "checks": [], "probes": []}
CHECKS = []


def ck(name, ok, detail=""):
    CHECKS.append({"check": name, "ok": bool(ok), "detail": detail})


def log(msg):
    print("[%7.1fs] %s" % (time.time() - T0, msg), file=sys.stderr, flush=True)


# ------------------------------------------------------------------------------------------------------------------
# Instrumentation
# ------------------------------------------------------------------------------------------------------------------
REC = None  # the current Recorder; wrappers write into it


def short(v):
    if isinstance(v, (bytes, bytearray)):
        return "0x" + v.hex() if 0 < len(v) <= 8 else "%d bytes" % len(v)
    if isinstance(v, bool) or v is None:
        return repr(v)
    if isinstance(v, int):
        return str(v)
    if isinstance(v, (list, tuple)):
        return "%s of %d" % (type(v).__name__, len(v))
    return type(v).__name__


class Recorder:
    """a: entry assertions, key -> [evaluations, min margin, args at min, fails].
    t: annotations, key -> [checks, min lower margin, min upper margin, violations, first violation]."""

    def __init__(self):
        self.a, self.t, self.calls = {}, {}, 0

    def amark(self, key, m, a, names):
        r = self.a.get(key)
        if r is None:
            r = self.a[key] = [0, None, None, 0]
        r[0] += 1
        if m is None:
            return
        if m is True or m is False:
            if m is False:
                r[3] += 1
            return
        if r[1] is None or m < r[1]:
            r[1] = m
            r[2] = ", ".join("%s=%s" % (n, short(x)) for n, x in zip(names, a) if n not in ("sk_seed", "pk_seed"))
        if m < 0:
            r[3] += 1

    def tmark(self, key, res, v):
        ok, lo, hi, desc = res
        r = self.t.get(key)
        if r is None:
            r = self.t[key] = [0, None, None, 0, None]
        r[0] += 1
        if lo is not None and (r[1] is None or lo < r[1]):
            r[1] = lo
        if hi is not None and (r[2] is None or hi < r[2]):
            r[2] = hi
        if not ok:
            r[3] += 1
            if r[4] is None:
                r[4] = "%s where the annotation is %s" % (short(v), desc)

    def merge(self, other, label=""):
        for k, (n, m, at, f) in other.a.items():
            r = self.a.setdefault(k, [0, None, None, 0])
            r[0] += n
            r[3] += f
            if m is not None and (r[1] is None or m < r[1]):
                r[1], r[2] = m, ("[%s] %s" % (label, at) if label else at)
        for k, (n, lo, hi, v, s) in other.t.items():
            r = self.t.setdefault(k, [0, None, None, 0, None])
            r[0] += n
            r[3] += v
            if lo is not None and (r[1] is None or lo < r[1]):
                r[1] = lo
            if hi is not None and (r[2] is None or hi < r[2]):
                r[2] = hi
            if r[4] is None:
                r[4] = s

    def report(self):
        ea = {}
        for k in sorted(self.a, key=site_order):
            n, m, at, f = self.a[k]
            e = {"evaluated": n, "fails": f}
            if m is not None:
                e["min_margin"] = m
                e["at"] = at
            ea[k] = e
        viol = [{"where": k, "count": r[3], "first": r[4]} for k, r in sorted(self.t.items()) if r[3]]
        upper = sorted(k for k, r in self.t.items() if r[2] == 0 and not r[3])
        return {"entry_assertions": ea,
                "annotations": {"checked": sum(r[0] for r in self.t.values()), "violations": viol,
                                "upper_bound_reached": upper}}


def site_order(k):
    # "impl/shrincs.py:1071" or "impl/shrincs.py:44 hi, to_bytes(x, 8) from :605"
    try:
        return (int(k.split(":")[1].split(" ")[0]), k)
    except Exception:
        return (10**9, k)


L = "impl/shrincs.py:"
# Entry assertions of R1 (impl/shrincs.py), as margin functions of the bound arguments. Each lambda reads the same
# expression as the assert line it is keyed by; None means "not evaluable here" (R1 fails on an earlier line).
E = 2 ** S.SPHX_TREE_INDEX_BITS - 1
ACHECKS = {
    "ceildiv": [(L + "20", lambda a: a[0]), (L + "21", lambda a: a[1] - 1)],
    "replicate": [(L + "26 lower", lambda a: a[0]), (L + "26 upper", lambda a: 255 - a[0]), (L + "27", lambda a: a[1])],
    "zeros": [(L + "32", lambda a: a[0])],
    "xor": [(L + "59", lambda a: len(a[0]) == len(a[1]))],
    "base_2b": [(L + "78", lambda a: a[1] - 1), (L + "79", lambda a: a[2] - 1)],
    "wots_tw_chain_iter": [(L + "645 lower", lambda a: a[2] - a[1]), (L + "645 upper", lambda a: 2 ** S.WOTS_TW_CHAIN_BITS - 1 - a[2])],
    "wots_c_chain_iter": [(L + "680 lower", lambda a: a[2] - a[1]), (L + "680 upper", lambda a: 2 ** S.WOTS_C_CHAIN_BITS - 1 - a[2])],
    "xmss_node": [(L + "1028", lambda a: S.SPHX_XMSS_HEIGHT - a[2]),
                  (L + "1029", lambda a: 2 ** (S.SPHX_XMSS_HEIGHT - a[2]) - 1 - a[1] if a[2] <= S.SPHX_XMSS_HEIGHT else None)],
    "xmss_sign": [(L + "1071", lambda a: 2 ** S.SPHX_XMSS_HEIGHT - 1 - a[2])],
    "xmss_pubkey_from_sig": [(L + "1110", lambda a: 2 ** S.SPHX_XMSS_HEIGHT - 1 - a[0])],
    "hypertree_sign": [(L + "1153", lambda a: E - a[3]), (L + "1154", lambda a: 2 ** S.SPHX_XMSS_HEIGHT - 1 - a[4])],
    "hypertree_verify": [(L + "1192", lambda a: E - a[3]), (L + "1193", lambda a: 2 ** S.SPHX_XMSS_HEIGHT - 1 - a[4])],
    "fxmss_node": [(L + "1231", lambda a: a[4] in (S.FXMSS_SHAPE_UNBALANCED, S.FXMSS_SHAPE_BALANCED)),
                   (L + "1232", lambda a: a[5] - (S.FXMSS_HEIGHT - a[2])),
                   (L + "1233", lambda a: 2 ** (S.FXMSS_HEIGHT - a[2]) - 1 - a[1] if a[2] <= S.FXMSS_HEIGHT else None),
                   (L + "1235", lambda a: S.FXMSS_INDEX_BITS - a[5] if a[4] == S.FXMSS_SHAPE_BALANCED else True),
                   (L + "1237", lambda a: a[4] == S.FXMSS_SHAPE_BALANCED or a[1] in (0, 1))],
    "fxmss_sign": [(L + "1289", lambda a: a[5] in (S.FXMSS_SHAPE_UNBALANCED, S.FXMSS_SHAPE_BALANCED)),
                   (L + "1290 lower", lambda a: a[3] - (S.FXMSS_HEIGHT - a[6])),
                   (L + "1290 upper", lambda a: S.FXMSS_HEIGHT - 1 - a[3]),
                   (L + "1291", lambda a: 2 ** (S.FXMSS_HEIGHT - a[3]) - 1 - a[2] if a[3] <= S.FXMSS_HEIGHT else None),
                   (L + "1293", lambda a: S.FXMSS_INDEX_BITS - a[6] if a[5] == S.FXMSS_SHAPE_BALANCED else True),
                   (L + "1295", lambda a: a[5] == S.FXMSS_SHAPE_BALANCED or a[2] in (0, 1)),
                   (L + "1297", lambda a: S.FXMSS_HEIGHT - a[3] == a[6] or (a[5] == S.FXMSS_SHAPE_UNBALANCED and a[2] == 1))],
    "fxmss_pubkey_from_sig": [(L + "1347", lambda a: len(a[2]) == 2 + S.WOTS_C_CHAINS_SIZE + 16 * (S.FXMSS_HEIGHT - a[1]))],
    "fors_node": [(L + "1440", lambda a: S.SPHX_FORS_HEIGHT - a[2]),
                  (L + "1441", lambda a: S.SPHX_FORS_COUNT * 2 ** (S.SPHX_FORS_HEIGHT - a[2]) - 1 - a[1] if a[2] <= S.SPHX_FORS_HEIGHT else None)],
    "shrincs_sf_leaf_select": [(L + "1767", lambda a: a[0][0] in (S.FXMSS_SHAPE_UNBALANCED, S.FXMSS_SHAPE_BALANCED)),
                               (L + "1768", lambda a: S.BXMSS_MAX_DEPTH - a[0][1] if a[0][0] == S.FXMSS_SHAPE_BALANCED else True),
                               (L + "1769", lambda a: a[0][1] - 1)],
}
# Parameter names the lambdas above index into, as read from the R1 functions (checked at start-up).
ANAMES = {
    "ceildiv": ["a", "b"], "replicate": ["b", "n"], "zeros": ["n"], "xor": ["s1", "s2"],
    "base_2b": ["x", "b", "out_len"],
    "wots_tw_chain_iter": ["node", "start", "stop", "pk_seed", "layer", "tree_address", "keypair_index", "chain_index"],
    "wots_c_chain_iter": ["node", "start", "stop", "pk_seed", "node_height", "node_index", "chain_index"],
    "xmss_node": ["sk_seed", "node_index", "node_height", "pk_seed", "layer", "tree_address"],
    "xmss_sign": ["message", "sk_seed", "keypair_index", "pk_seed", "layer", "tree_address"],
    "xmss_pubkey_from_sig": ["keypair_index", "signature", "message", "pk_seed", "layer", "tree_address"],
    "hypertree_sign": ["message", "sk_seed", "pk_seed", "tree_index", "leaf_index"],
    "hypertree_verify": ["message", "signature", "pk_seed", "tree_index", "leaf_index", "sl_root"],
    "fxmss_node": ["sk_seed", "node_index", "node_height", "pk_seed", "tree_shape", "tree_depth"],
    "fxmss_sign": ["message_digest", "sk_seed", "leaf_index", "leaf_height", "pk_seed", "tree_shape", "tree_depth"],
    "fxmss_pubkey_from_sig": ["leaf_index", "leaf_height", "signature", "message_digest", "pk_seed"],
    "fors_node": ["sk_seed", "node_index", "node_height", "pk_seed", "layer", "tree_address", "keypair_index"],
    "shrincs_sf_leaf_select": ["sf_structure", "state_ctr"],
}


def compile_ann(ann):
    """A checker v -> (ok, lower margin, upper margin, description), or None if the annotation bounds nothing."""
    o = typing.get_origin(ann)
    if o is typing.Annotated:
        base, meta = typing.get_args(ann)[0], ann.__metadata__
        for m in meta:
            if isinstance(m, S.UINT):
                top, desc = 2 ** m.bits - 1, "UInt%d" % m.bits

                def c(v, top=top, desc=desc):
                    if isinstance(v, bool) or not isinstance(v, int):
                        return (False, None, None, desc)
                    return (0 <= v <= top, v, top - v, desc)
                return c
            if isinstance(m, S.LEN):
                elem = None
                if typing.get_origin(base) is list and typing.get_args(base):
                    elem = compile_ann(typing.get_args(base)[0])
                size, mn, mx = m.size, m.min, m.max
                desc = ("Bytes[%d]" % size if size is not None else "Bytes[%s:%s]" % (mn or "", "" if mx is None else mx))
                if typing.get_origin(base) is list:
                    desc = "Array[.., %d]" % size

                def c(v, size=size, mn=mn, mx=mx, elem=elem, desc=desc):
                    try:
                        n = len(v)
                    except TypeError:
                        return (False, None, None, desc)
                    if size is not None:  # an exact size has no range, so no margin is recorded for it
                        ok, lo, hi = n == size, None, None
                    else:
                        ok = n >= mn and (mx is None or n <= mx)
                        lo, hi = n - mn, (None if mx is None else mx - n)
                    if ok and elem is not None:
                        for e in v:
                            if not elem(e)[0]:
                                return (False, lo, hi, desc + " elements")
                    return (ok, lo, hi, desc)
                return c
        return compile_ann(base)
    if o is typing.Union:
        subs = []
        for arg in typing.get_args(ann):
            if arg is type(None):
                subs.append(lambda v: (v is None, None, None, "None"))
            elif typing.get_origin(arg) is S.Err or arg is S.Err:
                subs.append(lambda v: (isinstance(v, S.Err), None, None, "Err"))
            else:
                c = compile_ann(arg)
                if c is None:
                    return None  # an unbounded branch: nothing to check for the union
                subs.append(c)

        def cu(v, subs=subs):
            for s in subs:
                r = s(v)
                if r[0]:
                    return r
            return (False, None, None, "one of the union's types")
        return cu
    if o is tuple:
        subs = [compile_ann(a) for a in typing.get_args(ann)]
        if all(s is None for s in subs):
            return None

        def ct(v, subs=subs):
            if not isinstance(v, tuple) or len(v) != len(subs):
                return (False, None, None, "tuple of %d" % len(subs))
            for s, e in zip(subs, v):
                if s is not None and not s(e)[0]:
                    return (False, None, None, "tuple element")
            return (True, None, None, "tuple")
        return ct
    return None


MISSING = object()
ORIG = {}


def make_wrapper(name, orig, names, defaults, achecks, pchecks, rcheck):
    nparams = len(names)

    def w(*args, **kw):
        rec = REC
        if kw or len(args) != nparams:
            a = list(args) + [MISSING] * (nparams - len(args))
            for i in range(len(args), nparams):
                nm = names[i]
                a[i] = kw[nm] if nm in kw else defaults.get(nm, MISSING)
        else:
            a = args
        rec.calls += 1
        for key, f in achecks:
            try:
                m = f(a)
            except Exception:
                m = None
            rec.amark(key, m, a, names)
        for i, key, chk in pchecks:
            rec.tmark(key, chk(a[i]), a[i])
        r = orig(*args, **kw)
        if rcheck is not None:
            rec.tmark(name + ".return", rcheck(r), r)
        return r
    w.__wrapped_r1__ = orig
    return w


def make_to_bytes(orig):
    def to_bytes(x, n):
        rec = REC
        rec.calls += 1
        line = sys._getframe(1).f_lineno
        try:
            lo, hi = x, 2 ** (8 * n) - 1 - x
        except Exception:
            lo = hi = None
        tag = " to_bytes(x, %s) from :%d" % (n, line)
        rec.amark(L + "44 lower," + tag, lo, (x, n), ("x", "n"))
        rec.amark(L + "44 upper," + tag, hi, (x, n), ("x", "n"))
        return orig(x, n)
    return to_bytes


FIELD = {}


def field_checks(cls):
    fc = FIELD.get(cls)
    if fc is None:
        fc = []
        for f in dataclasses.fields(cls):
            c = compile_ann(f.type)
            if c is not None:
                fc.append((f.name, "%s.%s" % (cls.__name__, f.name), c))
        FIELD[cls] = fc
    return fc


def install():
    for nm, obj in list(vars(S).items()):
        if not callable(obj) or getattr(obj, "__module__", None) != S.__name__ or isinstance(obj, type):
            continue
        if not hasattr(obj, "__code__"):
            continue
        ORIG[nm] = obj
        if nm == "to_bytes":
            setattr(S, nm, make_to_bytes(obj))
            continue
        code = obj.__code__
        names = list(code.co_varnames[:code.co_argcount])
        if nm in ANAMES:
            assert names == ANAMES[nm], (nm, names)
        defaults = {}
        if obj.__defaults__:
            for n_, d in zip(names[-len(obj.__defaults__):], obj.__defaults__):
                defaults[n_] = d
        hints = obj.__annotations__
        pchecks = []
        for i, n_ in enumerate(names):
            if n_ in hints:
                c = compile_ann(hints[n_])
                if c is not None:
                    pchecks.append((i, "%s.%s" % (nm, n_), c))
        rcheck = compile_ann(hints["return"]) if "return" in hints else None
        ach = ACHECKS.get(nm, [])
        if not ach and not pchecks and rcheck is None:
            continue
        setattr(S, nm, make_wrapper(nm, obj, names, defaults, ach, pchecks, rcheck))
    # Address.pack: its own UInt8/UInt32 parameters, plus every annotated field of the address being packed.
    pack = S.Address.pack
    ORIG["Address.pack"] = pack
    pnames = list(pack.__code__.co_varnames[:pack.__code__.co_argcount])
    pchk = [(i, "Address.pack.%s" % n_, compile_ann(pack.__annotations__[n_])) for i, n_ in enumerate(pnames)
            if n_ in pack.__annotations__ and compile_ann(pack.__annotations__[n_]) is not None]
    prc = compile_ann(pack.__annotations__["return"])

    def wpack(self, address_type, word1=0, word2=0, word3=0):
        rec = REC
        rec.calls += 1
        for fname, key, c in field_checks(type(self)):
            v = getattr(self, fname)
            rec.tmark(key, c(v), v)
        vals = (self, address_type, word1, word2, word3)
        for i, key, c in pchk:
            rec.tmark(key, c(vals[i]), vals[i])
        r = pack(self, address_type, word1, word2, word3)
        rec.tmark("Address.pack.return", prc(r), r)
        return r
    S.Address.pack = wpack


def uninstall():
    for nm, obj in ORIG.items():
        if nm == "Address.pack":
            S.Address.pack = obj
        else:
            setattr(S, nm, obj)
    ORIG.clear()


# ------------------------------------------------------------------------------------------------------------------
# Running one input
# ------------------------------------------------------------------------------------------------------------------
def frames(tb):
    return [":%d" % f.lineno for f in traceback.extract_tb(tb) if os.path.basename(f.filename) == "shrincs.py"]


def run(fn):
    try:
        r = fn()
    except AssertionError:
        tb = sys.exc_info()[2]
        fr = frames(tb)
        return {"result": "AssertionError", "at": L + fr[-1][1:] if fr else "?", "path": " -> ".join(fr)}
    except RecursionError:
        return {"result": "RecursionError"}
    except Exception as e:  # recorded, not hidden
        tb = sys.exc_info()[2]
        fr = frames(tb)
        return {"result": type(e).__name__, "detail": str(e)[:120], "at": L + fr[-1][1:] if fr else "?",
                "path": " -> ".join(fr)}
    if isinstance(r, S.Err):
        return {"result": "Err", "error": type(r.error).__name__}
    if isinstance(r, bool):
        return {"result": r}
    if isinstance(r, (bytes, bytearray)):
        return {"result": "bytes", "len": len(r), "hex": H(r)}
    if isinstance(r, tuple) and len(r) == 2 and all(isinstance(x, bytes) for x in r):
        return {"result": "keypair", "seckey_len": len(r[0]), "pubkey_len": len(r[1]), "seckey": H(r[0]), "pubkey": H(r[1])}
    return {"result": repr(r)[:200]}


def traced(fn):
    """Runs fn under the wrappers; returns (result record, Recorder)."""
    global REC
    REC = Recorder()
    res = run(fn)
    rec, REC = REC, None
    return res, rec


# ------------------------------------------------------------------------------------------------------------------
# Inputs
# ------------------------------------------------------------------------------------------------------------------
assert (S.SPHX_XMSS_HEIGHT, S.SPHX_TREE_INDEX_BITS, S.FXMSS_HEIGHT, S.WOTS_C_CONSTANT_SUM) == (9, 36, 255, 240)
assert (S.SHRINCS_SL_SIGNATURE_SIZE, S.SHRINCS_SF_SIGNATURE_SIZE_MIN, S.SHRINCS_SF_SIGNATURE_SIZE_MAX) == (5777, 548, 4619)
U64 = 2 ** 64
SEED = bytes(range(48))           # the key seed of TVS-000001 and TVS-000003..: sk_seed 00..0f, sk_prf 10..1f, pk_seed 20..2f
MSG = b"TASK-000305: entry-assertion closure"
CTX255 = b"\x5a" * 255


def blob_sha1(path):
    data = open(path, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


OUT["meta"].append({"python": sys.version.split()[0], "impl_blob": blob_sha1("impl/shrincs.py"),
                    "expected_impl_blob": "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"})
ck("impl/shrincs.py is the pinned blob 414ed01c", blob_sha1("impl/shrincs.py") == "414ed01cf03ab909cc4c3e1e248b890a33d9b04b")

log("plain keygen U1, B1, U255, B8")
KEYS = {}
for name, st in (("U1", b"\x00\x01"), ("B1", b"\x01\x01"), ("U255", b"\x00\xff"), ("B8", b"\x01\x08")):
    sk, pk = S.shrincs_keygen(SEED, st)
    KEYS[name] = (st, sk, pk)
SK_U1, PK_U1 = KEYS["U1"][1:]
SK_B1, PK_B1 = KEYS["B1"][1:]
SK_U255, PK_U255 = KEYS["U255"][1:]
SK_B8, PK_B8 = KEYS["B8"][1:]
SL_ROOT = SK_U1[48:64]
ck("sl_root of seed 00..2f is 017bd5a6... (as in TVS-000003 to TVS-000020)", H(SL_ROOT) == "017bd5a63a0ec4689a6e7ab02a58182b", H(SL_ROOT))


# --- opt_rand ground so that the digest puts a hypertree layer's leaf at 511 --------------------------------------
def hmac_states(key):
    k = key + bytes(64 - len(key))
    return hashlib.sha256(bytes(b ^ 0x36 for b in k)), hashlib.sha256(bytes(b ^ 0x5C for b in k))


def layer_leaves(ti, li):
    return [li] + [(ti >> (9 * j)) % 512 for j in range(4)]


def grind_optrand(seckey, message, ctx, cond, limit=1 << 24):
    """Smallest k such that opt_rand = k as 16 big-endian bytes makes cond(tree_index, leaf_index) true. My own
    transcription of PRF_msg_sl and slh_dsa_digest_message (impl/shrincs.py:563-581, :1558-1589), for the search only;
    the result is re-derived with R1's own functions below."""
    sk_prf, pk_seed, sl_root, sf_root = seckey[16:32], seckey[32:48], seckey[48:64], seckey[66:82]
    M = bytes([0, len(ctx)]) + ctx + sf_root + message
    i0, o0 = hmac_states(sk_prf)
    for k in range(limit):
        opt = k.to_bytes(16, "big")
        ih = i0.copy(); ih.update(opt + M)
        oh = o0.copy(); oh.update(ih.digest())
        R = oh.digest()[:16]
        inner = hashlib.sha256(R + pk_seed + sl_root + M).digest()
        d = hashlib.sha256(R + pk_seed + inner + bytes(4)).digest()
        ti = int.from_bytes(d[17:22], "big") % 2 ** 36
        li = int.from_bytes(d[22:24], "big") % 512
        if cond(ti, li):
            # Re-derive with R1.
            R1 = S.PRF_msg_sl(sk_prf, opt, M)
            _, ti1, li1 = S.slh_dsa_digest_message(R1, pk_seed, sl_root, M)
            return k, opt, R1, ti1, li1, (R1 == R and ti1 == ti and li1 == li)
    raise SystemExit("grind limit reached")


GRINDS = {}
for gid, message, ctx, cond, what in (
        ("A", MSG, b"", lambda ti, li: li == 511 and ti % 512 == 511, "leaf 511 at layers 0 and 1"),
        ("B", MSG, CTX255, lambda ti, li: (ti >> 9) % 512 == 511, "leaf 511 at layer 2"),
        ("C", b"", b"", lambda ti, li: ti >> 18 == 2 ** 18 - 1, "leaf 511 at layers 3 and 4 (tree_index >= 2**36 - 2**18)")):
    t = time.time()
    k, opt, R, ti, li, same = grind_optrand(SK_U1, message, ctx, cond)
    GRINDS[gid] = dict(message=message, ctx=ctx, opt=opt, k=k, R=R, ti=ti, li=li, what=what)
    ck("grind %s (%s): opt_rand %s gives tree_index %d, leaf_index %d; R1's PRF_msg_sl and slh_dsa_digest_message agree"
       % (gid, what, H(opt), ti, li), same and cond(ti, li), "k=%d, %.1fs, leaves by layer %s" % (k, time.time() - t, layer_leaves(ti, li)))
    log("grind %s done: k=%d" % (gid, k))

# --- a valid stateful signature whose WOTS+C counter is 65535 (U1, state 0, leaf (1, 254)) ------------------------
log("counter-65535 signature")
SIG_U1_C0 = S.shrincs_sign(MSG, b"", SK_U1, 0, None)
assert len(SIG_U1_C0) == 548 and SIG_U1_C0[0] == 254 and SIG_U1_C0[17] == 1
pk_seed, sk_seed, sf_root_u1 = SEED[32:48], SEED[0:16], SK_U1[66:82]
bound = bytes([0, 0]) + SL_ROOT + MSG
for k in range(1 << 20):
    R = k.to_bytes(16, "big")
    digest = S.H_msg_sf(R, pk_seed, sf_root_u1, 254, 1, bound)
    idx = S.wots_c_map_digest(pk_seed, digest, 254, 1, 65535)
    if idx is not None:
        break
chains = [S.wots_c_chain_iter(S.PRF(pk_seed, sk_seed, S.WotsCPrf(254, 1, 0, 1, i)), 0, idx[i], pk_seed, 254, 1, i)
          for i in range(S.WOTS_C_CHAIN_COUNT)]
SIG_C65535 = bytes([254]) + R + bytes([1]) + (65535).to_bytes(2, "big") + b"".join(chains) + SIG_U1_C0[532:548]
lowest = S.wots_c_grind_to_constant_sum(pk_seed, digest, 254, 1)
ck("counter-65535 signature: R = %s; 65535 is a valid counter for its digest, and the lowest valid counter is %d, "
   "so a signer following :875-878 would not emit 65535" % (H(R), lowest[0]), lowest[0] < 65535, "k=%d" % k)

# --- a type-valid verify input at indicator 0 (depth 255), leaf index 2**64 - 1, counter 65535 (constant-sum) -----
pk_seed_u255, sf_root_u255 = SK_U255[32:48], SK_U255[66:82]
for k in range(1 << 20):
    R = k.to_bytes(16, "big")
    digest = S.H_msg_sf(R, pk_seed_u255, sf_root_u255, 0, U64 - 1, bound)
    if S.wots_c_map_digest(pk_seed_u255, digest, 0, U64 - 1, 65535) is not None:
        break
SIG_D255_IMAX = b"\x00" + R + b"\xff" * 8 + b"\xff\xff" + bytes(S.WOTS_C_CHAINS_SIZE) + bytes(16 * 255)
ck("depth-255 index-max input: R = %s makes counter 65535 constant-sum at (0, 2**64 - 1); 4619 bytes" % H(R),
   len(SIG_D255_IMAX) == 4619, "k=%d" % k)

OPT15, OPT17 = bytes(range(0xC0, 0xCF)), bytes(range(0xC0, 0xD1))

# ------------------------------------------------------------------------------------------------------------------
# The vectors. Each: id, op, input dict, call, expectation (checked), expected text, reason, type_valid, probe.
# ------------------------------------------------------------------------------------------------------------------
V = []


def vec(vid, op, inp, call, expect, expected, reason, type_valid, probe):
    V.append(dict(id=vid, op=op, input=inp, call=call, expect=expect, expected=expected, reason=reason,
                  type_valid=type_valid, probe=probe))


def sign_inp(msg, ctx, key, seckey, ctr, opt):
    return {"message": H(msg), "ctx": H(ctx), "key": key, "seckey": H(seckey), "seckey_len": len(seckey),
            "state_ctr": ctr, "opt_rand": None if opt is None else H(opt)}


def sign_probe(msg, ctx, seckey, ctr, opt):
    return "sign|%s|%s|%s|%s|%s" % (H(msg), H(ctx), H(seckey), "none" if ctr is None else ctr, "none" if opt is None else H(opt))


def verify_inp(msg, sig, ctx, pk):
    return {"message": H(msg), "signature": H(sig), "signature_len": len(sig), "ctx": H(ctx), "pubkey": H(pk)}


def verify_probe(msg, sig, ctx, pk):
    return "verify|%s|%s|%s|%s" % (H(msg), H(sig), H(ctx), H(pk))


R_517 = "SHRINCS.md:517-518 (closure: type-valid public inputs never fail an entry assertion), :486-496 and :556 (value types)"

# Stateless signatures with a ground opt_rand (type-valid: Bytes[16]).
MARGIN_TEXT = {"A": "layers 0 and 1, and hypertree_sign's :1154 (leaf_index 511) with margin 0",
               "B": "layer 2",
               "C": "layers 3 and 4, and hypertree_sign's :1153 is within 2**18 of its bound (tree_index >= 2**36 - 2**18)"}
for gid, vid in (("A", "305-sl-leaf511-l0l1"), ("B", "305-sl-leaf511-l2"), ("C", "305-sl-leaf511-l3l4")):
    g = GRINDS[gid]
    vec(vid, "shrincs_sign", sign_inp(g["message"], g["ctx"], "U1", SK_U1, None, g["opt"]),
        (lambda g=g: S.shrincs_sign(g["message"], g["ctx"], SK_U1, None, g["opt"])),
        ("bytes", 5777),
        "5777-byte stateless signature; opt_rand %s puts the hypertree at tree_index %d, leaf_index %d (%s): "
        "xmss_sign's :1071 holds with margin 0 at %s; no entry assertion fails"
        % (H(g["opt"]), g["ti"], g["li"], g["what"], MARGIN_TEXT[gid]),
        "impl/shrincs.py:1857, :1153-1154, :1071; SHRINCS.md:2001, :2111-2112; " + R_517,
        True, sign_probe(g["message"], g["ctx"], SK_U1, None, g["opt"]))

vec("305-sf-b1-c0", "shrincs_sign", sign_inp(MSG, b"", "B1", SK_B1, 0, None),
    lambda: S.shrincs_sign(MSG, b"", SK_B1, 0, None), ("bytes", 548),
    "548-byte stateful signature at leaf (0, 254) of BXMSS depth 1: :1290 holds with margin 0 on both sides (254 is "
    "both FXMSS_HEIGHT - 1 and FXMSS_HEIGHT - depth); the authentication node is the rightmost node (1, 254), so "
    "fxmss_node's :1233 holds with margin 0",
    "impl/shrincs.py:1852, :1872, :1289-1297, :1231-1237; SHRINCS.md:2354-2360, :2418-2426; " + R_517,
    True, sign_probe(MSG, b"", SK_B1, 0, None))
vec("305-sf-b1-c1", "shrincs_sign", sign_inp(MSG, b"", "B1", SK_B1, 1, None),
    lambda: S.shrincs_sign(MSG, b"", SK_B1, 1, None), ("bytes", 548),
    "548-byte stateful signature at leaf (1, 254): leaf_index 1 = 2**1 - 1, so :1291 holds with margin 0, and :1290 "
    "with margin 0 on both sides",
    "impl/shrincs.py:1291, :1880; SHRINCS.md:2420; " + R_517, True, sign_probe(MSG, b"", SK_B1, 1, None))
vec("305-sf-u255-c254", "shrincs_sign", sign_inp(MSG, b"", "U255", SK_U255, 254, None),
    lambda: S.shrincs_sign(MSG, b"", SK_U255, 254, None), ("bytes", 4619),
    "4619-byte stateful signature at leaf (1, 0) of UXMSS depth 255: the right child at the bottom layer, where both "
    "disjuncts of :1297 hold; leaf_height 0 puts :1290 at margin 0 on its lower side",
    "impl/shrincs.py:1776-1778, :1290, :1297; SHRINCS.md:2419, :2426; " + R_517, True,
    sign_probe(MSG, b"", SK_U255, 254, None))
vec("305-sf-b8-c255-ctx255", "shrincs_sign", sign_inp(MSG, CTX255, "B8", SK_B8, 255, None),
    lambda: S.shrincs_sign(MSG, CTX255, SK_B8, 255, None), ("bytes", 660),
    "660-byte stateful signature at the last leaf (255, 247) of BXMSS depth 8, with a 255-byte ctx: the leaf index "
    "fills its one index byte, so to_bytes(leaf_index, 1) at :1880 holds with margin 0, as does :1291 (255 = "
    "2**8 - 1); the ctx length byte to_bytes(len(ctx), 1) at :1864 holds with margin 0",
    "impl/shrincs.py:1834-1835, :1864, :1880, :1291; SHRINCS.md:3189, :536, :2420; " + R_517, True,
    sign_probe(MSG, CTX255, SK_B8, 255, None))

SIGS = {}  # filled from the plain run, for the verify vectors


for vid, src, pk, key in (("305-sl-leaf511-l0l1-verify", "305-sl-leaf511-l0l1", PK_U1, "U1"),
                          ("305-sl-leaf511-l2-verify", "305-sl-leaf511-l2", PK_U1, "U1"),
                          ("305-sl-leaf511-l3l4-verify", "305-sl-leaf511-l3l4", PK_U1, "U1"),
                          ("305-sf-b1-c0-verify", "305-sf-b1-c0", PK_B1, "B1"),
                          ("305-sf-b1-c1-verify", "305-sf-b1-c1", PK_B1, "B1"),
                          ("305-sf-u255-c254-verify", "305-sf-u255-c254", PK_U255, "U255"),
                          ("305-sf-b8-c255-ctx255-verify", "305-sf-b8-c255-ctx255", PK_B8, "B8")):
    vec(vid, "shrincs_verify", {"of": src, "key": key},
        (lambda src=src, pk=pk: S.shrincs_verify(V_BY[src]["input_msg"], SIGS[src], V_BY[src]["input_ctx"], pk)),
        ("bool", True), "true: the signature of %s verifies; the verifier meets the same index bounds (:1110 and "
        ":1192-1193 for a stateless signature, :1347 for a stateful one)" % src,
        "impl/shrincs.py:1884-1975, :1110, :1192-1193, :1347; SHRINCS.md:2046, :2156-2157, :2485; " + R_517, True, None)

vec("305-vf-ctr65535", "shrincs_verify", verify_inp(MSG, SIG_C65535, b"", PK_U1),
    lambda: S.shrincs_verify(MSG, SIG_C65535, b"", PK_U1), ("bool", True),
    "true: a valid stateful signature (U1, leaf (1, 254)) whose WOTS+C counter is 65535, the largest UInt16; it is "
    "not the lowest valid counter, and the verifier accepts any counter with the constant sum (to_bytes(counter, 2) "
    "at :495 holds with margin 0)",
    "impl/shrincs.py:983-988, :848-853, :495, :44; SHRINCS.md:1011-1012, :536; " + R_517, True,
    verify_probe(MSG, SIG_C65535, b"", PK_U1))
vec("305-vf-d255-imax-ctr65535", "shrincs_verify", verify_inp(MSG, SIG_D255_IMAX, b"", PK_U255),
    lambda: S.shrincs_verify(MSG, SIG_D255_IMAX, b"", PK_U255), ("bool", False),
    "false at :1970 (root mismatch), after the full path: indicator 0 (depth 255), leaf index 2**64 - 1 (no bound "
    "at depth >= 64, :1950), a constant-sum counter 65535, zero chain values and a zero authentication path. Every "
    "WOTS+C address packs index 2**64 - 1 and the top FXMSS parent packs height 255: to_bytes holds with margin 0 "
    "at both",
    "impl/shrincs.py:1946-1970, :1359-1369, :277-282; SHRINCS.md:536; " + R_517, True,
    verify_probe(MSG, SIG_D255_IMAX, b"", PK_U255))

# Type-invalid public inputs (just outside the annotated type).
for vid, opt in (("305-neg-optrand-15", OPT15), ("305-neg-optrand-17", OPT17), ("305-neg-optrand-0", b"")):
    vec(vid, "shrincs_sign", sign_inp(MSG, b"", "U1", SK_U1, None, opt),
        (lambda opt=opt: S.shrincs_sign(MSG, b"", SK_U1, None, opt)), ("bytes", 5777),
        "5777-byte stateless signature: R1 has no check on opt_rand (outside Optional[Bytes[16]], %d bytes); "
        "PRF_msg_sl hashes it as given, so no entry assertion fails, and the result is a valid signature" % len(opt),
        "impl/shrincs.py:1792, :1857, :1629-1632, :581; SHRINCS.md:486-488, :517-518", False,
        sign_probe(MSG, b"", SK_U1, None, opt))
    vec(vid + "-verify", "shrincs_verify", {"of": vid, "key": "U1"},
        (lambda vid=vid: S.shrincs_verify(MSG, SIGS[vid], b"", PK_U1)), ("bool", True),
        "true: the signature made from the %d-byte opt_rand is a valid signature (the verifier never sees opt_rand)" % len(opt),
        "impl/shrincs.py:1933-1935; " + R_517, True, None)

vec("305-neg-optrand-15-stateful", "shrincs_sign", sign_inp(MSG, b"", "B1", SK_B1, 0, OPT15),
    lambda: S.shrincs_sign(MSG, b"", SK_B1, 0, OPT15), ("same_as", "305-sf-b1-c0"),
    "identical to 305-sf-b1-c0: the stateful path never reads opt_rand, whatever its length",
    "impl/shrincs.py:1811-1812, :1859-1882; SHRINCS.md:486-488", False, sign_probe(MSG, b"", SK_B1, 0, OPT15))
vec("305-neg-seckey-83", "shrincs_sign", sign_inp(MSG, b"", "B1+1", SK_B1 + b"\xee", 0, None),
    lambda: S.shrincs_sign(MSG, b"", SK_B1 + b"\xee", 0, None), ("same_as", "305-sf-b1-c0"),
    "identical to 305-sf-b1-c0: the 83rd byte is never read (:1837-1842 take fixed slices); sk_prf stays 16 bytes, so "
    "the 64-byte HMAC key of PRF_msg_sf (:606) keeps zeros(0) at :32 and equal lengths at :59",
    "impl/shrincs.py:1790, :1837-1842, :606, :393-395; SHRINCS.md:486-488, :583", False,
    sign_probe(MSG, b"", SK_B1 + b"\xee", 0, None))
vec("305-neg-seckey-0", "shrincs_sign", sign_inp(MSG, b"", "empty", b"", 0, None),
    lambda: S.shrincs_sign(MSG, b"", b"", 0, None), ("exc", "ValueError", 1844),
    "ValueError at :1844: the empty seckey's sf_structure slice is empty and does not unpack into shape and depth "
    "(not an entry assertion and not an Err)",
    "impl/shrincs.py:1790, :1841, :1844; SHRINCS.md:486-488", False, sign_probe(MSG, b"", b"", 0, None))
vec("305-neg-seed-0", "shrincs_keygen", {"seed": "", "sf_structure": "0001"},
    lambda: S.shrincs_keygen(b"", b"\x00\x01"), ("keypair", 34, 32),
    "a 34-byte seckey and a 32-byte pubkey: R1 has no check on the seed length (outside Bytes[48]); sk_seed, sk_prf and "
    "pk_seed are read as empty strings and every hash still runs, so no entry assertion fails",
    "impl/shrincs.py:1689, :1721-1730; SHRINCS.md:486-488", False, "keygen||0001")

if SMOKE:
    slow = {v["id"] for v in V if v["expect"] == ("bytes", 5777)}
    V = [v for v in V if v["id"] not in slow and v["input"].get("of") not in slow]
V_BY = {v["id"]: v for v in V}
for v in V:
    if v["op"] == "shrincs_sign":
        v["input_msg"], v["input_ctx"] = bytes.fromhex(v["input"]["message"]), bytes.fromhex(v["input"]["ctx"])


def check_expect(v, res):
    e = v["expect"]
    if e[0] == "bytes":
        return res.get("result") == "bytes" and res.get("len") == e[1]
    if e[0] == "bool":
        return res.get("result") is e[1]
    if e[0] == "same_as":
        return res.get("result") == "bytes" and res.get("hex") == PLAIN[e[1]].get("hex")
    if e[0] == "exc":
        return res.get("result") == e[1] and res.get("at") == L + str(e[2])
    if e[0] == "keypair":
        return res.get("result") == "keypair" and res.get("seckey_len") == e[1] and res.get("pubkey_len") == e[2]
    return False


# ------------------------------------------------------------------------------------------------------------------
# Plain pass (no wrappers): the results the vectors record, and the signatures the verify vectors take.
# ------------------------------------------------------------------------------------------------------------------
PLAIN = {}
for v in V:
    t = time.time()
    res = run(v["call"])
    PLAIN[v["id"]] = res
    if res.get("result") == "bytes":
        SIGS[v["id"]] = bytes.fromhex(res["hex"])
    log("plain %s: %s (%.1fs)" % (v["id"], res.get("result"), time.time() - t))
for v in V:  # verify probes need the signatures from the plain pass
    if v["probe"] is None and v["op"] == "shrincs_verify":
        src = v["input"]["of"]
        pk = {"U1": PK_U1, "B1": PK_B1, "U255": PK_U255, "B8": PK_B8}[v["input"]["key"]]
        msg, ctx = V_BY[src]["input_msg"], V_BY[src]["input_ctx"]
        v["input"] = dict(verify_inp(msg, SIGS[src], ctx, pk), of=src, key=v["input"]["key"])
        v["probe"] = verify_probe(msg, SIGS[src], ctx, pk)

# ------------------------------------------------------------------------------------------------------------------
# Closure sweep inputs (type-valid, seeded): random verify inputs, and stateful sign/verify with crafted keys.
# ------------------------------------------------------------------------------------------------------------------
log("sweep inputs")
rng = random.Random(305001)
rb = lambda n: bytes(rng.getrandbits(8) for _ in range(n))
SWEEP_V = []
for i in range(20 if SMOKE else 400):
    kind = i % 4
    msg, ctx = rb(rng.randrange(0, 80)), rb(rng.randrange(0, 256))
    pk = rng.choice([PK_U1, PK_U255, rb(48)])
    if kind == 0:
        sig = b"\xff" + rb(5776)
    else:
        ind = rng.randrange(0, 255)
        depth = 255 - ind
        isz = (min(depth, 64) + 7) // 8
        if kind == 1:
            idx = rb(isz)
        else:
            li = rng.randrange(0, 2 ** min(depth, 64))
            idx = li.to_bytes(isz, "big")
        body = rb(2 + 512 + 16 * depth)
        R = rb(16)
        if kind == 3:  # make the signature's counter constant-sum, so the chain and path loops run
            li = int.from_bytes(idx, "big")
            bnd = bytes([0, len(ctx)]) + ctx + pk[16:32] + msg
            ctr = int.from_bytes(body[0:2], "big")
            for _ in range(100000):
                R = rb(16)
                dg = S.H_msg_sf(R, pk[0:16], pk[32:48], ind, li, bnd)
                if S.wots_c_map_digest(pk[0:16], dg, ind, li, ctr) is not None:
                    break
        sig = bytes([ind]) + R + idx + body
    SWEEP_V.append(("sweep-v%03d" % i, msg, sig, ctx, pk))

rng2 = random.Random(305002)
rb2 = lambda n: bytes(rng2.getrandbits(8) for _ in range(n))
SWEEP_S = []
for i in range(4 if SMOKE else 48):
    shape = rng2.choice([0, 1])
    depth = rng2.randrange(1, 21) if shape == 0 else rng2.randrange(1, 7)
    sk_seed_, sk_prf_, pk_seed_, sl_root_ = rb2(16), rb2(16), rb2(16), rb2(16)
    sf_root_ = S.fxmss_node(sk_seed_, 0, S.FXMSS_HEIGHT, pk_seed_, shape, depth)
    seckey = sk_seed_ + sk_prf_ + pk_seed_ + sl_root_ + bytes([shape, depth]) + sf_root_
    pubkey = pk_seed_ + sl_root_ + sf_root_
    cap = depth + 1 if shape == 0 else 2 ** depth
    ctr = rng2.randrange(cap)
    opt = rng2.choice([None, rb2(16)])
    msg, ctx = rb2(rng2.randrange(0, 80)), rb2(rng2.randrange(0, 256))
    SWEEP_S.append(("sweep-s%02d" % i, msg, ctx, seckey, pubkey, ctr, opt, (shape, depth)))

# ------------------------------------------------------------------------------------------------------------------
# Instrumented pass
# ------------------------------------------------------------------------------------------------------------------
install()
ALLREC = Recorder()   # union over every type-valid run (key rows, type-valid vectors, sweep)

for name in ("U1", "B1", "U255", "B8"):
    st, sk, pk = KEYS[name]
    t = time.time()
    res, rec = traced(lambda st=st: S.shrincs_keygen(SEED, st))
    ALLREC.merge(rec, "key " + name)
    ck("key %s: instrumented keygen equals the plain one" % name, res.get("seckey") == H(sk) and res.get("pubkey") == H(pk))
    OUT["keys"].append({"format": "shrincs-vector/1", "kind": "key", "key": name, "seed": H(SEED), "sf_structure": H(st),
                        "seckey": H(sk), "pubkey": H(pk), "r1_keygen_trace": rec.report()})
    OUT["probes"].append("key-%s|keygen|%s|%s" % (name, H(SEED), H(st)))
    log("traced keygen %s (%.1fs, %d wrapped calls)" % (name, time.time() - t, rec.calls))

POSSIBLE = []
for v in V:
    t = time.time()
    res, rec = traced(v["call"])
    rep = rec.report()
    same = {k: x for k, x in res.items() if k != "path"} == {k: x for k, x in PLAIN[v["id"]].items() if k != "path"}
    ck("%s: instrumented result equals the plain result" % v["id"], same)
    ok = check_expect(v, PLAIN[v["id"]])
    ck("%s: R1 result matches the expected text (%s)" % (v["id"], v["expect"]), ok,
       json.dumps({k: x for k, x in PLAIN[v["id"]].items() if k != "hex"})[:300])
    if v["type_valid"]:
        ALLREC.merge(rec, v["id"])
        failed = [k for k, e in rep["entry_assertions"].items() if e["fails"]]
        if failed or res.get("result") == "AssertionError" or rep["annotations"]["violations"]:
            POSSIBLE.append({"id": v["id"], "result": res, "failed": failed, "violations": rep["annotations"]["violations"]})
    obs = dict(PLAIN[v["id"]])
    obs.update(rep)
    OUT["vectors"].append({"format": "shrincs-vector/1", "id": "TVS-000026/" + v["id"], "op": v["op"],
                           "type_valid": v["type_valid"], "input": v["input"], "expected": v["expected"],
                           "reason": v["reason"], "observed": {"r1_reference": obs}})
    OUT["probes"].append(v["id"] + "|" + v["probe"])
    log("traced %s: %s (%.1fs, %d wrapped calls)" % (v["id"], res.get("result"), time.time() - t, rec.calls))

# Sweep, instrumented: one Recorder for all of it.
log("sweep: %d verify inputs, %d sign inputs" % (len(SWEEP_V), len(SWEEP_S)))
SWREC = Recorder()
sweep_counts = {"verify": {}, "sign": {}, "sign_verify": {}}
for sid, msg, sig, ctx, pk in SWEEP_V:
    REC = SWREC
    res = run(lambda: S.shrincs_verify(msg, sig, ctx, pk))
    REC = None
    key = str(res.get("result")) + ("" if "at" not in res else " " + res["at"])
    sweep_counts["verify"][key] = sweep_counts["verify"].get(key, 0) + 1
    OUT["probes"].append("%s|verify|%s|%s|%s|%s" % (sid, H(msg), H(sig), H(ctx), H(pk)))
    OUT["sweep"].append({"id": sid, "op": "shrincs_verify", "r1": res.get("result"), "len": len(sig), "indicator": sig[0]})
for sid, msg, ctx, seckey, pubkey, ctr, opt, st in SWEEP_S:
    REC = SWREC
    res = run(lambda: S.shrincs_sign(msg, ctx, seckey, ctr, opt))
    key = str(res.get("result")) + ("" if "len" not in res else " %d bytes" % res["len"])
    sweep_counts["sign"][key] = sweep_counts["sign"].get(key, 0) + 1
    sig = bytes.fromhex(res["hex"]) if res.get("result") == "bytes" else b""
    res2 = run(lambda: S.shrincs_verify(msg, sig, ctx, pubkey))
    REC = None
    k2 = str(res2.get("result"))
    sweep_counts["sign_verify"][k2] = sweep_counts["sign_verify"].get(k2, 0) + 1
    OUT["probes"].append("%s|sign|%s|%s|%s|%d|%s|%s" % (sid, H(msg), H(ctx), H(seckey), ctr, "none" if opt is None else H(opt), H(sig)))
    OUT["probes"].append("%s-verify|verify|%s|%s|%s|%s" % (sid, H(msg), H(sig), H(ctx), H(pubkey)))
    OUT["sweep"].append({"id": sid, "op": "shrincs_sign", "structure": "%s%d" % ("UB"[st[0]], st[1]), "state_ctr": ctr,
                         "r1_sign": res.get("result"), "r1_sign_len": res.get("len"), "r1_verify": res2.get("result"),
                         "r1_sign_hex": res.get("hex")})
ALLREC.merge(SWREC, "sweep")
swrep = SWREC.report()
OUT["sweep"].insert(0, {"summary": sweep_counts, "r1_trace": swrep})
for k, e in swrep["entry_assertions"].items():
    if e["fails"]:
        POSSIBLE.append({"id": "sweep", "site": k, "entry": e})
if swrep["annotations"]["violations"]:
    POSSIBLE.append({"id": "sweep", "violations": swrep["annotations"]["violations"]})
uninstall()

# ------------------------------------------------------------------------------------------------------------------
# Union over all type-valid runs, and the end checks.
# ------------------------------------------------------------------------------------------------------------------
allrep = ALLREC.report()
OUT["meta"].append({"union_over_type_valid_runs": allrep})
ck("no entry assertion failed and no annotation was violated on any type-valid input (vectors, key rows, sweep)",
   not POSSIBLE, json.dumps(POSSIBLE)[:2000])
ck("sweep: every R1 stateful sign/verify pair verified true", sweep_counts["sign_verify"] == {"True": len(SWEEP_S)},
   json.dumps(sweep_counts["sign_verify"]))
ck("sweep: no R1 verify raised", all(not k.startswith(("Assertion", "Value", "Index", "Type", "Recursion"))
                                     for k in sweep_counts["verify"]), json.dumps(sweep_counts["verify"]))
OUT["checks"] = CHECKS
OUT["meta"].append({"seconds": round(time.time() - T0, 1)})

for name in ("meta", "keys", "vectors", "sweep", "checks"):
    print("==BEGIN %s==" % name)
    for row in OUT[name]:
        print(json.dumps(row, sort_keys=False))
    print("==END %s==" % name)
print("==BEGIN probes==")
for p in OUT["probes"]:
    print(p)
print("==END probes==")
log("done: %d vectors, %d checks, %d failed" % (len(V), len(CHECKS), sum(not c["ok"] for c in CHECKS)))
