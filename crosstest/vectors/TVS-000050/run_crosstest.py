#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Four-lane offline differential runner for TVS-000050 (TASK-038028).

Builds and executes clean-room harnesses against all four pinned R4 lanes:
  1. PIN-R4-libshrincs        (SHRINCS/libshrincs @ e33b4a62, 4-byte H_grind pad)
  2. PIN-R4-libshrincs-hgrind (SHRINCS/libshrincs @ db679c57, 8-byte H_grind pad)
  3. PIN-R4-bip-impl          (SHRINCS/shrincs-bip @ aba7b302, impl/shrincs.py)
  4. PIN-R4-net-node          (shrincsnet/bitcoin-dev @ d8b78453, src/crypto/shrincs.cpp)

Also runs a deterministic mock-SHA256 grind-exhaustion and counter=65535 loop
upper-bound check across all three signing lanes (libshrincs main, libshrincs
hgrind, and impl/shrincs.py).

Usage:
  python3 run_crosstest.py \
      --libshrincs-main /tmp/tvs50/libshrincs_main \
      --libshrincs-hgrind /tmp/tvs50/libshrincs_hgrind \
      --bip-impl /tmp/tvs50/bip_impl/shrincs.py \
      --bitcoin-dev-src /Users/dominick/shrincs-review/bitcoin-dev/src \
      --build-dir /tmp/tvs50/bin \
      --write-observed
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

EXPECTED_BLOBS = {
    "PIN-R4-libshrincs:src/wots.c": "d0db3c28eadc26b2223f9b7ed020b97979503176",
    "PIN-R4-libshrincs-hgrind:src/wots.c": "8d81ad3ea14c124067a5d65f4013bf82bd4da92f",
    "PIN-R4-bip-impl:impl/shrincs.py": "414ed01cf03ab909cc4c3e1e248b890a33d9b04b",
    "PIN-R4-net-node:src/crypto/shrincs.cpp": "74d6838f409dd5d9856c448f94de7663683cc78b",
}


def git_blob_sha(path: Path) -> str:
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def run_cmd(cmd: list[str], stdin_text: str | None = None) -> str:
    proc = subprocess.run(
        cmd,
        input=stdin_text,
        text=True,
        capture_output=True,
        check=True,
    )
    return proc.stdout


def build_binaries(
    here: Path,
    lib_main: Path,
    lib_hgrind: Path,
    btc_src: Path,
    build_dir: Path,
) -> dict[str, Path]:
    build_dir.mkdir(parents=True, exist_ok=True)
    bins = {
        "lib_main": build_dir / "libshrincs_main",
        "lib_hgrind": build_dir / "libshrincs_hgrind",
        "lib_main_exhaust": build_dir / "libshrincs_main_exhaust",
        "lib_hgrind_exhaust": build_dir / "libshrincs_hgrind_exhaust",
        "net_node": build_dir / "net_node",
    }
    for key, src_root in (("lib_main", lib_main), ("lib_hgrind", lib_hgrind)):
        run_cmd(
            [
                "clang",
                "-std=c99",
                "-O2",
                "-Wall",
                "-Wextra",
                "-Werror",
                f"-I{src_root / 'include'}",
                f"-I{src_root / 'src'}",
                str(here / "harness_libshrincs.c"),
                str(src_root / "src/wots.c"),
                str(src_root / "src/thash.c"),
                str(src_root / "src/sha256.c"),
                str(src_root / "src/util.c"),
                "-o",
                str(bins[key]),
            ]
        )
        run_cmd(
            [
                "clang",
                "-std=c99",
                "-O2",
                "-Wall",
                "-Wextra",
                "-Werror",
                f"-I{src_root / 'include'}",
                f"-I{src_root / 'src'}",
                str(here / "harness_grind_exhaust.c"),
                str(src_root / "src/wots.c"),
                str(src_root / "src/thash.c"),
                str(src_root / "src/util.c"),
                "-o",
                str(bins[f"{key}_exhaust"]),
            ]
        )
    run_cmd(
        [
            "g++",
            "-std=c++20",
            "-O2",
            "-Wall",
            "-Wextra",
            f"-I{btc_src}",
            "-DDISABLE_OPTIMIZED_SHA256",
            str(here / "harness_node.cpp"),
            str(btc_src / "crypto/sha256.cpp"),
            "-o",
            str(bins["net_node"]),
        ]
    )
    return bins


def load_bip_impl(path: Path) -> Any:
    spec = importlib.util.spec_from_file_location("shrincs_bip_r4", str(path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["shrincs_bip_r4"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_bip_impl_exhaust(bip_mod: Any) -> dict[str, Any]:
    """Run mock-SHA256 grind exhaustion and counter=65535 loop bound check on impl/shrincs.py."""
    orig_sha256 = bip_mod.sha256
    sk_seed = bytes(0x10 + i for i in range(16))
    pk_seed = bytes(0xA0 + i for i in range(16))
    digest = bytes(0x40 + i for i in range(32))

    def run_mode(mode: int) -> dict[str, Any]:
        calls = 0
        preimage_len = 0
        order_ok = True
        last_counter = -1

        def mock_sha256(data: bytes) -> bytes:
            nonlocal calls, preimage_len, order_ok, last_counter
            if len(data) in (112, 116) and data[73] == 22:
                ctr = int.from_bytes(data[-2:], "big")
                if preimage_len == 0:
                    preimage_len = len(data)
                if preimage_len != len(data):
                    order_ok = False
                if calls < 65536 and ctr != calls:
                    if not (mode == 1 and calls == 65536 and ctr == 65535):
                        order_ok = False
                calls += 1
                last_counter = ctr
                if mode == 1 and ctr == 65535:
                    return (b"\x78" * 16) + (b"\x00" * 16)
                return b"\x00" * 32
            return orig_sha256(data)

        bip_mod.sha256 = mock_sha256
        try:
            if mode == 0:
                res = bip_mod.wots_c_sign(
                    digest, sk_seed, pk_seed, 191, 0x0123456789ABCDEF, 0, 64
                )
                is_err = isinstance(res, bip_mod.Err) and isinstance(
                    res.error, bip_mod.WotsCGrindExhausted
                )
                assert is_err and calls == 65536 and order_ok and last_counter == 65535
                return {
                    "result": "Err(WotsCGrindExhausted)",
                    "calls": calls,
                    "preimage_bytes": preimage_len,
                    "order_ok": order_ok,
                    "last_counter": last_counter,
                }
            else:
                pk_gen = bip_mod.wots_c_pubkey_gen(
                    sk_seed, pk_seed, 191, 0x0123456789ABCDEF, 0, 64
                )
                sig_res = bip_mod.wots_c_sign(
                    digest, sk_seed, pk_seed, 191, 0x0123456789ABCDEF, 0, 64
                )
                assert not isinstance(sig_res, bip_mod.Err)
                sig_ctr = int.from_bytes(sig_res[:2], "big")
                pk_rec = bip_mod.wots_c_pubkey_from_sig(
                    sig_res, digest, pk_seed, 191, 0x0123456789ABCDEF
                )
                assert calls == 65537 and order_ok and sig_ctr == 65535 and pk_rec == pk_gen
                return {
                    "result": "OK",
                    "sign_calls": 65536,
                    "total_calls_with_verify": calls,
                    "preimage_bytes": preimage_len,
                    "order_ok": order_ok,
                    "sig_counter": sig_ctr,
                    "pk_match": pk_rec == pk_gen,
                }
        finally:
            bip_mod.sha256 = orig_sha256

    return {"exhaust": run_mode(0), "hit65535": run_mode(1)}


def batch_libshrincs(binary: Path, cmds: list[str]) -> list[str]:
    if not cmds:
        return []
    out = run_cmd([str(binary)], stdin_text="\n".join(cmds) + "\n")
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    assert len(lines) == len(cmds), f"Expected {len(cmds)} lines, got {len(lines)}"
    return lines


def parse_ok_or_err(line: str) -> tuple[bool, str | int]:
    parts = line.split()
    if parts[0] == "OK":
        return True, parts[1]
    assert parts[0] == "ERR", f"Unexpected output: {line}"
    return False, int(parts[1])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--libshrincs-main", type=Path, required=True)
    ap.add_argument("--libshrincs-hgrind", type=Path, required=True)
    ap.add_argument("--bip-impl", type=Path, required=True)
    ap.add_argument("--bitcoin-dev-src", type=Path, required=True)
    ap.add_argument("--build-dir", type=Path, default=Path("/tmp/tvs50/bin"))
    ap.add_argument("--write-observed", action="store_true")
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    vec_path = here / "vectors.jsonl"
    rows = [json.loads(ln) for ln in vec_path.read_text(encoding="utf-8").splitlines() if ln.strip()]

    # 1. Verify exact pinned git blob SHAs
    actual_blobs = {
        "PIN-R4-libshrincs:src/wots.c": git_blob_sha(args.libshrincs_main / "src/wots.c"),
        "PIN-R4-libshrincs-hgrind:src/wots.c": git_blob_sha(args.libshrincs_hgrind / "src/wots.c"),
        "PIN-R4-bip-impl:impl/shrincs.py": git_blob_sha(args.bip_impl),
        "PIN-R4-net-node:src/crypto/shrincs.cpp": git_blob_sha(
            args.bitcoin_dev_src / "crypto/shrincs.cpp"
        ),
    }
    for k, exp in EXPECTED_BLOBS.items():
        got = actual_blobs[k]
        assert got == exp, f"Blob mismatch for {k}: got {got}, expected {exp}"

    # 2. Build all C/C++ harnesses and load Python reference
    bins = build_binaries(
        here, args.libshrincs_main, args.libshrincs_hgrind, args.bitcoin_dev_src, args.build_dir
    )
    bip = load_bip_impl(args.bip_impl)

    # 3. Prepare batched commands for C/C++ lanes
    lib_cmds: list[str] = []
    lib_cmd_map: list[tuple[int, str]] = []
    node_cmds: list[str] = []
    node_cmd_map: list[tuple[int, str]] = []

    for idx, row in enumerate(rows):
        op = row["op"]
        inp = row["input"]
        exp = row["expected"]
        if op == "wots_c_roundtrip":
            bal = 1 if inp["tree_balanced"] else 0
            lib_cmds.append(
                f"PUBKEY {inp['sk_seed']} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} {bal} {inp['tree_depth']}"
            )
            lib_cmd_map.append((idx, "pubkey_gen"))
            lib_cmds.append(
                f"SIGN {inp['message_digest']} {inp['sk_seed']} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} {bal} {inp['tree_depth']}"
            )
            lib_cmd_map.append((idx, "sign"))
            lib_cmds.append(
                f"RECOVER {exp['signature_8byte']} {inp['message_digest']} {inp['pk_seed']} {inp['node_height']} {inp['node_index']}"
            )
            lib_cmd_map.append((idx, "recover_sig8"))
            node_cmds.append(
                f"RECOVER {exp['signature_8byte']} {inp['message_digest']} {inp['pk_seed']} {inp['node_height']} {inp['node_index']}"
            )
            node_cmd_map.append((idx, "recover_sig8"))
        elif op == "wots_c_pubkey_from_sig":
            if "sk_seed" in inp:
                bal = 1 if inp["tree_balanced"] else 0
                lib_cmds.append(
                    f"PUBKEY {inp['sk_seed']} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} {bal} {inp['tree_depth']}"
                )
                lib_cmd_map.append((idx, "pubkey_gen"))
            lib_cmds.append(
                f"RECOVER {inp['signature']} {inp['message_digest']} {inp['pk_seed']} {inp['node_height']} {inp['node_index']}"
            )
            lib_cmd_map.append((idx, "recover"))
            node_cmds.append(
                f"RECOVER {inp['signature']} {inp['message_digest']} {inp['pk_seed']} {inp['node_height']} {inp['node_index']}"
            )
            node_cmd_map.append((idx, "recover"))
        elif op == "shrincs_verify_stateful":
            msg_h = inp["message"] or "-"
            sig_h = inp["signature"] or "-"
            ctx_h = inp["ctx"] or "-"
            node_cmds.append(f"VERIFY {msg_h} {sig_h} {ctx_h} {inp['pubkey']}")
            node_cmd_map.append((idx, "verify"))
        else:
            raise ValueError(f"Unknown op {op}")

    out_main = batch_libshrincs(bins["lib_main"], lib_cmds)
    out_hgrind = batch_libshrincs(bins["lib_hgrind"], lib_cmds)
    out_node = batch_libshrincs(bins["net_node"], node_cmds)

    # Index outputs by (row_idx, sub_op)
    main_res: dict[tuple[int, str], str] = dict(zip(lib_cmd_map, out_main))
    hgrind_res: dict[tuple[int, str], str] = dict(zip(lib_cmd_map, out_hgrind))
    node_res: dict[tuple[int, str], str] = dict(zip(node_cmd_map, out_node))

    # 4. Execute Python lane & cross-verify ALL 4 lanes against expected
    stats = {
        "total_vectors": len(rows),
        "wots_c_roundtrip_count": 0,
        "wots_c_pubkey_from_sig_count": 0,
        "shrincs_verify_stateful_count": 0,
        "triad_8byte_mismatches": 0,
        "libshrincs_main_pubkey_gen_mismatches": 0,
        "libshrincs_main_4byte_model_mismatches": 0,
        "libshrincs_main_sign_divergences_vs_8byte": 0,
        "libshrincs_main_recover_divergences_vs_8byte": 0,
    }

    for idx, row in enumerate(rows):
        op = row["op"]
        inp = row["input"]
        exp = row["expected"]
        obs: dict[str, Any] = {}

        if op == "wots_c_roundtrip":
            stats["wots_c_roundtrip_count"] += 1
            sk_b = bytes.fromhex(inp["sk_seed"])
            pk_b = bytes.fromhex(inp["pk_seed"])
            dig_b = bytes.fromhex(inp["message_digest"])
            sig8_b = bytes.fromhex(exp["signature_8byte"])
            nh, ni, shape, depth = (
                inp["node_height"],
                inp["node_index"],
                inp["tree_shape"],
                inp["tree_depth"],
            )

            # Lane 3: bip_impl
            bip_pk = bip.wots_c_pubkey_gen(sk_b, pk_b, nh, ni, shape, depth).hex()
            bip_sig = bip.wots_c_sign(dig_b, sk_b, pk_b, nh, ni, shape, depth)
            assert not isinstance(bip_sig, bip.Err)
            bip_sig_hex = bip_sig.hex()
            bip_ctr = int.from_bytes(bip_sig[:2], "big")
            bip_rec = bip.wots_c_pubkey_from_sig(sig8_b, dig_b, pk_b, nh, ni)
            bip_rec_hex = bip_rec.hex() if bip_rec is not None else None
            obs["bip_impl_aba7b302"] = {
                "pubkey_gen": bip_pk,
                "sign_counter": bip_ctr,
                "sign_matches_expected_8byte": bip_sig_hex == exp["signature_8byte"],
                "recover_sig8_ok": bip_rec is not None,
                "recovered_pk": bip_rec_hex,
            }

            # Lane 2: libshrincs_hgrind
            ok_p2, pk2 = parse_ok_or_err(hgrind_res[(idx, "pubkey_gen")])
            ok_s2, sig2 = parse_ok_or_err(hgrind_res[(idx, "sign")])
            ok_r2, rec2 = parse_ok_or_err(hgrind_res[(idx, "recover_sig8")])
            assert ok_p2 and ok_s2 and ok_r2
            ctr2 = int(str(sig2)[:4], 16)
            obs["libshrincs_hgrind_db679c57"] = {
                "pubkey_gen": pk2,
                "sign_counter": ctr2,
                "sign_matches_expected_8byte": sig2 == exp["signature_8byte"],
                "recover_sig8_ok": ok_r2,
                "recovered_pk": rec2,
            }

            # Lane 4: net_node (verify-only)
            ok_r4, rec4 = parse_ok_or_err(node_res[(idx, "recover_sig8")])
            obs["net_node_d8b78453"] = {
                "recover_sig8_ok": ok_r4,
                "recovered_pk": rec4 if ok_r4 else None,
            }

            # Lane 1: libshrincs_main (4-byte H_grind)
            ok_p1, pk1 = parse_ok_or_err(main_res[(idx, "pubkey_gen")])
            ok_s1, sig1 = parse_ok_or_err(main_res[(idx, "sign")])
            ok_r1, rec1 = parse_ok_or_err(main_res[(idx, "recover_sig8")])
            assert ok_p1 and ok_s1
            ctr1 = int(str(sig1)[:4], 16)
            obs["libshrincs_main_e33b4a62"] = {
                "pubkey_gen": pk1,
                "sign_counter": ctr1,
                "sign_matches_legacy_4byte": sig1 == exp["legacy_4byte_signature"],
                "sign_matches_8byte": sig1 == exp["signature_8byte"],
                "recover_sig8_ok": ok_r1,
                "recovered_pk_on_sig8": rec1 if ok_r1 else None,
            }

            # Strict assertions
            if not (
                bip_pk == pk2 == exp["wots_pk"]
                and bip_sig_hex == sig2 == exp["signature_8byte"]
                and bip_rec_hex == rec2 == rec4 == exp["recovered_pk_8byte"]
            ):
                stats["triad_8byte_mismatches"] += 1
                raise AssertionError(f"8-byte triad mismatch on {row['id']}")

            if pk1 != exp["wots_pk"]:
                stats["libshrincs_main_pubkey_gen_mismatches"] += 1
                raise AssertionError(f"libshrincs_main pubkey_gen mismatch on {row['id']}")

            if not (
                sig1 == exp["legacy_4byte_signature"]
                and ok_r1 == exp["legacy_4byte_recover_sig8_ok"]
                and (rec1 if ok_r1 else None) == exp["legacy_4byte_recovered_pk_on_sig8"]
            ):
                stats["libshrincs_main_4byte_model_mismatches"] += 1
                raise AssertionError(f"libshrincs_main 4-byte model mismatch on {row['id']}")

            if sig1 != exp["signature_8byte"]:
                stats["libshrincs_main_sign_divergences_vs_8byte"] += 1
            if (not ok_r1) or (rec1 != exp["recovered_pk_8byte"]):
                stats["libshrincs_main_recover_divergences_vs_8byte"] += 1

        elif op == "wots_c_pubkey_from_sig":
            stats["wots_c_pubkey_from_sig_count"] += 1
            sig_b = bytes.fromhex(inp["signature"])
            dig_b = bytes.fromhex(inp["message_digest"])
            pk_b = bytes.fromhex(inp["pk_seed"])
            nh, ni = inp["node_height"], inp["node_index"]

            bip_rec = bip.wots_c_pubkey_from_sig(sig_b, dig_b, pk_b, nh, ni)
            bip_rec_hex = bip_rec.hex() if bip_rec is not None else None
            obs["bip_impl_aba7b302"] = {
                "recover_ok": bip_rec is not None,
                "recovered_pk": bip_rec_hex,
                "matches_true_pk": bip_rec_hex == exp["true_wots_pk"],
            }

            ok_r2, rec2 = parse_ok_or_err(hgrind_res[(idx, "recover")])
            rec2_hex = str(rec2) if ok_r2 else None
            obs["libshrincs_hgrind_db679c57"] = {
                "recover_ok": ok_r2,
                "recovered_pk": rec2_hex,
                "matches_true_pk": rec2_hex == exp["true_wots_pk"],
            }

            ok_r4, rec4 = parse_ok_or_err(node_res[(idx, "recover")])
            rec4_hex = str(rec4) if ok_r4 else None
            obs["net_node_d8b78453"] = {
                "recover_ok": ok_r4,
                "recovered_pk": rec4_hex,
                "matches_true_pk": rec4_hex == exp["true_wots_pk"],
            }

            ok_r1, rec1 = parse_ok_or_err(main_res[(idx, "recover")])
            rec1_hex = str(rec1) if ok_r1 else None
            obs["libshrincs_main_e33b4a62"] = {
                "recover_ok": ok_r1,
                "recovered_pk": rec1_hex,
                "matches_true_pk": rec1_hex == exp["true_wots_pk"],
            }

            if "sk_seed" in inp:
                sk_b = bytes.fromhex(inp["sk_seed"])
                bip_pg = bip.wots_c_pubkey_gen(
                    sk_b, pk_b, nh, ni, inp["tree_shape"], inp["tree_depth"]
                ).hex()
                ok_p2, pk2 = parse_ok_or_err(hgrind_res[(idx, "pubkey_gen")])
                ok_p1, pk1 = parse_ok_or_err(main_res[(idx, "pubkey_gen")])
                assert ok_p2 and ok_p1 and bip_pg == pk2 == pk1 == exp["true_wots_pk"]

            if not (
                (bip_rec is not None) == ok_r2 == ok_r4 == exp["recover_8byte_ok"]
                and bip_rec_hex == rec2_hex == rec4_hex == exp["recovered_pk_8byte"]
            ):
                stats["triad_8byte_mismatches"] += 1
                raise AssertionError(f"8-byte triad mismatch on {row['id']}")

            if not (
                ok_r1 == exp["legacy_4byte_recover_ok"]
                and rec1_hex == exp["legacy_4byte_recovered_pk"]
            ):
                stats["libshrincs_main_4byte_model_mismatches"] += 1
                raise AssertionError(f"libshrincs_main 4-byte model mismatch on {row['id']}")

            if (ok_r1 != exp["recover_8byte_ok"]) or (rec1_hex != exp["recovered_pk_8byte"]):
                stats["libshrincs_main_recover_divergences_vs_8byte"] += 1

        elif op == "shrincs_verify_stateful":
            stats["shrincs_verify_stateful_count"] += 1
            msg_b = bytes.fromhex(inp["message"])
            sig_b = bytes.fromhex(inp["signature"])
            ctx_b = bytes.fromhex(inp["ctx"])
            pk48_b = bytes.fromhex(inp["pubkey"])

            bip_ok = bool(bip.shrincs_verify(msg_b, sig_b, ctx_b, pk48_b))
            node_out = node_res[(idx, "verify")]
            assert node_out in ("TRUE", "FALSE")
            node_ok = node_out == "TRUE"

            obs["libshrincs_main_e33b4a62"] = "n/a (WOTS+C-only library; no FXMSS/shrincs_verify)"
            obs["libshrincs_hgrind_db679c57"] = "n/a (WOTS+C-only library; no FXMSS/shrincs_verify)"
            obs["bip_impl_aba7b302"] = {"valid": bip_ok}
            obs["net_node_d8b78453"] = {"valid": node_ok}

            if not (bip_ok == node_ok == exp["valid"]):
                stats["triad_8byte_mismatches"] += 1
                raise AssertionError(f"shrincs_verify mismatch on {row['id']}")

        row["observed"] = obs

    # 5. Run mock-SHA256 grind exhaustion & counter=65535 loop upper-bound checks
    exhaust_report = {
        "libshrincs_main_e33b4a62": json.loads(run_cmd([str(bins["lib_main_exhaust"])])),
        "libshrincs_hgrind_db679c57": json.loads(run_cmd([str(bins["lib_hgrind_exhaust"])])),
        "bip_impl_aba7b302": test_bip_impl_exhaust(bip),
        "net_node_d8b78453": "n/a (verifier-only; no grinding loop)",
    }

    if args.write_observed:
        with vec_path.open("w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")

    report = {
        "tvs_id": "TVS-000050",
        "task_id": "TASK-038028",
        "verified_blobs": actual_blobs,
        "summary": stats,
        "grind_exhaustion_and_65535_loop_bound": exhaust_report,
    }
    res_path = here / "results.json"
    res_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
