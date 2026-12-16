# Same descriptor text mr({pk_mr(shrincs(A)),pk_mr(shrincs(B))}) under the two libraries' leaf templates.
import hashlib
def th(tag, data):
    t = hashlib.sha256(tag.encode()).digest(); return hashlib.sha256(t + t + data).digest()
def leaf(ver, script): return th("TapLeaf", bytes([ver, len(script)]) + script)
def branch(a, b): return th("TapBranch", min(a, b) + max(a, b))
# Descriptor checksum (BIP 380), identical code in both libraries.
INPUT = "0123456789()[],'/*abcdefgh@:$%{}IJKLMNOPQRSTUVWXYZ&+-.;<=>?!^_|~ijklmnopqrstuvwxyzABCDEFGH`#\"\\ "
CS = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
def polymod(c, v):
    c0 = c >> 35; c = ((c & 0x7ffffffff) << 5) ^ v
    for i, g in enumerate([0xf5dee51989, 0xa9fdca3312, 0x1bab10e32d, 0x3706b1677a, 0x644d626ffd]):
        if c0 >> i & 1: c ^= g
    return c
def checksum(s):
    c, cls, cc = 1, 0, 0
    for ch in s:
        pos = INPUT.find(ch); c = polymod(c, pos & 31); cls = cls * 3 + (pos >> 5); cc += 1
        if cc == 3: c = polymod(c, cls); cls = 0; cc = 0
    if cc: c = polymod(c, cls)
    for _ in range(8): c = polymod(c, 0)
    c ^= 1; return "".join(CS[(c >> (5 * (7 - j))) & 31] for j in range(8))
A = bytes(range(1, 49)); B = bytes(range(101, 149))
desc = "mr({pk_mr(shrincs(%s)),pk_mr(shrincs(%s))})" % (A.hex(), B.hex())
print("descriptor#checksum:", desc[:40] + "...#" + checksum(desc))
hc = lambda k: bytes([48]) + k + bytes([0xd2])          # bdk-hashcover: <48-byte key> OP_CHECKSHRINCS, leaf 0xc0
dv = lambda k: bytes([49, 0x01]) + k + bytes([0xac])    # rust-miniscript-dev: <0x01 || key> OP_CHECKSIG, leaf 0xc2
r_hc = branch(leaf(0xc0, hc(A)), leaf(0xc0, hc(B)))
r_dv = branch(leaf(0xc2, dv(A)), leaf(0xc2, dv(B)))
print("bdk-hashcover root      :", r_hc.hex())
print("rust-miniscript-dev root:", r_dv.hex())
print("same output:", r_hc == r_dv)
