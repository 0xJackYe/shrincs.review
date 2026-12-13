#!/usr/bin/env python3
"""Own model of which builds of shrincs-rs (f597f79) can compile, and why not.

Python standard library only. It builds and runs nothing from the pinned
repository. The tables below are retyped from reading Cargo.toml L10-L32,
src/lib.rs L39-L62, src/wasm.rs L1-L11, src/pors_fp.rs L172/L279/L323 and
src/wots_c.rs L125/L205/L233.

Part A  predicted outcome for every selection of the features std,
        wasm-nodejs and wasm-web on three targets.
Part B  given the sandbox summary (evidence/sandbox/summary.txt) as argv[1]:
        compare the prediction with each of the 29 observed rows.
Part C  given a shrincs-rs checkout as argv[2]: read the five files as text
        (data only) and confirm the lines the model rests on.

Usage: python -I cfg_model.py [summary.txt [path-to-shrincs-rs-checkout]]
"""
import itertools
import pathlib
import re
import sys

# Cargo.toml L13-L24. "dep:x" switches an optional dependency on; a plain name is another feature.
FEATURES = {
    "std": ["dep:getrandom", "dep:aes"],
    "wasm-nodejs": ["std", "dep:wasm-bindgen", "getrandom/js"],
    "wasm-web": ["std", "dep:rayon", "dep:wasm-bindgen", "dep:wasm-bindgen-rayon", "getrandom/js"],
    "kat-tests": [],
}
# Cargo.toml L10-L11: crate-type = ["cdylib", "rlib"]. Cargo passes both to rustc on every build of
# the library, also when the crate is somebody's dependency.
CRATE_TYPES = ("cdylib", "rlib")

# name: (is wasm32, can the target produce a cdylib). The third value for the bare-metal target is
# an assumption (rustc drops crate types a target cannot produce); the sandbox has no row for it.
TARGETS = {
    "x86_64-unknown-linux-gnu": (False, True),
    "wasm32-unknown-unknown": (True, True),
    "riscv64imac-unknown-none-elf": (False, False),
}

# Failure classes. Each has the text that identifies it in compiler output.
DEP_JS = ("dependency getrandom refuses wasm32-unknown-unknown without its js feature (by design)",
          'you may need to enable the "js" feature')
DEP_ATOMICS = ("dependency wasm-bindgen-rayon refuses wasm32 without atomics (by design, README L151-L161)",
               "Did you forget to enable `atomics`")
NO_ALLOC = ("cdylib without std: no global allocator, no panic handler",
            "no global memory allocator found")
NO_BINDGEN = ("src/wasm.rs is compiled but wasm-bindgen is not a dependency",
              "cannot find module or crate `wasm_bindgen`")
NO_SIGNING = ("src/wasm.rs calls key_gen, restore, sign_*, which need std",
              "cannot find function `key_gen` in module `shrincs`")
NO_GRIND = ("std on wasm32 with neither wasm feature: pors_grind and wots_grind have no definition",
            "cannot find function `pors_grind` in this scope")
TWO_GRINDS = ("both wasm features: pors_grind and wots_grind are defined twice",
              "the name `pors_grind` is defined multiple times")


def closure(selected):
    """Everything a feature selection switches on (features, dep:..., dependency features)."""
    on, todo = set(), list(selected)
    while todo:
        f = todo.pop()
        if f not in on:
            on.add(f)
            todo.extend(FEATURES.get(f, []))
    return on


def predict(target, selected, atomics_visible=False):
    """Return (dependency_blockers, crate_errors). Cargo stops at a dependency blocker, so the
    crate's own errors are only seen when the first list is empty."""
    wasm32, has_cdylib = TARGETS[target]
    on = closure(selected)
    std = "std" in on
    dep, own = [], []
    if wasm32 and "dep:getrandom" in on and "getrandom/js" not in on:
        dep.append(DEP_JS)
    if wasm32 and "dep:wasm-bindgen-rayon" in on and not atomics_visible:
        dep.append(DEP_ATOMICS)
    # src/lib.rs L58-L59: #[cfg(target_arch = "wasm32")] pub mod wasm;  (no feature in the condition)
    if wasm32:
        if "dep:wasm-bindgen" not in on:
            own.append(NO_BINDGEN)          # src/wasm.rs L5 and 22 #[wasm_bindgen] attributes
        if not std:
            own.append(NO_SIGNING)          # src/wasm.rs L237, L251, L271, L276, L285-L287, L298
    # crate-type cdylib: a final artifact; without std nothing in src/ supplies what it needs
    if "cdylib" in CRATE_TYPES and has_cdylib and not std:
        own.append(NO_ALLOC)
    # pors_grind / wots_grind: three cfg-selected definitions each
    if std:
        defs = sum([
            not wasm32,                           # pors_fp.rs L172, wots_c.rs L125
            wasm32 and "wasm-nodejs" in on,       # pors_fp.rs L279, wots_c.rs L205
            wasm32 and "wasm-web" in on,          # pors_fp.rs L323, wots_c.rs L233
        ])
        if defs == 0:
            own.append(NO_GRIND)            # called at pors_fp.rs L620, wots_c.rs L350
        if defs > 1:
            own.append(TWO_GRINDS)
    return dep, own


def verdict(dep, own):
    if dep:
        return "FAIL (dependency)"
    return "FAIL" if own else "ok"


def part_a():
    print("Part A: predicted outcome, all selections of std / wasm-nodejs / wasm-web")
    print("(atomics not visible to cfg, as on a stable toolchain)\n")
    for target in TARGETS:
        for bits in itertools.product((0, 1), repeat=3):
            sel = [f for f, b in zip(("std", "wasm-nodejs", "wasm-web"), bits) if b]
            dep, own = predict(target, sel)
            why = "; ".join(c[0] for c in dep + own)
            if dep and own:
                why = "; ".join(c[0] for c in dep) + " | behind it: " + "; ".join(c[0] for c in own)
            print(f"  {target:30} {','.join(sel) or '(none)':28} {verdict(dep, own):18} {why}")
        print()
    print("  A wasm feature switches std on (Cargo.toml L16-L23), so 'wasm-web' and 'std,wasm-web' are")
    print("  the same build.")
    print("  The bare-metal row for (none) is 'ok' only under the assumption that rustc drops the")
    print("  cdylib crate type there. It is the one target the crate's CI builds without std.\n")


# The 29 sandbox rows: (target, features, atomics visible to cfg, note).
# Rows 23, 24 and 29 build a small crate that depends on shrincs-rs with default-features = false;
# the dependency is compiled with the same crate types, so the model treats it like rows 2 and 8.
X, W, R = "x86_64-unknown-linux-gnu", "wasm32-unknown-unknown", "riscv64imac-unknown-none-elf"
ALL = ["std", "wasm-nodejs", "wasm-web", "kat-tests"]
MATRIX = [(W, ["std"]), (W, []), (W, ["std"]), (W, ["wasm-nodejs"]), (W, ["wasm-web"]),
          (W, ["wasm-nodejs", "wasm-web"]), (X, ["std"]), (X, []), (X, ALL)]
ROWS = {}
for i, (t, f) in enumerate(MATRIX):
    ROWS[i + 1] = (t, f, False, "toolchain 1.95.0")
    ROWS[i + 10] = (t, f, False, "toolchain stable 1.100.1")
ROWS.update({
    19: (W, ["std", "getrandom/js"], False, "std plus getrandom/js, no wasm feature"),
    20: (W, ["wasm-web"], False, "RUSTFLAGS +atomics on a stable compiler: not visible to cfg"),
    21: (W, ["wasm-nodejs", "wasm-web"], False, "same"),
    22: (W, ALL, False, "same"),
    23: (W, [], False, "no_std crate depending on shrincs-rs, default-features = false"),
    24: (X, [], False, "no_std crate depending on shrincs-rs, default-features = false"),
    25: (R, [], False, "target not installed in the image: row is inconclusive"),
    26: (W, ["wasm-web"], True, "RUSTC_BOOTSTRAP=1, atomics visible"),
    27: (W, ["wasm-nodejs", "wasm-web"], True, "RUSTC_BOOTSTRAP=1, atomics visible"),
    28: (W, ALL, True, "RUSTC_BOOTSTRAP=1, atomics visible"),
    29: (X, [], False, "std crate depending on shrincs-rs, default-features = false"),
})


def read_summary(path):
    rows, last = {}, None
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(\d+)\s+\S+\s+.*?exit=(\d+)", line)
        if m:
            last = int(m.group(1))
            rows[last] = [int(m.group(2)), ""]
            continue
        m = re.match(r"^\s+first: (.*)$", line)
        if m and last is not None:
            rows[last][1] = m.group(1)
    return rows


def part_b(path):
    print(f"Part B: prediction against the observed sandbox rows ({pathlib.Path(path).name})\n")
    seen = read_summary(path)
    bad = 0
    for n in sorted(ROWS):
        target, feats, atomics, note = ROWS[n]
        dep, own = predict(target, feats, atomics)
        exit_code, first = seen[n]
        if n == 25:
            ok = exit_code != 0 and "can't find crate for `core`" in first
            print(f"  row {n:2}  not compared   observed exit={exit_code} ({first[:44]}): {note}")
            bad += not ok
            continue
        classes = dep if dep else own
        if not classes:
            ok = exit_code == 0 and first == "none"
            expect = "ok"
        else:
            # the first error cargo prints must be one of the predicted classes
            ok = exit_code != 0 and any(c[1] in first for c in classes)
            expect = "FAIL: " + "; ".join(c[0].split(":")[0] for c in classes)
        bad += not ok
        tgt = target.split("-")[0]
        print(f"  row {n:2}  {'MATCH   ' if ok else 'MISMATCH'}  {tgt:7} {','.join(feats) or '(none)':38} "
              f"observed exit={exit_code:<3} predicted {expect}")
    print(f"\n  rows compared: {len(ROWS) - 1}, mismatches: {bad}, not compared: 1 (row 25)\n")
    kinds = pathlib.Path(path).with_name("error-kinds.txt")
    if kinds.exists():
        # For the five rows whose output is in the package: every predicted class must appear among
        # the row's error lines, and no class the model does not predict may appear.
        blocks = {}
        for block in kinds.read_text(encoding="utf-8").split("== out-")[1:]:
            blocks[int(block.split(".txt")[0])] = block
        every = (DEP_JS, DEP_ATOMICS, NO_ALLOC, NO_BINDGEN, NO_SIGNING, NO_GRIND, TWO_GRINDS)
        print("  all error lines of the rows kept in the package (error-kinds.txt):")
        for n in sorted(blocks):
            target, feats, atomics, _ = ROWS[n]
            dep, own = predict(target, feats, atomics)
            want = {c[1] for c in (dep if dep else own)}
            got = {c[1] for c in every if c[1] in blocks[n]}
            ok = want == got
            bad += not ok
            print(f"  row {n:2}  {'MATCH   ' if ok else 'MISMATCH'}  classes present: {len(got)}, predicted: {len(want)}")
        print()
    return bad


def part_c(root):
    print("Part C: the lines the model rests on, read as text from the checkout\n")
    root = pathlib.Path(root)

    def lines(rel):
        return (root / rel).read_text(encoding="utf-8").splitlines()

    bad = 0

    def check(label, cond):
        nonlocal bad
        bad += not cond
        print(f"  {'ok  ' if cond else 'FAIL'}  {label}")

    cargo = lines("Cargo.toml")
    check('Cargo.toml L11 is crate-type = ["cdylib", "rlib"]', cargo[10].strip() == 'crate-type = ["cdylib", "rlib"]')
    check('Cargo.toml L14 default = ["std"]', cargo[13].strip() == 'default = ["std"]')
    check("Cargo.toml L16 wasm-nodejs switches on dep:wasm-bindgen", "dep:wasm-bindgen" in cargo[15])
    check("Cargo.toml L31 wasm-bindgen is optional", cargo[30].startswith("wasm-bindgen =") and "optional = true" in cargo[30])
    lib = lines("src/lib.rs")
    check("src/lib.rs L39 is #![no_std]", lib[38].strip() == "#![no_std]")
    check('src/lib.rs L58-L59 gate the wasm module on target_arch = "wasm32" only',
          lib[57].strip() == '#[cfg(target_arch = "wasm32")]' and lib[58].strip() == "pub mod wasm;")
    wasm = lines("src/wasm.rs")
    check("src/wasm.rs L5 imports wasm_bindgen unconditionally", wasm[4].strip() == "use wasm_bindgen::prelude::*;")
    check("src/wasm.rs has 22 #[wasm_bindgen...] attributes", sum(l.lstrip().startswith("#[wasm_bindgen") for l in wasm) == 22)
    for rel, name, nums in (("src/pors_fp.rs", "pors_grind", (172, 279, 323)), ("src/wots_c.rs", "wots_grind", (125, 205, 233))):
        src = lines(rel)
        want = ['#[cfg(all(feature = "std", not(target_arch = "wasm32")))]',
                '#[cfg(all(target_arch = "wasm32", feature = "std", feature = "wasm-nodejs"))]',
                '#[cfg(all(target_arch = "wasm32", feature = "std", feature = "wasm-web"))]']
        got = all(src[n - 1].strip() == w and src[n].startswith(f"pub fn {name}<") for n, w in zip(nums, want))
        check(f"{rel} L{nums[0]}, L{nums[1]}, L{nums[2]}: the three cfg conditions on {name}", got)
        check(f"{rel}: exactly three definitions of {name}", sum(l.startswith(f"pub fn {name}<") for l in src) == 3)
    hits = []
    for p in sorted((root / "src").glob("*.rs")):
        text = p.read_text(encoding="utf-8")
        hits += [p.name for word in ("global_allocator", "panic_handler") if word in text]
    check("no file in src/ contains global_allocator or panic_handler", not hits)
    print(f"\n  checks failed: {bad}\n")
    return bad


if __name__ == "__main__":
    part_a()
    failed = 0
    if len(sys.argv) > 1:
        failed += part_b(sys.argv[1])
    if len(sys.argv) > 2:
        failed += part_c(sys.argv[2])
    print("RESULT:", "all checks passed" if not failed else f"{failed} check(s) failed")
    sys.exit(1 if failed else 0)
