"""Check the mathematical examples. The earlier byte format is optional."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
FILES=[
    "DirectUpdate.lean",
    "axioms.txt",
    "adapter.py",
    "compare.py",
    "shifts.py",
    "transfer.py",
    "test_shifts.py",
    "test_transfer.py",
    "verify.py",
    "README.md"
]
REFERENCE={
    "machine.py": "abbbfb9d04152a5a2671f426b918af2ad08b8c0a8b1acb70fcd5017900b68ca4",
    "mixes.py": "68cbccd07ae99409b58d771ad71e5466602d0b13ca51d82890724f4eebdd83bd",
    "ranks.py": "ff7592b990604ff24ab3ba07bec36a002cdde6c0a6d2f3f59a802d02a3a2c778",
    "trials.py": "ee36048ef724ec322d798370ce840127e8dc9fabbba3ba007fba4eaff1ce3e98"
}


def verify_manifest():
    lines=(HERE/"SHA256SUMS").read_text().splitlines()
    assert [s.split("  ",1)[1] for s in lines]==FILES
    for line,name in zip(lines,FILES,strict=True):
        assert sha256((HERE/name).read_bytes()).hexdigest()==line.split("  ",1)[0]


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

    with TemporaryDirectory(prefix="direct-proof-") as name:
        dest = Path(name)
        version = tool("lean", "--version")
        assert "version 4.33.1," in version
        print(version.strip(), flush=True)
        code = (HERE/"DirectUpdate.lean").read_bytes()
        names = []
        current = ""
        for line in code.decode("utf-8").splitlines():
            if line.startswith("namespace "):
                current = line.split()[1]
            if line.startswith("theorem "):
                names.append(current+"."+line.split()[1])
        assert len(names)==len(set(names))==92
        assert len(names)==len(re.findall(r"(?m)^\s*(?:theorem|lemma) ",code.decode()))
        assert not re.search(r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by|extern|"
                             r"initialize|run_meta|run_cmd)\b", code.decode("utf-8"))
        (dest/"DirectUpdate.lean").write_bytes(code)
        flags = ("-j2", "-M4096", "-DwarningAsError=true")
        tool("lean", *flags, "-o", "DirectUpdate.olean", "DirectUpdate.lean")
        inspector = "import DirectUpdate\n" + "".join(
            "#print axioms " + n + "\n" for n in names)
        (dest/"Inspect.lean").write_text(inspector, encoding="utf-8")
        receipt = tool("lean", *flags, "Inspect.lean")
        assert receipt == (HERE/"axioms.txt").read_text()
        lines = receipt.splitlines()
        assert len(lines) == len(names)
        assert sum('does not depend on any axioms' in line for line in lines)==2
        for line, n in zip(lines, names, strict=True):
            assert line.startswith("'"+n+"' ")
            if line.endswith("does not depend on any axioms"):
                continue
            m = re.search(r"depends on axioms: \[(.+)\]$", line)
            assert m and set(m[1].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
        print(len(names), "declarations checked. Starting kernel replay.", flush=True)
        log = tool("leanchecker", "--fresh", "-v", "DirectUpdate")
        assert "replaying DirectUpdate with --fresh" in log
        print("Fresh replay passed.")


def examples():
    sys.path.insert(0,str(HERE))
    from transfer import Transfer
    from shifts import marker,mixed,run_sum,recover
    small=Transfer(lambda q:1+q,lambda q:8+q,
                   lambda z:min(4,max(0,z-1)),lambda z:min(4,max(0,z-8)),2,2)
    assert small.plan(2)==0
    assert [small.read(z,0) for z in (3,11,10)]==[(3,10,2),(3,10,1),(3,10,0)]
    x=bytes([2,2,8,8,2])
    assert marker(x,1)==(1,1,1)
    z=mixed(x,1,4)
    assert run_sum(z+bytes(1))==8
    assert list(recover(z,(1,1,1)))==[2,0,2,8,8,2]
    print("Both worked examples passed.",flush=True)


def compare(args):
    with TemporaryDirectory(prefix="direct-comparison-") as tmp:
        root=Path(tmp)
        for name,digest in REFERENCE.items():
            raw=(args.base/name).read_bytes()
            if sha256(raw).hexdigest()!=digest:
                raise ValueError("Reference differs: "+name)
            (root/name).write_bytes(raw)
        for name in ("adapter.py","compare.py","shifts.py","transfer.py"):
            (root/name).write_bytes((HERE/name).read_bytes())
        extra=["--full"] if args.full else []
        if args.save:
            extra+=["--save",str(args.save.resolve())]
        for p in dict.fromkeys(args.page or [512,1024,2048,4096]):
            subprocess.run([sys.executable,"-IB","compare.py",str(p),*extra],
                           cwd=root,check=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay",action="store_true")
    parser.add_argument("--bin",type=Path)
    parser.add_argument("--base",type=Path,help="FND-024950 evidence directory")
    parser.add_argument("--full",action="store_true",help="Include all large cases")
    parser.add_argument("--save",type=Path,help="Existing directory for new JSON files")
    parser.add_argument("--page",type=int,action="append",choices=(512,1024,2048,4096))
    parser.add_argument("--brief",action="store_true",help="Skip the two exhaustive list tests")
    args=parser.parse_args()
    if not __debug__:
        parser.error("Use Python with assertions enabled")
    if (args.full or args.page or args.save) and not args.base:
        parser.error("Supply --base for byte comparisons")
    if args.save and not args.save.is_dir():
        parser.error("Supply an existing output directory")
    verify_manifest()
    examples()
    if not args.brief:
        for name in ("test_transfer.py","test_shifts.py"):
            subprocess.run([sys.executable,"-IB",str(HERE/name)],cwd=HERE,check=True)
    if args.base:
        compare(args)
    if args.replay:
        replay(args.bin)
    print("Requested checks passed.")
