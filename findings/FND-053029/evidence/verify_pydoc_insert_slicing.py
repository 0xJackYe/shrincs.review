#!/usr/bin/env python3
"""Verify line-slicing omissions in SHRINCS/shrincs-bip@aba7b302 tools/pydoc_insert.py:
1. One-line def with docstring loses BOTH signature and body (emits empty ```py block).
2. Multi-line def with semicolon statement on docstring line silently drops that statement.
3. One-line library_wrappers def (sha256) without docstring loses its signature.
All three run cleanly through tools/pydoc_insert.py and pass tools/pre-commit (exit 0).

Usage:
  python3 verify_pydoc_insert_slicing.py /path/to/shrincs-bip
"""

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EXPECTED_COMMIT = "aba7b302fbd97059a52f06c3feb2acde9d3f56e0"
EXPECTED_BLOBS = {
    "tools/pydoc_insert.py": "78fdf4d698f7ee45ad49d9829e5e59ee345be67c",
    "tools/pre-commit": "1ae171a555d70b9159fc346019b607dd4167da10",
    "SHRINCS.md": "63d6e69c432cb5bc8dff6589069e332be7ff48c8",
    "impl/shrincs.py": "414ed01cf03ab909cc4c3e1e248b890a33d9b04b",
}


def git_blob_sha1(path: Path) -> str:
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def extract_doc_block(md: str, func_name: str) -> str:
    m = re.search(
        rf"<!-- DOC START {re.escape(func_name)} -->\n(.*?)<!-- DOC END {re.escape(func_name)} -->",
        md,
        re.S,
    )
    assert m, f"DOC block for {func_name} not found"
    return m.group(1)


def extract_py_fence(block: str) -> str:
    m = re.search(r"```py\n(.*?)\n```", block, re.S)
    assert m, f"py fence not found in block:\n{block}"
    return m.group(1)


def copy_repo(src: Path, dst: Path) -> None:
    shutil.copytree(src, dst, symlinks=True)


def run_pydoc_and_precommit(work: Path, mutate_fn) -> str:
    impl = work / "impl/shrincs.py"
    orig = impl.read_text(encoding="utf-8")
    mutated = mutate_fn(orig)
    assert mutated != orig, "Mutation did not alter impl/shrincs.py"
    impl.write_text(mutated, encoding="utf-8")

    # Confirm valid Python AST and compile
    compile(mutated, "impl/shrincs.py", "exec")

    # Run real tools/pydoc_insert.py (non-dry-run, matching `make template`)
    proc = subprocess.run([sys.executable, "-m", "tools.pydoc_insert"], cwd=work, capture_output=True, text=True)
    assert proc.returncode == 0, f"pydoc_insert failed: {proc.stderr}"

    # Stage impl/shrincs.py and SHRINCS.md and run shipped tools/pre-commit hook
    subprocess.run(["git", "add", "impl/shrincs.py", "SHRINCS.md"], cwd=work, check=True)
    hook = subprocess.run(["bash", "tools/pre-commit"], cwd=work, capture_output=True, text=True)
    assert hook.returncode == 0, f"pre-commit unexpectedly failed: {hook.stdout}\n{hook.stderr}"
    return (work / "SHRINCS.md").read_text(encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="Path to SHRINCS/shrincs-bip checkout at aba7b302")
    args = parser.parse_args()
    repo: Path = args.repo

    if (repo / ".git").exists():
        head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
        assert head == EXPECTED_COMMIT, f"HEAD mismatch: {head} != {EXPECTED_COMMIT}"
        print(f"[PASS] git HEAD == {head}")
    for rel, expected_sha in EXPECTED_BLOBS.items():
        actual_sha = git_blob_sha1(repo / rel)
        assert actual_sha == expected_sha, f"Blob mismatch for {rel}: {actual_sha} != {expected_sha}"
    print(f"[PASS] All {len(EXPECTED_BLOBS)} pinned file git blob SHA-1s verified.")

    xor_pattern = re.compile(
        r"def xor\(s1: bytes, s2: bytes\) -> bytes:\n.*?return bytes\(\(b1 \^ b2 for \(b1, b2\) in zip\(s1, s2\)\)\)",
        re.S,
    )
    sha256_pattern = re.compile(
        r"def sha256\(message: Bytes\[:2\*\*61 - 1\]\) -> Bytes\[32\]:\n.*?return hashlib\.sha256\(bytes\(message\)\)\.digest\(\)",
        re.S,
    )

    with tempfile.TemporaryDirectory(prefix="pydoc_verify_") as td:
        td_path = Path(td)

        # Case 1: One-line def WITH docstring -> signature AND body both lost (empty ```py block)
        w1 = td_path / "case1"
        copy_repo(repo, w1)
        md1 = run_pydoc_and_precommit(
            w1,
            lambda s: xor_pattern.sub(
                'def xor(s1: bytes, s2: bytes) -> bytes: """Requires `len(s1) == len(s2)`."""; assert len(s1) == len(s2); return bytes((b1 ^ b2 for (b1, b2) in zip(s1, s2)))',
                s,
                count=1,
            ),
        )
        blk1 = extract_doc_block(md1, "xor")
        code1 = extract_py_fence(blk1)
        assert "Requires `len(s1) == len(s2)`." in blk1
        assert code1 == "", f"Expected empty code block, got: {code1!r}"
        print("[PASS] Case 1 (one-line def + docstring): docstring preserved, ```py block is completely EMPTY (signature + body lost), tools/pre-commit exits 0.")

        # Case 2: Multi-line def with statement on docstring line -> first statement silently dropped
        w2 = td_path / "case2"
        copy_repo(repo, w2)
        md2 = run_pydoc_and_precommit(
            w2,
            lambda s: xor_pattern.sub(
                'def xor(s1: bytes, s2: bytes) -> bytes:\n  """Requires `len(s1) == len(s2)`."""; assert len(s1) == len(s2)\n  return bytes((b1 ^ b2 for (b1, b2) in zip(s1, s2)))',
                s,
                count=1,
            ),
        )
        code2 = extract_py_fence(extract_doc_block(md2, "xor"))
        assert "def xor(s1: bytes, s2: bytes) -> bytes:" in code2
        assert "return bytes" in code2
        assert "assert len(s1) == len(s2)" not in code2, f"Expected assert to be dropped, got: {code2!r}"
        print("[PASS] Case 2 (multi-line def + `; assert` on docstring line): `assert len(s1) == len(s2)` silently dropped from SHRINCS.md, tools/pre-commit exits 0.")

        # Case 3: One-line library_wrappers def (sha256) WITHOUT docstring -> signature lost
        w3 = td_path / "case3"
        copy_repo(repo, w3)
        md3 = run_pydoc_and_precommit(
            w3,
            lambda s: sha256_pattern.sub(
                "def sha256(message: Bytes[:2**61 - 1]) -> Bytes[32]: return hashlib.sha256(bytes(message)).digest()",
                s,
                count=1,
            ),
        )
        code3 = extract_py_fence(extract_doc_block(md3, "sha256"))
        assert code3 == "", f"Expected empty sha256 signature block, got: {code3!r}"
        print("[PASS] Case 3 (one-line library_wrappers def `sha256` without docstring): signature block is completely EMPTY, tools/pre-commit exits 0.")

        # Control: One-line non-wrapper def WITHOUT docstring preserves signature + body
        w4 = td_path / "ctrl"
        copy_repo(repo, w4)
        md4 = run_pydoc_and_precommit(
            w4,
            lambda s: xor_pattern.sub(
                "def xor(s1: bytes, s2: bytes) -> bytes: assert len(s1) == len(s2); return bytes((b1 ^ b2 for (b1, b2) in zip(s1, s2)))",
                s,
                count=1,
            ),
        )
        code4 = extract_py_fence(extract_doc_block(md4, "xor"))
        assert "def xor(s1: bytes, s2: bytes) -> bytes: assert len(s1) == len(s2);" in code4
        print("[PASS] Control (one-line def without docstring): full signature and body preserved in SHRINCS.md.")

    print("\nALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
