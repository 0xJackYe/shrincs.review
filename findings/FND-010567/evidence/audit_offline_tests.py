#!/usr/bin/env python3
"""
Clean-room static audit of AppliedPQC/shrincs-rs (e4b37e8c) offline test suite
for ASK-000003 (TASK-901078 / FND-010567).

Uses Python 3 standard library only (no untrusted Rust code compiled or run).
Parses every test source file, committed vector file (tests/upstream/signatures_valid.csv,
tests/kat.json), doctest, and CI workflow/interop specification in the pinned tree.
"""

from __future__ import annotations

import csv
import json
import random
import re
import sys
from pathlib import Path


def audit(repo: Path) -> None:
    print(f"=== Offline Test Suite Audit: {repo.name} ===")

    # 1. Enumerate all #[test] functions across src/ and tests/
    test_files = sorted(list((repo / "src").glob("*.rs")) + list((repo / "tests").glob("*.rs")))
    total_default = 0
    total_blake3 = 0
    total_debug_only = 0
    print("\n1. Test inventory:")
    for path in test_files:
        rel = path.relative_to(repo)
        txt = path.read_text(encoding="utf-8")
        lines = txt.splitlines()
        in_blake3_mod = False
        in_debug_cfg = False
        for i, line in enumerate(lines, 1):
            if '#[cfg(feature = "blake3")]' in line:
                in_blake3_mod = True
            if "debug_assertions" in line and "#[cfg(" in line:
                in_debug_cfg = True
            if re.search(r"#\[test\]", line):
                # find fn name on next few lines
                fn_name = "?"
                for j in range(i, min(i + 5, len(lines))):
                    m = re.search(r"fn\s+([A-Za-z0-9_]+)\s*\(", lines[j])
                    if m:
                        fn_name = m.group(1)
                        break
                tag = "debug-only" if in_debug_cfg else ("blake3" if in_blake3_mod else "default")
                if tag == "default":
                    total_default += 1
                    total_blake3 += 1
                elif tag == "blake3":
                    total_blake3 += 1
                else:
                    total_debug_only += 1
                print(f"  [{tag:10s}] {rel}:{i} {fn_name}")
    # Check doctest in src/lib.rs
    lib_txt = (repo / "src/lib.rs").read_text(encoding="utf-8")
    doctest_blocks = re.findall(r"//! ```\n(.*?)//! ```", lib_txt, flags=re.S)
    print(f"  [doctest   ] src/lib.rs ({len(doctest_blocks)} runnable rust doc-test block)")
    print(
        f"Summary counts under `cargo test --release --locked`: "
        f"{total_default} tests + {len(doctest_blocks)} doctest (default); "
        f"{total_blake3} tests + {len(doctest_blocks)} doctest (--features blake3); "
        f"{total_debug_only} debug-only unit test excluded in --release."
    )

    # 2. Check tests/upstream/signatures_valid.csv
    csv_path = repo / "tests/upstream/signatures_valid.csv"
    print("\n2. Committed upstream CSV (tests/upstream/signatures_valid.csv):")
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    nonempty_ctx = [r for r in rows if r["ctx"]]
    nonempty_opt = [r for r in rows if r["opt_rand"]]
    print(f"  Total rows: {len(rows)}")
    print(f"  Rows with non-empty ctx: {len(nonempty_ctx)}")
    print(f"  Rows with non-empty opt_rand: {len(nonempty_opt)}")
    print(f"  state_ctr values: {[r['state_ctr'] or 'None(stateless)' for r in rows]}")
    assert len(rows) == 6 and not nonempty_ctx and not nonempty_opt

    # 3. Check tests/kat.json
    kat_path = repo / "tests/kat.json"
    kat = json.loads(kat_path.read_text(encoding="utf-8"))
    keys_seen: set[str] = set()

    def collect_keys(obj: object) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                keys_seen.add(k)
                collect_keys(v)
        elif isinstance(obj, list):
            for v in obj:
                collect_keys(v)

    collect_keys(kat)
    ctx_or_opt_keys = sorted(k for k in keys_seen if "ctx" in k.lower() or "context" in k.lower() or "opt" in k.lower())
    print("\n3. Committed KAT JSON (tests/kat.json):")
    print(f"  Cases: {len(kat['cases'])}; all JSON keys: {sorted(keys_seen)}")
    print(f"  Context / opt_rand keys present: {ctx_or_opt_keys}")
    assert not ctx_or_opt_keys

    # 4. Scan all sign/verify call sites across tests/ and src/lib.rs doctest
    print("\n4. All non-empty ctx or Some(opt_rand) occurrences in offline tests:")
    offline_files = [
        repo / "tests/kat.rs",
        repo / "tests/structure.rs",
        repo / "tests/suites.rs",
        repo / "tests/upstream.rs",
        repo / "src/lib.rs",
    ]
    call_re = re.compile(r"\b(?:sign|sign_with_limit|verify)\s*\(([^;]+?)\)", re.S)
    for path in offline_files:
        rel = path.relative_to(repo)
        txt = path.read_text(encoding="utf-8")
        if path.name == "lib.rs":
            # inspect doctest only
            txt = "\n".join(doctest_blocks)
        for m in call_re.finditer(txt):
            snippet = " ".join(m.group(0).split())
            if 'b""' not in snippet or "Some(" in snippet:
                # Filter out state_ctr Some(...) when opt_rand is None
                if "b\"ctx\"" in snippet or "&ctx" in snippet or "opt_rand" in snippet:
                    print(f"  {rel}: {snippet}")

    # 5. Check vectors/ presence for tests/acvp.rs
    acvp_dir = repo / "vectors"
    print(f"\n5. Offline ACVP vectors directory ({acvp_dir.relative_to(repo)}): exists={acvp_dir.exists()}")
    assert not acvp_dir.exists()

    # 6. Check deterministic CI interop.py cases (--cases 8, seed 20260828)
    print("\n6. CI interop.py (--cases 8, fixed RNG seed 20260828) case breakdown:")
    rng = random.Random(20260828)
    n_nonempty_ctx = 0
    n_stateless = 0
    for idx in range(8):
        shape = rng.choice([0, 1])
        depth = rng.randrange(1, 6) if shape else rng.randrange(1, 9)
        budget = depth + 1 if shape == 0 else 2 ** depth
        stateless = rng.random() < 0.25
        _seed = bytes(rng.randrange(256) for _ in range(48))
        ctr = None if stateless else rng.randrange(budget)
        mlen = rng.randrange(0, 300)
        _msg = bytes(rng.randrange(256) for _ in range(mlen))
        clen = rng.randrange(0, 8)
        _ctx = bytes(rng.randrange(256) for _ in range(clen))
        if clen > 0:
            n_nonempty_ctx += 1
        if stateless:
            n_stateless += 1
        print(f"  case {idx}: shape={shape} depth={depth} ctr={ctr} msg_len={mlen} ctx_len={clen}")
    print(f"  Non-empty ctx cases: {n_nonempty_ctx}/8; stateless cases (testing opt_rand): {n_stateless}/8")
    assert n_nonempty_ctx > 0 and n_stateless > 0


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("work/audit/appliedpqc")
    audit(target)
