#!/usr/bin/env python3
"""
Local-regtest verification harness for FND-000982 (TASK-003131).
Target: PIN-R1-net-node (shrincsnet/bitcoin-dev @ d8b78453361927175ce9c3c4465bd9294659f26a).

Runs isolated local regtest bitcoind instances with -testactivationheight=p2mr@1
on ephemeral temp datadirs and random loopback ports to verify:
  1. Valid & standard 0xc2 spend duplicating a 6000-byte item to 1000 elements via OP_3DUP/OP_2DROP.
  2. Valid & standard 0xc2 spend duplicating a 6000-byte item onto altstack via 999 x (OP_DUP OP_TOALTSTACK).
  3. Zero-fee rejected 0xc2 spends failing CLEANSTACK (1000 items) and STACK_SIZE (OP_3DUP overshoot).
  4. Max-weight standard 0xc2 transaction (56 inputs, 394,406 WU <= 400,000 WU).
  5. Cold-cache parallel ConnectBlock RSS comparison (-par=1 vs -par=16) across identical-parent
     fork blocks: no-dup control, Tapscript 0xc0 (520 B), P2MR 0xc2 (6000 B), and 560-input ~3.94 MW block.

Usage:
  BITCOIN_DEV=/path/to/shrincs-bitcoin-dev python3 repro_regtest_stack_heap.py
"""

import base64
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

BITCOIN_DEV = os.environ.get("BITCOIN_DEV", "/Users/arthur/Developer/shrincs-bitcoin-dev")
BITCOIND = os.path.join(BITCOIN_DEV, "build/bin/bitcoind")

sys.path.insert(0, os.path.join(BITCOIN_DEV, "test/functional"))
from test_framework.key import compute_xonly_pubkey
from test_framework.messages import (
    COutPoint,
    CTransaction,
    CTxIn,
    CTxInWitness,
    CTxOut,
    CTxWitness,
)
from test_framework.p2mr import (
    LEAF_VERSION_PQC,
    p2mr_construct,
    p2mr_control_block,
)
from test_framework.script import (
    CScript,
    LEAF_VERSION_TAPSCRIPT,
    OP_2DROP,
    OP_3DUP,
    OP_DROP,
    OP_DUP,
    OP_NOP,
    OP_TOALTSTACK,
    OP_TRUE,
    taproot_construct,
)


def get_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def get_rss_kb(pid):
    try:
        out = subprocess.check_output(["ps", "-o", "rss=", "-p", str(pid)], text=True).strip()
        return int(out) if out else 0
    except Exception:
        return 0


class RegtestNode:
    def __init__(self, datadir, rpcport, p2pport, par=4, txindex=False):
        self.datadir = datadir
        self.rpcport = rpcport
        self.p2pport = p2pport
        self.par = par
        self.txindex = txindex
        self.proc = None
        self._auth = base64.b64encode(b"testuser:testpass").decode("ascii")
        self._req_id = 0

    def start(self):
        cmd = [
            BITCOIND,
            "-regtest",
            f"-datadir={self.datadir}",
            f"-rpcport={self.rpcport}",
            f"-port={self.p2pport}",
            "-rpcuser=testuser",
            "-rpcpassword=testpass",
            "-server=1",
            "-listen=0",
            "-fallbackfee=0.0001",
            "-testactivationheight=p2mr@1",
            f"-par={self.par}",
            "-dbcache=64",
            "-maxmempool=300",
        ]
        if self.txindex:
            cmd.append("-txindex=1")
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        for _ in range(100):
            try:
                self.rpc("getblockchaininfo")
                return
            except Exception:
                if self.proc.poll() is not None:
                    err = self.proc.stderr.read().decode(errors="replace")
                    raise RuntimeError(f"bitcoind exited early: {err}")
                time.sleep(0.1)
        raise RuntimeError("bitcoind failed to start in time")

    def rpc(self, method, *params, wallet=None):
        self._req_id += 1
        url = f"http://127.0.0.1:{self.rpcport}/"
        if wallet:
            url += f"wallet/{wallet}"
        payload = json.dumps(
            {"jsonrpc": "2.0", "id": self._req_id, "method": method, "params": list(params)}
        ).encode()
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Authorization": f"Basic {self._auth}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            body = json.loads(e.read().decode())
        if body.get("error"):
            raise RuntimeError(f"RPC {method} failed: {body['error']}")
        return body["result"]

    def stop(self):
        if self.proc and self.proc.poll() is None:
            try:
                self.rpc("stop")
            except Exception:
                self.proc.terminate()
            try:
                self.proc.wait(timeout=15)
            except Exception:
                self.proc.kill()


def make_p2mr_info(leaf_script_bytes, dummy_tag):
    leaf0 = CScript(leaf_script_bytes)
    leaf1 = CScript([dummy_tag, OP_DROP, OP_TRUE])
    return p2mr_construct([("target", leaf0, LEAF_VERSION_PQC), ("sib", leaf1, LEAF_VERSION_PQC)])


def build_p2mr_spend(prevouts, p2mr_info, witness_elem, out_spk, fee_sats):
    tx = CTransaction()
    tx.version = 2
    total_in = 0
    for txid_hex, vout, val_sats in prevouts:
        tx.vin.append(CTxIn(COutPoint(int(txid_hex, 16), vout), b"", 0xFFFFFFFE))
        total_in += val_sats
    tx.vout.append(CTxOut(total_in - fee_sats, out_spk))
    leaf = p2mr_info.leaves["target"]
    cb = p2mr_control_block(leaf)
    tx.wit = CTxWitness()
    for _ in prevouts:
        w = CTxInWitness()
        w.scriptWitness.stack = [witness_elem, bytes(leaf.script), cb]
        tx.wit.vtxinwit.append(w)
    return tx


def tx_stats(tx):
    raw_wit = tx.serialize_with_witness()
    raw_no_wit = tx.serialize_without_witness()
    base_size = len(raw_no_wit)
    total_size = len(raw_wit)
    weight = base_size * 3 + total_size
    return {
        "txid": tx.txid_hex,
        "wtxid": tx.wtxid_hex,
        "base_size": base_size,
        "total_size": total_size,
        "witness_bytes": total_size - base_size,
        "weight": weight,
        "vsize": (weight + 3) // 4,
    }


def main():
    base_tmp = tempfile.mkdtemp(prefix="fnd982_regtest_")
    node1 = None
    try:
        d1 = os.path.join(base_tmp, "node1")
        os.makedirs(d1)
        node1 = RegtestNode(d1, get_free_port(), get_free_port(), par=16, txindex=True)
        node1.start()

        node1.rpc("createwallet", "w1")
        addr = node1.rpc("getnewaddress", wallet="w1")
        node1.rpc("generatetoaddress", 115, addr)
        out_spk = bytes.fromhex(node1.rpc("getaddressinfo", addr, wallet="w1")["scriptPubKey"])

        elem_6000 = bytes([0x41]) * 6000
        elem_520 = bytes([0x42]) * 520

        def fund_many(spk, count):
            utxos = node1.rpc("listunspent", 1, 9999999, wallet="w1")
            u = next(x for x in utxos if x["amount"] >= 10)
            ftx = CTransaction()
            ftx.version = 2
            ftx.vin.append(CTxIn(COutPoint(int(u["txid"], 16), u["vout"]), b"", 0xFFFFFFFE))
            for _ in range(count):
                ftx.vout.append(CTxOut(100_000, spk))
            chg = int(round(u["amount"] * 1e8)) - count * 100_000 - 50_000
            ftx.vout.append(CTxOut(chg, out_spk))
            signed = node1.rpc("signrawtransactionwithwallet", ftx.serialize_without_witness().hex(), wallet="w1")
            assert signed["complete"]
            ftxid = node1.rpc("sendrawtransaction", signed["hex"])
            node1.rpc("generatetoaddress", 1, addr)
            return [(ftxid, i, 100_000) for i in range(count)]

        # 1. Valid & standard 0xc2 spend (OP_3DUP + OP_2DROP, 835 B script)
        script_a = (
            bytes([OP_DUP, OP_DUP])
            + bytes([OP_3DUP]) * 332
            + bytes([OP_DUP])
            + bytes([OP_2DROP]) * 499
            + bytes([OP_DROP])
        )
        p2mr_a = make_p2mr_info(script_a, b"sibA")
        tx_a = build_p2mr_spend(fund_many(p2mr_a.scriptPubKey, 1), p2mr_a, elem_6000, out_spk, 5_000)
        print("Scenario A (valid 0xc2 stack):", json.dumps({
            "stats": tx_stats(tx_a),
            "testmempoolaccept": node1.rpc("testmempoolaccept", [tx_a.serialize_with_witness().hex()]),
        }))
        node1.rpc("sendrawtransaction", tx_a.serialize_with_witness().hex())
        node1.rpc("generatetoaddress", 1, addr)

        # 2. Valid & standard 0xc2 spend (999 x OP_DUP OP_TOALTSTACK, 1998 B script, zero drops)
        script_b = bytes([OP_DUP, OP_TOALTSTACK]) * 999
        p2mr_b = make_p2mr_info(script_b, b"sibB")
        tx_b = build_p2mr_spend(fund_many(p2mr_b.scriptPubKey, 1), p2mr_b, elem_6000, out_spk, 5_000)
        print("Scenario B (valid 0xc2 altstack):", json.dumps({
            "stats": tx_stats(tx_b),
            "testmempoolaccept": node1.rpc("testmempoolaccept", [tx_b.serialize_with_witness().hex()]),
        }))
        node1.rpc("sendrawtransaction", tx_b.serialize_with_witness().hex())
        node1.rpc("generatetoaddress", 1, addr)

        # 3. Zero-fee rejected spends (CLEANSTACK & OP_3DUP STACK_SIZE overshoot)
        script_c1 = bytes([OP_DUP, OP_DUP]) + bytes([OP_3DUP]) * 332 + bytes([OP_DUP])
        script_c2 = script_c1 + bytes([OP_3DUP])
        for label, sc in [("C1_cleanstack", script_c1), ("C2_stacksize_overshoot", script_c2)]:
            p2mr_c = make_p2mr_info(sc, label.encode())
            tx_c = build_p2mr_spend(fund_many(p2mr_c.scriptPubKey, 1), p2mr_c, elem_6000, out_spk, 5_000)
            print(f"Scenario {label}:", json.dumps({
                "stats": tx_stats(tx_c),
                "testmempoolaccept": node1.rpc("testmempoolaccept", [tx_c.serialize_with_witness().hex()]),
            }))

        # 4. 56-input standard transaction (394,406 WU <= 400,000 WU)
        tx_d = build_p2mr_spend(fund_many(p2mr_a.scriptPubKey, 56), p2mr_a, elem_6000, out_spk, 200_000)
        print("Scenario D (56-input standard tx):", json.dumps({
            "stats": tx_stats(tx_d),
            "testmempoolaccept": node1.rpc("testmempoolaccept", [tx_d.serialize_with_witness().hex()]),
        }))
        node1.rpc("sendrawtransaction", tx_d.serialize_with_witness().hex())
        node1.rpc("generatetoaddress", 1, addr)

        # 5. Cold-cache parallel ConnectBlock RSS comparison (-par=1 vs -par=16)
        hold_ops = bytes([OP_DUP, OP_DROP]) * 12_000
        script_c2_hold = bytes([OP_DUP, OP_DUP]) + bytes([OP_3DUP]) * 332 + hold_ops + bytes([OP_2DROP]) * 499
        script_ctrl = bytes([OP_NOP]) * len(script_c2_hold)
        script_c0_hold = CScript(
            bytes(CScript([elem_520]))
            + bytes([OP_DUP, OP_DUP])
            + bytes([OP_3DUP]) * 332
            + hold_ops
            + bytes([OP_2DROP]) * 499
        )
        p2mr_c2_hold = make_p2mr_info(script_c2_hold, b"c2hold")
        p2mr_ctrl = make_p2mr_info(script_ctrl, b"ctrl")
        internal_pk, _ = compute_xonly_pubkey(b"\x01" * 32)
        tr_c0_hold = taproot_construct(internal_pk, [("target", script_c0_hold)])

        prevs_ctrl = fund_many(p2mr_ctrl.scriptPubKey, 64)
        prevs_c0 = fund_many(tr_c0_hold.scriptPubKey, 64)
        prevs_c2 = fund_many(p2mr_c2_hold.scriptPubKey, 64)
        prevs_560 = fund_many(p2mr_a.scriptPubKey, 560)

        base_height = node1.rpc("getblockcount")
        base_blocks = [node1.rpc("getblock", node1.rpc("getblockhash", h), 0) for h in range(1, base_height + 1)]

        def mine_fork_block(tx_hex_list):
            bh = node1.rpc("generateblock", addr, tx_hex_list)["hash"]
            bhex = node1.rpc("getblock", bh, 0)
            binfo = node1.rpc("getblock", bh, 1)
            node1.rpc("invalidateblock", bh)
            return bhex, binfo

        ctrl_txs = [build_p2mr_spend(prevs_ctrl[i:i + 12], p2mr_ctrl, elem_6000, out_spk, 200_000).serialize_with_witness().hex() for i in range(0, 64, 12)]
        c2_txs = [build_p2mr_spend(prevs_c2[i:i + 12], p2mr_c2_hold, elem_6000, out_spk, 200_000).serialize_with_witness().hex() for i in range(0, 64, 12)]
        f560_txs = [build_p2mr_spend(prevs_560[i:i + 56], p2mr_a, elem_6000, out_spk, 200_000).serialize_with_witness().hex() for i in range(0, 560, 56)]

        tr_leaf = tr_c0_hold.leaves["target"]
        tr_cb = bytes([LEAF_VERSION_TAPSCRIPT | tr_c0_hold.negflag]) + tr_c0_hold.internal_pubkey + tr_leaf.merklebranch
        c0_txs = []
        for i in range(0, 64, 12):
            chunk = prevs_c0[i:i + 12]
            tx = CTransaction()
            tx.version = 2
            tot = 0
            for txid_h, vout_i, val_s in chunk:
                tx.vin.append(CTxIn(COutPoint(int(txid_h, 16), vout_i), b"", 0xFFFFFFFE))
                tot += val_s
            tx.vout.append(CTxOut(tot - 200_000, out_spk))
            tx.wit = CTxWitness()
            for _ in chunk:
                w = CTxInWitness()
                w.scriptWitness.stack = [bytes(tr_leaf.script), tr_cb]
                tx.wit.vtxinwit.append(w)
            c0_txs.append(tx.serialize_with_witness().hex())

        blk_ctrl_hex, _ = mine_fork_block(ctrl_txs)
        blk_c0_hex, _ = mine_fork_block(c0_txs)
        blk_c2_hex, _ = mine_fork_block(c2_txs)
        blk_560_hex, _ = mine_fork_block(f560_txs)

        def measure(label, par_val, target_hex):
            d = os.path.join(base_tmp, f"cold_{label}_par{par_val}")
            os.makedirs(d)
            n = RegtestNode(d, get_free_port(), get_free_port(), par=par_val)
            try:
                n.start()
                for bhx in base_blocks:
                    assert n.rpc("submitblock", bhx) in ("", None)
                time.sleep(0.3)
                pid = n.proc.pid
                rss_before = get_rss_kb(pid)
                peak_rss = rss_before
                stop_flag = False

                def sampler():
                    nonlocal peak_rss
                    while not stop_flag:
                        r = get_rss_kb(pid)
                        if r > peak_rss:
                            peak_rss = r
                        time.sleep(0.001)

                t = threading.Thread(target=sampler)
                t.start()
                t0 = time.perf_counter()
                assert n.rpc("submitblock", target_hex) in ("", None)
                dt = time.perf_counter() - t0
                stop_flag = True
                t.join()
                rss_after = get_rss_kb(pid)
                return {
                    "label": label,
                    "par": par_val,
                    "rss_before_mib": round(rss_before / 1024.0, 2),
                    "peak_rss_mib": round(peak_rss / 1024.0, 2),
                    "rss_after_mib": round(rss_after / 1024.0, 2),
                    "peak_delta_mib": round((peak_rss - rss_before) / 1024.0, 2),
                    "elapsed_ms": round(dt * 1000.0, 2),
                }
            finally:
                n.stop()

        for label, bhex in [
            ("ctrl_nodup_64in", blk_ctrl_hex),
            ("c0_520B_64in", blk_c0_hex),
            ("c2_6000B_64in", blk_c2_hex),
            ("c2_6000B_560in_fullblk", blk_560_hex),
        ]:
            for par_val in (1, 16):
                print("RSS:", json.dumps(measure(label, par_val, bhex)))
    finally:
        if node1:
            node1.stop()
        shutil.rmtree(base_tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
