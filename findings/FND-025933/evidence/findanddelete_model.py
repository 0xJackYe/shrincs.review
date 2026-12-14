#!/usr/bin/env python3
"""Independent model of the Python helper and C++ consensus FindAndDelete."""

OP_0 = 0x00
OP_1 = 0x51
OP_2 = 0x52


def raw_iter(script):
    i = 0
    while i < len(script):
        start = i
        opcode = script[i]
        i += 1
        if opcode > 0x4E:
            yield opcode, None, start
            continue
        if opcode < 0x4C:
            size = opcode
        elif opcode == 0x4C:
            size = script[i]
            i += 1
        elif opcode == 0x4D:
            size = script[i] | (script[i + 1] << 8)
            i += 2
        else:
            size = script[i] | (script[i + 1] << 8) | (script[i + 2] << 16) | (script[i + 3] << 24)
            i += 4
        data = script[i:i + size]
        if len(data) < size:
            raise ValueError("truncated push")
        i += size
        yield opcode, data, start


def python_findanddelete(script, sig):
    result = b""
    last_sop_idx = sop_idx = 0
    skip = True
    for _opcode, _data, sop_idx in raw_iter(script):
        if not skip:
            result += script[last_sop_idx:sop_idx]
        last_sop_idx = sop_idx
        skip = script[sop_idx:sop_idx + len(sig)] == sig
    if not skip:
        result += script[last_sop_idx:]
    return result


def cpp_getop(script, pc):
    if pc >= len(script):
        return None
    opcode = script[pc]
    pc += 1
    if opcode <= 0x4E:
        if opcode < 0x4C:
            size = opcode
        elif opcode == 0x4C:
            if pc >= len(script):
                return len(script), False
            size = script[pc]
            pc += 1
        elif opcode == 0x4D:
            if pc + 1 >= len(script):
                return len(script), False
            size = script[pc] | (script[pc + 1] << 8)
            pc += 2
        else:
            if pc + 3 >= len(script):
                return len(script), False
            size = script[pc] | (script[pc + 1] << 8) | (script[pc + 2] << 16) | (script[pc + 3] << 24)
            pc += 4
        pc += size
        if pc > len(script):
            return len(script), False
    return pc, True


def cpp_findanddelete(script, sig):
    if not sig:
        return script
    result = bytearray()
    pc = 0
    pc2 = 0
    found = 0
    while True:
        result += script[pc2:pc]
        while len(script) - pc >= len(sig) and script[pc:pc + len(sig)] == sig:
            pc += len(sig)
            found += 1
        pc2 = pc
        step = cpp_getop(script, pc)
        if step is None:
            break
        pc, ok = step
        if not ok:
            break
    if found:
        result += script[pc2:]
        return bytes(result)
    return script


CASES = [
    ("empty removal is a no-op", "5152", "", "5152"),
    ("two-opcode removal", "00005151", "0051", "0051"),
    ("two removals", "000051005151", "0051", "0051"),
    ("push-prefix removal", "0302ff030302ff03", "03", "02ff0302ff03"),
    ("sequence spans opcodes", "02feed5169", "02feed51", "69"),
    ("sequence spans opcodes after prefix", "516902feed5169", "02feed51", "516969"),
    ("single non-push opcode", "515253", "52", "5153"),
    ("single push opcode", "0302ff030302ff03", "0302ff03", ""),
]

failures = 0
for name, script_hex, sig_hex, expected_hex in CASES:
    script = bytes.fromhex(script_hex)
    sig = bytes.fromhex(sig_hex)
    expected = bytes.fromhex(expected_hex)
    py = python_findanddelete(script, sig)
    cpp = cpp_findanddelete(script, sig)
    ok = cpp == expected
    if not ok:
        raise AssertionError((name, cpp.hex(), expected_hex))
    different = py != cpp
    failures += different
    print(f"{name}:")
    print(f"  script={script_hex} sig={sig_hex or '(empty)'}")
    print(f"  Python helper: {py.hex() or '(empty)'}")
    print(f"  C++ consensus: {cpp.hex() or '(empty)'} (expected {expected_hex or '(empty)'})")
    print(f"  differ: {different}")
print(f"Python-helper mismatches: {failures} of {len(CASES)}")
