"""Rebuild this one study with Python 3.10+ and stock Lean 4.33.1."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def verify_manifest():
    expected_names = ["SparseSnapshot.lean","arithmetic.py","snapshot.py","cases.py",
                      "restore.py","rebuild.py","reference.c","sweep.c","verify.py",
                      "README.md","axioms.txt"]
    manifest = (HERE/"SHA256SUMS").read_text().splitlines()
    assert [row.split("  ", 1)[1] for row in manifest] == expected_names
    for row in manifest:
        expected, name = row.split("  ", 1)
        assert name == Path(name).name
        assert sha256((HERE/name).read_bytes()).hexdigest() == expected, name


def replay(binary_dir):
    env = os.environ.copy()
    for var in ("LEAN_PATH", "LEAN_SRC_PATH", "LEAN_SYSROOT"):
        env.pop(var, None)
    env["LEAN_PATH"] = "."
    if binary_dir:
        env["PATH"] = str(binary_dir.resolve()) + os.pathsep + env["PATH"]

    def tool(name, *args):
        exe = shutil.which(name, path=env["PATH"])
        if not exe:
            raise SystemExit(f"Please provide {name} from Lean 4.33.1 with --bin")
        r = subprocess.run([exe, *args], env=env, cwd=dest,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if r.returncode:
            print(r.stdout, file=sys.stderr)
            r.check_returncode()
        return r.stdout

    with TemporaryDirectory(prefix="snapshot-proof-") as name:
        dest = Path(name)
        version = tool("lean", "--version")
        assert "version 4.33.1," in version
        print(version.strip(), flush=True)
        code = (HERE/"SparseSnapshot.lean").read_bytes()
        names = []
        current = ""
        for line in code.decode("utf-8").splitlines():
            if line.startswith("namespace "):
                current = line.split()[1]
            if line.startswith("theorem "):
                names.append(current+"."+line.split()[1])
        assert len(names)==len(set(names))==118
        assert len(names)==len(re.findall(r"(?m)^\s*(?:theorem|lemma) ",code.decode()))
        assert not re.search(r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by|extern|"
                             r"initialize|run_meta|run_cmd)\b", code.decode("utf-8"))
        (dest/"SparseSnapshot.lean").write_bytes(code)
        flags = ("-j2", "-M4096", "-DwarningAsError=true")
        tool("lean", *flags, "-o", "SparseSnapshot.olean", "SparseSnapshot.lean")
        inspector = "import SparseSnapshot\n" + "".join(
            "#print axioms " + n + "\n" for n in names)
        (dest/"Inspect.lean").write_text(inspector, encoding="utf-8")
        receipt = tool("lean", *flags, "Inspect.lean")
        assert receipt == (HERE/"axioms.txt").read_text()
        lines = receipt.splitlines()
        assert len(lines) == len(names)
        for line, n in zip(lines, names, strict=True):
            assert line.startswith("'"+n+"' ")
            if line.endswith("does not depend on any axioms"):
                continue
            m = re.search(r"depends on axioms: \[(.+)\]$", line)
            assert m and set(m[1].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
        print(len(names), "declarations checked. Starting kernel replay.", flush=True)
        log = tool("leanchecker", "--fresh", "-v", "SparseSnapshot")
        assert "replaying SparseSnapshot with --fresh" in log
        print("Fresh replay passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--bin", type=Path)
    parser.add_argument("--full",action="store_true",help="Include the large cases and path checks")
    parser.add_argument("--binary",action="append",type=Path,default=[],
                        help="Compare an already compiled copy of reference.c")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use Python with assertions enabled")
    verify_manifest()

    def run(script,*extra):
        subprocess.run([sys.executable,"-IB",str(HERE/script),*extra],check=True,cwd=HERE)

    run("arithmetic.py")
    with TemporaryDirectory(prefix="snapshot-tables-") as tmp:
        cases = Path(tmp)/"cases.json"
        roots = Path(tmp)/"rebuild.json"
        flags = [item for exe in args.binary for item in ("--binary",str(exe.resolve()))]
        run("cases.py","--save",str(cases),*flags,*([] if args.full else ["--quick"]))
        if args.full:
            assert sha256(cases.read_bytes()).hexdigest() == (
                "2322ab87c235dc32b517dc8f315c4b3904719f42bbb67889d91b9879f995abee")
            run("rebuild.py","--full","--save",str(roots))
            assert sha256(roots.read_bytes()).hexdigest() == (
                "e9629206ab6977fedf6f225a6feaac04d92a7b5f2ed9464f78104ce636a2db83")
        else:
            run("rebuild.py")
    if args.replay:
        replay(args.bin)
