#!/usr/bin/env python3
"""End-to-end check on regtest: SHRINCS keys of the published vectors in P2MR leaf version 0xc2.

Runs with the pinned node's own functional-test framework (shrincsnet/bitcoin-dev d8b78453,
test/functional/test_framework, copied unchanged) against bitcoind built from that commit. Signatures are made by
the R1 reference (SHRINCS/shrincs-bip 4a01ad55, impl/shrincs.py) and by the wallet crate (shrincsnet/bdk-dev
88a2202a, through wallet/main.rs); the node's Python copy of the reference is not used for signing.

Each spend goes through one leaf `<0x01 || pubkey> OP_CHECKSIG` of a P2MR tree. The signature message is the P2MR
sighash (SIGHASH_ALL, key_version 0x01, as test/functional/feature_p2mr.py:279-280 makes it), signed with an
empty ctx, which is what the interpreter passes (src/script/interpreter.cpp:1875).

For each case the changed signature (one byte flipped) is offered first, to the mempool and in a block; it must be
refused with "Invalid SHRINCS signature". Then the signature as made goes to testmempoolaccept, and all of those
are mined together in one block with generateblock.

Environment: VEC5_R1 (path of impl/shrincs.py), VEC5_VECTORS (folder with keygen.csv and signatures_valid.csv),
VEC5_WALLET (wallet driver binary), VEC5_OUT (JSON result file).
"""
import csv
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time

from test_framework.authproxy import JSONRPCException
from test_framework.messages import COutPoint, CTransaction, CTxIn, CTxInWitness, CTxOut
from test_framework.p2mr import KEY_TYPE_SHRINCS, LEAF_VERSION_PQC, p2mr_construct, p2mr_control_block, p2mr_sighash
from test_framework.script import CScript, OP_CHECKSIG, SIGHASH_ALL
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal
from test_framework.wallet import MiniWallet

ACTIVATION_HEIGHT = 120
AMOUNT = 100_000
FEE = 20_000
ANYONE = "raw(51)"
ERR_SHRINCS = "Invalid SHRINCS signature"
KEYGEN_TAGS = ["bxmss-5", "bxmss-8", "uxmss-5", "uxmss-6", "uxmss-8", "uxmss-255"]


def load_r1(path):
    spec = importlib.util.spec_from_file_location("r1_shrincs", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r1_shrincs"] = mod
    spec.loader.exec_module(mod)
    return mod


def wallet_sign(sk, msg, ctr):
    line = f"{sk.hex()} {msg.hex()} - {'-' if ctr is None else ctr} -\n"
    p = subprocess.run([os.environ["VEC5_WALLET"], "sign"], input=line, capture_output=True, text=True, check=True)
    out = p.stdout.strip()
    return bytes.fromhex(out) if all(c in "0123456789abcdef" for c in out) and out else out


def flip(b, pos):
    b = bytearray(b)
    b[pos] ^= 1
    return bytes(b)


class Vec5P2MR(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True
        self.extra_args = [[f"-testactivationheight=p2mr@{ACTIVATION_HEIGHT}", "-acceptnonstdtxn=0"]]
        self.rpc_timeout = 600

    def fund(self, scripts):
        tx = self.wallet.create_self_transfer(fee_rate=0)["tx"]
        tx.vout[0].nValue -= AMOUNT * len(scripts) + FEE
        for script in scripts:
            tx.vout.append(CTxOut(AMOUNT, script))
        self.wallet.sendrawtransaction(from_node=self.nodes[0], tx_hex=tx.serialize().hex())
        return [(COutPoint(tx.txid_int, 1 + i), tx.vout[1 + i]) for i in range(len(scripts))]

    def build(self, outpoint, leaf, sig):
        tx = CTransaction()
        tx.version = 2
        tx.vin = [CTxIn(outpoint, nSequence=0xfffffffd)]
        tx.vout = [CTxOut(AMOUNT - FEE, self.wallet.get_output_script())]
        tx.wit.vtxinwit = [CTxInWitness()]
        tx.wit.vtxinwit[0].scriptWitness.stack = [sig, bytes(leaf.script), p2mr_control_block(leaf)]
        return tx

    def try_mempool(self, tx):
        try:
            self.nodes[0].sendrawtransaction(tx.serialize().hex())
            return "accepted"
        except JSONRPCException as e:
            return f"rejected: {e.error['message']}"

    def try_block(self, tx):
        try:
            self.nodes[0].generateblock(ANYONE, [tx.serialize().hex()], called_by_framework=True)
            return "mined"
        except JSONRPCException as e:
            return f"rejected: {e.error['message']}"

    def run_test(self):
        r1 = load_r1(os.environ["VEC5_R1"])
        vdir = os.environ["VEC5_VECTORS"]
        with open(os.path.join(vdir, "keygen.csv"), newline="") as fh:
            kg = list(csv.DictReader(fh))
        with open(os.path.join(vdir, "signatures_valid.csv"), newline="") as fh:
            sv = list(csv.DictReader(fh))

        # Keys: the six keygen.csv rows and the keys of the six signatures_valid.csv rows (deduplicated by pubkey).
        keys = {}
        for k, row in enumerate(kg, start=1):
            keys.setdefault(row["pubkey"], (f"kg{k}", bytes.fromhex(row["seckey"])))
        for k, row in enumerate(sv, start=1):
            keys.setdefault(row["pubkey"], (f"sv{k}", bytes.fromhex(row["seckey"])))
        leaves = [(name, CScript([bytes([KEY_TYPE_SHRINCS]) + bytes.fromhex(pk), OP_CHECKSIG]), LEAF_VERSION_PQC)
                  for pk, (name, _) in keys.items()]
        tree = p2mr_construct(leaves)
        leaf_of = {pk: tree.leaves[name] for pk, (name, _) in keys.items()}
        self.log.info(f"P2MR tree of {len(leaves)} SHRINCS leaves (0xc2): {', '.join(n for n, _, _ in leaves)}")

        cases = []
        for k, row in enumerate(kg, start=1):
            tag = KEYGEN_TAGS[k - 1]
            for label, ctr in (("sf0", 0), ("sl", None)):
                cases.append({"id": f"431-rt-{tag}-{label}", "task": "431", "source": f"keygen.csv row {k}",
                              "pubkey": row["pubkey"], "seckey": row["seckey"], "state_ctr": ctr})
        for k, row in enumerate(sv, start=1):
            ctr = None if row["state_ctr"] == "" else int(row["state_ctr"])
            cases.append({"id": f"432-rt-row{k}", "task": "432", "source": f"signatures_valid.csv row {k}",
                          "pubkey": row["pubkey"], "seckey": row["seckey"], "state_ctr": ctr})

        self.wallet = MiniWallet(self.nodes[0])
        self.generate(self.wallet, 10)
        self.generate(self.nodes[0], 100)
        self.generate(self.nodes[0], ACTIVATION_HEIGHT - 1 - self.nodes[0].getblockcount())
        self.generate(self.nodes[0], 1)
        assert_equal(self.nodes[0].getdeploymentinfo()["deployments"]["p2mr"]["active"], True)
        funded = self.fund([tree.scriptPubKey] * len(cases))
        self.generate(self.nodes[0], 1)

        results, valid_txs = [], []
        for case, (outpoint, spent) in zip(cases, funded):
            leaf = leaf_of[case["pubkey"]]
            sk = bytes.fromhex(case["seckey"])
            pk = bytes.fromhex(case["pubkey"])
            probe = self.build(outpoint, leaf, b"")
            sighash = p2mr_sighash(probe, [spent], SIGHASH_ALL, 0, leaf, key_version=KEY_TYPE_SHRINCS)
            t = time.time()
            r1_sig = r1.shrincs_sign(sighash, b"", sk, case["state_ctr"], None)
            t_r1 = time.time() - t
            assert isinstance(r1_sig, bytes), r1_sig
            w_sig = wallet_sign(sk, sighash, case["state_ctr"])
            res = {k: case[k] for k in ("id", "task", "source", "state_ctr")}
            res.update({"sighash": sighash.hex(), "signature_len": len(r1_sig), "indicator": r1_sig[0],
                        "r1_signature_sha256": hashlib.sha256(r1_sig).hexdigest(), "wallet_eq_r1": w_sig == r1_sig,
                        "r1_verify_sighash": bool(r1.shrincs_verify(sighash, r1_sig, b"", pk)),
                        "r1_sign_seconds": round(t_r1, 1)})
            if r1_sig[0] == 255:
                pos, what = 1, "byte 1 (first byte of R)"
            else:
                depth = 255 - r1_sig[0]
                pos = 17 + (min(depth, 64) + 7) // 8 - 1
                what = f"byte {pos} (last byte of the leaf index)"
            bad = self.build(outpoint, leaf, flip(r1_sig, pos) + bytes([SIGHASH_ALL]))
            res["changed"] = {"flip": what, "mempool": self.try_mempool(bad), "block": self.try_block(bad)}
            good = self.build(outpoint, leaf, r1_sig + bytes([SIGHASH_ALL]))
            res["txid"] = good.txid_hex
            tma = self.nodes[0].testmempoolaccept([good.serialize().hex()])[0]
            res["testmempoolaccept"] = {"allowed": tma["allowed"], "vsize": tma.get("vsize"), "reject-reason": tma.get("reject-reason")}
            valid_txs.append(good)
            results.append(res)
            self.log.info(f"{case['id']}: {len(r1_sig)} B, wallet==r1 {res['wallet_eq_r1']}, changed -> {res['changed']['mempool'][:60]} / {res['changed']['block'][:60]}; as made -> allowed {res['testmempoolaccept']['allowed']}")

        height = self.nodes[0].getblockcount()
        block = self.nodes[0].generateblock(ANYONE, [tx.serialize().hex() for tx in valid_txs], called_by_framework=True)
        assert_equal(self.nodes[0].getblockcount(), height + 1)
        for res, tx in zip(results, valid_txs):
            spent_now = self.nodes[0].gettxout(tx.vin[0].prevout.hash.to_bytes(32, "big").hex(), tx.vin[0].prevout.n)
            res["mined_in_block"] = block["hash"]
            res["prevout_spent"] = spent_now is None
            res["in_block"] = tx.txid_hex in self.nodes[0].getblock(block["hash"])["tx"]
        summary = {"block": block["hash"], "height": height + 1, "spends": len(valid_txs),
                   "block_weight": self.nodes[0].getblock(block["hash"])["weight"]}
        with open(os.environ["VEC5_OUT"], "w") as fh:
            json.dump({"summary": summary, "cases": results}, fh, indent=0, default=str)
        self.log.info(f"Mined {len(valid_txs)} SHRINCS spends in block {block['hash']}")


if __name__ == "__main__":
    Vec5P2MR(__file__).main()
