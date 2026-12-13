#!/usr/bin/env python3
"""Three-way differential for TASK-000431, TASK-000432 and TASK-000433 (R1).

Implementations (each at its R1 pin, run only inside the network-off sandbox):
  r1      SHRINCS/shrincs-bip 4a01ad55, impl/shrincs.py (imported in-process from r1/impl/shrincs.py)
  wallet  shrincsnet/bdk-dev 88a2202a, crates/shrincs, through wallet/main.rs (debug and release builds)
  node    shrincsnet/bitcoin-dev d8b78453, shrincs::Verify, through node/verify_main.cpp

Inputs: the published vector files keygen.csv and signatures_valid.csv, regenerated from R1's own
tools/gen_test_vectors.py into r1/vectors/ by run.sh and checked against the pinned fingerprints, and the
node's src/test/data/shrincs_vectors.json (node/shrincs_vectors.json).

Usage: python3 -I diff5.py <wallet-debug-bin> <wallet-release-bin> <node-verify-bin> [--quick]
Prints one JSON object per line between ==BEGIN <name>== and ==END <name>== markers.
"""
import csv
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.abspath(__file__))
WALLET_DEBUG, WALLET_RELEASE, NODE = sys.argv[1:4]
QUICK = "--quick" in sys.argv

PINNED_FP = {
    "keygen.csv": "bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a",
    "signatures_valid.csv": "d63891b6bbc7076b8e7b2b7e8c8e6a8ed346d45f1b2f77c2d37f49a9e21c364a",
}
# The fingerprint the wallet crate's tests/upstream_vectors.rs:16-17 pins for signatures_valid.csv (spec ab78e53).
WALLET_PINNED_SIGS_FP = "25e48a0ead2232b13102fb3f91c4fc75ca3400160dc05c94cb48ffbdffa548c4"
# tools/gen_test_vectors.py:26-33 (R1): the keygen inputs, in file order.
KEYGEN_INPUTS = [("bxmss-5", 1, 5), ("bxmss-8", 1, 8), ("uxmss-5", 0, 5),
                 ("uxmss-6", 0, 6), ("uxmss-8", 0, 8), ("uxmss-255", 0, 255)]


def load_r1():
    path = os.path.join(ROOT, "r1", "impl", "shrincs.py")
    spec = importlib.util.spec_from_file_location("r1_shrincs", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r1_shrincs"] = mod
    spec.loader.exec_module(mod)
    return mod


r1 = load_r1()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def hx(b):
    return b.hex() if b else "-"


def emit_block(name, records):
    print(f"==BEGIN {name}==")
    for r in records:
        print(json.dumps(r, sort_keys=True))
    print(f"==END {name}==")
    sys.stdout.flush()


def batch(args, lines):
    """Run a line-protocol binary on all lines at once; one answer per line."""
    if not lines:
        return []
    p = subprocess.run(args, input="\n".join(lines) + "\n", capture_output=True, text=True)
    out = p.stdout.splitlines()
    if len(out) != len(lines):
        raise SystemExit(f"harness error: {args} gave {len(out)} answers for {len(lines)} lines; rc={p.returncode}; stderr={p.stderr[-2000:]}")
    return out


def r1_verify(pk, msg, ctx, sig):
    try:
        return "1" if r1.shrincs_verify(msg, sig, ctx, pk) else "0"
    except Exception as e:  # recorded, never expected
        tb = e.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        return f"X:{type(e).__name__}@{tb.tb_lineno}"


def r1_sign(msg, ctx, sk, ctr, opt_rand):
    res = r1.shrincs_sign(msg, ctx, sk, ctr, opt_rand)
    if isinstance(res, r1.Err):
        return f"ERR:{type(res.error).__name__}"
    return bytes(res)


class VerifySet:
    """Collects verify requests and runs them on all four columns."""

    def __init__(self):
        self.items = []

    def add(self, key, pk, msg, ctx, sig):
        self.items.append((key, pk, msg, ctx, sig))

    def run(self):
        lines = [f"{hx(pk)} {hx(msg)} {hx(ctx)} {hx(sig)}" for _, pk, msg, ctx, sig in self.items]
        t = time.time()
        res_r1 = [r1_verify(pk, msg, ctx, sig) for _, pk, msg, ctx, sig in self.items]
        t_r1 = time.time() - t
        t = time.time()
        res_wd = batch([WALLET_DEBUG, "verify"], lines)
        res_wr = batch([WALLET_RELEASE, "verify"], lines)
        t_w = time.time() - t
        t = time.time()
        res_nd = batch([NODE], lines)
        t_n = time.time() - t
        out = {}
        for i, (key, *_rest) in enumerate(self.items):
            out[key] = {"r1_reference": res_r1[i], "wallet_debug": res_wd[i], "wallet_release": res_wr[i], "node": res_nd[i]}
        print(f"# verify batch: {len(lines)} inputs; r1 {t_r1:.1f}s, wallet debug+release {t_w:.1f}s, node {t_n:.1f}s", flush=True)
        return out


def read_csv(name):
    with open(os.path.join(ROOT, "r1", "vectors", name), "rb") as fh:
        raw = fh.read()
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")))
    return raw, rows


def csv_bytes(header, rows):
    buf = io.StringIO(newline="")
    w = csv.writer(buf)
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue().encode()


def pinned_fp(name):
    with open(os.path.join(ROOT, "r1", "pinned", name + ".fp"), "rb") as fh:
        return fh.read().decode().strip()


def generated_fp(name):
    with open(os.path.join(ROOT, "r1", "vectors", name + ".fp"), "rb") as fh:
        return fh.read().decode().strip()


def flip(b, pos, mask=1):
    b = bytearray(b)
    b[pos] ^= mask
    return bytes(b)


def node_test_mutations(pk, msg, ctx, sig):
    """The derived inputs of the node's own unit test, src/test/shrincs_tests.cpp:40-72, for one valid row."""
    out = []
    step = 97 if len(sig) == 5777 else 7
    pos = 0
    while pos < len(sig):
        out.append(("sig-bit", f"byte {pos} ^= {1 << (pos % 8):#04x}", pk, msg, ctx, flip(sig, pos, 1 << (pos % 8))))
        pos += 1 if pos < 32 else step
    for pos in range(len(pk)):
        out.append(("pubkey-bit", f"pubkey byte {pos} ^= 0x80", flip(pk, pos, 0x80), msg, ctx, sig))
    for cut in (1, 16, len(sig) - 1, len(sig)):
        out.append(("sig-cut", f"last {cut} bytes removed", pk, msg, ctx, sig[:len(sig) - cut]))
    out.append(("sig-extend", "1 zero byte appended", pk, msg, ctx, sig + b"\x00"))
    out.append(("sig-extend", "16 zero bytes appended", pk, msg, ctx, sig + bytes(16)))
    out.append(("message", "one zero byte appended to the message", pk, msg + b"\x00", ctx, sig))
    octx = ctx + b"\x00" if len(ctx) < 255 else ctx[:-1] + bytes([ctx[-1] ^ 1])
    out.append(("ctx", "ctx extended by a zero byte, or its last byte ^= 1 at 255 bytes", pk, msg, octx, sig))
    out.append(("pubkey-47", "pubkey cut to 47 bytes", pk[:47], msg, ctx, sig))
    return out


def sweep(label, valid_rows):
    """valid_rows: list of (row_id, pk, msg, ctx, sig). Returns a summary and every disagreement."""
    vs = VerifySet()
    meta = []
    for row_id, pk, msg, ctx, sig in valid_rows:
        for n, (cls, desc, mpk, mmsg, mctx, msig) in enumerate(node_test_mutations(pk, msg, ctx, sig)):
            key = f"{row_id}#{n}"
            vs.add(key, mpk, mmsg, mctx, msig)
            meta.append((key, row_id, cls, desc))
    res = vs.run()
    summary = {}
    disagreements = []
    for key, row_id, cls, desc in meta:
        r = res[key]
        s = summary.setdefault(cls, {"inputs": 0, "all_false": 0, "wallet_key_refused": 0, "other": 0})
        s["inputs"] += 1
        w_ok = lambda v: v == "0" or (cls == "pubkey-47" and v == "K")
        if r["r1_reference"] == "0" and r["node"] == "0" and w_ok(r["wallet_debug"]) and w_ok(r["wallet_release"]):
            if r["wallet_debug"] == "K":
                s["wallet_key_refused"] += 1
            else:
                s["all_false"] += 1
        else:
            s["other"] += 1
            disagreements.append({"row": row_id, "class": cls, "mutation": desc, "observed": r})
    total = sum(v["inputs"] for v in summary.values())
    return {"label": label, "rows": len(valid_rows), "inputs": total, "by_class": summary,
            "disagreements": disagreements}


# ---------------------------------------------------------------------------------------------------------------
def task431():
    raw, rows = read_csv("keygen.csv")
    recs = []
    fp_raw = sha(raw)
    recs.append({"id": "431-file-r1", "op": "fingerprint", "file": "keygen.csv", "rows": len(rows),
                 "sha256_generated": fp_raw, "fp_written_by_generator": generated_fp("keygen.csv"),
                 "fp_committed": pinned_fp("keygen.csv"), "fp_pin_record": PINNED_FP["keygen.csv"]})
    assert len(rows) == len(KEYGEN_INPUTS)
    # keygen on all three columns
    kg_lines, r1_keys = [], []
    for k, (tag, shape, depth) in enumerate(KEYGEN_INPUTS, start=1):
        row = rows[k - 1]
        seed = (hashlib.sha256(tag.encode() + b"1").digest() + hashlib.sha256(tag.encode() + b"2").digest())[:48]
        structure = bytes([shape, depth])
        t = time.time()
        res = r1.shrincs_keygen(seed, structure)
        dt = time.time() - t
        sk, pk = (bytes(res[0]), bytes(res[1])) if not isinstance(res, r1.Err) else (None, None)
        r1_keys.append((sk, pk))
        kg_lines.append(f"{seed.hex()} {structure.hex()}")
        recs.append({"id": f"431-kg-{tag}", "op": "keygen", "row": k, "tag": tag, "structure": structure.hex(),
                     "seed_matches_row": seed.hex() == row["seed"], "structure_matches_row": structure.hex() == row["structure"],
                     "row_sha256": {f: sha(bytes.fromhex(row[f])) for f in ("seed", "structure", "seckey", "pubkey")},
                     "r1": {"seckey_sha256": sha(sk) if sk else None, "pubkey_sha256": sha(pk) if pk else None,
                            "seckey_eq_row": sk is not None and sk.hex() == row["seckey"],
                            "pubkey_eq_row": pk is not None and pk.hex() == row["pubkey"], "seconds": round(dt, 1)}})
        print(f"# r1 keygen {tag}: {dt:.1f}s", flush=True)
    for build, binp in (("wallet_debug", WALLET_DEBUG), ("wallet_release", WALLET_RELEASE)):
        t = time.time()
        outs = batch([binp, "keygen"], kg_lines)
        print(f"# {build} keygen x{len(kg_lines)}: {time.time() - t:.1f}s", flush=True)
        wallet_rows = []
        for k, o in enumerate(outs, start=1):
            row = rows[k - 1]
            rec = next(r for r in recs if r.get("row") == k and r["op"] == "keygen")
            if " " in o:
                wsk, wpk = o.split(" ")
                rec[build] = {"seckey_sha256": sha(bytes.fromhex(wsk)), "pubkey_sha256": sha(bytes.fromhex(wpk)),
                              "seckey_eq_row": wsk == row["seckey"], "pubkey_eq_row": wpk == row["pubkey"]}
                wallet_rows.append([row["seed"], row["structure"], wsk, wpk])
            else:
                rec[build] = {"result": o}
                wallet_rows.append([row["seed"], row["structure"], "", ""])
        rebuilt = csv_bytes(["seed", "structure", "seckey", "pubkey"], wallet_rows)
        recs.append({"id": f"431-file-{build.replace('_', '-')}", "op": "fingerprint", "file": "keygen.csv",
                     "rebuilt_from": build, "sha256_rebuilt": sha(rebuilt), "equals_generated_bytes": rebuilt == raw})
    # node-checkable rows: signatures under each keygen key, by R1 and by the wallet, verified by all three
    vs = VerifySet()
    sign_lines, sign_meta = [], []
    sig_recs = []
    for k, (tag, shape, depth) in enumerate(KEYGEN_INPUTS, start=1):
        sk, pk = r1_keys[k - 1]
        msg = f"shrincs-vector/1 keygen.csv row {k}".encode()
        ctx = b""
        last = depth if shape == 0 else 2 ** depth - 1
        plan = [("sf-first", 0), ("sf-last", last), ("sl", None)]
        if QUICK:
            plan = [("sf-first", 0)]
        for label, ctr in plan:
            t = time.time()
            sig = r1_sign(msg, ctx, sk, ctr, None)
            dt = time.time() - t
            print(f"# r1 sign {tag} {label}: {dt:.1f}s", flush=True)
            vid = f"431-{tag}-{label}"
            rec = {"id": vid, "op": "sign+verify", "row": k, "tag": tag, "message": msg.hex(), "ctx": "",
                   "state_ctr": ctr, "opt_rand": None, "r1_sign_seconds": round(dt, 1)}
            if isinstance(sig, bytes):
                rec["r1_signature"] = sig.hex()
                rec["signature_len"] = len(sig)
                rec["signature_sha256"] = sha(sig)
                vs.add(vid, pk, msg, ctx, sig)
                # negatives: one public-key component changed
                negs = [("pk-seed", 0)] if label != "sl" else []
                negs += [("sl-root", 16), ("sf-root", 47)]
                for comp, pos in negs:
                    vs.add(f"{vid}-bad-{comp}", flip(pk, pos), msg, ctx, sig)
                    sig_recs.append({"id": f"{vid}-bad-{comp}", "op": "verify", "row": k, "tag": tag, "of": vid,
                                     "pubkey_change": f"byte {pos} ^= 0x01 ({comp})"})
            else:
                rec["r1_signature"] = sig
            sign_lines.append(f"{sk.hex()} {msg.hex()} - {'-' if ctr is None else ctr} -")
            sign_meta.append(rec)
            sig_recs.append(rec)
    for build, binp in (("wallet_debug", WALLET_DEBUG), ("wallet_release", WALLET_RELEASE)):
        t = time.time()
        outs = batch([binp, "sign"], sign_lines)
        print(f"# {build} sign x{len(sign_lines)}: {time.time() - t:.1f}s", flush=True)
        for rec, o in zip(sign_meta, outs):
            if o.startswith(("ERR", "P", "E")) and len(o) < 100:
                rec[build + "_signature"] = o
            else:
                rec[build + "_signature_eq_r1"] = o == rec.get("r1_signature")
                if o != rec.get("r1_signature"):
                    rec[build + "_signature"] = o
                    w = bytes.fromhex(o)
                    pk = r1_keys[rec["row"] - 1][1]
                    vs.add(rec["id"] + f"-{build}-sig", pk, bytes.fromhex(rec["message"]), b"", w)
    vres = vs.run()
    for rec in sig_recs:
        if rec["id"] in vres:
            rec["verify"] = vres[rec["id"]]
        for build in ("wallet_debug", "wallet_release"):
            if rec["id"] + f"-{build}-sig" in vres:
                rec[f"verify_{build}_signature"] = vres[rec["id"] + f"-{build}-sig"]
    return recs + sig_recs


# ---------------------------------------------------------------------------------------------------------------
def task432():
    raw, rows = read_csv("signatures_valid.csv")
    header = ["seckey", "pubkey", "message", "ctx", "opt_rand", "state_ctr", "signature"]
    recs = []
    recs.append({"id": "432-file-r1", "op": "fingerprint", "file": "signatures_valid.csv", "rows": len(rows),
                 "sha256_generated": sha(raw), "fp_written_by_generator": generated_fp("signatures_valid.csv"),
                 "fp_committed": pinned_fp("signatures_valid.csv"), "fp_pin_record": PINNED_FP["signatures_valid.csv"]})
    first4 = csv_bytes(header, [[r[h] for h in header] for r in rows[:4]])
    recs.append({"id": "432-file-wallet-pin", "op": "fingerprint", "file": "signatures_valid.csv",
                 "note": "header plus R1 rows 1-4 only", "sha256_rows_1_4": sha(first4),
                 "wallet_pinned_fp": WALLET_PINNED_SIGS_FP, "equal": sha(first4) == WALLET_PINNED_SIGS_FP,
                 "rows_5_6_state_ctr": [rows[4]["state_ctr"], rows[5]["state_ctr"]] if len(rows) >= 6 else None})
    vs = VerifySet()
    row_recs, sign_lines = [], []
    valid_rows = []
    for k, row in enumerate(rows, start=1):
        sk, pk = bytes.fromhex(row["seckey"]), bytes.fromhex(row["pubkey"])
        msg, ctx = bytes.fromhex(row["message"]), bytes.fromhex(row["ctx"])
        sig = bytes.fromhex(row["signature"])
        ctr = None if row["state_ctr"] == "" else int(row["state_ctr"])
        opt = None if row["opt_rand"] == "" else bytes.fromhex(row["opt_rand"])
        ind = sig[0]
        leaf_depth = None if ind == 255 else 255 - ind
        idx_size = None if ind == 255 else (min(leaf_depth, 64) + 7) // 8
        leaf_index = None if ind == 255 else int.from_bytes(sig[17:17 + idx_size], "big")
        shape = sk[64]
        info = {"row": k, "state_ctr": ctr, "opt_rand": row["opt_rand"] or None, "message": row["message"],
                "ctx": row["ctx"], "sf_structure": sk[64:66].hex(), "signature_len": len(sig),
                "indicator": ind, "leaf_depth": leaf_depth, "leaf_index": leaf_index, "index_bytes": idx_size,
                "row_sha256": {f: sha(bytes.fromhex(row[f])) for f in ("seckey", "pubkey", "signature")},
                "pubkey_from_seckey_eq_row": bytes(r1.shrincs_pubkey_from_seckey(sk)) == pk}
        vid = f"432-row{k}-verify"
        vs.add(vid, pk, msg, ctx, sig)
        valid_rows.append((f"row{k}", pk, msg, ctx, sig))
        row_recs.append(dict(info, id=vid, op="verify"))
        # R1 re-sign and wallet sign of the row's inputs
        t = time.time()
        rsig = r1_sign(msg, ctx, sk, ctr, opt)
        dt = time.time() - t
        print(f"# r1 re-sign row {k}: {dt:.1f}s", flush=True)
        srec = dict(info, id=f"432-row{k}-sign", op="sign", r1_sign_seconds=round(dt, 1),
                    r1_eq_row=isinstance(rsig, bytes) and rsig == sig)
        if not isinstance(rsig, bytes):
            srec["r1_result"] = rsig
        row_recs.append(srec)
        sign_lines.append(f"{sk.hex()} {hx(msg)} {hx(ctx)} {'-' if ctr is None else ctr} {'-' if opt is None else opt.hex()}")
        # negatives
        nmsg = flip(msg, len(msg) - 1) if msg else b"\x00"
        vs.add(f"432-row{k}-msg", pk, nmsg, ctx, sig)
        row_recs.append(dict(info, id=f"432-row{k}-msg", op="verify", change=f"message last byte ^= 0x01 ({msg.hex()} -> {nmsg.hex()})"))
        if ind != 255:
            pos = 17 + idx_size - 1
            vs.add(f"432-row{k}-idx", pk, msg, ctx, flip(sig, pos))
            row_recs.append(dict(info, id=f"432-row{k}-idx", op="verify",
                                 change=f"signature byte {pos} ^= 0x01 (last byte of the leaf index: {leaf_index} -> {leaf_index ^ 1})",
                                 mutated_sha256=sha(flip(sig, pos))))
        else:
            vs.add(f"432-row{k}-r", pk, msg, ctx, flip(sig, 1))
            row_recs.append(dict(info, id=f"432-row{k}-r", op="verify", change="signature byte 1 ^= 0x01 (first byte of R)",
                                 mutated_sha256=sha(flip(sig, 1))))
    for build, binp in (("wallet_debug", WALLET_DEBUG), ("wallet_release", WALLET_RELEASE)):
        t = time.time()
        outs = batch([binp, "sign"], sign_lines)
        print(f"# {build} sign x{len(sign_lines)}: {time.time() - t:.1f}s", flush=True)
        wallet_rows = []
        for k, (row, o) in enumerate(zip(rows, outs), start=1):
            srec = next(r for r in row_recs if r["id"] == f"432-row{k}-sign")
            srec[build + "_eq_row"] = o == row["signature"]
            if o != row["signature"]:
                srec[build + "_result"] = o if len(o) < 200 else f"{len(o) // 2} bytes, sha256 {sha(bytes.fromhex(o))}"
            wallet_rows.append([row[h] if h != "signature" else o for h in header])
        rebuilt = csv_bytes(header, wallet_rows)
        recs.append({"id": f"432-file-{build.replace('_', '-')}", "op": "fingerprint", "file": "signatures_valid.csv",
                     "rebuilt_from": build, "sha256_rebuilt": sha(rebuilt), "equals_generated_bytes": rebuilt == raw,
                     "sha256_rows_1_4": sha(csv_bytes(header, wallet_rows[:4]))})
    vres = vs.run()
    for rec in row_recs:
        if rec["id"] in vres:
            rec["observed"] = vres[rec["id"]]
    sw = sweep("signatures_valid.csv", valid_rows) if not QUICK else None
    return recs + row_recs, sw


# ---------------------------------------------------------------------------------------------------------------
def task433():
    path = os.path.join(ROOT, "node", "shrincs_vectors.json")
    with open(path, "rb") as fh:
        raw = fh.read()
    cases = json.loads(raw)
    recs = [{"id": "433-file", "op": "fingerprint", "file": "src/test/data/shrincs_vectors.json", "cases": len(cases),
             "sha256": sha(raw), "valid_true": sum(1 for c in cases if c["valid"]), "valid_false": sum(1 for c in cases if not c["valid"])}]
    vs = VerifySet()
    valid_rows = []
    for i, c in enumerate(cases):
        pk, msg, ctx, sig = (bytes.fromhex(c[f]) for f in ("pubkey", "msg", "ctx", "sig"))
        vid = f"433-case{i:02d}"
        vs.add(vid, pk, msg, ctx, sig)
        ind = sig[0] if sig else None
        recs.append({"id": vid, "op": "verify", "index": i, "comment": c["comment"], "expected_valid": c["valid"],
                     "lens": {"pubkey": len(pk), "msg": len(msg), "ctx": len(ctx), "sig": len(sig)}, "indicator": ind,
                     "sha256": {"pubkey": sha(pk), "msg": sha(msg), "ctx": sha(ctx), "sig": sha(sig)}})
        if c["valid"]:
            valid_rows.append((vid, pk, msg, ctx, sig))
    vres = vs.run()
    for rec in recs:
        if rec["id"] in vres:
            rec["observed"] = vres[rec["id"]]
    sw = sweep("shrincs_vectors.json", valid_rows if not QUICK else valid_rows[:2])
    return recs, sw


if __name__ == "__main__":
    t0 = time.time()
    print(f"# python {sys.version.split()[0]}", flush=True)
    r433, s433 = task433()
    emit_block("433", r433)
    emit_block("433-sweep", [s433])
    r432, s432 = task432()
    emit_block("432", r432)
    if s432:
        emit_block("432-sweep", [s432])
    r431 = task431()
    emit_block("431", r431)
    print(f"# diff5 done in {time.time() - t0:.0f}s", flush=True)
