#!/usr/bin/env python3
"""Own analysis script (protocol A7) for LSE-035796 / FND-030362.

Question: at PIN-R1-rel-golf, does the shrincs.golf verifier hit Python's recursion
limit on a submission tree, and is RecursionError caught?

This script imports NO upstream code. It rebuilds only the call-stack shape of
verifier/verify.py (module -> main() -> verify() -> stdlib call) with verify.py's
exact except tuple (L242: FetchError and VerifyError are ValueError subclasses, plus
OSError and subprocess.SubprocessError), and runs it in a fresh interpreter on
synthetic directories of empty files:
  submission/{Solution.lean, claim.json, ShrincsGolfCandidate/a/a/.../a/M.lean}
depth = number of "a" directories below ShrincsGolfCandidate.

Cases (each the first standard-library call that walks the tree on its path):
  local : verify.py L189-190 shutil.copytree(args.local, source, symlinks=True);
          the mode scripts/run.py L15-17 uses in official CI. Runs before check().
  mkdir : fetch.py L119-121 output.parent.mkdir(parents=True, exist_ok=True),
          reached from verify.py L192 (PR mode), before check().
  rglob : check_submission.py L113 sorted(root.rglob("*")) (control).

macOS limits one path argument to 1023 bytes; the verifier runs on Linux (4096).
So the child runs with cwd = a short base directory and relative paths, and the
crash depth is measured at several lowered recursion limits L to get the exact
line depth(L); at the default limit 1000 it is measured directly when the path fits.

Usage: python3 -I depth_check.py <scratch-dir>
"""
import os
import subprocess
import sys
import textwrap
from pathlib import Path

CHILD = textwrap.dedent('''
    import json, shutil, subprocess, sys
    from pathlib import Path

    class FetchError(ValueError): pass
    class VerifyError(ValueError): pass

    CASE, SRC, DST, LEAF, LIMIT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    if LIMIT:
        sys.setrecursionlimit(LIMIT)

    def verify():
        result = {"status": "failed"}
        try:
            if CASE == "local":
                shutil.copytree(SRC, DST, symlinks=True)
            elif CASE == "mkdir":
                out = DST / LEAF
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(b"")
            elif CASE == "rglob":
                result["entries"] = len(sorted(SRC.rglob("*")))
            result["status"] = "reached-next-step"
            return result
        except (FetchError, VerifyError, OSError, subprocess.SubprocessError) as exc:
            result.update(status="failed", reason=type(exc).__name__ + ": " + str(exc)[:80])
            return result

    def main():
        result = verify()
        print(json.dumps(result, sort_keys=True))
        return 0

    if __name__ == "__main__":
        raise SystemExit(main())
''')

LEAF_PARTS = lambda d: ["ShrincsGolfCandidate", *(["a"] * d), "M.lean"]
RUN = [0]


def build(base: Path, depth: int) -> None:
    """Iterative os.mkdir with paths relative to base, so the parent never recurses."""
    cwd = os.getcwd()
    os.chdir(base)
    try:
        os.mkdir("s")
        os.chdir("s")
        for name in LEAF_PARTS(depth)[:-1]:
            os.mkdir(name)
            os.chdir(name)
        Path("M.lean").write_bytes(b"")
    finally:
        os.chdir(cwd)
    (base / "s" / "Solution.lean").write_bytes(b"")
    (base / "s" / "claim.json").write_bytes(b"{}")


def run(case, scratch, depth, limit):
    RUN[0] += 1
    base = scratch / f"{RUN[0]:03d}"
    os.mkdir(base)
    child = base / "c.py"
    child.write_text(CHILD)
    if case == "mkdir":
        os.mkdir(base / "d")
    else:
        build(base, depth)
    leaf = "/".join(LEAF_PARTS(depth))
    p = subprocess.run([sys.executable, "-I", "c.py", case, "s", "d", leaf, str(limit)],
                       cwd=base, capture_output=True, text=True, timeout=300)
    last = (p.stderr.strip().splitlines() or [""])[-1]
    return {"rc": p.returncode, "out": p.stdout.strip(), "err": last, "rel_path_len": len("d/" + leaf)}


def crashed(r):
    return r["rc"] != 0 and r["out"] == "" and r["err"].startswith("RecursionError")


def threshold(case, scratch, limit, lo, hi):
    rlo, rhi = run(case, scratch, lo, limit), run(case, scratch, hi, limit)
    if crashed(rlo) or not crashed(rhi):
        return None, rlo, rhi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        rm = run(case, scratch, mid, limit)
        if crashed(rm):
            hi, rhi = mid, rm
        else:
            lo, rlo = mid, rm
    return hi, rlo, rhi


def main():
    scratch = Path(sys.argv[1]).resolve()
    scratch.mkdir(parents=True, exist_ok=True)
    print(f"python {sys.version.split()[0]}  default recursionlimit {sys.getrecursionlimit()}  platform {sys.platform}")
    print("issubclass(RecursionError, (ValueError, OSError, SubprocessError)) =",
          issubclass(RecursionError, (ValueError, OSError, subprocess.SubprocessError)),
          "| MRO:", " > ".join(c.__name__ for c in RecursionError.__mro__))
    for case in ("local", "mkdir"):
        print(f"\n[{case}]  smallest crashing depth T(L) at recursion limit L")
        pts = []
        for limit in (200, 300, 400, 500):
            t, below, at = threshold(case, scratch, limit, 1, limit)
            if t is None:
                print(f"  L={limit}: no monotone crash in [1,{limit}]: lo={below} hi={at}")
                continue
            pts.append((limit, t))
            print(f"  L={limit}: T={t}   depth {t-1}: rc={below['rc']} out={below['out'][:60]!r}"
                  f" | depth {t}: rc={at['rc']} out={at['out']!r} err={at['err'][:70]!r}")
        if len(pts) >= 2:
            (l1, t1), (l2, t2) = pts[0], pts[-1]
            slope = (l2 - l1) / (t2 - t1)
            pred = t1 + (1000 - l1) / slope
            print(f"  frames per directory level = {slope:.3f}; predicted T(1000) = {pred:.1f}")
        # direct check at the default limit, if the relative path fits macOS's 1023-byte cap
        for d in sorted({int(pred) - 1, int(pred), int(pred) + 1, int(pred) + 2}):
            r = run(case, scratch, d, 0)
            note = "path too long for macOS" if r["rel_path_len"] > 1023 else ""
            print(f"  default limit, depth {d}: rc={r['rc']} out={r['out'][:70]!r} err={r['err'][:70]!r}"
                  f" rel_path_len={r['rel_path_len']} {note}")
    print("\n[rglob control] check() walk at default limit")
    for d in (100, 400, 480):
        r = run("rglob", scratch, d, 0)
        print(f"  depth {d}: rc={r['rc']} out={r['out']!r} err={r['err'][:60]!r}")


if __name__ == "__main__":
    main()
