#!/usr/bin/env python3
"""Checks behind FND-050524. Standard library only; reads every input as data.

Run:
    python3 -I check_claim.py FULL MAIN REF_OLD REF_NEW

    FULL     checkout of SHRINCS/libshrincs at 8d3798fe60f03e12ad71669e55e1e993d7737029
    MAIN     checkout of SHRINCS/libshrincs at e33b4a62a686330f68b043e1c75ff70deeb8db71
    REF_OLD  impl/shrincs.py of SHRINCS/shrincs-bip at 86cfca6ddcf79da87cd9a6d0ddc388cf43176b95
    REF_NEW  impl/shrincs.py of SHRINCS/shrincs-bip at 4fe68e3a68fd58be6b0e19436ff6fb7a3357a291

Nothing is imported, built or executed from these inputs. The Python files are
parsed with ast.parse; the Rocq file is read as text. The script prints
repository-relative paths, line numbers, counts and names only.
"""
import ast
import hashlib
import os
import sys

OLD = "86cfca6ddcf79da87cd9a6d0ddc388cf43176b95"
NEW = "4fe68e3a68fd58be6b0e19436ff6fb7a3357a291"
EXPECT_BLOB = {
    "generator": "a91f8b6f7d60aff34ea68d4fe578d287e63f5ef5",
    "spec_full": "720ac3c13c19e078a6d648536f3113fff2d744ad",
    "readme_full": "5d1a68eb9ef53a285e3a8ac7b8d90493cbdf53bc",
    "proof_readme_full": "f41c533359aefb4d3be8c263e4f74f9303c15daf",
    "spec_main": "448f38ad3e399b423066553b7f4d096eaab8f8c9",
    "ref_old": "7906be5a26c890f4843cd371a2bb737f69fa522d",
    "ref_new": "4e7269af3d0e53b0670c1703bc4cb6a063580fb8",
}
ok = []


def check(label, value):
    ok.append(bool(value))
    print(f"  [{'ok' if value else 'FAIL'}] {label}")


def data(path):
    with open(path, "rb") as handle:
        return handle.read()


def blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def lines(raw):
    return raw.decode("utf-8", "replace").split("\n")


# ---------------------------------------------------------------- inputs
full, main, ref_old_path, ref_new_path = sys.argv[1:5]
gen_full = data(os.path.join(full, "test/spec/gen_vectors.py"))
gen_main = data(os.path.join(main, "test/spec/gen_vectors.py"))
spec_full = data(os.path.join(full, "proof/spec.v"))
spec_main = data(os.path.join(main, "proof/spec.v"))
readme_full = data(os.path.join(full, "README.md"))
proof_readme_full = data(os.path.join(full, "proof/README.md"))
ref_old = data(ref_old_path)
ref_new = data(ref_new_path)

print("1. Git blob ids, computed here from the bytes")
for label, raw in (("generator", gen_full), ("spec_full", spec_full), ("readme_full", readme_full),
                   ("proof_readme_full", proof_readme_full), ("spec_main", spec_main),
                   ("ref_old", ref_old), ("ref_new", ref_new)):
    check(f"{label}: {blob(raw)}", blob(raw) == EXPECT_BLOB[label])
check("generator on the main checkout is the same blob as on the full checkout", blob(gen_main) == blob(gen_full))

# ---------------------------------------------------------------- the texts
print("2. The texts that name a commit (line numbers, 1-based)")
g = lines(gen_full)
check("gen_vectors.py 16-17: 'must be at PINNED_COMMIT' ... 'transcribes exactly that file'",
      "must be at PINNED_COMMIT" in g[15] and "proof/spec.v transcribes exactly that file" in g[16])
check("gen_vectors.py 26: PINNED_COMMIT is the 40-character id 86cfca6...", g[25] == f'PINNED_COMMIT = "{OLD}"')
check("gen_vectors.py 27: REFERENCE is impl/shrincs.py", g[26] == 'REFERENCE = "impl/shrincs.py"')
check("gen_vectors.py 40-45: load_reference compares HEAD with PINNED_COMMIT and asks git status about REFERENCE",
      g[39].startswith("def load_reference(") and '"rev-parse", "HEAD"' in g[40] and "head != PINNED_COMMIT" in g[41]
      and "sys.exit(" in g[42] and '"status", "--porcelain", "--", REFERENCE' in g[43] and "sys.exit(" in g[44])
s = lines(spec_full)
check("proof/spec.v 9-10 (full): 'transcription of impl/shrincs.py from shrincs-bip, commit' + 40-character id 4fe68e3...",
      "A transcription of impl/shrincs.py from shrincs-bip, commit" in s[8] and s[9].strip() == NEW + ".")
r = lines(readme_full)
check("README.md 16 (full): names proof/spec.v and 'at commit `4fe68e3`' (7 characters, no file name of the reference)",
      "proof/spec.v" in r[15] and "at commit `4fe68e3`" in r[15] and "impl/shrincs.py" not in r[15] and NEW not in r[15])
p = lines(proof_readme_full)
check("proof/README.md 5 (full): 'impl/shrincs.py` at commit `4fe68e3`' (7 characters)",
      "`impl/shrincs.py` at commit `4fe68e3`" in p[4] and NEW not in p[4])
m = lines(spec_main)
check("proof/spec.v 9 (main): names 86cfca6... and 'Only what WOTS+C uses is transcribed'",
      OLD in m[8] and "Only what WOTS+C uses is transcribed" in m[8])

print("3. Every line in the full checkout that has '86cfca6', '4fe68e3' or 'transcribes exactly'")
hits = {"86cfca6": [], "4fe68e3": [], "transcribes exactly": []}
count = 0
for root, dirs, files in os.walk(full):
    dirs[:] = sorted(d for d in dirs if d != ".git")
    for name in sorted(files):
        path = os.path.join(root, name)
        if os.path.islink(path):
            continue
        count += 1
        raw = data(path)
        if not any(key.encode() in raw for key in hits):
            continue
        for number, text in enumerate(lines(raw), 1):
            for key in hits:
                if key in text:
                    hits[key].append(f"{os.path.relpath(path, full)}:{number}")
print(f"  files read: {count}")
for key in hits:
    print(f"  {key!r}: {len(hits[key])} lines: {', '.join(hits[key])}")
check("86cfca6 only at test/spec/gen_vectors.py:26 and test/spec/vectors/wots_c.kat:3",
      hits["86cfca6"] == ["test/spec/gen_vectors.py:26", "test/spec/vectors/wots_c.kat:3"])
check("'transcribes exactly' only at test/spec/gen_vectors.py:17", hits["transcribes exactly"] == ["test/spec/gen_vectors.py:17"])
check("4fe68e3 at README.md:16, proof/README.md:5 and proof/spec.v:10",
      {"README.md:16", "proof/README.md:5", "proof/spec.v:10"} <= set(hits["4fe68e3"]))

# ---------------------------------------------------------------- the two reference files
print("4. The two reference files, compared as syntax trees (ast.parse, nothing imported)")


def toplevel(raw):
    tree = ast.parse(raw)
    named, unnamed = {}, []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            named[node.name] = node
        elif isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) for t in node.targets):
            for target in node.targets:
                named[target.id] = node
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            named[node.target.id] = node
        else:
            unnamed.append(ast.dump(node))
    return named, unnamed


old, old_rest = toplevel(ref_old)
new, new_rest = toplevel(ref_new)
changed = sorted(n for n in old if n in new and ast.dump(old[n]) != ast.dump(new[n]))
added = sorted(n for n in new if n not in old)
removed = sorted(n for n in old if n not in new)
print(f"  top-level names: {len(old)} at 86cfca6, {len(new)} at 4fe68e3")
print(f"  different syntax tree: {changed}")
print(f"  only at 4fe68e3: {added}; only at 86cfca6: {removed}")
check("changed: hypertree_sign, hypertree_verify, fors_sign, fors_pubkey_from_sig; added: shrincs_extract_pubkey; removed: none",
      changed == ["fors_pubkey_from_sig", "fors_sign", "hypertree_sign", "hypertree_verify"]
      and added == ["shrincs_extract_pubkey"] and removed == [])
check(f"top-level statements that bind no name are equal ({len(old_rest)} and {len(new_rest)})", old_rest == new_rest)


def outside_body(node):
    return [ast.dump(d) for d in node.decorator_list], ast.dump(node.args), \
        ast.dump(node.returns) if node.returns else None


check("the four changed functions differ in their bodies only (decorators, arguments and return annotation are equal)",
      all(outside_body(old[n]) == outside_body(new[n]) for n in changed))
check("shrincs_extract_pubkey at 4fe68e3 is a plain function definition",
      isinstance(new["shrincs_extract_pubkey"], ast.FunctionDef))


def calls(node, name):
    return sum(1 for n in ast.walk(node) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == name)


def stored(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}


features = {
    "old": (calls(old["hypertree_sign"], "xmss_sign"), calls(old["hypertree_verify"], "xmss_pubkey_from_sig"),
            sorted(stored(old["fors_sign"]) & {"leaf_index", "tree_index"}),
            sorted(stored(old["fors_pubkey_from_sig"]) & {"leaf_index", "tree_index", "tree_offset", "signature_offset"})),
    "new": (calls(new["hypertree_sign"], "xmss_sign"), calls(new["hypertree_verify"], "xmss_pubkey_from_sig"),
            sorted(stored(new["fors_sign"]) & {"leaf_index", "tree_index"}),
            sorted(stored(new["fors_pubkey_from_sig"]) & {"leaf_index", "tree_index", "tree_offset", "signature_offset"})),
}
print(f"  86cfca6: xmss_sign calls in hypertree_sign {features['old'][0]}, xmss_pubkey_from_sig calls in hypertree_verify "
      f"{features['old'][1]}, fors_sign locals {features['old'][2]}, fors_pubkey_from_sig locals {features['old'][3]}")
print(f"  4fe68e3: xmss_sign calls in hypertree_sign {features['new'][0]}, xmss_pubkey_from_sig calls in hypertree_verify "
      f"{features['new'][1]}, fors_sign locals {features['new'][2]}, fors_pubkey_from_sig locals {features['new'][3]}")
check("86cfca6 has two calls per hypertree function and the locals leaf_index, tree_offset",
      features["old"] == (2, 2, ["leaf_index"], ["leaf_index", "tree_offset"]))
check("4fe68e3 has one call per hypertree function and the locals tree_index, signature_offset",
      features["new"] == (1, 1, ["tree_index"], ["signature_offset", "tree_index"]))
for label, table in (("86cfca6", old), ("4fe68e3", new)):
    print(f"  line ranges at {label}: " + ", ".join(
        f"{n} {table[n].lineno}-{table[n].end_lineno}" for n in changed + added if n in table))

# ---------------------------------------------------------------- spec.v on the full checkout
print("5. proof/spec.v on the full checkout at the five places (text only)")


def definition(name):
    start = next(i for i, text in enumerate(s) if text.startswith(f"Definition {name} "))
    end = next(i for i in range(start, len(s)) if s[i].rstrip().endswith("."))
    return start + 1, end + 1, "\n".join(s[start:end + 1])


want = {"hypertree_sign": (482, 495), "hypertree_verify": (497, 505), "fors_sign": (625, 643),
        "fors_pubkey_from_sig": (645, 664), "shrincs_extract_pubkey": (756, 757)}
text = {}
for name, span in want.items():
    first, last, body = definition(name)
    text[name] = body
    check(f"{name} is at lines {first}-{last}", (first, last) == span)
check("hypertree_sign: one 'xmss_sign ' call, one fold over 'iota 0 SPHX_LAYER_COUNT'",
      text["hypertree_sign"].count("xmss_sign ") == 1 and text["hypertree_sign"].count("(iota 0 SPHX_LAYER_COUNT)") == 1)
check("hypertree_verify: one 'xmss_pubkey_from_sig ' call, one fold over 'iota 0 SPHX_LAYER_COUNT'",
      text["hypertree_verify"].count("xmss_pubkey_from_sig ") == 1
      and text["hypertree_verify"].count("(iota 0 SPHX_LAYER_COUNT)") == 1)
check("fors_sign: has tree_index, has no leaf_index",
      "tree_index" in text["fors_sign"] and "leaf_index" not in text["fors_sign"])
check("fors_pubkey_from_sig: has signature_offset and tree_index, has no tree_offset and no leaf_index",
      "signature_offset" in text["fors_pubkey_from_sig"] and "tree_index" in text["fors_pubkey_from_sig"]
      and "tree_offset" not in text["fors_pubkey_from_sig"] and "leaf_index" not in text["fors_pubkey_from_sig"])
check("spec.v 12-13 says the hypertree and FORS keep the reference names and loop structure",
      "the hypertree and FORS preserve" in s[11] and "the reference names, parameter order and loop structure" in s[12])

# ---------------------------------------------------------------- what the generator can reach
print("6. Reference definitions the generator can reach")
gen_tree = ast.parse(gen_full)
generate = next(n for n in gen_tree.body if isinstance(n, ast.FunctionDef) and n.name == "generate")
parameter = generate.args.args[0].arg
seeds = sorted({n.attr for n in ast.walk(generate)
                if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == parameter})
other_uses = [n for n in ast.walk(gen_tree) if isinstance(n, ast.Name) and n.id == parameter
              and not any(n is a.value for a in ast.walk(gen_tree) if isinstance(a, ast.Attribute))]
print(f"  names taken from the reference module in generate({parameter}): {len(seeds)}: {', '.join(seeds)}")
check("17 names, all defined at both commits", len(seeds) == 17 and all(n in old and n in new for n in seeds))
check(f"the module object '{parameter}' is used only as '{parameter}.<name>'", other_uses == [])


def members(table):
    result = {}
    for name, node in table.items():
        if isinstance(node, ast.ClassDef):
            own = set()
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    own.add(item.name)
                elif isinstance(item, ast.Assign):
                    own |= {t.id for t in item.targets if isinstance(t, ast.Name)}
                elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    own.add(item.target.id)
            result[name] = own
    return result


def closure(table, wide):
    owned = members(table)
    seen, todo = set(), list(seeds)
    while todo:
        name = todo.pop()
        if name in seen or name not in table:
            continue
        seen.add(name)
        node = table[name]
        refs = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        if wide:
            dotted = {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}
            refs |= {cls for cls, own in owned.items() if own & dotted}
        todo.extend(refs & set(table))
    return seen


for wide, rule in ((False, "by name: every top-level name a reached definition mentions"),
                   (True, "wider: also every class that defines a member some reached definition accesses by dot")):
    reach_old, reach_new = closure(old, wide), closure(new, wide)
    differing = sorted(n for n in reach_old | reach_new
                       if n not in old or n not in new or ast.dump(old[n]) != ast.dump(new[n]))
    print(f"  rule ({rule}): {len(reach_old)} at 86cfca6, {len(reach_new)} at 4fe68e3")
    check("same set at both commits, every member has an equal syntax tree", reach_old == reach_new and differing == [])
    check("none of the five changed or added definitions is reached",
          not (set(changed) | set(added)) & (reach_old | reach_new))
holder = next(name for name, node in old.items() if node.lineno <= 161 <= node.end_lineno)
print(f"  line 161 at 86cfca6 (the one diff hunk that only adds comments) is inside top-level definition {holder!r}")
check(f"{holder} is reached under both rules and has an equal syntax tree at both commits",
      holder in closure(old, False) and holder in closure(old, True) and ast.dump(old[holder]) == ast.dump(new[holder]))
dynamic = ["globals(", "getattr(", "eval(", "exec(", "vars(", "locals(", "__dict__", "sys.modules", "importlib"]
check("neither reference file contains " + ", ".join(dynamic),
      not any(word.encode() in ref_old or word.encode() in ref_new for word in dynamic))

print(f"ALL CHECKS PASS: {all(ok)} ({sum(ok)} of {len(ok)})")
