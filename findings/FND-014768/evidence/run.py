# Usage: python3 -I run.py REPO_COPY  (REPO_COPY = SHRINCS/shrincs-bip at 4a01ad5)
# For the pinned code and each of four one-line changes to impl/shrincs.py, runs
# the repository's own suite (CI command) and then the attached test file.
# Each run uses a fresh copy, inside docker with --network none.
import shutil, subprocess, sys, os, tempfile

CHANGES = [
  ("pinned", None, None),
  ("M1 line 850, == to !=",
   "if sum(indexes) == WOTS_C_CONSTANT_SUM:", "if sum(indexes) != WOTS_C_CONSTANT_SUM:"),
  ("M2 line 128, drop first - 1",
   "(WOTS_C_CHAIN_COUNT - 1) * (2**WOTS_C_CHAIN_BITS - 1)", "(WOTS_C_CHAIN_COUNT) * (2**WOTS_C_CHAIN_BITS - 1)"),
  ("M3 line 128, drop second - 1",
   "(WOTS_C_CHAIN_COUNT - 1) * (2**WOTS_C_CHAIN_BITS - 1)", "(WOTS_C_CHAIN_COUNT - 1) * (2**WOTS_C_CHAIN_BITS)"),
  ("M4 line 118, drop - 1",
   "= WOTS_TW_CHAIN_COUNT1 * (2**WOTS_TW_CHAIN_BITS - 1)", "= WOTS_TW_CHAIN_COUNT1 * (2**WOTS_TW_CHAIN_BITS)"),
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

for name, old, new in CHANGES:
  d = tempfile.mkdtemp(prefix="bipsum", dir=here)
  shutil.rmtree(d); shutil.copytree(sys.argv[1], d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
  f = os.path.join(d, "impl", "shrincs.py")
  if old:
    t = open(f).read(); assert t.count(old) == 1, name
    open(f, "w").write(t.replace(old, new))
  suite, _ = run(d, ["-s", "tests", "-t", "."])
  shutil.copy(os.path.join(here, "test_wots_c_sum.py"), os.path.join(d, "tests", "unit"))
  att, fails = run(d, ["-s", "tests/unit", "-p", "test_wots_c_sum.py", "-t", "."])
  print(f"{name}\n  repository suite: {suite}\n  attached tests:   {att} {fails}", flush=True)
  shutil.rmtree(d, ignore_errors=True)
