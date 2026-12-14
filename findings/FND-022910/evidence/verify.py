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
    for row in (HERE/"SHA256SUMS").read_text().splitlines():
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

    with TemporaryDirectory(prefix="level-check-") as name:
        dest = Path(name)
        version = tool("lean", "--version")
        assert "version 4.33.1," in version
        print(version.strip(), flush=True)
        code = (HERE/"SparseLevels.lean").read_bytes()
        names = re.findall(r"(?m)^(?:private )?theorem (\w+)", code.decode("utf-8"))
        assert len(names) == len(set(names)) == 80
        assert not re.search(r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by|extern|"
                             r"initialize|run_meta|run_cmd)\b", code.decode("utf-8"))
        (dest/"SparseLevels.lean").write_bytes(code)
        flags = ("-j2", "-M4096", "-DwarningAsError=true")
        tool("lean", *flags, "-o", "SparseLevels.olean", "SparseLevels.lean")
        title = "end WholeLevels"
        extra = "".join("#print axioms " + n + "\n" for n in names)
        inspector = code.decode("utf-8").replace(title, extra+title)
        (dest/"Receipt.lean").write_text(inspector, encoding="utf-8")
        receipt = tool("lean", *flags, "Receipt.lean")
        assert receipt == (HERE/"axioms.txt").read_text()
        lines = receipt.splitlines()
        assert len(lines) == len(names)
        for line, n in zip(lines, names, strict=True):
            assert line.startswith("'WholeLevels."+n+"' ") or \
                line.startswith("'_private.Receipt.0.WholeLevels."+n+"' ")
            if line.endswith("does not depend on any axioms"):
                continue
            m = re.search(r"depends on axioms: \[(.+)\]$", line)
            assert m and set(m[1].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
        print(len(names), "declarations checked. Starting kernel replay.", flush=True)
        log = tool("leanchecker", "--fresh", "-v", "SparseLevels")
        assert "replaying SparseLevels with --fresh" in log
        print("Fresh replay passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--bin", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use Python with assertions enabled")
    verify_manifest()
    subprocess.run([sys.executable, "-IB", str(HERE/"check.py")], check=True, cwd=HERE)
    if args.replay:
        replay(args.bin)
