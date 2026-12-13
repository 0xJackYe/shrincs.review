# Written for FND-000788. Computes the BIP 341 signature message with the BIP 342 extension
# (ext_flag 1, key_version set as P2MR 0xc2 does) for two different transactions that spend
# the same P2MR output, and compares the TapSighash under every sighash type the 0xc2 leaf
# version allows. Standard library only; no upstream code.
import hashlib, struct

def sha(b): return hashlib.sha256(b).digest()
def tagged(tag, b): t = sha(tag.encode()); return sha(t + t + b)
def cs(n): return bytes([n]) if n < 0xfd else b'\xfd' + struct.pack('<H', n)
def ser_out(v, spk): return struct.pack('<q', v) + cs(len(spk)) + spk

def sigmsg(tx, prevouts, i, ht, leaf_hash, key_version):
    acp, out = ht & 0x80, ht & 0x03
    m = bytes([ht]) + struct.pack('<i', tx['version']) + struct.pack('<I', tx['locktime'])
    if not acp:
        m += sha(b''.join(txid + struct.pack('<I', n) for (txid, n, _) in tx['ins']))
        m += sha(b''.join(struct.pack('<q', v) for (v, _) in prevouts))
        m += sha(b''.join(cs(len(s)) + s for (_, s) in prevouts))
        m += sha(b''.join(struct.pack('<I', q) for (_, _, q) in tx['ins']))
    if out not in (2, 3):
        m += sha(b''.join(ser_out(v, s) for (v, s) in tx['outs']))
    m += bytes([1 * 2 + 0])  # ext_flag 1, no annex
    if acp:
        txid, n, q = tx['ins'][i]; v, s = prevouts[i]
        m += txid + struct.pack('<I', n) + struct.pack('<q', v) + cs(len(s)) + s + struct.pack('<I', q)
    else:
        m += struct.pack('<I', i)
    if out == 3:
        m += sha(ser_out(*tx['outs'][i]))
    m += leaf_hash + bytes([key_version]) + struct.pack('<I', 0xFFFFFFFF)
    return tagged('TapSighash', b'\x00' + m)

p2mr_spk = b'\x52\x20' + bytes(range(32))          # OP_2 <32 bytes>: the spent P2MR output
other_spk = b'\x52\x20' + bytes(range(32, 64))
leaf_hash = sha(b'example leaf')
mine = (bytes(32 * [0x11]), 0, 0xfffffffd)
theirs = (bytes(32 * [0x22]), 1, 0xfffffffd)

# Transaction A: one input (ours), one output.
A = {'version': 2, 'locktime': 0, 'ins': [mine], 'outs': [(90_000, other_spk)]}
pa = [(100_000, p2mr_spk)]
# Transaction B: same input at the same index, a second input someone else added, other outputs.
B = {'version': 2, 'locktime': 0, 'ins': [mine, theirs],
     'outs': [(90_000, other_spk), (5_000, bytes.fromhex('0014') + bytes(20))]}
pb = [(100_000, p2mr_spk), (7_000, other_spk)]
# Transaction C: same single input, a different output only.
C = {'version': 2, 'locktime': 0, 'ins': [mine], 'outs': [(80_000, bytes.fromhex('0014') + bytes(20))]}
pc = pa

def txid(tx):
    b = struct.pack('<i', tx['version']) + cs(len(tx['ins']))
    for (t, n, q) in tx['ins']: b += t + struct.pack('<I', n) + b'\x00' + struct.pack('<I', q)
    b += cs(len(tx['outs'])) + b''.join(ser_out(v, s) for (v, s) in tx['outs']) + struct.pack('<I', tx['locktime'])
    return sha(sha(b))[::-1].hex()

print('txid A', txid(A)); print('txid B', txid(B)); print('txid C', txid(C))
print('type  A==B  A==C   (key_version 0x01, input 0, leaf hash fixed)')
for ht in (0x01, 0x02, 0x03, 0x81, 0x82, 0x83):
    a = sigmsg(A, pa, 0, ht, leaf_hash, 0x01)
    print(f'0x{ht:02x}  {str(a == sigmsg(B, pb, 0, ht, leaf_hash, 0x01)):5} {str(a == sigmsg(C, pc, 0, ht, leaf_hash, 0x01)):5}')
