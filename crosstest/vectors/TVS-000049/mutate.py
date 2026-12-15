# SPDX-License-Identifier: MIT
import subprocess, json, os
SRC = '/home/claude/build/bitcoin-dev/src/crypto/shrincs.cpp'
orig = open(SRC).read().split('\n')
M = {
 'M01 delete pubkey size check (L337)': (337, ''),
 'M02 delete context length check (L338)': (338, ''),
 'M03 delete empty-signature check (L342)': (342, ''),
 'M04 delete stateful size bounds (L352)': (352, ''),
 'M05 delete exact length check (L359)': (359, ''),
 'M06 delete leaf_index range check (L364)': (364, ''),
 'M07 range check without the depth < 64 guard (L364)': (364, '    if (leaf_index >= (uint64_t{1} << (leaf_depth & 63))) return false;'),
 'M08 range check off by one, > instead of >= (L364)': (364, '    if (leaf_depth < FXMSS_INDEX_BITS && leaf_index > (uint64_t{1} << leaf_depth)) return false;'),
 'M09 delete digit-sum check (L304)': (304, ''),
 'M10 ShiftRight without the shift >= 64 guard (L171)': (171, '    return x >> (shift & 63);'),
 'M11 auth-path order inverted (L328)': (328, '        node = hasher.Parent(parent, *node, xmss_auth.subspan(level * N, N), !(ancestor_index & 1));'),
 'M12 index width not capped at 64 bits (L356)': (356, '    const size_t leaf_index_size{(size_t{leaf_depth} + 7) / 8};'),
 'M14 delete only the upper size bound (L352)': (352, '    if (sig.size() < STATEFUL_SIGNATURE_SIZE_MIN) return false;'),
 'M15 delete only the lower size bound (L352)': (352, '    if (sig.size() > STATEFUL_SIGNATURE_SIZE_MAX) return false;'),
 'M13 stateful hash skips the context (L374)': (374, ''),
}
rows = [json.loads(l) for l in open('vectors.jsonl')]
inp = open('in.txt').read()
res = {}
for name, (ln, rep) in M.items():
    src = list(orig); src[ln - 1] = rep
    path = '/tmp/shrincs_mut.cpp'; open(path, 'w').write('\n'.join(src))
    b = subprocess.run(['bash', 'build.sh', path, '/tmp/vmut'], capture_output=True, text=True)
    if not os.path.exists('/tmp/vmut'):
        res[name] = 'build-failed: ' + b.stdout[-200:]; continue
    r = subprocess.run(['unshare', '-rn', '/tmp/vmut'], input=inp, capture_output=True, text=True, timeout=600)
    out = r.stdout.split()
    killers = []
    for i, row in enumerate(rows):
        exp = int(row['expected']['valid'])
        got = out[i] if i < len(out) else 'crash'
        if got != str(exp): killers.append(row['id'] + ('' if got in '01' else '(' + got + ')'))
    if len(out) < len(rows): killers.append(f'crash after {len(out)} rows rc={r.returncode}')
    res[name] = killers
    os.remove('/tmp/vmut')
json.dump(res, open('mutation.json', 'w'), indent=1)
for k, v in res.items(): print(k, '->', 'SURVIVED' if not v else f'killed by {len(v)}: ' + ', '.join(v[:4]))
