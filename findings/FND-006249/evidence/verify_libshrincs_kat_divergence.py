#!/usr/bin/env python3
"""Clean-room differential verification of KAT harness divergences in SHRINCS/libshrincs (PIN-R1-libshrincs).

Compares clean-room transcriptions of:
  - Rocq KAT translator & harness: `test/spec/kat_to_v.awk` + `test/spec/harness.v` + `proof/spec.v` (`slice`)
  - C KAT runner: `test/wots/wots.c` (`run_wots_kat`, `kat_hex`, `kat_uint`, `kat_grind_to_constant_sum`, `kat_base_2b`)

Reproduces 4 concrete defects:
1. Unchecked fixed-buffer byte lengths in `kat_to_v.awk` (`fixed` / `bytes`) + silent zero-pad/truncation in `harness.v`
   (`slice (free bytes) 0 n`), accepting `"empty"`, short, and oversized hex fields that C `kat_hex` rejects.
2. Broken `output = none` handling and unvalidated `parts[1]` Rocq expression splicing in `kat_to_v.awk`
   `wots_c_grind_to_constant_sum` (L85-88), whereas C `kat_grind_to_constant_sum` accepts `output = none` and validates
   `counter <= UINT16_MAX`.
3. Unchecked integer width bounds (`word` wraps `256 -> 0` for U8, `65536 -> 0` for U16, `2^32 -> 0` for U32,
   `2^64 -> 0` for U64 via `wrepr`) and unstripped CRLF `\r` line endings in `kat_to_v.awk`, diverging from C `kat_uint`
   and `strcspn(value, "\\r\\n")`.
4. Silent skip (`KAT_ABSENT` instead of `KAT_MISMATCH`) in C `kat_base_2b` (`test/wots/wots.c` L203-205) when a
   `b = 4, outlen = 32` vector (the exact C `shrincs_wots_c_base_2b` instance) has a wrong-length `x` hex string.
"""
from __future__ import annotations

import re

UINT8_MAX = 0xFF
UINT16_MAX = 0xFFFF
UINT32_MAX = 0xFFFFFFFF
UINT64_MAX = 0xFFFFFFFFFFFFFFFF
N = 16
WOTS_C_CHAIN_BITS = 4
WOTS_C_CHAIN_COUNT = 32


class AwkFail(Exception):
    pass


# --- Clean-room transcription of test/spec/kat_to_v.awk + test/spec/harness.v + proof/spec.v ---

def awk_bytes(hex_str: str) -> list[int]:
    """kat_to_v.awk L21-28 + harness.v `free`."""
    if hex_str == "empty":
        return []
    if not re.fullmatch(r"([0-9a-f][0-9a-f])+", hex_str):
        raise AwkFail(f"not a hex byte string: {hex_str}")
    return [int(hex_str[i:i + 2], 16) for i in range(0, len(hex_str), 2)]


def rocq_fixed(size: int, raw_bytes: list[int]) -> list[int]:
    """harness.v L18 `slice (free bytes) 0 n` + proof/spec.v L55-56 `[seq nth (uint U8 0) x i | i <- iota 0 n]`."""
    return [raw_bytes[i] if i < len(raw_bytes) else 0 for i in range(size)]


def awk_word_wrepr(bits: int, value_str: str) -> int:
    """kat_to_v.awk L41-45 `word(size, name)` + SSProve `wrepr` mod 2^bits."""
    if not re.fullmatch(r"[0-9]+", value_str):
        raise AwkFail(f"not an integer: {value_str}")
    return int(value_str, 10) % (1 << bits)


def awk_numbers(text: str) -> list[int]:
    if not re.fullmatch(r"[0-9]+( [0-9]+)*", text):
        raise AwkFail(f"not a list of integers: {text}")
    return [int(tok, 10) for tok in text.split(" ")]


def awk_parse_and_translate_one(raw_kat_text: str) -> dict:
    """kat_to_v.awk L70-136 line parser and statement builder for key cases."""
    field: dict[str, str] = {}
    for raw_line in raw_kat_text.split("\n"):
        if raw_line.startswith("#"):
            continue
        if re.fullmatch(r"[ \t\r]*", raw_line):
            if "function" in field:
                break
            continue
        sep = raw_line.find(" = ")
        if sep == -1:
            raise AwkFail(f"not a 'name = value' line: {raw_line}")
        key = raw_line[:sep]
        if key in field:
            raise AwkFail(f"field {key} given twice")
        field[key] = raw_line[sep + 3:]  # Note: does NOT strip trailing '\r'!

    f = field["function"]
    output = field["output"]
    if f == "H_grind":
        return {
            "pk_seed": rocq_fixed(16, awk_bytes(field["pk_seed"])),
            "height": awk_word_wrepr(8, field["height"]),
            "index": awk_word_wrepr(64, field["index"]),
            "digest": rocq_fixed(32, awk_bytes(field["digest"])),
            "counter": awk_word_wrepr(16, field["counter"]),
            "expected": awk_bytes(output),
        }
    if f == "wots_c_grind_to_constant_sum":
        parts = output.split(" : ")
        if len(parts) != 2:
            raise AwkFail(f"not a grinding result: {output}")
        # parts[0] (AWK parts[1]) is spliced verbatim with NO /^[0-9]+$/ or <= 65535 validation!
        return {
            "pk_seed": rocq_fixed(16, awk_bytes(field["pk_seed"])),
            "message_digest": rocq_fixed(32, awk_bytes(field["message_digest"])),
            "node_height": awk_word_wrepr(8, field["node_height"]),
            "node_index": awk_word_wrepr(64, field["node_index"]),
            "spliced_counter_expr": parts[0],
            "indexes": awk_numbers(parts[1]),
        }
    raise AwkFail(f"unknown function {f!r}")


# --- Clean-room transcription of test/wots/wots.c KAT validators ---

def c_kat_hex(text: str | None, n: int) -> list[int] | None:
    """test/wots/wots.c L105-119."""
    if text is None or len(text) != 2 * n:
        return None
    if not re.fullmatch(r"[0-9a-f]*", text):
        return None
    return [int(text[2 * i:2 * i + 2], 16) for i in range(n)]


def c_kat_uint(text: str | None, max_val: int) -> int | None:
    """test/wots/wots.c L128-146."""
    if not text or not re.fullmatch(r"[0-9]+", text):
        return None
    val = int(text, 10)
    return val if val <= max_val else None


def c_kat_grind_parse_output(output: str) -> tuple[str, int | None, list[int] | None]:
    """test/wots/wots.c L326-333: returns ('NONE_OK' | 'SOME_OK' | 'MISMATCH', counter, indexes)."""
    if output == "none":
        return ("NONE_OK", None, None)
    m = re.match(r"^([0-9]+)( : )(.*)$", output)
    if not m:
        return ("MISMATCH", None, None)
    ctr = int(m.group(1), 10)
    if ctr > UINT16_MAX:
        return ("MISMATCH", None, None)
    toks = m.group(3).split(" ")
    if len(toks) != WOTS_C_CHAIN_COUNT or not all(re.fullmatch(r"[0-9]+", t) and int(t) <= 255 for t in toks):
        return ("MISMATCH", None, None)
    return ("SOME_OK", ctr, [int(t) for t in toks])


def c_kat_base_2b_dispatch(x_text: str, b: int, outlen: int) -> str:
    """test/wots/wots.c L195-214."""
    if b != WOTS_C_CHAIN_BITS or outlen != WOTS_C_CHAIN_COUNT or len(x_text) != 2 * N:
        return "KAT_ABSENT"
    if c_kat_hex(x_text, N) is None:
        return "KAT_MISMATCH"
    return "KAT_CHECKED"


def test_defect_1_fixed_hex_pad_and_truncate() -> None:
    # 1a. "empty" and 4-byte short pk_seed + 34-byte oversized digest:
    # C rejects all of them (KAT_MISMATCH); kat_to_v.awk + harness.v silently zero-pads / truncates!
    kat_short_and_long = "\n".join([
        "function = H_grind",
        "pk_seed = empty",
        "height = 0",
        "index = 0",
        "digest = " + ("aa" * 34),  # 34 bytes instead of 32!
        "counter = 0",
        "output = " + ("00" * 16),
    ])
    parsed = awk_parse_and_translate_one(kat_short_and_long)
    assert parsed["pk_seed"] == [0] * 16  # silently zero-filled from "empty"!
    assert parsed["digest"] == [0xAA] * 32  # silently truncated from 34 B to 32 B!
    assert c_kat_hex("empty", 16) is None
    assert c_kat_hex("aa" * 34, 32) is None


def test_defect_2_grind_none_and_unvalidated_counter_splice() -> None:
    # 2a. Valid exhaustion case `output = none`: C accepts, kat_to_v.awk aborts with AwkFail!
    assert c_kat_grind_parse_output("none")[0] == "NONE_OK"
    kat_none = "\n".join([
        "function = wots_c_grind_to_constant_sum",
        "pk_seed = " + ("11" * 16),
        "message_digest = " + ("22" * 32),
        "node_height = 0",
        "node_index = 0",
        "output = none",
    ])
    failed_on_none = False
    try:
        awk_parse_and_translate_one(kat_none)
    except AwkFail as exc:
        failed_on_none = ("not a grinding result: none" in str(exc))
    assert failed_on_none

    # 2b. Unvalidated parts[1] expression / out-of-range counter (>65535):
    idx32 = " ".join(["7"] * 31 + ["23"])
    kat_inject = "\n".join([
        "function = wots_c_grind_to_constant_sum",
        "pk_seed = " + ("11" * 16),
        "message_digest = " + ("22" * 32),
        "node_height = 0",
        "node_index = 0",
        f"output = (0 + 0) : {idx32}",
    ])
    spliced = awk_parse_and_translate_one(kat_inject)
    assert spliced["spliced_counter_expr"] == "(0 + 0)"  # arbitrary Rocq syntax spliced into theorem!
    assert c_kat_grind_parse_output(f"(0 + 0) : {idx32}")[0] == "MISMATCH"
    assert c_kat_grind_parse_output(f"70000 : {idx32}")[0] == "MISMATCH"


def test_defect_3_word_overflow_wrap_and_crlf() -> None:
    # 3a. Out-of-range integers wrap modulo 2^8 / 2^16 / 2^64 in kat_to_v.awk wrepr while C rejects!
    kat_wrap = "\n".join([
        "function = H_grind",
        "pk_seed = " + ("00" * 16),
        "height = 256",
        f"index = {1 << 64}",
        "digest = " + ("00" * 32),
        "counter = 65536",
        "output = " + ("00" * 16),
    ])
    wrapped = awk_parse_and_translate_one(kat_wrap)
    assert (wrapped["height"], wrapped["index"], wrapped["counter"]) == (0, 0, 0)
    assert c_kat_uint("256", UINT8_MAX) is None
    assert c_kat_uint(str(1 << 64), UINT64_MAX) is None
    assert c_kat_uint("65536", UINT16_MAX) is None

    # 3b. CRLF line endings break kat_to_v.awk on the very first function line (`H_grind\r`)
    crlf_failed = False
    try:
        awk_parse_and_translate_one(kat_wrap.replace("\n", "\r\n"))
    except AwkFail as exc:
        crlf_failed = ("H_grind\\r" in str(exc))
    assert crlf_failed


def test_defect_4_c_base_2b_silent_absent_on_malformed_x() -> None:
    # On b=4, outlen=32 (the exact C shrincs_wots_c_base_2b instance), wrong-length x returns KAT_ABSENT (skip)!
    assert c_kat_base_2b_dispatch("aa" * 16, 4, 32) == "KAT_CHECKED"
    assert c_kat_base_2b_dispatch("aa" * 15, 4, 32) == "KAT_ABSENT"
    assert c_kat_base_2b_dispatch("aa" * 17, 4, 32) == "KAT_ABSENT"
    assert c_kat_base_2b_dispatch("empty", 4, 32) == "KAT_ABSENT"


def main() -> None:
    test_defect_1_fixed_hex_pad_and_truncate()
    test_defect_2_grind_none_and_unvalidated_counter_splice()
    test_defect_3_word_overflow_wrap_and_crlf()
    test_defect_4_c_base_2b_silent_absent_on_malformed_x()
    print("PASS: All 4 SHRINCS/libshrincs KAT translator & C KAT runner divergences verified.")


if __name__ == "__main__":
    main()
