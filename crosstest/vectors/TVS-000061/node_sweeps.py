#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Full-range P2MR sweeps run against a regtest node built from PIN-R4-net-node.

Runs on the node's own functional test framework (test/functional of the pinned checkout,
put on sys.path by the caller). Every spend goes through testmempoolaccept (policy) and then
generateblock with that transaction alone (consensus). Results are written as JSON lines to
$TVS_OUT; the vector files are assembled from them by generate.py.

Sweeps:
  hashtype  all 256 hash type bytes on a SHRINCS (0x01) signature
  keytype   all 256 key type bytes on 49-, 115- and 147-byte keys of the PQC leaf version
  leafver   all 128 even leaf versions, script OP_TRUE
  opcode    all 256 single-byte scripts under leaf versions 0xc2 and 0xc4
"""
import json
import os

from test_framework.authproxy import JSONRPCException
from test_framework.crypto import p521
from test_framework.messages import COutPoint, CTransaction, CTxIn, CTxInWitness, CTxOut
from test_framework.p2mr import (
    KEY_TYPE_HYBRID,
    KEY_TYPE_HYBRID_SECP256K1,
    KEY_TYPE_SHRINCS,
    LEAF_VERSION_ECC,
    LEAF_VERSION_PQC,
    ShrincsKey,
    generate_secp256k1_key,
    p2mr_construct,
    p2mr_control_block,
    p2mr_sighash,
    pqc_hybrid_pubkey,
    pqc_hybrid_secp256k1_pubkey,
    pqc_shrincs_pubkey,
    sign_pqc_hybrid,
    sign_pqc_hybrid_secp256k1,
    sign_pqc_shrincs,
)
from test_framework.script import CScript, OP_CHECKSIG, OP_TRUE, SIGHASH_ALL
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal
from test_framework.wallet import MiniWallet

ACTIVATION_HEIGHT = 120
AMOUNT = 100_000
FEE = 20_000
ANYONE = "raw(51)"
DEFINED_HASH_TYPES = (0x01, 0x02, 0x03, 0x81, 0x82, 0x83)


class Sweeps(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True
        _, tripwire_pubkey = p521.generate_key(b"tvs-tripwire")
        self.extra_args = [[
            f"-testactivationheight=p2mr@{ACTIVATION_HEIGHT}",
            f"-testp2mrtripwirekey={tripwire_pubkey.hex()}",
            "-acceptnonstdtxn=0",
        ]]
        self.rpc_timeout = 600

    def fund(self, spk, n):
        tx = self.wallet.create_self_transfer(fee_rate=0)["tx"]
        tx.vout[0].nValue -= AMOUNT * n + 500_000
        for _ in range(n):
            tx.vout.append(CTxOut(AMOUNT, spk))
        self.wallet.sendrawtransaction(from_node=self.nodes[0], tx_hex=tx.serialize().hex())
        self.generate(self.nodes[0], 1)
        return [(COutPoint(tx.txid_int, 1 + i), tx.vout[1 + i]) for i in range(n)]

    def base_tx(self, outpoint):
        tx = CTransaction()
        tx.version = 2
        tx.vin = [CTxIn(outpoint, nSequence=0xfffffffd)]
        tx.vout = [CTxOut(AMOUNT - FEE, self.wallet.get_output_script())]
        return tx

    def run_one(self, sweep, params, tx, stack):
        tx.wit.vtxinwit = [CTxInWitness()]
        tx.wit.vtxinwit[0].scriptWitness.stack = stack
        hexed = tx.serialize().hex()
        node = self.nodes[0]
        r = node.testmempoolaccept([hexed])[0]
        mempool = "accept" if r["allowed"] else r.get("reject-reason", "?") + ((" (" + r["reject-details"] + ")") if r.get("reject-details") else "")
        try:
            node.generateblock(ANYONE, [hexed], called_by_framework=True)
            block = "valid"
        except JSONRPCException as e:
            block = e.error.get("message", "?")
        self.out.write(json.dumps({"sweep": sweep, "params": params, "mempool": mempool, "block": block,
                                   "weight": tx.get_weight()}, sort_keys=True) + "\n")
        self.out.flush()

    def sweep_hashtype(self):
        keys = [ShrincsKey(b"tvs-hashtype-%d" % i, depth=60) for i in range(5)]
        tree = p2mr_construct([("k%d" % i, CScript([pqc_shrincs_pubkey(k), OP_CHECKSIG]), LEAF_VERSION_PQC) for i, k in enumerate(keys)])
        funded = self.fund(tree.scriptPubKey, 256)
        for ht in range(256):
            i = ht % 5
            leaf = tree.leaves["k%d" % i]
            outpoint, spent = funded[ht]
            tx = self.base_tx(outpoint)
            tx.wit.vtxinwit = [CTxInWitness()]
            signed_as = ht if ht in DEFINED_HASH_TYPES else SIGHASH_ALL
            m = p2mr_sighash(tx, [spent], signed_as, 0, leaf, key_version=KEY_TYPE_SHRINCS)
            sig = sign_pqc_shrincs(keys[i], m, signed_as)
            sig = sig[:-1] + bytes([ht])
            self.run_one("hashtype", {"hash_type": ht, "signed_as": signed_as, "sig_len": len(sig)}, tx,
                         [sig, bytes(leaf.script), p2mr_control_block(leaf)])

    def sweep_keytype(self):
        s1, s2, s3 = ShrincsKey(b"tvs-kt-1", depth=8), ShrincsKey(b"tvs-kt-2", depth=8), ShrincsKey(b"tvs-kt-3", depth=8)
        e_sec, e_pub = p521.generate_key(b"tvs-kt-p521")
        k_sec, k_pub = generate_secp256k1_key(b"tvs-kt-secp")
        bases = {49: pqc_shrincs_pubkey(s1), 115: pqc_hybrid_pubkey(s2, e_pub), 147: pqc_hybrid_secp256k1_pubkey(s3, e_pub, k_pub)}
        leaves = []
        for size, base in bases.items():
            for t in range(256):
                leaves.append(("s%d_t%02x" % (size, t), CScript([bytes([t]) + base[1:], OP_CHECKSIG]), LEAF_VERSION_PQC))
        tree = p2mr_construct(leaves)
        funded = self.fund(tree.scriptPubKey, len(leaves))
        real = {(49, KEY_TYPE_SHRINCS), (115, KEY_TYPE_HYBRID), (147, KEY_TYPE_HYBRID_SECP256K1)}
        for (name, _, _), (outpoint, spent) in zip(leaves, funded):
            size, t = int(name[1:name.index("_")]), int(name[-2:], 16)
            leaf = tree.leaves[name]
            tx = self.base_tx(outpoint)
            tx.wit.vtxinwit = [CTxInWitness()]
            if (size, t) in real:
                m = p2mr_sighash(tx, [spent], SIGHASH_ALL, 0, leaf, key_version=t)
                if t == KEY_TYPE_SHRINCS:
                    sig = sign_pqc_shrincs(s1, m, SIGHASH_ALL)
                elif t == KEY_TYPE_HYBRID:
                    sig = sign_pqc_hybrid(s2, e_sec, m, SIGHASH_ALL)
                else:
                    sig = sign_pqc_hybrid_secp256k1(s3, e_sec, k_sec, m, SIGHASH_ALL)
                kind = "signed"
            else:
                sig = b"\x01"
                kind = "one-byte"
            self.run_one("keytype", {"key_size": size, "key_type": t, "sig": kind, "sig_len": len(sig)}, tx,
                         [sig, bytes(leaf.script), p2mr_control_block(leaf)])

    def sweep_leafver(self):
        leaves = [("v%02x" % v, CScript([OP_TRUE]), v) for v in range(0, 256, 2)]
        tree = p2mr_construct(leaves)
        funded = self.fund(tree.scriptPubKey, len(leaves))
        for (name, _, v), (outpoint, _) in zip(leaves, funded):
            leaf = tree.leaves[name]
            self.run_one("leafver", {"leaf_version": v, "control_byte": v | 1, "depth": len(leaf.merklebranch) // 32},
                         self.base_tx(outpoint), [bytes(leaf.script), p2mr_control_block(leaf)])

    def sweep_opcode(self):
        leaves = [("%02x_%02x" % (v, op), CScript(bytes([op])), v) for v in (LEAF_VERSION_PQC, LEAF_VERSION_ECC) for op in range(256)]
        tree = p2mr_construct(leaves)
        funded = self.fund(tree.scriptPubKey, len(leaves))
        for (name, _, v), (outpoint, _) in zip(leaves, funded):
            leaf = tree.leaves[name]
            self.run_one("opcode", {"leaf_version": v, "opcode": int(name[-2:], 16)},
                         self.base_tx(outpoint), [bytes(leaf.script), p2mr_control_block(leaf)])

    def run_test(self):
        node = self.nodes[0]
        self.wallet = MiniWallet(node)
        self.generate(self.wallet, 10)
        self.generate(node, ACTIVATION_HEIGHT - node.getblockcount())
        assert_equal(node.getdeploymentinfo()["deployments"]["p2mr"]["active"], True)
        self.out = open(os.environ["TVS_OUT"], "w")
        which = os.environ.get("TVS_SWEEPS", "leafver,opcode,keytype,hashtype").split(",")
        for name in which:
            self.log.info("sweep %s", name)
            getattr(self, "sweep_" + name)()
        self.out.close()


if __name__ == "__main__":
    Sweeps(__file__).main()
