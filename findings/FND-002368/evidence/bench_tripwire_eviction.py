#!/usr/bin/env python3
# Copyright (c) 2026 Arthur Ariel Sabintsev
# Distributed under the MIT software license.
"""Reproducible local-regtest benchmark for FND-002368 (TASK-003225).

Measures Chainstate::ConnectTip Tripwire mempool eviction latency, cs_main +
m_mempool->cs lock-hold duration, and post-Tripwire MakeAllAcceptable(0) cost
against shrincsnet/bitcoin-dev at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a).

Usage:
    python3 bench_tripwire_eviction.py --bitcoin-dev /path/to/shrincs-bitcoin-dev
"""
import argparse
import base64
import datetime
import hashlib
import http.client
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time


class FastRPC:
    def __init__(self, host, port, user, password):
        self.host = host
        self.port = port
        auth = base64.b64encode(f"{user}:{password}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/json",
            "Connection": "keep-alive",
        }
        self.conn = http.client.HTTPConnection(host, port, timeout=600)
        self._id = 0

    def call(self, method, *params):
        self._id += 1
        payload = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": list(params)})
        try:
            self.conn.request("POST", "/", payload, self.headers)
            resp = self.conn.getresponse()
        except Exception:
            self.conn = http.client.HTTPConnection(self.host, self.port, timeout=600)
            self.conn.request("POST", "/", payload, self.headers)
            resp = self.conn.getresponse()
        data = json.loads(resp.read().decode())
        if data.get("error"):
            raise RuntimeError(f"RPC {method} error: {data['error']}")
        return data["result"]

    def batch_sendrawtx(self, hex_list, chunk_size=1000):
        for i in range(0, len(hex_list), chunk_size):
            chunk = hex_list[i:i + chunk_size]
            batch = []
            for h in chunk:
                self._id += 1
                batch.append({"jsonrpc": "2.0", "id": self._id, "method": "sendrawtransaction", "params": [h, 0]})
            payload = json.dumps(batch)
            try:
                self.conn.request("POST", "/", payload, self.headers)
                resp = self.conn.getresponse()
            except Exception:
                self.conn = http.client.HTTPConnection(self.host, self.port, timeout=600)
                self.conn.request("POST", "/", payload, self.headers)
                resp = self.conn.getresponse()
            results = json.loads(resp.read().decode())
            for r in results:
                if r.get("error"):
                    raise RuntimeError(f"Batch sendrawtransaction error: {r['error']}")


def parse_last_connect_bench(debug_log_path, after_offset=0):
    with open(debug_log_path, "r", errors="replace") as f:
        f.seek(after_offset)
        text = f.read()
        new_offset = f.tell()
    res = {}
    for key, pat in [
        ("connect_total_ms", r"- Connect total: ([0-9.]+)ms"),
        ("flush_ms", r"- Flush: ([0-9.]+)ms"),
        ("chainstate_ms", r"- Writing chainstate: ([0-9.]+)ms"),
        ("postprocess_ms", r"- Connect postprocess: ([0-9.]+)ms"),
        ("connect_block_ms", r"- Connect block: ([0-9.]+)ms"),
    ]:
        matches = re.findall(pat, text)
        if matches:
            res[key] = float(matches[-1])
    return res, new_offset, text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bitcoin-dev", required=True, help="Path to compiled shrincsnet/bitcoin-dev checkout")
    ap.add_argument("--p2p-port", type=int, default=19235)
    ap.add_argument("--rpc-port", type=int, default=19236)
    args = ap.parse_args()

    bitcoind = os.path.join(args.bitcoin_dev, "build/bin/bitcoind")
    sys.path.insert(0, os.path.join(args.bitcoin_dev, "test/functional"))

    from test_framework.crypto import p521
    from test_framework.messages import COIN, COutPoint, CTransaction, CTxIn, CTxInWitness, CTxOut
    from test_framework.p2mr import (
        LEAF_VERSION_ECC, LEAF_VERSION_PQC, p2mr_construct, p2mr_control_block,
        p2mr_sighash, p2mr_tripwire_script, sign_ecc,
    )
    from test_framework.script import CScript, OP_1

    git_commit = subprocess.check_output(["git", "-C", args.bitcoin_dev, "rev-parse", "HEAD"]).decode().strip()
    ver_line = subprocess.check_output([bitcoind, "--version"]).decode().splitlines()[0]

    print(f"FND-002368 / TASK-003225 Local Regtest Benchmark Results")
    print(f"Timestamp (UTC): {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    print(f"Host: {platform.system()} {platform.machine()} (Python {platform.python_version()})")
    print(f"Pin: PIN-R1-net-node (shrincsnet/bitcoin-dev @ {git_commit})")
    print(f"Binary: {ver_line}")
    print(f"Flags: -regtest -testactivationheight=p2mr@1 -checkmempool=0 -maxmempool=300 -disablewallet -debug=bench (Suite 4 also adds -debug=mempool)")
    print("=" * 96)

    tw_sk, tw_pk = p521.generate_key(b"fnd-002368-task-003225-tripwire-key")
    tw_spk, tw_leaf = p2mr_tripwire_script(tw_pk)
    print(f"Test Tripwire P-521 x-only pubkey (66 B): {tw_pk.hex()}")

    ecc_info = p2mr_construct([("a", CScript([OP_1]), LEAF_VERSION_ECC), ("b", CScript([OP_1, OP_1, OP_1]), LEAF_VERSION_ECC)])
    ecc_leaf = ecc_info.leaves["a"]
    pqc_info = p2mr_construct([("a", CScript([OP_1]), LEAF_VERSION_PQC), ("b", CScript([OP_1, OP_1, OP_1]), LEAF_VERSION_PQC)])
    pqc_leaf = pqc_info.leaves["a"]

    mocktime = [int(time.time()) + 50000]

    def make_spend_tx(prev_txid_int, prev_vout, value_out, out_spk, leaf, extra_outs=None):
        tx = CTransaction()
        tx.version = 2
        tx.vin = [CTxIn(COutPoint(prev_txid_int, prev_vout), b"", 0xffffffff)]
        tx.vout = [CTxOut(value_out, out_spk)] if extra_outs is None else extra_outs
        tx.wit.vtxinwit = [CTxInWitness()]
        tx.wit.vtxinwit[0].scriptWitness.stack = [leaf.script, p2mr_control_block(leaf)]
        return tx

    def make_multi_in_tx(inputs_with_leaves, outputs):
        tx = CTransaction()
        tx.version = 2
        tx.vin = [CTxIn(COutPoint(txid_int, vout), b"", 0xffffffff) for (txid_int, vout, _) in inputs_with_leaves]
        tx.vout = outputs
        tx.wit.vtxinwit = []
        for (_, _, leaf) in inputs_with_leaves:
            w = CTxInWitness()
            w.scriptWitness.stack = [leaf.script, p2mr_control_block(leaf)]
            tx.wit.vtxinwit.append(w)
        return tx

    def mine_to_spk(rpc, spk, nblocks, extra_txs=None):
        info = rpc.call("getblockchaininfo")
        mocktime[0] = max(mocktime[0] + 2, info["mediantime"] + 10)
        rpc.call("setmocktime", mocktime[0])
        desc = rpc.call("getdescriptorinfo", f"raw({spk.hex()})")["descriptor"]
        if extra_txs is None:
            return rpc.call("generatetodescriptor", nblocks, desc)
        assert nblocks == 1
        return [rpc.call("generateblock", desc, extra_txs)["hash"]]

    def start_fresh_node(port_offset=0, debug_mempool=False):
        datadir = tempfile.mkdtemp(prefix="shrincs_fnd2368_")
        debug_log = os.path.join(datadir, "regtest", "debug.log")
        cmd = [
            bitcoind, "-regtest", f"-datadir={datadir}",
            f"-port={args.p2p_port + port_offset}", f"-rpcport={args.rpc_port + port_offset}",
            "-rpcuser=bench", "-rpcpassword=benchpass", "-server=1", "-listen=0",
            "-disablewallet", "-checkmempool=0", "-maxmempool=300",
            "-testactivationheight=p2mr@1", f"-testp2mrtripwirekey={tw_pk.hex()}",
            "-debug=bench", "-printtoconsole=0", "-rpcworkqueue=64", "-maxtxfee=1.0",
        ]
        if debug_mempool:
            cmd.append("-debug=mempool")
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        rpc = FastRPC("127.0.0.1", args.rpc_port + port_offset, "bench", "benchpass")
        for _ in range(100):
            try:
                rpc.call("getblockchaininfo")
                break
            except Exception:
                if proc.poll() is not None:
                    raise RuntimeError(proc.stderr.read().decode(errors="replace"))
                time.sleep(0.1)
        cb_hashes = mine_to_spk(rpc, pqc_info.scriptPubKey, 150)
        mature = []
        for bh in cb_hashes[:50]:
            blk = rpc.call("getblock", bh, 2)
            cb = blk["tx"][0]
            mature.append((int(cb["txid"], 16), 0, int(round(cb["vout"][0]["value"] * COIN))))

        p_txid, p_vout, p_val = mature.pop(0)
        tw_amt = 100000
        tw_fund = make_spend_tx(
            p_txid, p_vout, 0, pqc_info.scriptPubKey, pqc_leaf,
            extra_outs=[CTxOut(tw_amt, tw_spk), CTxOut(p_val - tw_amt - 5000, pqc_info.scriptPubKey)],
        )
        mature.insert(0, (int(tw_fund.txid_hex, 16), 1, p_val - tw_amt - 5000))
        tw_fund_blk = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[tw_fund.serialize().hex()])[0]

        tw_spend = CTransaction()
        tw_spend.version = 4  # Non-standard so invalidateblock does not re-add it to mempool
        tw_spend.vin = [CTxIn(COutPoint(int(tw_fund.txid_hex, 16), 0), b"", 0xffffffff)]
        tw_spend.vout = [CTxOut(tw_amt, pqc_info.scriptPubKey)]
        sh = p2mr_sighash(tw_spend, [CTxOut(tw_amt, tw_spk)], 0, 0, tw_leaf)
        sig = sign_ecc(tw_sk, sh)
        tw_spend.wit.vtxinwit = [CTxInWitness()]
        tw_spend.wit.vtxinwit[0].scriptWitness.stack = [sig, tw_leaf.script, p2mr_control_block(tw_leaf)]
        tw_spend_hex = tw_spend.serialize().hex()

        def fund_utxos(count, target_spk, each_sat=5000):
            utxos = []
            txs_hex = []
            while len(utxos) < count:
                need = min(1000, count - len(utxos))
                total_out = need * each_sat
                fee = 50000
                while True:
                    ptx, pv, pval = mature.pop(0)
                    if pval > total_out + fee + 100000:
                        break
                chg = pval - total_out - fee
                outs = [CTxOut(each_sat, target_spk) for _ in range(need)] + [CTxOut(chg, pqc_info.scriptPubKey)]
                tx = make_spend_tx(ptx, pv, 0, target_spk, pqc_leaf, extra_outs=outs)
                txs_hex.append(tx.serialize().hex())
                tid = int(tx.txid_hex, 16)
                for idx in range(need):
                    utxos.append((tid, idx, each_sat))
                mature.insert(0, (tid, need, chg))
                if len(txs_hex) >= 8:
                    mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=txs_hex)
                    txs_hex = []
            if txs_hex:
                mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=txs_hex)
            return utxos

        meta = {
            "tw_fund_txid": tw_fund.txid_hex,
            "tw_fund_block": tw_fund_blk,
            "tw_spend_txid": tw_spend.txid_hex,
        }
        return datadir, debug_log, proc, rpc, tw_spend_hex, fund_utxos, meta

    def stop_cleanup(proc, rpc, datadir):
        try:
            rpc.call("stop")
        except Exception:
            pass
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        shutil.rmtree(datadir, ignore_errors=True)

    # -------------------------------------------------------------------------
    # SUITE 1: Singleton 0xc4 scaling (1k -> 50k -> full 300 MB 265k) & 0xc2-only scan
    # -------------------------------------------------------------------------
    print("\n[Suite 1] Singleton 0xc4 Scaling & Pure Non-0xc4 (0xc2) Scan")
    datadir, debug_log, proc, rpc, tw_spend_hex, fund_utxos, meta = start_fresh_node(0)
    try:
        print(f"  Tripwire funding txid={meta['tw_fund_txid']}:0 (block {meta['tw_fund_block']})")
        print(f"  Tripwire spend   txid={meta['tw_spend_txid']} (input 0)")
        ecc_utxos = fund_utxos(265000, ecc_info.scriptPubKey, each_sat=5000)
        pqc_utxos = fund_utxos(50000, pqc_info.scriptPubKey, each_sat=5000)
        base_h = rpc.call("getblockcount")
        print(f"  Base tip height before trials: {base_h}")

        for N in [1000, 5000, 10000, 20000, 50000, 265000]:
            batch = []
            for i in range(N):
                tid, vout, val = ecc_utxos[i]
                fee = 1000 + (i % 997)
                batch.append(make_spend_tx(tid, vout, val - fee, pqc_info.scriptPubKey, ecc_leaf).serialize().hex())
                if len(batch) >= 5000:
                    rpc.batch_sendrawtx(batch)
                    batch.clear()
            if batch:
                rpc.batch_sendrawtx(batch)
            mp_b = rpc.call("getmempoolinfo")

            off_n = os.path.getsize(debug_log)
            nbh = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[])[0]
            bn, _, _ = parse_last_connect_bench(debug_log, off_n)
            rpc.call("invalidateblock", nbh)

            off_t = os.path.getsize(debug_log)
            bh = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[tw_spend_hex])[0]
            bt, _, _ = parse_last_connect_bench(debug_log, off_t)
            mp_a = rpc.call("getmempoolinfo")
            h_trip = rpc.call("getblockcount")
            assert mp_a["size"] == 0 and rpc.call("getp2mrtripwireinfo")["tripped"]

            extra = ""
            if N == 265000:
                tn0 = time.perf_counter()
                nbh2 = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[])[0]
                tn1 = time.perf_counter()
                extra = f" | next_blk_wall={(tn1-tn0)*1000:.2f}ms"
                rpc.call("invalidateblock", nbh2)

            print(
                f"  singleton_0xc4 N={N:6d} usage={mp_b['usage']/1e6:6.2f}MB ({mp_b['usage']/N:6.1f}B/tx) "
                f"| nonTW_post={bn.get('postprocess_ms',-1):5.2f}ms "
                f"| TW_post={bt.get('postprocess_ms',-1):7.2f}ms ({bt.get('postprocess_ms',0)*1000/N:5.2f}us/tx) "
                f"| TW_connect_blk={bt.get('connect_block_ms',-1):7.2f}ms | h={h_trip} bh={bh}{extra}",
                flush=True,
            )
            rpc.call("invalidateblock", bh)

        # Pure non-0xc4 (0xc2) mempool: isolates entryAll() sort + scan with 0 evictions
        batch = []
        for i in range(50000):
            tid, vout, val = pqc_utxos[i]
            fee = 1000 + (i % 997)
            batch.append(make_spend_tx(tid, vout, val - fee, pqc_info.scriptPubKey, pqc_leaf).serialize().hex())
            if len(batch) >= 5000:
                rpc.batch_sendrawtx(batch)
                batch.clear()
        if batch:
            rpc.batch_sendrawtx(batch)
        mp_b = rpc.call("getmempoolinfo")
        off_t = os.path.getsize(debug_log)
        bh = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[tw_spend_hex])[0]
        bt, _, _ = parse_last_connect_bench(debug_log, off_t)
        mp_a = rpc.call("getmempoolinfo")
        assert mp_a["size"] == 50000
        print(
            f"  non_0xc4_only  N= 50000 usage={mp_b['usage']/1e6:6.2f}MB (0 evicted) "
            f"| TW_post={bt.get('postprocess_ms',-1):7.2f}ms ({bt.get('postprocess_ms',0)*1000/50000:5.2f}us/tx) "
            f"| bh={bh}",
            flush=True,
        )
    finally:
        stop_cleanup(proc, rpc, datadir)

    # -------------------------------------------------------------------------
    # SUITE 2: 64-tx Fan-Out Clusters (1 0xc2 parent + 63 0xc4 children) up to full 300 MB
    # -------------------------------------------------------------------------
    print("\n[Suite 2] 64-tx Fan-Out Clusters (1 0xc2 parent + 63 0xc4 children -> 63 Split() per cluster)")
    datadir, debug_log, proc, rpc, tw_spend_hex, fund_utxos, meta = start_fresh_node(2)
    try:
        roots = fund_utxos(4050, pqc_info.scriptPubKey, each_sat=500000)
        print(f"  Tripwire spend txid={meta['tw_spend_txid']} (input 0), base_height={rpc.call('getblockcount')}")
        created = 0
        all_children = []
        for M in [64, 256, 1024, 4050]:
            batch = []
            for c in range(created, M):
                r_txid, r_vout, _ = roots[c]
                p_outs = [CTxOut(5000, ecc_info.scriptPubKey) for _ in range(63)]
                ptx = make_spend_tx(r_txid, r_vout, 0, ecc_info.scriptPubKey, pqc_leaf, extra_outs=p_outs)
                batch.append(ptx.serialize().hex())
                ptid = int(ptx.txid_hex, 16)
                for k in range(63):
                    fee = 2500 - k * 20
                    ctx = make_spend_tx(ptid, k, 5000 - fee, pqc_info.scriptPubKey, ecc_leaf)
                    h = ctx.serialize().hex()
                    batch.append(h)
                    all_children.append(h)
                if len(batch) >= 6400:
                    rpc.batch_sendrawtx(batch)
                    batch.clear()
            if batch:
                rpc.batch_sendrawtx(batch)
            if created > 0:
                # Re-submit previously evicted children
                for j in range(0, created * 63, 5000):
                    rpc.batch_sendrawtx(all_children[j:min(j + 5000, created * 63)])
            created = M
            mp_b = rpc.call("getmempoolinfo")

            off_n = os.path.getsize(debug_log)
            nbh = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[])[0]
            bn, _, _ = parse_last_connect_bench(debug_log, off_n)
            rpc.call("invalidateblock", nbh)

            off_t = os.path.getsize(debug_log)
            bh = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[tw_spend_hex])[0]
            bt, _, _ = parse_last_connect_bench(debug_log, off_t)
            mp_a = rpc.call("getmempoolinfo")
            h_trip = rpc.call("getblockcount")
            assert mp_a["size"] == M
            print(
                f"  fanout64 M={M:4d} N={mp_b['size']:6d} evicted={mp_b['size']-mp_a['size']:6d} "
                f"usage={mp_b['usage']/1e6:6.2f}MB ({mp_b['usage']/mp_b['size']:6.1f}B/tx) "
                f"| nonTW_post={bn.get('postprocess_ms',-1):5.2f}ms "
                f"| TW_post={bt.get('postprocess_ms',-1):7.2f}ms ({bt.get('postprocess_ms',0)*1000/mp_b['size']:5.2f}us/tx) "
                f"| TW_connect_blk={bt.get('connect_block_ms',-1):7.2f}ms | h={h_trip} bh={bh}",
                flush=True,
            )
            rpc.call("invalidateblock", bh)
    finally:
        stop_cleanup(proc, rpc, datadir)

    # -------------------------------------------------------------------------
    # SUITE 3: Dense 32+32 Clusters (32 0xc2 chain + 32 0xc4 leaves) & 64-tx Pure 0xc4 Chains
    # -------------------------------------------------------------------------
    print("\n[Suite 3] Dense 32+32 Clusters (32 0xc2 chain + 32 0xc4 leaves) & 64-tx Pure 0xc4 Chains")
    datadir, debug_log, proc, rpc, tw_spend_hex, fund_utxos, meta = start_fresh_node(4)
    try:
        ecc_roots = fund_utxos(256, ecc_info.scriptPubKey, each_sat=500000)
        batch = []
        for c in range(256):
            cur_txid, cur_vout, cur_val = ecc_roots[c]
            for k in range(64):
                cur_val -= (1000 + k * 10)
                tx = make_spend_tx(cur_txid, cur_vout, cur_val, ecc_info.scriptPubKey, ecc_leaf)
                batch.append(tx.serialize().hex())
                cur_txid = int(tx.txid_hex, 16)
                cur_vout = 0
        rpc.batch_sendrawtx(batch)
        mp_b = rpc.call("getmempoolinfo")
        off_t = os.path.getsize(debug_log)
        bh = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[tw_spend_hex])[0]
        bt, _, _ = parse_last_connect_bench(debug_log, off_t)
        mp_a = rpc.call("getmempoolinfo")
        assert mp_a["size"] == 0
        print(
            f"  chain64_0xc4 M= 256 N={mp_b['size']:6d} evicted={mp_b['size']:6d} usage={mp_b['usage']/1e6:6.2f}MB "
            f"| TW_post={bt.get('postprocess_ms',-1):7.2f}ms ({bt.get('postprocess_ms',0)*1000/mp_b['size']:5.2f}us/tx) "
            f"| bh={bh}",
            flush=True,
        )
        rpc.call("invalidateblock", bh)

        # Dense 32+32: 3,400 clusters = 217,600 txs (108,800 0xc4 leaves evicted)
        pqc_roots = fund_utxos(3400, pqc_info.scriptPubKey, each_sat=500000)
        batch = []
        for c in range(3400):
            cur_txid, cur_vout, cur_val = pqc_roots[c]
            for _ in range(31):
                cur_val -= 1000
                tx = make_spend_tx(cur_txid, cur_vout, cur_val, pqc_info.scriptPubKey, pqc_leaf)
                batch.append(tx.serialize().hex())
                cur_txid = int(tx.txid_hex, 16)
                cur_vout = 0
            b31_outs = [CTxOut(5000, ecc_info.scriptPubKey) for _ in range(32)]
            tx31 = make_spend_tx(cur_txid, cur_vout, 0, ecc_info.scriptPubKey, pqc_leaf, extra_outs=b31_outs)
            batch.append(tx31.serialize().hex())
            b31_tid = int(tx31.txid_hex, 16)
            for k in range(32):
                fee = 2500 - k * 40
                batch.append(make_spend_tx(b31_tid, k, 5000 - fee, pqc_info.scriptPubKey, ecc_leaf).serialize().hex())
            if len(batch) >= 6400:
                rpc.batch_sendrawtx(batch)
                batch.clear()
        if batch:
            rpc.batch_sendrawtx(batch)
        mp_b = rpc.call("getmempoolinfo")
        off_t = os.path.getsize(debug_log)
        bh = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[tw_spend_hex])[0]
        bt, _, _ = parse_last_connect_bench(debug_log, off_t)
        mp_a = rpc.call("getmempoolinfo")
        evicted = mp_b["size"] - mp_a["size"]
        assert evicted == 3400 * 32
        print(
            f"  dense32+32   M=3400 N={mp_b['size']:6d} evicted={evicted:6d} usage={mp_b['usage']/1e6:6.2f}MB "
            f"| TW_post={bt.get('postprocess_ms',-1):7.2f}ms ({bt.get('postprocess_ms',0)*1000/evicted:5.2f}us/evicted-tx) "
            f"| bh={bh}",
            flush=True,
        )
    finally:
        stop_cleanup(proc, rpc, datadir)

    # -------------------------------------------------------------------------
    # SUITE 4: Hard 3-Regular Bipartite Clusters (entryAll POST_CHANGE_COST bypass & post-TW MakeAllAcceptable)
    # -------------------------------------------------------------------------
    print("\n[Suite 4] Hard Bipartite deg3_tight (62 0xc2 + 1 0xc4): POST_CHANGE_COST Bypass & Missing DoWork")
    datadir, debug_log, proc, rpc, tw_spend_hex, fund_utxos, meta = start_fresh_node(6, debug_mempool=True)
    try:
        M = 60
        utxos = fund_utxos(M * 31 + 10, pqc_info.scriptPubKey, each_sat=500000)
        u_ptr = 0
        txs = []
        ecc_hexes = []
        root0_hexes = []
        for c in range(M):
            perms = []
            for d in range(3):
                arr = list(range(31))
                for i in range(30, 0, -1):
                    h = hashlib.sha256(f"deg3:{c}:{d}:{i}".encode()).digest()
                    j = int.from_bytes(h[:4], "little") % (i + 1)
                    arr[i], arr[j] = arr[j], arr[i]
                perms.append(arr)
            child_parents = [[] for _ in range(31)]
            parent_slot_count = [0] * 31
            for j in range(31):
                used = set()
                for d in range(3):
                    p = perms[d][j]
                    while p in used:
                        p = (p + 1) % 31
                    used.add(p)
                    child_parents[j].append((p, parent_slot_count[p]))
                    parent_slot_count[p] += 1
            p_txids, p_out_val = [], []
            for p in range(31):
                utxid, uvout, uval = utxos[u_ptr]
                u_ptr += 1
                n_outs = max(1, parent_slot_count[p])
                extra_ecc = (p == 0)
                h = hashlib.sha256(f"pf:{c}:{p}".encode()).digest()
                pfee = 1000 + (int.from_bytes(h[:2], "little") % 401)
                rem = uval - pfee - (20000 if extra_ecc else 0)
                each = rem // n_outs
                outs = [CTxOut(each, pqc_info.scriptPubKey) for _ in range(n_outs)]
                if extra_ecc:
                    outs.append(CTxOut(20000, ecc_info.scriptPubKey))
                tx = make_spend_tx(utxid, uvout, 0, pqc_info.scriptPubKey, pqc_leaf, extra_outs=outs)
                txs.append(tx.serialize().hex())
                p_txids.append(int(tx.txid_hex, 16))
                p_out_val.append(each)
                if extra_ecc:
                    root0_hexes.append(tx.serialize().hex())
                    etx = make_spend_tx(p_txids[0], n_outs, 19000, pqc_info.scriptPubKey, ecc_leaf)
                    ecc_hexes.append(etx.serialize().hex())
            for j in range(31):
                ins = [(p_txids[p], slot, pqc_leaf) for (p, slot) in child_parents[j]]
                tin = sum(p_out_val[p] for (p, _) in child_parents[j])
                h = hashlib.sha256(f"cf:{c}:{j}".encode()).digest()
                cfee = 2200 + (int.from_bytes(h[:2], "little") % 1001)
                tx = make_multi_in_tx(ins, [CTxOut(tin - cfee, pqc_info.scriptPubKey)])
                txs.append(tx.serialize().hex())
            txs.append(ecc_hexes[-1])

        rpc.batch_sendrawtx(txs, chunk_size=500)
        rpc.call("getblocktemplate", {"rules": ["segwit"]})
        mp_b = rpc.call("getmempoolinfo")

        # 1 RBF victim
        ru_txid, ru_vout, ru_val = utxos[u_ptr]
        rbf_orig = make_spend_tx(ru_txid, ru_vout, ru_val - 2000, pqc_info.scriptPubKey, pqc_leaf)
        rbf_repl = make_spend_tx(ru_txid, ru_vout, ru_val - 5000, pqc_info.scriptPubKey, pqc_leaf)
        rpc.call("sendrawtransaction", rbf_orig.serialize().hex(), 0)

        # (a) Empty Tripwire block -> evicts 60 0xc4 children -> all 60 clusters left NEEDS_RELINEARIZE (no DoWork!)
        off_a = os.path.getsize(debug_log)
        bh_a = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[tw_spend_hex])[0]
        ba, _, _ = parse_last_connect_bench(debug_log, off_a)
        tr0 = time.perf_counter()
        rpc.call("sendrawtransaction", rbf_repl.serialize().hex(), 0)
        tr1 = time.perf_counter()
        rbf_ms = (tr1 - tr0) * 1000.0
        rpc.call("invalidateblock", bh_a)
        rpc.batch_sendrawtx(ecc_hexes, chunk_size=500)
        rpc.call("getblocktemplate", {"rules": ["segwit"]})

        # (b) Non-Tripwire block confirming 60 roots (removeForBlock caps DoWork at POST_CHANGE_COST!)
        off_n = os.path.getsize(debug_log)
        nbh = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=root0_hexes)[0]
        bn, _, log_n = parse_last_connect_bench(debug_log, off_n)
        non_opt_n = log_n.count("Mempool in non-optimal ordering after block.")
        rpc.call("invalidateblock", nbh)
        rpc.call("getblocktemplate", {"rules": ["segwit"]})

        # (c) Tripwire block confirming 60 roots -> entryAll() bypasses POST_CHANGE_COST and relinearizes ALL 60!
        off_b = os.path.getsize(debug_log)
        bh_b = mine_to_spk(rpc, pqc_info.scriptPubKey, 1, extra_txs=[tw_spend_hex] + root0_hexes)[0]
        bb, _, log_b = parse_last_connect_bench(debug_log, off_b)
        non_opt_b = log_b.count("Mempool in non-optimal ordering after block.")

        kb_per_cl = (mp_b["usage"] / M) / 1000.0
        cl_300 = 300_000.0 / kb_per_cl
        print(
            f"  deg3_tight M={M} N={mp_b['size']} usage={mp_b['usage']/1e6:.2f}MB ({kb_per_cl:.1f}KB/cl, ~{cl_300:.0f} cl/300MB)",
            flush=True,
        )
        print(
            f"    (a) Empty Tripwire post={ba.get('postprocess_ms',-1):.2f}ms -> immediate RBF MakeAllAcceptable={rbf_ms:.2f}ms "
            f"({rbf_ms/M:.3f}ms/cl -> {rbf_ms/M*cl_300/1000:.2f}s/300MB)",
            flush=True,
        )
        print(
            f"    (b) Non-Tripwire block (60 roots): post={bn.get('postprocess_ms',-1):.2f}ms (non-optimal log count={non_opt_n})",
            flush=True,
        )
        print(
            f"    (c) Tripwire block     (60 roots): post={bb.get('postprocess_ms',-1):.2f}ms (non-optimal log count={non_opt_b}) "
            f"[{bb.get('postprocess_ms',0)/max(0.01,bn.get('postprocess_ms',1)):.2f}x non-Tripwire due to entryAll() MakeAcceptable bypass]",
            flush=True,
        )
    finally:
        stop_cleanup(proc, rpc, datadir)

    print("\nAll suites completed cleanly; all temporary regtest daemons and datadirs removed.")


if __name__ == "__main__":
    main()
