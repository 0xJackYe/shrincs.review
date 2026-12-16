#!/usr/bin/env python3
"""Offline Lean 4 axiom & sorry audit helper for shrincs.review runner VMs.

Stdlib only (Python 3.12+). Scans Lean proof files under `proofs/lean/review/` (or specified paths) for:
  1. Static forbidden constructs outside comments: `sorry`, `admit`, `axiom `, `implemented_by`, `extern`.
  2. Optional `#print axioms` check via `lake env lean` (when `--run-lean` is passed and `lake` is available),
     asserting that only Lean's three standard axioms (`propext`, `Classical.choice`, `Quot.sound`) appear.

Outputs a structured JSON summary to stdout and exits 0 iff zero violations are found.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN_TOKEN_RE = re.compile(r"\b(sorry|admit)\b")
CUSTOM_AXIOM_RE = re.compile(r"^\s*(?:private\s+|protected\s+)?axiom\s+([A-Za-z_][A-Za-z0-9_'.]*)", re.MULTILINE)
UNSAFE_ATTR_RE = re.compile(r"@\[[^\]]*\b(implemented_by|extern)\b[^\]]*\]")
THEOREM_DECL_RE = re.compile(r"^\s*(?:private\s+|protected\s+)?(?:theorem|lemma)\s+([A-Za-z_][A-Za-z0-9_'.]*)", re.MULTILINE)
PRINT_AXIOMS_RE = re.compile(r"depends on axioms:\s*\[([^\]]*)\]")


def strip_lean_comments(src: str) -> str:
    """Remove Lean line (`-- ...`) and nested block (`/- ... -/`) comments while preserving newlines."""
    out: list[str] = []
    i = 0
    n = len(src)
    depth = 0
    in_str = False
    while i < n:
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if depth > 0:
            if ch == "/" and nxt == "-":
                depth += 1
                i += 2
            elif ch == "-" and nxt == "/":
                depth -= 1
                i += 2
            else:
                if ch == "\n":
                    out.append("\n")
                i += 1
            continue
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(src[i + 1])
                i += 2
                continue
            if ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
        elif ch == "/" and nxt == "-":
            depth = 1
            i += 2
        elif ch == "-" and nxt == "-":
            while i < n and src[i] != "\n":
                i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def scan_file(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8", errors="replace")
    cleaned = strip_lean_comments(text)
    violations: list[dict] = []
    for m in FORBIDDEN_TOKEN_RE.finditer(cleaned):
        line = cleaned.count("\n", 0, m.start()) + 1
        violations.append({"file": str(path), "line": line, "kind": m.group(1), "detail": f"forbidden `{m.group(1)}`"})
    for m in CUSTOM_AXIOM_RE.finditer(cleaned):
        line = cleaned.count("\n", 0, m.start()) + 1
        violations.append({"file": str(path), "line": line, "kind": "custom-axiom", "detail": f"custom axiom `{m.group(1)}`"})
    for m in UNSAFE_ATTR_RE.finditer(cleaned):
        line = cleaned.count("\n", 0, m.start()) + 1
        violations.append({"file": str(path), "line": line, "kind": m.group(1), "detail": f"unsafe attribute `{m.group(1)}`"})
    return violations


def collect_lean_files(targets: list[str]) -> list[Path]:
    files: list[Path] = []
    for t in targets:
        p = Path(t)
        if p.is_file() and p.suffix == ".lean":
            files.append(p)
        elif p.is_dir():
            files.extend(sorted(p.rglob("*.lean")))
    return sorted(set(files))


def run_lean_axiom_print(lean_dir: Path, files: list[Path]) -> list[dict]:
    """Optional dynamic `#print axioms` check using `lake env lean` (offline)."""
    if not shutil.which("lake"):
        return [{"file": str(lean_dir), "line": 0, "kind": "toolchain-missing", "detail": "`lake` not found on PATH"}]
    violations: list[dict] = []
    review_dir = lean_dir / "review"
    for f in files:
        try:
            rel = f.resolve().relative_to(review_dir.resolve())
        except ValueError:
            continue
        mod = ".".join(rel.with_suffix("").parts)
        text = strip_lean_comments(f.read_text(encoding="utf-8", errors="replace"))
        theorems = THEOREM_DECL_RE.findall(text)
        if not theorems:
            continue
        snippet_lines = [f"import {mod}"] + [f"#print axioms {thm}" for thm in theorems[:100]]
        proc = subprocess.run(
            ["lake", "env", "lean", "--stdin"],
            cwd=str(lean_dir),
            input="\n".join(snippet_lines).encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=120,
            env={**os.environ, "LAKE_NO_FETCH": "1"},
        )
        output = proc.stdout.decode("utf-8", errors="replace")
        if proc.returncode != 0:
            violations.append({
                "file": str(f),
                "line": 0,
                "kind": "lean-check-failed",
                "detail": f"lake env lean exited {proc.returncode}: {output.strip()[:200]}",
            })
            continue
        for m in PRINT_AXIOMS_RE.finditer(output):
            axioms = [a.strip() for a in m.group(1).split(",") if a.strip()]
            bad = [a for a in axioms if a not in STANDARD_AXIOMS]
            if bad:
                violations.append({"file": str(f), "line": 0, "kind": "non-standard-axiom", "detail": f"non-standard axioms: {', '.join(bad)}"})
    return violations


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check Lean 4 files for sorry/admit/custom axioms.")
    ap.add_argument("targets", nargs="*", default=["proofs/lean/review"], help="Lean files or directories to audit")
    ap.add_argument("--lean-dir", default="proofs/lean", help="Lake project root directory")
    ap.add_argument("--run-lean", action="store_true", help="Also run offline `lake env lean` #print axioms checks")
    args = ap.parse_args(argv)

    files = collect_lean_files(args.targets)
    violations: list[dict] = []
    for f in files:
        violations.extend(scan_file(f))
    if args.run_lean and files:
        violations.extend(run_lean_axiom_print(Path(args.lean_dir), files))

    summary = {
        "schema": "shrincs-lean-axioms/1",
        "files_checked": len(files),
        "passed": len(files) if not violations else max(0, len(files) - len({v["file"] for v in violations})),
        "failed": len({v["file"] for v in violations}),
        "skipped": 0,
        "total": len(files),
        "violations": violations,
    }
    print(json.dumps(summary, sort_keys=True))
    return 0 if not violations else 1


if __name__ == "__main__":
    sys.exit(main())
