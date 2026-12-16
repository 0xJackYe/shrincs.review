# idscan.py -- usage: python3 -I idscan.py <libshrincs checkout>/proof
# Reads the .v files as text only (comments included). Standard library, integers only.
import os, re, sys
root = sys.argv[1]
raw = {}
for d, _, names in os.walk(root):
    for n in names:
        if n.endswith('.v'):
            p = os.path.join(d, n)
            with open(p, encoding='utf-8') as fh:
                raw[os.path.relpath(p, root)] = fh.read().split('\n')
print('files', len(raw))
NATDEF = r'^\s*Definition\s+(\w+)\s*:\s*nat\s*:=\s*(\d+)\s*\.'
def rows(pattern, lo, hi):
    out = []
    for k in sorted(raw):
        for i, line in enumerate(raw[k]):
            for m in re.finditer(pattern, line):
                if lo <= int(m.group(m.lastindex)) <= hi:
                    out.append((k, i + 1, ' '.join(m.group(0).split())))
    return out
def show(title, found):
    print(title, len(found))
    for r in found: print('   %s:%d: %s' % r)
show('integers 2000..2004 anywhere in the text:', rows(r'(?<![\w.])(\d+)(?![\w])', 2000, 2004))
show('"mkloc N" with N in 2000..2004:', rows(r'\bmkloc\s+(\d+)\b', 2000, 2004))
show('"Definition NAME : nat := N." with N in 2000..2004:', rows(NATDEF, 2000, 2004))
show('"Definition NAME : nat := N." with N in 1500..1599:', rows(NATDEF, 1500, 1599))
show('"mkloc N" with N in 1500..1599:', rows(r'\bmkloc\s+(\d+)\b', 1500, 1599))
print('lines containing "identifiers occupy":')
for k in sorted(raw):
    for i, line in enumerate(raw[k]):
        if 'identifiers occupy' in line: print('   %s:%d: %s' % (k, i + 1, line.strip(' (*)')))
