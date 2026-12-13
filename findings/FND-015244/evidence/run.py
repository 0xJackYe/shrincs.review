# Usage: python3 -I run.py REPO_COPY  (REPO_COPY = SHRINCS/shrincs-bip at 4a01ad5)
# For the pinned code and each of seven one-token changes to impl/shrincs.py
# (see changes.txt), runs the repository's own suite (the CI command) and then
# the attached test file. Each run uses a fresh copy, in docker --network none.
import shutil, subprocess, sys, os, tempfile

# (name, line, text the line must contain, replacement for that text)
CHANGES = [
  ("pinned", None, None, None),
  ("F1 line 1443, == to !=", 1443, "node_height == 0", "node_height != 0"),
  ("F2 line 1456, drop + 1", 1456, "lchild_index + 1,", "lchild_index,"),
  ("F3 line 1533, drop + 1", 1533, "(SPHX_FORS_HEIGHT + 1)", "(SPHX_FORS_HEIGHT)"),
  ("F4 line 1541, first j + 1 to j", 1541, "keypair_index, j + 1,", "keypair_index, j,"),
  ("F5 line 1541, second j + 1 to j", 1541, ">> (j + 1)", ">> (j)"),
  ("F6 line 1544, j + 1 to j", 1544, "16 * (j + 1)", "16 * (j)"),
  ("F7 line 1547, == to !=", 1547, "% 2 == 1", "% 2 != 1"),
]
here = os.path.dirname(os.path.abspath(__file__))

def run(d, args):
  p = subprocess.run(["docker", "run", "--rm", "--network", "none", "-v", "/usr:/usr:ro",
                      "-v", d + ":/b", "-w", "/b", "-e", "PYTHONDONTWRITEBYTECODE=1", "ubuntu:26.04",
                      "python3", "-I", "-m", "unittest", "discover"] + args,
                     capture_output=True, text=True, timeout=1800)
  lines = p.stderr.splitlines()
  summary = [l for l in lines if l.startswith(("Ran ", "OK", "FAILED"))]
  fails = [l.split(" (")[0] for l in lines if l.startswith(("FAIL:", "ERROR:"))]
  return " ".join(summary), fails

for name, line, old, new in CHANGES:
  d = tempfile.mkdtemp(prefix="bipfors", dir=here)
  shutil.rmtree(d); shutil.copytree(sys.argv[1], d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
  f = os.path.join(d, "impl", "shrincs.py")
  if line:
    src = open(f).read().split("\n")
    assert src[line - 1].count(old) == 1, name
    src[line - 1] = src[line - 1].replace(old, new)
    open(f, "w").write("\n".join(src))
  suite, _ = run(d, ["-s", "tests", "-t", "."])
  shutil.copy(os.path.join(here, "test_fors_tree.py"), os.path.join(d, "tests", "unit"))
  att, fails = run(d, ["-s", "tests/unit", "-p", "test_fors_tree.py", "-t", "."])
  print(f"{name}\n  repository suite: {suite}\n  attached tests:   {att} {fails}", flush=True)
  shutil.rmtree(d, ignore_errors=True)
