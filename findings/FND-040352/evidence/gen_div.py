# SPDX-License-Identifier: MIT
# Clean-room generator: spends of a P2MR leaf of version 0xc0 that separate the large-element
# rules of shrincsnet/bitcoin-dev 52785a9 (unbounded initial elements that may not be copied,
# 520-byte pushes, no large final element) from bip-checkshrincs at bitcoin-hashcover/bips
# 8eb6515 (6,000-byte initial elements and pushes, copyable, may be the final element).
# Written from the BIP text and BIP 341/360 hashing rules; output is the node's vector format.
import hashlib, json, struct, sys

def th(tag, b):
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + b).digest()

def cs(n):
    if n < 0xfd: return bytes([n])
    if n <= 0xffff: return b'\xfd' + struct.pack('<H', n)
    return b'\xfe' + struct.pack('<I', n)

def push(d):
    n = len(d)
    if n < 0x4c: return bytes([n]) + d
    if n <= 0xff: return b'\x4c' + bytes([n]) + d
    if n <= 0xffff: return b'\x4d' + struct.pack('<H', n) + d
    return b'\x4e' + struct.pack('<I', n) + d

OP_0, OP_1, OP_IF, OP_ENDIF, OP_DROP, OP_2DROP, OP_DUP = 0x00, 0x51, 0x63, 0x68, 0x75, 0x6d, 0x76
OP_CHECKSHRINCS = 0xd2
DEAD = bytes([OP_0, OP_IF, OP_CHECKSHRINCS, OP_ENDIF])   # the opcode, never executed
SIBLING = hashlib.sha256(b'sibling leaf').digest()

def spend(script, items, comment, bip_valid, node_valid, expect_err):
    leaf = th('TapLeaf', bytes([0xc0]) + cs(len(script)) + script)
    a, b = sorted([leaf, SIBLING])
    root = th('TapBranch', a + b)
    spk = bytes([0x52, 0x20]) + root
    prevout = struct.pack('<q', 100000) + cs(len(spk)) + spk
    tx = (struct.pack('<i', 2) + cs(1) + hashlib.sha256(comment.encode()).digest() + struct.pack('<I', 0)
          + b'\x00' + struct.pack('<I', 0xffffffff) + cs(1) + struct.pack('<q', 90000) + cs(1) + b'\x51'
          + struct.pack('<I', 0))
    wit = [x.hex() for x in items] + [script.hex(), (bytes([0xc1]) + SIBLING).hex()]
    row = {'comment': comment, 'tx': tx.hex(), 'prevouts': [prevout.hex()], 'index': 0,
           'flags': 'P2SH,WITNESS,TAPROOT,P2MR,CHECKSHRINCS', 'bip_valid': bip_valid, 'node_valid_expected': node_valid}
    # Expected result is the BIP's.
    if bip_valid: row['success'] = {'scriptSig': '', 'witness': wit}
    else: row['failure'] = {'scriptSig': '', 'witness': wit}; row['error'] = expect_err
    return row

E1 = lambda n: b'\x01' * n
rows = [
 spend(bytes([OP_DROP, OP_1]) + DEAD, [E1(6000)], 'A1 6000-byte witness element, consumed', True, True, ''),
 spend(bytes([OP_DROP, OP_1]) + DEAD, [E1(6001)], 'A2 6001-byte witness element, consumed', False, True, 'Push value size limit exceeded'),
 spend(bytes([OP_DROP, OP_1]) + DEAD, [E1(100000)], 'A3 100000-byte witness element, consumed', False, True, 'Push value size limit exceeded'),
 spend(bytes([OP_DUP, OP_2DROP, OP_1]) + DEAD, [E1(600)], 'B1 OP_DUP of a 600-byte witness element', True, False, ''),
 spend(push(E1(600)) + bytes([OP_DROP, OP_1]) + DEAD, [], 'C1 600-byte push in the script', True, False, ''),
 spend(push(E1(6000)) + bytes([OP_DROP, OP_1]) + DEAD, [], 'C2 6000-byte push in the script', True, False, ''),
 spend(DEAD, [E1(600)], 'D1 600-byte final element', True, False, ''),
 spend(bytes([OP_DROP, OP_1]), [E1(600)], 'Z1 control: 600-byte element, script without the opcodes', False, False, 'Push value size limit exceeded'),
]
json.dump(rows, open(sys.argv[1], 'w'), indent=1)
print(len(rows))
