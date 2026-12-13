#!/usr/bin/env python3
"""Reproduce -signetblocktime=1209600 assertion crash and 4x/block PoW retarget bug.

Runs isolated custom-signet bitcoind instances against the compiled node binary
from shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a:

  1. -signetblocktime=1209600 + getmininginfo    -> SIGABRT at node/miner.cpp:71
  2. -signetblocktime=1209600 + getblocktemplate -> SIGABRT at node/miner.cpp:71
  3. -signetblocktime=1209600 + submitheader     -> 4x harder nBits at h=1, 16x at h=2
                                                    despite exact +1,209,600 s spacing
  4. Negative controls (-signetblocktime=604800 and -signetblocktime=150):
     getmininginfo, getblocktemplate, and submitheader(h=1, genesis nBits) all succeed.
"""

import argparse
import json
import os
import struct
import subprocess
import tempfile
import time

GENESIS_HASH = "00000008819873e925422c1ff0f99f7cc9bbb232af63a077a480a3633bee1ef6"
GENESIS_TIME = 1598918400
TIMESPAN = 14 * 24 * 60 * 60  # 1,209,600 s

# Pre-ground 80-byte headers with exact +1,209,600 s timestamp steps:
# - H1_GEN:  parent=genesis, time=T0+TIMESPAN, bits=0x1e0377ae (1x genesis difficulty)
# - H1_Q:    parent=genesis, time=T0+TIMESPAN, bits=0x1e00ddeb (4x genesis difficulty)
# - H2_SAME: parent=H1_Q,    time=T0+2*TIMESPAN, bits=0x1e00ddeb (4x genesis difficulty)
# - H2_16TH: parent=H1_Q,    time=T0+2*TIMESPAN, bits=0x1d377ac0 (16x genesis difficulty)
H1_Q_HASH = "00000069948664adf84093015535634def5cad236718f8ac8b94a581fcad5c3e"
H2_16TH_HASH = "000000181fa16146a7d9d3f2c1df95bd304a1cd015099c51450eb6b3af3eace3"


def build_header(prev_hex: str, ntime: int, nbits: int, nonce: int) -> str:
    return struct.pack(
        "<I32s32sIII",
        0x20000000,
        bytes.fromhex(prev_hex)[::-1],
        bytes(32),
        ntime,
        nbits,
        nonce,
    ).hex()


def wait_rpc_ready(cli_bin: str, datadir: str, port: int, proc: subprocess.Popen, timeout: float = 10.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"bitcoind exited early with code {proc.returncode}")
        r = subprocess.run(
            [cli_bin, f"-datadir={datadir}", "-signet", f"-rpcport={port}", "getblockchaininfo"],
            capture_output=True,
            text=True,
        )
        if r.returncode == 0:
            return
        time.sleep(0.2)
    raise TimeoutError("bitcoind RPC did not become ready")


def start_signet(bitcoind_bin: str, cli_bin: str, datadir: str, blocktime: int, port: int) -> subprocess.Popen:
    proc = subprocess.Popen(
        [
            bitcoind_bin,
            f"-datadir={datadir}",
            "-signet",
            "-signetchallenge=51",
            f"-signetblocktime={blocktime}",
            "-listen=0",
            "-connect=0",
            "-server=1",
            f"-rpcport={port}",
            "-printtoconsole=0",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    wait_rpc_ready(cli_bin, datadir, port, proc)
    return proc


def run_cli(cli_bin: str, datadir: str, port: int, *args: str) -> tuple[int, str, str]:
    r = subprocess.run(
        [cli_bin, f"-datadir={datadir}", "-signet", f"-rpcport={port}", *args],
        capture_output=True,
        text=True,
    )
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def stop_node(proc: subprocess.Popen) -> tuple[int, str]:
    if proc.poll() is None:
        proc.terminate()
    _, err = proc.communicate(timeout=10)
    return proc.returncode, err.strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--bitcoind",
        default=os.environ.get("BITCOIND", "bitcoind"),
    )
    parser.add_argument(
        "--cli",
        default=os.environ.get("BITCOIN_CLI", "bitcoin-cli"),
    )
    parser.add_argument("--base-port", type=int, default=19540)
    args = parser.parse_args()

    t1 = GENESIS_TIME + TIMESPAN
    t2 = t1 + TIMESPAN
    h1_gen = build_header(GENESIS_HASH, t1, 0x1E0377AE, 15369055)
    h1_q = build_header(GENESIS_HASH, t1, 0x1E00DDEB, 1054214)
    h2_same = build_header(H1_Q_HASH, t2, 0x1E00DDEB, 2549861)
    h2_16th = build_header(H1_Q_HASH, t2, 0x1D377AC0, 44720583)

    # 1. Read-only getmininginfo crash on -signetblocktime=1209600
    with tempfile.TemporaryDirectory() as d:
        p = start_signet(args.bitcoind, args.cli, d, TIMESPAN, args.base_port)
        rc_cli, _, err_cli = run_cli(args.cli, d, args.base_port, "getmininginfo")
        time.sleep(0.5)
        rc_daemon, err_daemon = stop_node(p)
        print("[Case 1] -signetblocktime=1209600 -> getmininginfo")
        print(f"  cli_rc={rc_cli} daemon_rc={rc_daemon}")
        print(f"  daemon_stderr={err_daemon}")
        assert rc_daemon == -6, f"expected SIGABRT (-6), got {rc_daemon}"
        assert "node/miner.cpp:71" in err_daemon and "pindexPrev->GetAncestor(first_height)" in err_daemon

    # 2. Mining getblocktemplate crash on -signetblocktime=1209600
    with tempfile.TemporaryDirectory() as d:
        p = start_signet(args.bitcoind, args.cli, d, TIMESPAN, args.base_port + 1)
        rc_cli, _, err_cli = run_cli(
            args.cli, d, args.base_port + 1, "getblocktemplate", json.dumps({"rules": ["segwit", "signet"]})
        )
        time.sleep(0.5)
        rc_daemon, err_daemon = stop_node(p)
        print("[Case 2] -signetblocktime=1209600 -> getblocktemplate")
        print(f"  cli_rc={rc_cli} daemon_rc={rc_daemon}")
        print(f"  daemon_stderr={err_daemon}")
        assert rc_daemon == -6, f"expected SIGABRT (-6), got {rc_daemon}"
        assert "node/miner.cpp:71" in err_daemon and "pindexPrev->GetAncestor(first_height)" in err_daemon

    # 3. Consensus 4x/block difficulty explosion via submitheader on -signetblocktime=1209600
    with tempfile.TemporaryDirectory() as d:
        p = start_signet(args.bitcoind, args.cli, d, TIMESPAN, args.base_port + 2)
        port = args.base_port + 2
        r_h1_gen = run_cli(args.cli, d, port, "submitheader", h1_gen)
        r_h1_q = run_cli(args.cli, d, port, "submitheader", h1_q)
        r_h2_same = run_cli(args.cli, d, port, "submitheader", h2_same)
        r_h2_16th = run_cli(args.cli, d, port, "submitheader", h2_16th)
        h0_info = json.loads(run_cli(args.cli, d, port, "getblockheader", GENESIS_HASH)[1])
        h1_info = json.loads(run_cli(args.cli, d, port, "getblockheader", H1_Q_HASH)[1])
        h2_info = json.loads(run_cli(args.cli, d, port, "getblockheader", H2_16TH_HASH)[1])
        stop_node(p)
        print("[Case 3] -signetblocktime=1209600 -> submitheader PoW retargeting (+1,209,600 s per block)")
        print(f"  h=0 genesis: bits={h0_info['bits']} difficulty={h0_info['difficulty']}")
        print(f"  h=1 submit(0x1e0377ae, 1x):  rc={r_h1_gen[0]} err={r_h1_gen[2].splitlines()[-1]}")
        print(f"  h=1 submit(0x1e00ddeb, 4x):  rc={r_h1_q[0]} accepted height={h1_info['height']} bits={h1_info['bits']} difficulty={h1_info['difficulty']}")
        print(f"  h=2 submit(0x1e00ddeb, 4x):  rc={r_h2_same[0]} err={r_h2_same[2].splitlines()[-1]}")
        print(f"  h=2 submit(0x1d377ac0, 16x): rc={r_h2_16th[0]} accepted height={h2_info['height']} bits={h2_info['bits']} difficulty={h2_info['difficulty']}")
        assert r_h1_gen[0] != 0 and "bad-diffbits" in r_h1_gen[2]
        assert r_h1_q[0] == 0 and h1_info["bits"] == "1e00ddeb"
        assert r_h2_same[0] != 0 and "bad-diffbits" in r_h2_same[2]
        assert r_h2_16th[0] == 0 and h2_info["bits"] == "1d377ac0"

    # 4. Negative controls: -signetblocktime=604800 (interval 2) and -signetblocktime=150 (interval 8064)
    for idx, bt in enumerate((604800, 150), start=3):
        with tempfile.TemporaryDirectory() as d:
            port = args.base_port + idx
            p = start_signet(args.bitcoind, args.cli, d, bt, port)
            r_mi = run_cli(args.cli, d, port, "getmininginfo")
            r_gbt = run_cli(
                args.cli, d, port, "getblocktemplate", json.dumps({"rules": ["segwit", "signet"]})
            )
            r_sub = run_cli(args.cli, d, port, "submitheader", h1_gen)
            stop_node(p)
            mi = json.loads(r_mi[1])
            gbt = json.loads(r_gbt[1])
            print(f"[Case 4.{idx - 2}] Negative control -signetblocktime={bt} (interval={TIMESPAN // bt})")
            print(f"  getmininginfo ok={r_mi[0] == 0} next.bits={mi['next']['bits']} next.difficulty={mi['next']['difficulty']}")
            print(f"  getblocktemplate ok={r_gbt[0] == 0} height={gbt['height']} bits={gbt['bits']} mintime={gbt['mintime']}")
            print(f"  submitheader(h=1, 0x1e0377ae) ok={r_sub[0] == 0}")
            assert r_mi[0] == 0 and mi["next"]["bits"] == "1e0377ae"
            assert r_gbt[0] == 0 and gbt["bits"] == "1e0377ae"
            assert r_sub[0] == 0

    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
