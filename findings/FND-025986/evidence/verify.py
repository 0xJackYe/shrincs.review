"""Check the synthetic batch-opening model without downloads."""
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
    "BatchOpen.lean",
    "axioms.txt",
    "sizes.py",
    "codec.py",
    "paths.py",
    "count.py",
    "envelope.py",
    "opening.h",
    "opening.c",
    "run.c",
    "cases.py",
    "shapes.py",
    "verify.py",
    "README.md"
]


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

    with TemporaryDirectory(prefix="batch-proof-") as name:
        dest = Path(name)
        version = tool("lean", "--version")
        assert "version 4.33.1," in version
        print(version.strip(), flush=True)
        code = (HERE/"BatchOpen.lean").read_bytes()
        names = []
        current = ""
        for line in code.decode("utf-8").splitlines():
            if line.startswith("namespace "):
                current = line.split()[1]
            if line.startswith("theorem "):
                names.append(current+"."+line.split()[1])
        assert len(names)==len(set(names))==162
        assert len(names)==len(re.findall(r"(?m)^\s*(?:theorem|lemma) ",code.decode()))
        assert not re.search(r"\b(sorry|admit|sorryAx|axiom|native_decide|unsafe|implemented_by|extern|"
                             r"initialize|run_meta|run_cmd)\b", code.decode("utf-8"))
        (dest/"BatchOpen.lean").write_bytes(code)
        flags = ("-j2", "-M4096", "-DwarningAsError=true")
        tool("lean", *flags, "-o", "BatchOpen.olean", "BatchOpen.lean")
        inspector = "import BatchOpen\n" + "".join(
            "#print axioms " + n + "\n" for n in names)
        (dest/"Inspect.lean").write_text(inspector, encoding="utf-8")
        receipt = tool("lean", *flags, "Inspect.lean")
        assert receipt == (HERE/"axioms.txt").read_text()
        lines = receipt.splitlines()
        assert len(lines) == len(names)
        assert sum('does not depend on any axioms' in line for line in lines)==5
        for line, n in zip(lines, names, strict=True):
            assert line.startswith("'"+n+"' ")
            if line.endswith("does not depend on any axioms"):
                continue
            m = re.search(r"depends on axioms: \[(.+)\]$", line)
            assert m and set(m[1].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
        print(len(names), "declarations checked. Starting kernel replay.", flush=True)
        log = tool("leanchecker", "--fresh", "-v", "BatchOpen")
        assert "replaying BatchOpen with --fresh" in log
        print("Fresh replay passed.")


def examples():
    sys.path.insert(0,str(HERE))
    from codec import encode,decode
    from sizes import frontier,bits,plan
    from paths import gaps,host,read,spread
    from envelope import envelopes,metrics
    from count import exact
    assert list((b,h) for k,_,b,h in exact(32,27) if k==1)==[(33,34)]
    fields = [(False,0)]*32+[(True,1)]+[(True,0)]*26
    data = encode(fields)
    assert data == bytes([4])+bytes(32)+bytes([64])
    assert decode([k for k,_ in fields],data)==fields
    print("One relative root",data.hex(),flush=True)
    root,fields = host([0],{31:256})
    data = encode(fields)
    assert data.hex()=="bc0000000fff80"
    assert read([0],data)==root
    print("One label",data.hex(),root.hex(),flush=True)
    f = frontier(64)
    assert f==1344 and bits(f,64)==367
    assert gaps(spread(64))==1344 and gaps(list(range(64)))==21
    assert plan(2048,1344,0,64)==(2095,6,17)
    assert next(row for row in envelopes(2048,f) if row[0]==64)==(64,2094,2095)
    assert metrics(64,f,64)==(45120,4328,2472)
    print("64 packets and budget 64. Minimum 2094, maximum frame 2095.",flush=True)
    selected = spread(64)
    values = {j*1048573 % (1<<32):1+j%256 for j in range(1500)}
    values[32*selected[-1]+31] = 256
    root,fields = host(selected,values)
    a = encode(fields)
    assert len(values)==1501 and len(a)==5444 and read(selected,a)==root
    assert sum(k and bool(v) for k,v in fields)==167
    assert sum(not k and bool(v) for k,v in fields)==2
    print("64 synthetic packets, 5444 bytes",root.hex(),flush=True)


def cases(args):
    cmd = [sys.executable,"-IB","cases.py"]
    if args.full:
        cmd += ["--full"]
    if args.reader:
        cmd += ["--reader",str(args.reader.resolve())]
    subprocess.run(cmd,cwd=HERE,check=True)
    if args.full:
        for script in ("shapes.py","count.py","envelope.py"):
            subprocess.run([sys.executable,"-IB",script],cwd=HERE,check=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full",action="store_true",help="All sizes, shapes and integer checks")
    parser.add_argument("--reader",type=Path,help="Explicit path to the compiled C99 test driver")
    parser.add_argument("--cases",action="store_true",help="Short field-level comparison")
    parser.add_argument("--replay",action="store_true",help="Compile, inspect and replay all Lean proofs")
    parser.add_argument("--bin",type=Path,help="Directory containing stock Lean 4.33.1 binaries")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    verify_manifest()
    examples()
    if args.full or args.reader or args.cases:
        cases(args)
    if args.replay:
        replay(args.bin)
    print("Requested checks passed.",flush=True)
