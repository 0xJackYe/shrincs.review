#!/usr/bin/env python3
"""Verify three defects in SHRINCS/libshrincs@8d3798fe test/spec KAT harness:
1. test/spec/harness.v Ltac run omits shrincs_sf_sign from cbv delta (breaking HB.lock sha256.unlock).
2. test/spec/kat_to_v.awk shrincs_sf_consume rejects non-final transitions and refusals.
3. test/spec/kat_to_v.awk shrincs_keygen rejects output = none refusals.

Usage:
  python3 verify_spec_kat_harness.py /path/to/libshrincs-full
"""

import argparse
import hashlib
import re
import subprocess
import tempfile
from pathlib import Path

EXPECTED_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"
EXPECTED_BLOBS = {
    "proof/spec.v": "720ac3c13c19e078a6d648536f3113fff2d744ad",
    "proof/schemes.v": "aace82b5f5212531a8e1a7fa1ea01a98eb7cc055",
    "proof/README.md": "f41c533359aefb4d3be8c263e4f74f9303c15daf",
    "test/spec/harness.v": "6a4484c5a9f0d4607ff99310e29cc7c98b6dfec0",
    "test/spec/kat_to_v.awk": "5944966772b4469b60b4d47fede5d7e38323daf9",
    "test/spec/gen_fxmss_vectors.py": "a4d10736c2732224f0971a7fff8bc77b178d1ac6",
    "test/spec/gen_shrincs_vectors.py": "4add6ec45dc031735a669c232fcb6cd5a51089fe",
    "test/spec/vectors/fxmss.kat": "f5331fef8a95ad7a7d7aae534e55892aa1315f56",
    "test/spec/vectors/shrincs.kat": "2806c3ffb9defb77ea43a3f8112da75e649baad4",
    "test/spec/test.sh": "79df7aa9ea1352e3d7d529f2b4e5e1c0167b33dc",
}


def git_blob_sha1(path: Path) -> str:
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def strip_rocq_comments(src: str) -> str:
    out = []
    depth = 0
    i = 0
    n = len(src)
    while i < n:
        if i + 1 < n and src[i : i + 2] == "(*":
            depth += 1
            i += 2
        elif i + 1 < n and src[i : i + 2] == "*)" and depth > 0:
            depth -= 1
            i += 2
        elif depth == 0:
            out.append(src[i])
            i += 1
        else:
            if src[i] == "\n":
                out.append("\n")
            i += 1
    return "".join(out)


def parse_kat_cases(kat_text: str) -> list[dict[str, str]]:
    cases = []
    cur: dict[str, str] = {}
    for raw in kat_text.splitlines():
        line = raw.strip()
        if not line:
            if cur:
                cases.append(cur)
                cur = {}
            continue
        if line.startswith("#"):
            continue
        if " = " in line:
            k, v = line.split(" = ", 1)
            cur[k] = v
    if cur:
        cases.append(cur)
    return cases


def run_awk(awk_path: Path, kat_content: str) -> tuple[int, str, str, str]:
    with tempfile.TemporaryDirectory(prefix="kat_check_") as td:
        kat_file = Path(td) / "probe.kat"
        out_dir = Path(td) / "out"
        out_dir.mkdir()
        kat_file.write_text(kat_content, encoding="utf-8")
        proc = subprocess.run(
            ["awk", "-v", f"out={out_dir}", "-f", str(awk_path), str(kat_file)],
            capture_output=True,
            text=True,
        )
        gen = ""
        c1 = out_dir / "case_001.v"
        if c1.exists():
            gen = c1.read_text(encoding="utf-8")
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip(), gen


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="Path to SHRINCS/libshrincs checkout at 8d3798fe")
    args = parser.parse_args()
    repo: Path = args.repo

    if (repo / ".git").exists():
        head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
        assert head == EXPECTED_COMMIT, f"HEAD mismatch: {head} != {EXPECTED_COMMIT}"
        print(f"[PASS] git HEAD == {head}")
    for rel, expected_sha in EXPECTED_BLOBS.items():
        actual_sha = git_blob_sha1(repo / rel)
        assert actual_sha == expected_sha, f"Blob mismatch for {rel}: {actual_sha} != {expected_sha}"
    print(f"[PASS] All {len(EXPECTED_BLOBS)} pinned/cited file git blob SHA-1s verified.")

    spec_clean = strip_rocq_comments((repo / "proof/spec.v").read_text(encoding="utf-8"))
    harness_clean = strip_rocq_comments((repo / "test/spec/harness.v").read_text(encoding="utf-8"))
    kat_awk = (repo / "test/spec/kat_to_v.awk").read_text(encoding="utf-8")

    delta_match = re.search(r"cbv delta \[(.*?)\]", harness_clean, re.S)
    assert delta_match, "Could not locate cbv delta [...] in test/spec/harness.v"
    delta_set = set(delta_match.group(1).split())
    kat_funcs = sorted(set(re.findall(r'f == "([^"]+)"', kat_awk)))

    def_pat = re.compile(
        r"(?:^|\n)(?:HB\.lock\s+)?(Definition|Fixpoint)\s+([A-Za-z0-9_]+)\b(.*?)\.\s*(?=\n|$)",
        re.S,
    )
    defs: dict[str, tuple[int, str, str]] = {}
    for m in def_pat.finditer(spec_clean):
        line = spec_clean[: m.start()].count("\n") + 1
        defs[m.group(2)] = (line, m.group(1), m.group(3))

    assert "sha256" in defs
    assert "HB.lock Definition sha256" in spec_clean

    all_names = set(defs.keys())
    calls: dict[str, set[str]] = {}
    for name, (_, _, body) in defs.items():
        rhs = body.split(":=", 1)[1] if ":=" in body else body
        calls[name] = (set(re.findall(r"\b[A-Za-z0-9_]+\b", rhs)) & all_names) - {name}

    reaches_sha = {"sha256"}
    changed = True
    while changed:
        changed = False
        for k, cs in calls.items():
            if k not in reaches_sha and (cs & reaches_sha):
                reaches_sha.add(k)
                changed = True

    kat_sha_funcs = sorted(f for f in kat_funcs if f in reaches_sha)
    missing_from_delta = sorted(f for f in kat_sha_funcs if f not in delta_set)
    print(
        f"[INFO] proof/spec.v defs={len(defs)}, transitive sha256 callers={len(reaches_sha) - 1}, "
        f"kat_to_v.awk sha256 callers={len(kat_sha_funcs)}, harness.v cbv delta count={len(delta_set)}"
    )
    assert missing_from_delta == ["shrincs_sf_sign"], f"Unexpected missing set: {missing_from_delta}"
    print(
        f"[PASS] Defect 1 confirmed: shrincs_sf_sign is the SOLE kat_to_v.awk sha256-caller omitted "
        f"from harness.v cbv delta ({len(kat_sha_funcs) - 1}/{len(kat_sha_funcs)} present)."
    )

    fxmss_cases = parse_kat_cases((repo / "test/spec/vectors/fxmss.kat").read_text(encoding="utf-8"))
    shrincs_cases = parse_kat_cases((repo / "test/spec/vectors/shrincs.kat").read_text(encoding="utf-8"))
    assert len(fxmss_cases) == 24 and len(shrincs_cases) == 33

    sf_sign_cases = [c for c in fxmss_cases if c["function"] == "shrincs_sf_sign"]
    assert len(sf_sign_cases) == 3 and all(c["output"] == "none" for c in sf_sign_cases)
    sf_consume_cases = [c for c in fxmss_cases if c["function"] == "shrincs_sf_consume"]
    assert len(sf_consume_cases) == 4 and all(c["output"].startswith("none : ") for c in sf_consume_cases)
    keygen_cases = [c for c in shrincs_cases if c["function"] == "shrincs_keygen"]
    assert len(keygen_cases) == 0
    print(
        "[PASS] Committed KAT census: fxmss.kat has 3 shrincs_sf_sign (all output=none) and "
        "4 shrincs_sf_consume (all output=none : ...); shrincs.kat has 0 shrincs_keygen."
    )

    awk_path = repo / "test/spec/kat_to_v.awk"
    row2_verify = fxmss_cases[0]
    row2_seckey = sf_sign_cases[0]["seckey"]
    assert row2_verify["function"] == "shrincs_sf_verify" and row2_verify["output"] == "1"
    sk_bytes = bytes.fromhex(row2_seckey)
    assert (sk_bytes[32:64] + sk_bytes[66:82]).hex() == row2_verify["pubkey"]

    pos_sf_sign_kat = (
        "function = shrincs_sf_sign\n"
        f"message = {row2_verify['message']}\n"
        f"ctx = {row2_verify['ctx']}\n"
        f"seckey = {row2_seckey}\n"
        "state = 0\n"
        f"output = {row2_verify['signature']}\n"
    )
    rc, out, err, gen = run_awk(awk_path, pos_sf_sign_kat)
    assert rc == 0 and out == "1", f"Expected awk exit 0 on positive shrincs_sf_sign, got rc={rc} err={err}"
    assert "omap bytes_of (shrincs_sf_sign " in gen and "Proof. run. Qed." in gen
    assert "shrincs_sf_sign" not in delta_set
    print(
        "[PASS] Defect 1b live gawk: positive shrincs_sf_sign KAT translates cleanly (exit 0) and "
        "emits `Proof. run. Qed.` calling `shrincs_sf_sign`, which `Ltac run` never unfolds before "
        "`rewrite ?sha256.unlock`."
    )

    for label, kat_text, expected_substr in [
        (
            "non-final U1 state=0",
            "function = shrincs_sf_consume\nstructure = 0001\nstate = 0\noutput = 1 : 1 : 254\n",
            "not a final consumption result: 1 : 1 : 254",
        ),
        (
            "non-final B1 state=0",
            "function = shrincs_sf_consume\nstructure = 0101\nstate = 0\noutput = 1 : 0 : 254\n",
            "not a final consumption result: 1 : 0 : 254",
        ),
        (
            "refusal U1 state=none",
            "function = shrincs_sf_consume\nstructure = 0001\nstate = none\noutput = none : none\n",
            "not a final consumption result: none : none",
        ),
    ]:
        rc, out, err, gen = run_awk(awk_path, kat_text)
        assert rc == 1 and expected_substr in err, f"Expected exit 1 ({expected_substr}) for {label}, got rc={rc} err={err}"
        print(f"[PASS] Defect 2 live gawk ({label}): rejected with exit 1 (`{err}`).")

    ctrl_consume = "function = shrincs_sf_consume\nstructure = 0001\nstate = 1\noutput = none : 0 : 254\n"
    rc, out, err, gen = run_awk(awk_path, ctrl_consume)
    assert rc == 0 and "== (None, Some (wrepr U64 Z0, wrepr U8 (Zpos 254%positive)))" in gen
    print("[PASS] Defect 2 control (final-leaf U1 state=1): accepted (exit 0), hardcoded `(None, Some (...))` RHS emitted.")

    keygen_refusal = (
        "function = shrincs_keygen\n"
        f"seed = {'00' * 48}\n"
        "sf_structure = 0201\n"
        "output = none\n"
    )
    rc, out, err, gen = run_awk(awk_path, keygen_refusal)
    assert rc == 1 and "not an 82-byte secret and 48-byte public key pair: none" in err
    print(f"[PASS] Defect 3 live gawk (shrincs_keygen refusal shape=0x02): rejected with exit 1 (`{err}`).")

    keygen_pos = (
        "function = shrincs_keygen\n"
        f"seed = {'00' * 48}\n"
        "sf_structure = 0001\n"
        f"output = {'11' * 82} : {'22' * 48}\n"
    )
    rc, out, err, gen = run_awk(awk_path, keygen_pos)
    assert rc == 0 and "omap keypair_bytes_of (shrincs_keygen " in gen and "== Some (" in gen
    print("[PASS] Defect 3 control (positive shrincs_keygen pair): accepted (exit 0), hardcoded `== Some (...)` RHS emitted.")

    print("\nALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
