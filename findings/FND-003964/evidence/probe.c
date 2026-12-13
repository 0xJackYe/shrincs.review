/* Test adapter. No implementation under test besides frame.c. */
#include "frame.c"

unsigned check_codes(void) {
    unsigned checked = 0;
    for (unsigned d = 0; d <= 255; ++d) {
        const unsigned count = d ? 35u + d : 361u;
        for (unsigned j = 0; j < count; ++j) {
            unsigned p = start_of(d) + j;
            if (depth(p) != d || p >= 0xf000u || p <= FAILED) return 0;
            for (unsigned n = 0; n <= 15; ++n) {
                frame f = {{0}};
                for (unsigned i = 0; i < n; ++i) f.b[i] = (unsigned char)(i + 17u);
                keep(&f, p, n);
                unsigned c = control(&f);
                if (n == 15u) {
                    if (c != p) return 0;
                } else if (c != 61440u + p / 256u * 16u + n ||
                           f.b[14] != p % 256u) return 0;
                for (unsigned i = 0; i < n; ++i)
                    if (f.b[i] != i + 17u) return 0;
                ++checked;
            }
        }
    }
    return checked;
}

/* At each split, copy only the 17 bytes to a new object, test the
 * boundary on an independent copy, then continue from the checkpoint.
 * Log each field's end position, coordinates, length, and payload.
 * Any premature record boundary must remain failed even if bytes follow. */
int trace(const unsigned char *input, unsigned len, unsigned char *out) {
    if (len == 0 || len > 5777u) return -1;
    frame s = {{0}};
    field f;
    unsigned j = 0;
    for (unsigned i = 0; i < len; ++i) {
        frame copy = s;
        if (framing_complete(&copy) || take_byte(&copy, input[i], &f) != INVALID ||
            framing_complete(&copy)) return -2;
        frame resume = s;
        enum result r = take_byte(&resume, input[i], &f);
        s = resume;
        if (r == INVALID || (r == FIELD && (f.width > 16u || j >= 361u))) return -3;
        if (r == FIELD) {
            unsigned char *row = out + j * 22u;
            row[0] = (unsigned char)((i+1u) >> 8);
            row[1] = (unsigned char)(i+1u);
            row[2] = (unsigned char)f.indicator;
            row[3] = (unsigned char)(f.number >> 8);
            row[4] = (unsigned char)f.number;
            row[5] = (unsigned char)f.width;
            for (unsigned k = 0; k < f.width; ++k) row[6u+k] = f.data[k];
            ++j;
        }
    }
    frame end = s;
    if (!framing_complete(&end)) return -4;
    for (unsigned i = 0; i < 256u; ++i) {
        frame extra = s;
        if (take_byte(&extra, (unsigned char)i, &f) != INVALID ||
            framing_complete(&extra)) return -5;
    }
    return (int)j;
}

/* Test the first big-endian index octet independently of other fields. */
int index_octet(unsigned char indicator, unsigned char b) {
    frame s = {{0}};
    field f;
    if (take_byte(&s, indicator, &f) != MORE) return -1;
    for (unsigned i = 0; i < 16; ++i)
        if (take_byte(&s, 0, &f) != (i == 15u ? FIELD : MORE)) return -2;
    if (take_byte(&s, b, &f) != INVALID) return 1;
    return take_byte(&s, 0, &f) == INVALID && !framing_complete(&s) ? 0 : -3;
}

/* Exercise the witnesses from Labelled.lean. Each earlier field is zero.
 * On all 16-byte fields try three different prefixes, then branch from
 * the saved state for every possible last byte. This is a test adapter.
 * The distinct-code table belongs to the observer, never to the reader. */
static unsigned char pattern(unsigned kind, unsigned i) {
    if (kind == 0u) return 0;
    if (kind == 1u) return 255;
    return (unsigned char)(19u + i * 67u);
}

unsigned long check_labels(void) {
    unsigned char seen[65536] = {0};
    unsigned long tested = 0;
    for (unsigned d = 0; d < 256u; ++d) {
        const unsigned char indicator = (unsigned char)(255u - d);
        const unsigned count = d ? 35u + d : 361u;
        frame base = {{0}};
        field f;
        if (take_byte(&base, indicator, &f) != MORE) return 0;
        for (unsigned j = 0; j < count; ++j) {
            const unsigned w = d && j == 1u ? (d < 64u ? (d + 7u)/8u : 8u)
                              : d && j == 2u ? 2u : 16u;
            if (w == 16u) {
                for (unsigned k = 0; k < 3u; ++k) {
                    frame paused = base;
                    for (unsigned i = 0; i < 15u; ++i)
                        if (take_byte(&paused, pattern(k,i), &f) != MORE) return 0;
                    if (k == 0u) {
                        unsigned code = control(&paused);
                        if (seen[code]) return 0;
                        seen[code] = 1;
                    }
                    for (unsigned x = 0; x < 256u; ++x) {
                        frame saved = paused;
                        field event = {0};
                        if (take_byte(&saved, (unsigned char)x, &event) != FIELD ||
                            event.indicator != indicator || event.number != j ||
                            event.width != 16u || event.data[15] != x) return 0;
                        for (unsigned i = 0; i < 15u; ++i)
                            if (event.data[i] != pattern(k,i)) return 0;
                        ++tested;
                    }
                }
            }
            for (unsigned i = 1u; i <= w; ++i)
                if (take_byte(&base, 0, &f) != (i == w ? FIELD : MORE)) return 0;
        }
        if (!framing_complete(&base)) return 0;
    }
    return tested;
}
