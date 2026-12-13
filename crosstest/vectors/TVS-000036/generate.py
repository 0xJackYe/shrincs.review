"""Generate TVS-000036 with Python 3. No dependency on SHRINCS code or large buffers."""
import json

CAP = (1 << 61) - 384
MAX_SHA = ((1 << 64) - 1) // 8

# Fixed bytes preceding the public message, excluding ctx itself.
# Each path binds a 2-byte context header and a 16-byte opposite root.
FIXED = {
    "PRF_msg_sf": 64 + 16 + 9 + 2 + 16,
    "PRF_msg_sl": 64 + 16 + 2 + 16,
    "H_msg_sf": 3 * 16 + 9 + 2 + 16,
    "H_msg_sl": 3 * 16 + 2 + 16,
}


def row(name, op, inputs, expected, reason, source):
    return dict(format="shrincs-vector/1", id="036-" + name, op=op,
                input=inputs, expected=expected, reason=reason,
                observed_by_inspection=source)


def integers():
    for width in (1, 2, 4, 8):
        bits = width * 8
        end = 1 << bits
        # Distinct bytes detect reversed order even when endpoint encodings cannot.
        probe = int.from_bytes(bytes(range(1, width + 1)), "big")
        for name, x in (("below", -1), ("zero", 0), ("order", probe),
                        ("last", end - 1), ("above", end)):
            fits = 0 <= x < end
            encoded = f"{x:0{2 * width}x}" if fits else None
            native = "representable" if fits else "outside-field-type"
            yield row("u%d-%s" % (bits, name), "uint_be",
                      {"width_bytes": width, "value": str(x)},
                      {"in_range": fits, "hex": encoded},
                      "SHRINCS.md:494,508-510,536-537,550-558",
                      {"reference": "encodes" if fits else "assertion-enabled-failure",
                       "node": native, "wallet": native})


def budget(n, ctx):
    # Context rejection precedes hash framing. This row uses an empty message.
    if ctx > 255:
        return {"context_valid": False, "message_in_range": n <= CAP,
                "sign": "ContextTooLong", "verify": False, "inner": None}
    inner = {}
    for path, fixed in FIXED.items():
        total = fixed + ctx + n
        inner[path] = {
            "remaining_bytes": str(MAX_SHA - total),
            "bit_length_be": (total * 8).to_bytes(8, "big").hex() if total <= MAX_SHA else None,
        }
    return {"context_valid": True, "message_in_range": 0 <= n <= CAP, "inner": inner}


def messages():
    for ctx in (0, 255):
        cases = [("empty", 0), ("below", CAP - 1), ("cap", CAP), ("above", CAP + 1)]
        for path, fixed in FIXED.items():
            last = MAX_SHA - fixed - ctx
            cases.extend([(path + "-last", last), (path + "-past", last + 1)])
        for name, n in cases:
            yield row("ctx%d-%s" % (ctx, name), "message_budget",
                      {"message_bytes": str(n), "ctx_bytes": ctx}, budget(n, ctx),
                      "SHRINCS.md:870-871,3002-3015,3179,3278",
                      {"reference": "annotation-only", "node": "no-public-cap-branch",
                       "wallet": "no-public-cap-branch"})
    yield row("ctx256-empty", "message_budget",
              {"message_bytes": "0", "ctx_bytes": 256}, budget(0, 256),
              "SHRINCS.md:3189-3190,3280-3281",
              {"reference": "sign-error/verify-false", "node": "verify-false",
               "wallet": "sign-error/verify-false"})


if __name__ == "__main__":
    for vectors in (integers(), messages()):
        for vector in vectors:
            print(json.dumps(vector, separators=(",", ":"), sort_keys=True))
