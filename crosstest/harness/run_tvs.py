#!/usr/bin/env python3
"""Platform-locked cross-test vector harness (`crosstest/harness/run_tvs.py`, policy/paths.yaml:47).

Stdlib only (Python 3.12+). Supports two modes:
  1. `--dry-run <TVS-dir-or-jsonl> [...]`:
     Validates `shrincs-vector/1` JSONL rows (required fields, hex formatting for keys, `id`/`op`/`input`/`expected`
     for vector rows, unique IDs) and verifies that the vector row count matches `count:` in the sibling `TVS-*.md`
     metadata record when present.
  2. Offline execution (default, without `--dry-run`):
     Validates schema first, then executes each vector offline against read-only mounted pinned binaries/adapters in
     `--bin-dir` (or `SHRINCS_PIN_BIN_DIR`, default `/opt/shrincs/pins/bin`), reporting structured pass/fail/skip
     counts to stdout as JSON.

Outputs a single structured JSON summary (`passed`, `failed`, `skipped`, `total`, ...) and exits 0 iff `failed == 0`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

VECTOR_FORMAT = "shrincs-vector/1"
HEX_RE = re.compile(r"^(?:[0-9a-fA-F]{2})*$")
FRONTMATTER_COUNT_RE = re.compile(r"^count:\s*(\d+)\s*$", re.MULTILINE)
VALID_OPS = {"verify", "sign", "keygen", "serialize", "deserialize", "hash", "derive", "encode", "decode", "parse", "script-verify", "address"}


def resolve_vector_file(target: str) -> tuple[Path, Path | None]:
    """Return (vectors.jsonl path, optional sibling TVS-*.md path)."""
    p = Path(target)
    if p.is_dir():
        jsonl = p / "vectors.jsonl"
        md = p.parent / f"{p.name}.md"
        return jsonl, md if md.is_file() else None
    if p.is_file() and p.suffix == ".md":
        jsonl = p.with_suffix("") / "vectors.jsonl"
        return jsonl, p
    md = p.parent.parent / f"{p.parent.name}.md"
    return p, md if md.is_file() else None


def declared_count_from_md(md_path: Path | None) -> int | None:
    if md_path is None or not md_path.is_file():
        return None
    text = md_path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    fm = text[3:end]
    m = FRONTMATTER_COUNT_RE.search(fm)
    return int(m.group(1)) if m else None


def validate_key_row(row: dict, line_no: int) -> list[str]:
    errs: list[str] = []
    if not isinstance(row.get("key"), str) or not row["key"].strip():
        errs.append(f"line {line_no}: key row missing non-empty `key`")
    for field in ("seed", "sf_structure", "pubkey"):
        val = row.get(field)
        if not isinstance(val, str) or not val or not HEX_RE.match(val):
            errs.append(f"line {line_no}: key row `{field}` must be a non-empty even-length hex string")
    return errs


def validate_vector_row(row: dict, line_no: int, seen_ids: set[str]) -> list[str]:
    errs: list[str] = []
    vid = row.get("id")
    if not isinstance(vid, str) or not vid.strip():
        errs.append(f"line {line_no}: vector row missing non-empty `id`")
    elif vid in seen_ids:
        errs.append(f"line {line_no}: duplicate vector id `{vid}`")
    else:
        seen_ids.add(vid)
    op = row.get("op")
    if not isinstance(op, str) or not op.strip():
        errs.append(f"line {line_no}: vector row missing non-empty `op`")
    elif not re.fullmatch(r"[a-z][a-z0-9_-]{0,48}", op):
        errs.append(f"line {line_no}: vector row has invalid `op` `{op}`")
    inp = row.get("input")
    if not isinstance(inp, dict) or len(inp) == 0:
        errs.append(f"line {line_no}: vector row missing non-empty object `input`")
    if "expected" not in row or row["expected"] is None:
        errs.append(f"line {line_no}: vector row missing `expected`")
    return errs


def validate_target(target: str) -> dict:
    jsonl_path, md_path = resolve_vector_file(target)
    errors: list[str] = []
    keys: dict[str, dict] = {}
    vectors: list[dict] = []
    seen_ids: set[str] = set()

    if not jsonl_path.is_file():
        return {
            "target": target,
            "jsonl": str(jsonl_path),
            "md": str(md_path) if md_path else None,
            "keys": {},
            "vectors": [],
            "passed": 0,
            "failed": 1,
            "skipped": 0,
            "total": 0,
            "errors": [f"vectors file not found: {jsonl_path}"],
        }

    raw_lines = jsonl_path.read_text(encoding="utf-8").splitlines()
    row_passed = 0
    row_failed = 0
    for idx, line in enumerate(raw_lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            row = json.loads(stripped)
        except json.JSONDecodeError as exc:
            errors.append(f"line {idx}: invalid JSON ({exc.msg})")
            row_failed += 1
            continue
        if not isinstance(row, dict):
            errors.append(f"line {idx}: JSONL row must be an object")
            row_failed += 1
            continue
        if row.get("format") != VECTOR_FORMAT:
            errors.append(f"line {idx}: `format` must be `{VECTOR_FORMAT}`, got `{row.get('format')}`")
            row_failed += 1
            continue
        if row.get("kind") == "key":
            row_errs = validate_key_row(row, idx)
            if row_errs:
                errors.extend(row_errs)
                row_failed += 1
            else:
                keys[row["key"]] = row
        else:
            row_errs = validate_vector_row(row, idx, seen_ids)
            if row_errs:
                errors.extend(row_errs)
                row_failed += 1
            else:
                vectors.append(row)
                row_passed += 1

    declared = declared_count_from_md(md_path)
    if declared is not None and len(vectors) != declared:
        errors.append(
            f"{md_path}: declared count ({declared}) does not match vector rows in {jsonl_path} ({len(vectors)})"
        )
        row_failed += 1

    return {
        "target": target,
        "jsonl": str(jsonl_path),
        "md": str(md_path) if md_path else None,
        "declared_count": declared,
        "keys": keys,
        "vectors": vectors,
        "passed": row_passed if row_failed == 0 else row_passed,
        "failed": row_failed,
        "skipped": 0,
        "total": len(vectors),
        "errors": errors,
    }


def execute_against_binary(binary: Path, vector: dict, keys: dict[str, dict], timeout_sec: int) -> tuple[str, str]:
    """Execute one vector against a pinned offline adapter binary over stdin/stdout JSON.

    Protocol:
      stdin:  {"format": "shrincs-vector/1", "vector": {...}, "keys": {...}}
      stdout: {"status": "pass"|"fail"|"skip", "detail": "..."}
    """
    payload = json.dumps({"format": VECTOR_FORMAT, "vector": vector, "keys": keys}).encode("utf-8")
    try:
        proc = subprocess.run(
            [str(binary)],
            input=payload,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return "fail", f"{binary.name}: timeout after {timeout_sec}s"
    except OSError as exc:
        return "fail", f"{binary.name}: exec failed ({exc})"

    out = proc.stdout.decode("utf-8", errors="replace").strip()
    if proc.returncode == 0:
        if not out:
            return "pass", ""
        try:
            res = json.loads(out.splitlines()[-1])
            st = res.get("status", "pass")
            if st in ("pass", "fail", "skip"):
                return st, str(res.get("detail", ""))
        except json.JSONDecodeError:
            pass
        return "pass", ""
    return "fail", f"{binary.name}: exit {proc.returncode} ({out[:200]})"


def run_offline_execution(validated: dict, bin_dir: Path, timeout_sec: int) -> dict:
    """Run validated vectors against any executable pinned binaries mounted read-only in `bin_dir`."""
    if validated["failed"] > 0:
        return validated
    binaries = sorted(
        p for p in (bin_dir.iterdir() if bin_dir.is_dir() else [])
        if p.is_file() and os.access(p, os.X_OK)
    )
    if not binaries:
        return {
            **validated,
            "passed": 0,
            "failed": 0,
            "skipped": validated["total"],
            "note": f"no pinned binaries mounted in {bin_dir}; schema validated only",
        }
    passed = 0
    failed = 0
    skipped = 0
    errors = list(validated["errors"])
    for vec in validated["vectors"]:
        vec_failed = False
        vec_skipped = True
        for b in binaries:
            st, detail = execute_against_binary(b, vec, validated["keys"], timeout_sec)
            if st == "fail":
                vec_failed = True
                vec_skipped = False
                errors.append(f"{vec.get('id', '?')}: {detail}")
            elif st == "pass":
                vec_skipped = False
        if vec_failed:
            failed += 1
        elif vec_skipped:
            skipped += 1
        else:
            passed += 1
    return {
        **validated,
        "binaries": [b.name for b in binaries],
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate and execute SHRINCS cross-test vector sets offline.")
    ap.add_argument("--dry-run", action="store_true", help="Schema-validate vectors.jsonl and check count against TVS-*.md without running binaries")
    ap.add_argument("--bin-dir", default=os.environ.get("SHRINCS_PIN_BIN_DIR", "/opt/shrincs/pins/bin"), help="Read-only directory containing pinned offline binaries")
    ap.add_argument("--timeout-sec", type=int, default=30, help="Per-vector execution timeout in seconds")
    ap.add_argument("targets", nargs="+", help="TVS-* directory, TVS-*.md, or vectors.jsonl paths")
    args = ap.parse_args(argv)

    results = []
    total_passed = 0
    total_failed = 0
    total_skipped = 0
    total_vectors = 0
    total_keys = 0
    all_errors: list[str] = []

    for target in args.targets:
        v = validate_target(target)
        if not args.dry_run:
            v = run_offline_execution(v, Path(args.bin_dir), max(1, min(args.timeout_sec, 600)))
        total_passed += v["passed"]
        total_failed += v["failed"]
        total_skipped += v["skipped"]
        total_vectors += v["total"]
        total_keys += len(v["keys"])
        all_errors.extend(v["errors"])
        results.append({
            "target": v["target"],
            "keys": len(v["keys"]),
            "declared_count": v.get("declared_count"),
            "passed": v["passed"],
            "failed": v["failed"],
            "skipped": v["skipped"],
            "total": v["total"],
            "errors": v["errors"],
            **({"binaries": v["binaries"]} if "binaries" in v else {}),
            **({"note": v["note"]} if "note" in v else {}),
        })

    summary = {
        "schema": "shrincs-tvs-run/1",
        "mode": "dry-run" if args.dry_run else "execute",
        "keys": total_keys,
        "passed": total_passed,
        "failed": total_failed,
        "skipped": total_skipped,
        "total": total_vectors,
        "targets": results,
        "errors": all_errors,
    }
    print(json.dumps(summary, sort_keys=True))
    if total_failed > 0:
        return 1
    if not args.dry_run and total_passed == 0:
        # In execute mode, never report exit 0 (passed) when no vectors were actually executed against pinned binaries.
        return 6
    return 0


if __name__ == "__main__":
    sys.exit(main())
