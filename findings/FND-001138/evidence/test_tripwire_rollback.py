#!/usr/bin/env python3
"""
Local regtest reproduction for FND-001138 (TASK-003204) against
shrincsnet/bitcoin-dev at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a).

Usage:
    python3 test_tripwire_rollback.py /path/to/shrincs-bitcoin-dev [build_subdir]

Starts isolated regtest bitcoind instances with -par=2 (parallel CCheckQueue,
matching default multi-core behavior) and -par=1 (inline script checks),
submits crafted blocks that spend a Tripwire output and fail either:
  (A) queued script verification with an invalid P-521 signature on the Tripwire spend,
  (B) coinbase reward verification (bad-cb-amount, +1 sat), or
  (C) queued script verification on a later transaction in the same block,
and records both UTXO/RPC/mempool integrity and the debug.log output.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: test_tripwire_rollback.py <bitcoin-dev-repo> [build-dir]")
    repo = os.path.abspath(sys.argv[1])
    build_dir = os.path.join(repo, sys.argv[2] if len(sys.argv) > 2 else "build")
    bitcoind = os.path.join(build_dir, "bin", "bitcoind")
    bitcoin_cli = os.path.join(build_dir, "bin", "bitcoin-cli")
    sys.path.insert(0, os.path.join(repo, "test", "functional"))

    from test_framework.blocktools import (
        add_witness_commitment,
        create_block,
        create_coinbase,
    )
    from test_framework.crypto import p521
    from test_framework.messages import (
        COIN,
        COutPoint,
        CTransaction,
        CTxIn,
        CTxInWitness,
        CTxOut,
    )
    from test_framework.p2mr import (
        LEAF_VERSION_ECC,
        LEAF_VERSION_PQC,
        p2mr_construct,
        p2mr_control_block,
        p2mr_sighash,
        p2mr_tripwire_script,
        sign_ecc,
    )
    from test_framework.script import CScript, OP_0, OP_CHECKSIG, OP_TRUE

    commit = subprocess.check_output(
        ["git", "-C", repo, "rev-parse", "HEAD"], text=True
    ).strip()
    print(f"Repo HEAD: {commit}")

    class RegtestNode:
        def __init__(self, extra_args=None):
            self.datadir = tempfile.mkdtemp(prefix="shrincs_tw_fnd1138_")
            self.rpcport = free_port()
            self.p2pport = free_port()
            cmd = [
                bitcoind,
                "-regtest",
                f"-datadir={self.datadir}",
                f"-rpcport={self.rpcport}",
                f"-port={self.p2pport}",
                "-rpcuser=test",
                "-rpcpassword=test",
                "-listen=0",
                "-server=1",
                "-fallbackfee=0.0002",
            ] + (extra_args or [])
            self.proc = subprocess.Popen(
                cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            self._wait_ready()

        def cli(self, *args):
            res = subprocess.run(
                [
                    bitcoin_cli,
                    "-regtest",
                    f"-datadir={self.datadir}",
                    f"-rpcport={self.rpcport}",
                    "-rpcuser=test",
                    "-rpcpassword=test",
                    *args,
                ],
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                raise RuntimeError(f"CLI error {args}: {res.stderr.strip()}")
            out = res.stdout.strip()
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                return out

        def _wait_ready(self):
            for _ in range(100):
                try:
                    self.cli("getblockchaininfo")
                    return
                except Exception:
                    time.sleep(0.1)
            raise RuntimeError("bitcoind failed to start")

        def debug_log_path(self):
            return os.path.join(self.datadir, "regtest", "debug.log")

        def log_size(self):
            return os.path.getsize(self.debug_log_path())

        def read_log_from(self, offset):
            with open(self.debug_log_path(), "r", errors="replace") as f:
                f.seek(offset)
                return f.read()

        def stop(self):
            try:
                self.cli("stop")
            except Exception:
                pass
            try:
                self.proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
            shutil.rmtree(self.datadir, ignore_errors=True)

    def make_spend(prev_txid_hex, prev_vout, prev_txout, leaf, dest_spk, amount, sig_fn):
        tx = CTransaction()
        tx.version = 2
        tx.vin = [CTxIn(COutPoint(int(prev_txid_hex, 16), prev_vout), b"", 0xFFFFFFFE)]
        tx.vout = [CTxOut(amount, dest_spk)]
        sh = p2mr_sighash(tx, [prev_txout], 0, 0, leaf)
        tx.wit.vtxinwit = [CTxInWitness()]
        tx.wit.vtxinwit[0].scriptWitness.stack = [
            sig_fn(sh),
            leaf.script,
            p2mr_control_block(leaf),
        ]
        return tx

    def build_block_on_tip(node, txs, coinbase_extra_sats=0):
        tip_hash = node.cli("getbestblockhash")
        tip_hdr = node.cli("getblockheader", tip_hash)
        height = tip_hdr["height"] + 1
        cb = create_coinbase(height)
        cb.vout[0].nValue = 50 * COIN + 1000 * len(txs) + coinbase_extra_sats
        blk = create_block(int(tip_hash, 16), cb, ntime=tip_hdr["time"] + 1, txlist=txs)
        add_witness_commitment(blk)
        blk.solve()
        return blk

    tw_sk, tw_pk = p521.generate_key(b"task-003204-tripwire-key")
    ecc_sk, ecc_pk = p521.generate_key(b"task-003204-ecc-key")
    wrong_sk, _ = p521.generate_key(b"task-003204-wrong-key")

    tw_spk, tw_leaf = p2mr_tripwire_script(tw_pk)
    p2mr_tree = p2mr_construct([
        ("ecc", CScript([ecc_pk, OP_CHECKSIG]), LEAF_VERSION_ECC),
        ("pqc", CScript([OP_TRUE]), LEAF_VERSION_PQC),
    ])
    ecc_leaf = p2mr_tree.leaves["ecc"]
    anyone_spk = CScript([OP_TRUE])
    std_dest_spk = CScript([OP_0, b"\x01" * 20])

    for par_value in (2, 1):
        print(f"\n==================== SUITE: -par={par_value} ====================")
        node = RegtestNode([
            f"-par={par_value}",
            "-testactivationheight=p2mr@1",
            f"-testp2mrtripwirekey={tw_pk.hex()}",
        ])
        try:
            desc = node.cli("getdescriptorinfo", "raw(51)")["descriptor"]
            hashes = node.cli("generatetodescriptor", "105", desc)
            blk1 = node.cli("getblock", hashes[0], "2")
            cb_txid = blk1["tx"][0]["txid"]
            cb_val = int(round(blk1["tx"][0]["vout"][0]["value"] * COIN))

            fund_tx = CTransaction()
            fund_tx.version = 2
            fund_tx.vin = [CTxIn(COutPoint(int(cb_txid, 16), 0), b"", 0xFFFFFFFE)]
            out_amt = 1 * COIN
            fund_tx.vout = [
                CTxOut(out_amt, tw_spk),
                CTxOut(out_amt, p2mr_tree.scriptPubKey),
                CTxOut(out_amt, p2mr_tree.scriptPubKey),
                CTxOut(out_amt, p2mr_tree.scriptPubKey),
                CTxOut(cb_val - 4 * out_amt - 1000, anyone_spk),
            ]
            fund_blk = build_block_on_tip(node, [fund_tx])
            assert node.cli("submitblock", fund_blk.serialize().hex()) in (None, "")

            base_height = node.cli("getblockcount")
            base_hash = node.cli("getbestblockhash")
            fund_txid = fund_tx.txid_hex

            mempool_ecc_tx = make_spend(
                fund_txid, 1, fund_tx.vout[1], ecc_leaf, std_dest_spk, out_amt - 1000,
                lambda sh: sign_ecc(ecc_sk, sh),
            )
            node.cli("sendrawtransaction", mempool_ecc_tx.serialize().hex())

            base_tw = node.cli("getp2mrtripwireinfo")
            base_utxo = node.cli("gettxoutsetinfo")
            print(f"Baseline: height={base_height} hash={base_hash}")
            print(f"  getp2mrtripwireinfo={json.dumps(base_tw)}")
            print(f"  txouts={base_utxo['txouts']} hash_serialized_3={base_utxo['hash_serialized_3']}")
            print(f"  fund_txid={fund_txid} mempool_ecc_tx={mempool_ecc_tx.txid_hex}")

            bad_tw_tx = make_spend(
                fund_txid, 0, fund_tx.vout[0], tw_leaf, std_dest_spk, out_amt - 1000,
                lambda sh: sign_ecc(wrong_sk, sh),
            )
            valid_tw_tx = make_spend(
                fund_txid, 0, fund_tx.vout[0], tw_leaf, std_dest_spk, out_amt - 1000,
                lambda sh: sign_ecc(tw_sk, sh),
            )
            bad_later_tx = make_spend(
                fund_txid, 2, fund_tx.vout[2], ecc_leaf, std_dest_spk, out_amt - 1000,
                lambda sh: sign_ecc(wrong_sk, sh),
            )
            valid_ecc_tx = make_spend(
                fund_txid, 3, fund_tx.vout[3], ecc_leaf, std_dest_spk, out_amt - 1000,
                lambda sh: sign_ecc(ecc_sk, sh),
            )

            scenarios = [
                ("A: Tripwire spend with INVALID P-521 signature", [bad_tw_tx], 0),
                ("B: VALID Tripwire spend + OVERPAID coinbase (+1 sat)", [valid_tw_tx], 1),
                ("C: VALID Tripwire spend + LATER tx INVALID P-521 sig", [valid_tw_tx, bad_later_tx], 0),
            ]
            for label, txs, extra_sats in scenarios:
                print(f"\n--- Scenario {label} (-par={par_value}) ---")
                blk = build_block_on_tip(node, txs, coinbase_extra_sats=extra_sats)
                off = node.log_size()
                res = node.cli("submitblock", blk.serialize().hex())
                log_chunk = node.read_log_from(off)
                tw = node.cli("getp2mrtripwireinfo")
                utxo = node.cli("gettxoutsetinfo")
                mp = node.cli("getrawmempool")
                tma = node.cli("testmempoolaccept", json.dumps([valid_ecc_tx.serialize().hex()]))
                false_trip_logged = "The P2MR Tripwire is tripped by block" in log_chunk
                print(f"  block={blk.hash_hex} txs={[t.txid_hex for t in txs]}")
                print(f"  submitblock={res!r} false_trip_logged={false_trip_logged}")
                print(
                    f"  tripped={tw['tripped']} height={node.cli('getblockcount')} "
                    f"txouts={utxo['txouts']} utxo_hash_unchanged={utxo['hash_serialized_3'] == base_utxo['hash_serialized_3']} "
                    f"mempool_preserved={mp == [mempool_ecc_tx.txid_hex]} "
                    f"testmempoolaccept_0xc4={tma[0]['allowed']}"
                )
                for line in log_chunk.splitlines():
                    if any(k in line for k in ("Tripwire", "Block validation error", "ConnectTip")):
                        print(f"  LOG: {line}")

            print(f"\n--- Scenario D (-par={par_value}): Mine valid 0xc4 ECC spend after rejected blocks ---")
            blk_ecc = build_block_on_tip(node, [valid_ecc_tx])
            res_ecc = node.cli("submitblock", blk_ecc.serialize().hex())
            print(
                f"  block={blk_ecc.hash_hex} tx={valid_ecc_tx.txid_hex} "
                f"submitblock={res_ecc!r} height={node.cli('getblockcount')} "
                f"tripped={node.cli('getp2mrtripwireinfo')['tripped']}"
            )

            if par_value == 2:
                print(f"\n--- Scenario E (-par={par_value}): Positive control (valid Tripwire block) ---")
                blk_ok = build_block_on_tip(node, [valid_tw_tx])
                off = node.log_size()
                res_ok = node.cli("submitblock", blk_ok.serialize().hex())
                log_ok = node.read_log_from(off)
                tw_ok = node.cli("getp2mrtripwireinfo")
                utxo_ok = node.cli("gettxoutsetinfo")
                mp_ok = node.cli("getrawmempool")
                tma_ok = node.cli("testmempoolaccept", json.dumps([mempool_ecc_tx.serialize().hex()]))
                print(f"  block={blk_ok.hash_hex} submitblock={res_ok!r}")
                print(f"  getp2mrtripwireinfo={json.dumps(tw_ok)}")
                print(f"  txouts={utxo_ok['txouts']} mempool_after={mp_ok}")
                print(f"  testmempoolaccept(0xc4)={tma_ok[0]['allowed']} reason={tma_ok[0].get('reject-reason')}")
                for line in log_ok.splitlines():
                    if "Tripwire" in line:
                        print(f"  LOG: {line}")
        finally:
            node.stop()


if __name__ == "__main__":
    main()
