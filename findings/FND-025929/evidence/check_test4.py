#!/usr/bin/env python3
"""Clean-room check of Test 4 in the pinned test_desc.rs.

Reads the test source as text, applies its own K/K! and X/X! legend,
parses the Test 4 descriptor's two leaves, and counts the witness items
a script-path spend of each leaf needs (one per pk signature, plus the
script and control block). No repository code is imported or executed.
"""
import re
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "bitcoind-tests/tests/test_desc.rs"
lines = open(path, encoding="utf-8").read().splitlines()

legend = {}
for line in lines:
    m = re.match(r"\s*//\s*([KX])\s*:\s*(.*)", line)
    if m:
        legend[m.group(1)] = m.group(2).strip()
    m = re.match(r"\s*//\s*([KX]!):\s*(.*)", line)
    if m:
        legend[m.group(1)] = m.group(2).strip()
print("legend:", legend)

start = next(i for i, line in enumerate(lines) if line.strip() == "// Test 4: Force to spend with script spend. Unknown internal key and multiple script paths")
end = next(i for i in range(start + 1, len(lines)) if lines[i].strip().startswith("// Test 5:"))
block = lines[start:end]
comment = "\n".join(line.strip() for line in block if line.lstrip().startswith("//"))
descriptor = next(re.search(r'test_desc_satisfy\(cl, testdata, "([^"]+)"\)', line).group(1)
                 for line in block if "test_desc_satisfy" in line)
assertion = next(line.strip() for line in block if "assert!" in line)
print("comment:\n" + comment)
print("descriptor:", descriptor)
print("assertion:", assertion)


def split_top(text):
    parts, start, depth = [], 0, 0
    for i, char in enumerate(text):
        if char in "({[":
            depth += 1
        elif char in ")}]":
            depth -= 1
        elif char == "," and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    parts.append(text[start:])
    return parts


assert descriptor.startswith("tr(") and descriptor.endswith(")")
inner_key, tree = split_top(descriptor[3:-1])
assert inner_key == "X!" and tree.startswith("{") and tree.endswith("}")
leaf_texts = split_top(tree[1:-1])
leaf_keys = [re.findall(r"pk\((X\d+!?)\)", leaf) for leaf in leaf_texts]
print("leaf keys:", [key for group in leaf_keys for key in group])
for group in leaf_keys:
    for key in group:
        known = not key.endswith("!")
        print(f"  {key}: {'known' if known else 'unknown'} per legend")

# Each pk needs one signature; a script-path witness also carries script +
# control block.
for leaf in leaf_texts:
    sigs = leaf.count("pk(")
    print(f"leaf {leaf}: signatures={sigs}, script-path witness items={sigs + 2}")

comment_key = re.search(r"Leaf 1 -> pk\((X\d+!?)\)", comment).group(1)
code_key = leaf_keys[0][0]
print(f"comment leaf-1 key={comment_key}; descriptor leaf-1 key={code_key}; "
      f"mismatch={comment_key != code_key}")
assert comment_key == "X1!" and code_key == "X1"
assert [leaf.count("pk(") + 2 for leaf in leaf_texts] == [3, 4]