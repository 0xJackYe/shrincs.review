"""Builds the staged vectors.jsonl files for TVS-000023, TVS-000024 and TVS-000025, plus markdown table snippets, from
the sandbox output of work-diff/run.sh (my own harness output; no upstream code runs here).
Usage: python -I build5.py <run-output> <node shrincs_vectors.json>"""
import hashlib
import json
import os
import sys

OUT, NODE_JSON_PATH = sys.argv[1], sys.argv[2]
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FMT = "shrincs-vector/1"
KG_FP = "bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a"
SV_FP = "d63891b6bbc7076b8e7b2b7e8c8e6a8ed346d45f1b2f77c2d37f49a9e21c364a"
WALLET_FP = "25e48a0ead2232b13102fb3f91c4fc75ca3400160dc05c94cb48ffbdffa548c4"
NODE_NONE = "no key generation and no signer: the node is verify-only (src/crypto/shrincs.h:19)"

text = open(OUT, encoding="utf-8").read().replace("\r", "")
blocks, cur = {}, None
for ln in text.split("\n"):
    if ln.startswith("==BEGIN ") and ln.endswith("=="):
        cur = ln[8:-2]
        blocks[cur] = []
    elif ln.startswith("==END "):
        cur = None
    elif cur is not None and ln.strip():
        blocks[cur].append(ln)
R = {k: [json.loads(x) for x in v] for k, v in blocks.items() if k != "regtest"}
RT = json.loads("\n".join(blocks["regtest"]))
rt = {c["id"]: c for c in RT["cases"]}
node_cases = json.load(open(NODE_JSON_PATH, encoding="utf-8"))

B = {"1": True, "0": False}


def col(v):
    if v in B:
        return B[v]
    if v == "K":
        return "key refused: PublicKey::from_slice returns Err(InvalidLength), so verify is not called"
    return v


def obs4(o):
    return {"r1_reference": col(o["r1_reference"]), "node": col(o["node"]),
            "wallet_debug": col(o["wallet_debug"]), "wallet_release": col(o["wallet_release"])}


def cell(v):
    return {True: "true", False: "false"}.get(v, str(v))


def line(tvs, vid, op, inp, expected, reason, observed):
    return json.dumps({"format": FMT, "id": f"{tvs}/{vid}", "op": op, "input": inp, "expected": expected,
                       "reason": reason, "observed": observed}, separators=(",", ":"), ensure_ascii=False)


def write(task, tvs, lines, tables):
    d = os.path.join(BASE, task, "stage", tvs)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "vectors.jsonl")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    with open(os.path.join(BASE, task, "tables.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(tables)
    print(tvs, len(lines), "vectors", os.path.getsize(p), "bytes")


def rt_obs(cid, extra_note=""):
    c = rt[cid]
    node = {"testmempoolaccept_allowed": c["testmempoolaccept"]["allowed"],
            "mined_by_generateblock": bool(c["in_block"] and c["prevout_spent"]),
            "signature_one_byte_changed": {"byte": c["changed"]["flip"],
                                           "sendrawtransaction": c["changed"]["mempool"].split(", input 0")[0],
                                           "generateblock": c["changed"]["block"].split(", input 0")[0]}}
    return {"r1_reference": {"signature_len": c["signature_len"], "signature_sha256": c["r1_signature_sha256"],
                             "verify": c["r1_verify_sighash"]},
            "node": node,
            "wallet_debug": "not run (the release build signed in the regtest run; debug and release signatures are compared on the other vectors)",
            "wallet_release": {"signature_equals_r1": c["wallet_eq_r1"]}}


RT_REASON = ("for a 0x01 key under leaf version 0xc2 the node takes the last witness byte as the hash type, checks the size, "
             "computes the P2MR signature message and calls shrincs::Verify on it with an empty ctx (node "
             "src/script/interpreter.cpp:1936-1948, :1972-1975, :1871-1876); a valid SHRINCS signature passes "
             "(SHRINCS.md:3244-3340) and one with a changed byte fails with SCRIPT_ERR_SHRINCS_SIG")

# ------------------------------------------------------------------------------------------------ TVS-000023
def build431():
    T = "TVS-000023"
    recs = R["431"]
    by = {r["id"]: r for r in recs}
    L, tab = [], ["| Vector | Row | R1 | node | wallet debug | wallet release |", "|---|---|---|---|---|---|"]
    f = by["431-file-r1"]
    wd, wr = by["431-file-wallet-debug"], by["431-file-wallet-release"]
    L.append(line(T, "431-file", "fingerprint",
                  {"file": "vectors/keygen.csv (V-up, not copied)", "generator": "tools/gen_test_vectors.py (blob 2dfbbec7), run as python3 -m tools.gen_test_vectors",
                   "wallet_rebuild": "the CSV rebuilt with the wallet's keygen outputs in place of the seckey and pubkey columns, Python csv.writer line format"},
                  f"sha256 {KG_FP}, the content of vectors/keygen.csv.fp (blob b60cb27a) and of PIN-R1-bip-vectors",
                  "tools/gen_test_vectors.py:8-16, :35-53 (the file and its .fp fingerprint); SHRINCS.md:3367-3375 (the reference implementation generates the vectors)",
                  {"r1_reference": {"rows": f["rows"], "sha256": f["sha256_generated"], "fp_written_by_generator": f["fp_written_by_generator"],
                                    "equals_committed_fp": f["sha256_generated"] == f["fp_committed"] == KG_FP},
                   "node": NODE_NONE,
                   "wallet_debug": {"sha256_rebuilt": wd["sha256_rebuilt"], "equals_r1_bytes": wd["equals_generated_bytes"]},
                   "wallet_release": {"sha256_rebuilt": wr["sha256_rebuilt"], "equals_r1_bytes": wr["equals_generated_bytes"]}}))
    tags = []
    for r in [x for x in recs if x["op"] == "keygen"]:
        tags.append(r["tag"])
        def kc(c):
            return {"seckey_equals_row": c["seckey_eq_row"], "pubkey_equals_row": c["pubkey_eq_row"],
                    "seckey_sha256": c["seckey_sha256"], "pubkey_sha256": c["pubkey_sha256"]}
        L.append(line(T, r["id"], "keygen",
                      {"row": f"keygen.csv row {r['row']} (V-up, cited by row and file fingerprint {KG_FP[:8]})", "tag": r["tag"],
                       "seed": f"first 48 bytes of sha256(\"{r['tag']}1\") || sha256(\"{r['tag']}2\")", "sf_structure": r["structure"]},
                      f"seckey and pubkey equal those of keygen.csv row {r['row']} (sha256 seckey {r['row_sha256']['seckey']}, pubkey {r['row_sha256']['pubkey']})",
                      "SHRINCS.md:3022-3069 (shrincs_keygen), :2933-2961 (key encodings); impl/shrincs.py:1688-1730; tools/gen_test_vectors.py:26-46 (inputs and seed derivation)",
                      {"r1_reference": kc(r["r1"]), "node": NODE_NONE + "; the node checks this key through the 431-" + r["tag"] + "-* vectors",
                       "wallet_debug": kc(r["wallet_debug"]), "wallet_release": kc(r["wallet_release"])}))
        ok = all(r[c]["seckey_eq_row"] and r[c]["pubkey_eq_row"] for c in ("r1", "wallet_debug", "wallet_release"))
        tab.append(f"| {r['id']} | row {r['row']}, sf_structure {r['structure']} | = row | none (verify-only) | {'= row' if r['wallet_debug']['seckey_eq_row'] and r['wallet_debug']['pubkey_eq_row'] else 'DIFFERS'} | {'= row' if r['wallet_release']['seckey_eq_row'] and r['wallet_release']['pubkey_eq_row'] else 'DIFFERS'} |")
    sv = [x for x in recs if x["op"] == "sign+verify"]
    neg = {x["id"]: x for x in recs if x["op"] == "verify"}
    tab.append("")
    tab.append("| Vector | Signature | R1 verify | node | wallet debug | wallet release | wallet signature = R1 |")
    tab.append("|---|---|---|---|---|---|---|")
    for r in sv:
        ctr = r["state_ctr"]
        kind = "stateless" if ctr is None else f"stateful, state_ctr {ctr}"
        sig = bytes.fromhex(r["r1_signature"])
        pos = None
        if ctr is not None:
            depth = 255 - sig[0]
            isz = (min(depth, 64) + 7) // 8
            pos = (int.from_bytes(sig[17:17 + isz], "big"), depth)
        inp = {"key": f"keygen.csv row {r['row']} ({r['tag']})", "message": r["message"], "ctx": "", "state_ctr": ctr, "opt_rand": None}
        exp = (f"R1 signs on the stateful path at leaf index {pos[0]}, depth {pos[1]} ({len(sig)} bytes); all verifiers return true" if pos
               else "R1 signs on the stateless path (5777 bytes); all verifiers return true")
        reason = ("SHRINCS.md:3139-3239 (shrincs_sign), :3090-3136 (leaf choice), :3244-3340 (shrincs_verify); impl/shrincs.py:1744-1975; "
                  + ("stateful signing is deterministic (SHRINCS.md:1136)" if pos else "stateless signing with opt_rand None is deterministic (SHRINCS.md:2829-2830)"))
        o = obs4(r["verify"])
        L.append(line(T, r["id"], "sign+verify", inp, exp, reason,
                      {"r1_reference": {"signature": r["r1_signature"], "verify": o["r1_reference"]},
                       "node": {"verify": o["node"]},
                       "wallet_debug": {"signature_equals_r1": r["wallet_debug_signature_eq_r1"], "verify": o["wallet_debug"]},
                       "wallet_release": {"signature_equals_r1": r["wallet_release_signature_eq_r1"], "verify": o["wallet_release"]}}))
        tab.append(f"| {r['id']} | {kind}, {len(sig)} B | {cell(o['r1_reference'])} | {cell(o['node'])} | {cell(o['wallet_debug'])} | {cell(o['wallet_release'])} | {'yes' if r['wallet_debug_signature_eq_r1'] and r['wallet_release_signature_eq_r1'] else 'NO'} |")
        for comp, why in (("pk-seed", "pk_seed keys every tweakable hash and H_msg_sf, so the recomputed root differs (SHRINCS.md:3324-3333; impl/shrincs.py:1963-1970)"),
                          ("sl-root", "a stateful signature binds sl_root (SHRINCS.md:3219, :3324; impl/shrincs.py:1864, :1961); a stateless one is checked against it (SHRINCS.md:2165; impl/shrincs.py:1201)"),
                          ("sf-root", "a stateful signature is checked against sf_root (SHRINCS.md:3333; impl/shrincs.py:1970); a stateless one binds it into its message (SHRINCS.md:3212, :3298; impl/shrincs.py:1857, :1935)")):
            nid = f"{r['id']}-bad-{comp}"
            if nid not in neg:
                continue
            n = neg[nid]
            L.append(line(T, nid, "verify",
                          {"signature_of": f"{T}/{r['id']}", "message": r["message"], "ctx": "",
                           "pubkey": f"keygen.csv row {r['row']} pubkey with {n['pubkey_change']}"},
                          False, why, obs4(n["verify"])))
    negs = [x for x in neg.values()]
    all_false = all(set(x["verify"].values()) == {"0"} for x in negs)
    tab.append("")
    tab.append(f"Changed keys: {len(negs)} vectors, " + ("false in all four columns on every one." if all_false else "NOT all false: see vectors.jsonl."))
    tab.append("")
    tab.append("| Vector | Key, state_ctr | Signature | R1 verify of the sighash | Changed signature: mempool / block | As made: testmempoolaccept / mined | wallet = R1 |")
    tab.append("|---|---|---|---|---|---|---|")
    for k, tag in enumerate(tags, start=1):
        for lab, ctr in (("sf0", 0), ("sl", None)):
            cid = f"431-rt-{tag}-{lab}"
            c = rt[cid]
            L.append(line(T, cid, "p2mr-0xc2-spend",
                          {"key": f"keygen.csv row {k} ({tag})", "leaf": "<0x01 || pubkey> OP_CHECKSIG, leaf version 0xc2",
                           "message": c["sighash"], "message_note": "the P2MR SIGHASH_ALL signature message of this run's spend (key_version 0x01); it depends on the run's transactions",
                           "ctx": "", "state_ctr": ctr, "opt_rand": None},
                          "valid spend: accepted by testmempoolaccept and mined; with one signature byte changed it is refused in the mempool and in a block with Invalid SHRINCS signature",
                          RT_REASON, rt_obs(cid)))
            tab.append(f"| {cid} | row {k}, {'stateless' if ctr is None else ctr} | {c['signature_len']} B | {cell(c['r1_verify_sighash'])} | {short(c['changed']['mempool'])} / {short(c['changed']['block'])} | {cell(c['testmempoolaccept']['allowed'])} / {cell(c['in_block'] and c['prevout_spent'])} | {'yes' if c['wallet_eq_r1'] else 'NO'} |")
    write("431", T, L, "\n".join(tab) + "\n")


def short(msg):
    return "refused (Invalid SHRINCS signature)" if "Invalid SHRINCS signature" in msg else msg[:80]


# ------------------------------------------------------------------------------------------------ TVS-000024
def build432():
    T = "TVS-000024"
    recs = R["432"]
    by = {r["id"]: r for r in recs}
    L, tab = [], []
    f, wp = by["432-file-r1"], by["432-file-wallet-pin"]
    wd, wr = by["432-file-wallet-debug"], by["432-file-wallet-release"]
    L.append(line(T, "432-file", "fingerprint",
                  {"file": "vectors/signatures_valid.csv (V-up, not copied)", "generator": "tools/gen_test_vectors.py (blob 2dfbbec7), run as python3 -m tools.gen_test_vectors",
                   "wallet_rebuild": "the CSV rebuilt with the wallet's signatures in the signature column",
                   "rows_1_4": "the header and rows 1-4 only, written the same way"},
                  f"sha256 {SV_FP}, the content of vectors/signatures_valid.csv.fp (blob c1401ce5); rows 1-4 alone give {WALLET_FP[:8]}…, the fingerprint the wallet crate pins (tests/upstream_vectors.rs:16-17)",
                  "tools/gen_test_vectors.py:71-201; PIN-R1-bip-vectors (fingerprint history: rows for leaves deeper than 64 were added after ab78e53)",
                  {"r1_reference": {"rows": f["rows"], "sha256": f["sha256_generated"], "equals_committed_fp": f["sha256_generated"] == f["fp_committed"] == SV_FP,
                                    "sha256_rows_1_4": wp["sha256_rows_1_4"], "rows_1_4_equal_wallet_pin": wp["equal"]},
                   "node": NODE_NONE,
                   "wallet_debug": {"sha256_rebuilt": wd["sha256_rebuilt"], "equals_r1_bytes": wd["equals_generated_bytes"], "sha256_rows_1_4": wd["sha256_rows_1_4"]},
                   "wallet_release": {"sha256_rebuilt": wr["sha256_rebuilt"], "equals_r1_bytes": wr["equals_generated_bytes"], "sha256_rows_1_4": wr["sha256_rows_1_4"]}}))
    tab.append("| Vector | Row | R1 | node | wallet debug | wallet release |")
    tab.append("|---|---|---|---|---|---|")
    rows = [x for x in recs if x["op"] == "sign"]
    for s in rows:
        k = s["row"]
        v = by[f"432-row{k}-verify"]
        kind = "stateless" if s["state_ctr"] is None else f"state_ctr {s['state_ctr']}: leaf index {s['leaf_index']} at depth {s['leaf_depth']}, {s['index_bytes']}-byte index"
        rowdesc = {"row": f"signatures_valid.csv row {k} (V-up, cited by row and file fingerprint {SV_FP[:8]})",
                   "sf_structure": s["sf_structure"], "message": s["message"], "ctx": s["ctx"], "state_ctr": s["state_ctr"], "opt_rand": s["opt_rand"],
                   "signature_len": s["signature_len"], "sha256": s["row_sha256"]}
        o = obs4(v["observed"])
        L.append(line(T, f"432-row{k}-verify", "verify", rowdesc, True,
                      "R1 made and checked the row (tools/gen_test_vectors.py:169-184); SHRINCS.md:3244-3340 (shrincs_verify); impl/shrincs.py:1884-1975; "
                      "verification does not depend on the tree shape (SHRINCS.md:2212); from depth 64 on the index is 8 bytes and has no range check (impl/shrincs.py:1946-1951)",
                      o))
        tab.append(f"| 432-row{k}-verify | {kind}, {s['signature_len']} B | {cell(o['r1_reference'])} | {cell(o['node'])} | {cell(o['wallet_debug'])} | {cell(o['wallet_release'])} |")
        L.append(line(T, f"432-row{k}-sign", "sign", dict(rowdesc, seckey=f"seckey of row {k} (sha256 {s['row_sha256']['seckey']})"),
                      f"the signature of row {k} (sha256 {s['row_sha256']['signature']}), byte for byte",
                      "SHRINCS.md:3139-3239 (shrincs_sign); impl/shrincs.py:1787-1882; deterministic on both paths (SHRINCS.md:1136, :2829-2830); tools/gen_test_vectors.py:169-178",
                      {"r1_reference": {"equals_row": s["r1_eq_row"]}, "node": NODE_NONE,
                       "wallet_debug": {"equals_row": s["wallet_debug_eq_row"]}, "wallet_release": {"equals_row": s["wallet_release_eq_row"]}}))
        tab.append(f"| 432-row{k}-sign | re-sign row {k} | = row | none (verify-only) | {'= row' if s['wallet_debug_eq_row'] else 'DIFFERS'} | {'= row' if s['wallet_release_eq_row'] else 'DIFFERS'} |")
        for suf, why in (("msg", "the signature covers the message: H_msg_sf over the bound message (SHRINCS.md:3324) or H_msg_sl over sf_root + message (:3298)"),
                         ("idx", "the leaf index is hashed into H_msg_sf and orders the authentication path (SHRINCS.md:3324-3333; impl/shrincs.py:1947-1970); the changed index is still accepted by the range check (:1950)"),
                         ("r", "R is an input of the message digest, so the FORS digest and the hypertree indexes change (SHRINCS.md:2913-2922)")):
            nid = f"432-row{k}-{suf}"
            if nid not in by:
                continue
            n = by[nid]
            on = obs4(n["observed"])
            L.append(line(T, nid, "verify", {"row": f"signatures_valid.csv row {k}", "change": n["change"],
                                             **({"mutated_signature_sha256": n["mutated_sha256"]} if "mutated_sha256" in n else {})},
                          False, why, on))
            tab.append(f"| {nid} | {n['change'].split(' (')[0]} | {cell(on['r1_reference'])} | {cell(on['node'])} | {cell(on['wallet_debug'])} | {cell(on['wallet_release'])} |")
    tab.append("")
    tab.append("| Vector | Row, state_ctr | Signature | R1 verify of the sighash | Changed signature: mempool / block | As made: testmempoolaccept / mined | wallet = R1 |")
    tab.append("|---|---|---|---|---|---|---|")
    for s in rows:
        k = s["row"]
        cid = f"432-rt-row{k}"
        c = rt[cid]
        L.append(line(T, cid, "p2mr-0xc2-spend",
                      {"key": f"seckey and pubkey of signatures_valid.csv row {k}", "leaf": "<0x01 || pubkey> OP_CHECKSIG, leaf version 0xc2",
                       "message": c["sighash"], "message_note": "the P2MR SIGHASH_ALL signature message of this run's spend (key_version 0x01); it depends on the run's transactions",
                       "ctx": "", "state_ctr": s["state_ctr"], "opt_rand": None},
                      "valid spend at the row's leaf (or the stateless path): accepted and mined; with one signature byte changed it is refused in the mempool and in a block with Invalid SHRINCS signature",
                      RT_REASON, rt_obs(cid)))
        tab.append(f"| {cid} | row {k}, {'stateless' if s['state_ctr'] is None else s['state_ctr']} | {c['signature_len']} B | {cell(c['r1_verify_sighash'])} | {short(c['changed']['mempool'])} / {short(c['changed']['block'])} | {cell(c['testmempoolaccept']['allowed'])} / {cell(c['in_block'] and c['prevout_spent'])} | {'yes' if c['wallet_eq_r1'] else 'NO'} |")
    sw = R["432-sweep"][0]
    tab.append("")
    tab.append(sweep_table(sw))
    write("432", T, L, "\n".join(tab) + "\n")


def sweep_table(sw):
    t = ["| Change (as in src/test/shrincs_tests.cpp:40-72) | Inputs | false in all four | wallet refuses the key | other |", "|---|---|---|---|---|"]
    names = {"sig-bit": "one bit of one signature byte (bit pos mod 8; every byte below 32, then every 7th, every 97th for stateless)",
             "pubkey-bit": "one public-key bit (each of the 48 bytes, 0x80)", "sig-cut": "signature shortened by 1, 16, len-1 and len bytes",
             "sig-extend": "signature extended by 1 and by 16 zero bytes", "message": "message extended by one zero byte",
             "ctx": "ctx extended by one zero byte (last byte changed when it is 255 bytes)", "pubkey-47": "public key cut to 47 bytes"}
    for cls in ("sig-bit", "pubkey-bit", "sig-cut", "sig-extend", "message", "ctx", "pubkey-47"):
        s = sw["by_class"][cls]
        t.append(f"| {names[cls]} | {s['inputs']} | {s['all_false']} | {s['wallet_key_refused']} | {s['other']} |")
    t.append(f"| total ({sw['rows']} valid rows) | {sw['inputs']} | {sum(v['all_false'] for v in sw['by_class'].values())} | {sum(v['wallet_key_refused'] for v in sw['by_class'].values())} | {sum(v['other'] for v in sw['by_class'].values())} |")
    return "\n".join(t)


# ------------------------------------------------------------------------------------------------ TVS-000025
def reason433(i, c, sig):
    com = c["comment"]
    if c["valid"]:
        return ("the node's file marks it valid; R1's shrincs_verify is the normative check (SHRINCS.md:3244-3340; impl/shrincs.py:1884-1975); "
                "verification does not depend on the tree shape (SHRINCS.md:2212)")
    if "other message" in com or "message extended" in com:
        return "the signature covers the message (SHRINCS.md:3298 stateless, :3324 stateful)"
    if "other context" in com:
        return "the signature covers ctx (SHRINCS.md:2965-2972; stateless :3298 passes ctx to slh_dsa_verify, stateful :3324 binds len(ctx) || ctx)"
    if "indicator complemented" in com:
        if sig[0] == 0:
            return "indicator 0 selects the stateful path, whose longest signature is 4619 bytes; 5777 is outside the range (SHRINCS.md:3303-3304; impl/shrincs.py:1940-1941)"
        d = 255 - sig[0]
        exp = 1 + 16 + (min(d, 64) + 7) // 8 + 2 + 512 + 16 * d
        return f"indicator {sig[0]} means leaf depth {d}, whose signature is {exp} bytes, not {len(sig)} (SHRINCS.md:3319-3320; impl/shrincs.py:1955-1957)"
    if "out of range" in com:
        d = 255 - sig[0]
        return f"leaf index {int.from_bytes(sig[17:18], 'big')} is not below 2**{d} (SHRINCS.md:3313-3314; impl/shrincs.py:1950-1951)"
    if com.startswith("all-zero 548-byte"):
        return "indicator 0 means leaf depth 255, whose signature is 4619 bytes, not 548 (SHRINCS.md:3319-3320; impl/shrincs.py:1955-1957)"
    if com.startswith("all-zero stateless"):
        return "the hypertree root of an all-zero signature is not sl_root (SHRINCS.md:2165; impl/shrincs.py:1201, via :1935)"
    if com.startswith("all-zero stateful"):
        return "an all-zero depth-1 signature passes the length checks but fails in fxmss_pubkey_from_sig or at the root comparison (SHRINCS.md:3329-3333; impl/shrincs.py:1966-1970)"
    return "see the comment"


def build433():
    T = "TVS-000025"
    recs = R["433"]
    L, tab = [], []
    f = recs[0]
    L.append(line(T, "433-file", "fingerprint", {"file": "src/test/data/shrincs_vectors.json at shrincsnet/bitcoin-dev d8b78453 (blob 29175c1f)"},
                  f"{f['cases']} cases: {f['valid_true']} valid, {f['valid_false']} invalid",
                  "PIN-R1-net-node (path and blob); src/test/shrincs_tests.cpp:23-76 reads every case",
                  {"r1_reference": {"sha256": f["sha256"], "cases": f["cases"]}, "node": "the same file is the input of the node's own reference_vectors unit test",
                   "wallet_debug": "n/a", "wallet_release": "n/a"}))
    tab.append("| Vector | Case (comment from the node's file) | valid | R1 | node | wallet debug | wallet release |")
    tab.append("|---|---|---|---|---|---|---|")
    for r in recs[1:]:
        i = r["index"]
        c = node_cases[i]
        sig = bytes.fromhex(c["sig"])
        assert hashlib.sha256(sig).hexdigest() == r["sha256"]["sig"]
        o = obs4(r["observed"])
        L.append(line(T, r["id"], "verify",
                      {"case": f"shrincs_vectors.json[{i}]", "comment": c["comment"], "pubkey": c["pubkey"], "msg": c["msg"], "ctx": c["ctx"],
                       "sig": f"shrincs_vectors.json[{i}].sig (not copied; sha256 below)", "lengths": r["lens"], "indicator": r["indicator"],
                       "sha256": r["sha256"]},
                      c["valid"], reason433(i, c, sig), o))
        tab.append(f"| {r['id']} | {c['comment']} | {cell(c['valid'])} | {cell(o['r1_reference'])} | {cell(o['node'])} | {cell(o['wallet_debug'])} | {cell(o['wallet_release'])} |")
    tab.append("")
    tab.append(sweep_table(R["433-sweep"][0]))
    write("433", T, L, "\n".join(tab) + "\n")


if __name__ == "__main__":
    build431()
    build432()
    build433()
