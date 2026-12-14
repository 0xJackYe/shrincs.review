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
    expected_names = ["AtomicSnapshot.lean","axioms.txt","direct.py","history.py","machine.py","mixes.py",
                      "ranks.py","testmix.py","trials.py","verify.py","README.md"]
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
        code = (HERE/"AtomicSnapshot.lean").read_bytes()
        names = []
        current = ""
        for line in code.decode("utf-8").splitlines():
            if line.startswith("namespace "):
                current = line.split()[1]
            if line.startswith("theorem "):
                names.append(current+"."+line.split()[1])
        assert len(names)==len(set(names))==201
        assert len(names)==len(re.findall(r"(?m)^\s*(?:theorem|lemma) ",code.decode()))
        assert not re.search(r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by|extern|"
                             r"initialize|run_meta|run_cmd)\b", code.decode("utf-8"))
        (dest/"AtomicSnapshot.lean").write_bytes(code)
        flags = ("-j2", "-M4096", "-DwarningAsError=true")
        tool("lean", *flags, "-o", "AtomicSnapshot.olean", "AtomicSnapshot.lean")
        inspector = "import AtomicSnapshot\n" + "".join(
            "#print axioms " + n + "\n" for n in names)
        (dest/"Inspect.lean").write_text(inspector, encoding="utf-8")
        receipt = tool("lean", *flags, "Inspect.lean")
        assert receipt == (HERE/"axioms.txt").read_text()
        lines = receipt.splitlines()
        assert len(lines) == len(names)
        assert sum('does not depend on any axioms' in line for line in lines)==19
        for line, n in zip(lines, names, strict=True):
            assert line.startswith("'"+n+"' ")
            if line.endswith("does not depend on any axioms"):
                continue
            m = re.search(r"depends on axioms: \[(.+)\]$", line)
            assert m and set(m[1].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
        print(len(names), "declarations checked. Starting kernel replay.", flush=True)
        log = tool("leanchecker", "--fresh", "-v", "AtomicSnapshot")
        assert "replaying AtomicSnapshot with --fresh" in log
        print("Fresh replay passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--bin", type=Path)
    parser.add_argument("--full",action="store_true",help="Include all large traces")
    parser.add_argument("--page",action="append",type=int,choices=(512,1024,2048,4096),
                        help="Limit the selected sizes in trials.py. Repeat as needed.")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use Python with assertions enabled")
    verify_manifest()

    def run(script,*extra):
        subprocess.run([sys.executable,"-IB",str(HERE/script),*extra],check=True,cwd=HERE)

    # Check both sides of the capacity threshold by exact direct binomials.
    from math import comb
    u,k=2**32,19268
    assert comb(u,k).bit_length()==370107
    assert comb(u,k+1)*(k+1)*255 * 256**k > 2**524290
    assert (256**65537-1)//255 < 2**524289
    print("Exact counts checked.",flush=True)
    run("direct.py")
    run("testmix.py")
    run("history.py")
    expected = {
        512: "29daf2ad3bcc87ddccbd8af4681f93351eedca6d61e810a570c4a5075cfc3d1e",
        1024: "133ff31661de0dc1a91c219d9f7b6740a853ec5c7405671499140658649b9072",
        2048: "00158bcbd00ed7254b36ed246bd7ec2b98c46e32fe0eccbc78280767a6bad0ee",
        4096: "ecc763f55129dc5a35f7ab79f2047336419071f81eb32b878fc1afce18f8e7fe",
    }
    with TemporaryDirectory(prefix="snapshot-check-") as tmp:
        for p in dict.fromkeys(args.page or expected):
            path = Path(tmp)/f"{p}.json"
            run("trials.py","--page",str(p),"--save",str(path),*(["--full"] if args.full else []))
            if args.full:
                assert sha256(path.read_bytes()).hexdigest()==expected[p]
    if args.replay:
        replay(args.bin)
