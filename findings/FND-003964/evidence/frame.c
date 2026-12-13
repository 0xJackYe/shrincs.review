/* SHRINCS R1 structural framing only. This code authenticates nothing.
 * Use with a separate verifier and a trusted, single-signature boundary.
 * All fields are tentative until framing AND verification succeed.
 * C99, MIT. The caller owns a fresh zero-initialized frame per record.
 * Feed bytes in order. The reader owns exactly 17 bytes between calls.
 * On FIELD only, consume the output before the next call. Never alias
 * input, output or state, and do not resume externally supplied states.
 */
#include <limits.h>
#if UCHAR_MAX != 255 || UINT_MAX < 65535
#error "Requires eight-bit bytes and at least 16-bit unsigned int"
#endif

typedef struct { unsigned char b[17]; } frame;
typedef char check_size[sizeof(frame) == 17 ? 1 : -1];
typedef struct {
    unsigned indicator, number, width;
    unsigned char data[16];
} field;

enum result { INVALID = -1, MORE = 0, FIELD = 1 };
enum {
    START = 0, EXACT = 1, FAILED = 2,
    SL = 3, SMALL = SL + 361, LARGE = SMALL + 128 * 163
};

/* Fewer than 15 buffered bytes leave a spare byte b[14].
 * With 15 bytes the entire two-byte control is the position. */
static unsigned control(const frame *s) {
    return 256u * s->b[15] + s->b[16];
}

static void put(frame *s, unsigned code) {
    s->b[15] = (unsigned char)(code >> 8);
    s->b[16] = (unsigned char)code;
}

static void keep(frame *s, unsigned pos, unsigned n) {
    if (n == 15u) {
        put(s, pos);
    } else {
        s->b[14] = (unsigned char)pos;
        put(s, 0xf000u + 16u * (pos >> 8) + n);
    }
}

static unsigned start_of(unsigned d) {
    if (d == 0u) return SL;
    if (d <= 128u) return SMALL + (d - 1u) * 163u;
    return LARGE + (d - 129u) * 290u;
}

static unsigned depth(unsigned pos) {
    if (pos < SMALL) return 0u;
    if (pos < LARGE) return 1u + (pos - SMALL) / 163u;
    return 129u + (pos - LARGE) / 290u;
}

static enum result fail(frame *s) {
    put(s, FAILED);
    return INVALID;
}

/* Ordinals exclude the indicator. R is always field 0. */
enum result take_byte(frame *s, unsigned char x, field *out) {
    const unsigned c = control(s);
    if (c == START) {
        keep(s, start_of(255u - x), 0);
        return MORE;
    }
    if (c == EXACT || c == FAILED) return fail(s);

    const unsigned n = c < 0xf000u ? 15u : c % 16u;
    const unsigned pos = c < 0xf000u ? c : ((c / 16u) % 256u) * 256u + s->b[14];
    const unsigned d = depth(pos);
    const unsigned j = pos - start_of(d);
    const unsigned count = d == 0u ? 361u : 35u + d;
    unsigned width = 16u;
    if (d != 0u && j == 1u) {
        width = d >= 64u ? 8u : (d + 7u) / 8u;
        if (n == 0u && d < 64u && d % 8u != 0u && x >= (1u << (d % 8u)))
            return fail(s);
    }
    if (d != 0u && j == 2u) width = 2u;
    if (n + 1u < width) {
        s->b[n] = x;
        keep(s, pos, n + 1u);
        return MORE;
    }
    out->indicator = 255u - d;
    out->number = j;
    out->width = width;
    for (unsigned i = 0; i < n; ++i) out->data[i] = s->b[i];
    out->data[n] = x;
    if (j + 1u == count) put(s, EXACT);
    else keep(s, pos + 1u, 0);
    return FIELD;
}

/* Called at the real record boundary. A premature boundary poisons
 * the record. Extra data after the expected length also fails. */
int framing_complete(frame *s) {
    if (control(s) == EXACT) return 1;
    put(s, FAILED);
    return 0;
}
