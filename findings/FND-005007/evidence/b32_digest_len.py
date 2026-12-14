#!/usr/bin/env python3
"""Own model for the SHRINCS-B32 doc line in shrincs-rs src/constants.rs L187.

Python standard library only. It executes nothing from any pinned repository.
The size formulas are retyped from the family-B specification
(4-params.tex L34, 11-data-structures.tex) and agree with the derived
constants in shrincs-rs src/constants.rs L104-L126.

Part A  sizes of the three parameter sets with n = 16 (the value the
        specification and the code give), checked against the sizes the
        specification prints.
Part B  the same SHRINCS-B32 parameters with n = 32, the digest length the
        doc line states, checked against the specification's printed sizes
        and its rule "maximum stateful signature < stateless signature".
Part C  optional: given the path of a shrincs-rs checkout as argv[1], read
        src/constants.rs as text (data only) and report line 187, every
        `const N` definition and whether any impl block overrides N.

Usage: python -I b32_digest_len.py [path-to-shrincs-rs-checkout]
"""
import re
import sys

R_SIZE = 32  # randomness in a signature, bytes (4-params.tex L29)
C = 4        # WOTS+C counter, bytes (4-params.tex L28)

# name: (l, hsf, hsl, d, k, m_max)  -- 4-params.tex L18-L27
SETS = {
    "SHRINCS-B":   (16, 141, 24, 2, 6, 91),
    "SHRINCS-L":   (64, 189, 24, 2, 6, 91),
    "SHRINCS-B32": (16, 210, 32, 4, 11, 111),
}
# Sizes the specification prints: 1-motivation.tex L27 (stateless) and
# 11-data-structures.tex L99, L111 / 8-uxmss.tex L191 (B32).
SPEC_STATELESS = {"SHRINCS-B": 2568, "SHRINCS-L": 4104, "SHRINCS-B32": 3680}
SPEC_B32_MAX_STATEFUL = 3668


def sizes(n, l, hsf, hsl, d, k, m_max):
    wots = R_SIZE + C + l * n
    xmss = wots + (hsl // d) * n
    pors = R_SIZE + (k + m_max) * n
    return {
        "public_key": 2 * n,
        "max_stateful": n + wots + hsf * n,
        "stateless": n + pors + d * xmss,
    }


def main():
    ok = True
    print("Part A: n = 16 (specification 4-params.tex L16; constants.rs L43)")
    for name, p in SETS.items():
        s = sizes(16, *p)
        match = s["stateless"] == SPEC_STATELESS[name]
        rule = s["max_stateful"] < s["stateless"]
        ok &= match and rule
        print(f"  {name:12} public_key={s['public_key']:3} max_stateful={s['max_stateful']:5} "
              f"stateless={s['stateless']:5} spec_stateless={SPEC_STATELESS[name]:5} "
              f"match={match} max_stateful<stateless={rule}")
    b32 = sizes(16, *SETS["SHRINCS-B32"])
    m = b32["max_stateful"] == SPEC_B32_MAX_STATEFUL
    ok &= m
    print(f"  SHRINCS-B32 max_stateful matches the printed {SPEC_B32_MAX_STATEFUL}: {m}")

    print("Part B: SHRINCS-B32 with n = 32 (the doc line's '32-byte digests')")
    s = sizes(32, *SETS["SHRINCS-B32"])
    match = s["stateless"] == SPEC_STATELESS["SHRINCS-B32"]
    rule = s["max_stateful"] < s["stateless"]
    print(f"  public_key={s['public_key']} max_stateful={s['max_stateful']} stateless={s['stateless']} "
          f"spec_stateless={SPEC_STATELESS['SHRINCS-B32']} match={match} max_stateful<stateless={rule}")
    ok &= (not match) and (not rule)
    print("  digest bits: n = 16 ->", 16 * 8, "; n = 32 ->", 32 * 8)
    print("  2^hsl for SHRINCS-B32 = 2^32 =", 2 ** 32, "(signature count, 4-params.tex L34)")

    if len(sys.argv) > 1:
        print("Part C: src/constants.rs read as text")
        path = sys.argv[1].rstrip("/\\") + "/src/constants.rs"
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        print(f"  L187: {lines[186].strip()}")
        n_defs = [(i + 1, t.strip()) for i, t in enumerate(lines) if re.search(r"\bconst N\s*:", t)]
        for i, t in n_defs:
            print(f"  L{i}: {t}")
        start = next(i for i, t in enumerate(lines) if t.startswith("impl Params for SHRINCS_B32"))
        end = next(i for i in range(start, len(lines)) if lines[i] == "}")
        body = lines[start:end + 1]
        override = any(re.search(r"\bconst N\s*:", t) for t in body)
        print(f"  impl Params for SHRINCS_B32: L{start + 1}-L{end + 1}, overrides N: {override}")
        hits = [i + 1 for i, t in enumerate(lines) if "256-bit" in t or "32-byte digests" in t]
        print(f"  lines containing '256-bit' or '32-byte digests': {hits}")
        ok &= (len(n_defs) == 1 and n_defs[0][0] == 43 and not override and hits == [187])

    print("RESULT:", "all checks as stated in the finding" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
