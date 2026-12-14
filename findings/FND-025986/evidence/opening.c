/* See opening.h. The structural caller supplies the shared order. */
#include "opening.h"
#include <limits.h>
#if UINT_MAX < 4294967295U
#error Use a target with unsigned of at least 32 bits.
#endif

#define SMALL (UINT64_C(1) << 30)
#define HALF (UINT64_C(1) << 31)
#define FULL (UINT64_C(1) << 32)

enum { EMPTY, PURE, MIXED, DENSE };

typedef struct { uint64_t m; unsigned e; } Upper;

/* Multiply by a ratio at least one. Round after normalizing. */
static void advance(Upper *u, unsigned a, unsigned b) {
    const uint64_t x = u->m * a;
    uint64_t q = b;
    while (x >= q * HALF) {
        q *= 2;
        ++u->e;
    }
    u->m = (x+q-1)/q;
    if (u->m == HALF) {
        u->m = SMALL;
        ++u->e;
    }
}

static unsigned cost(Upper u) {
    return u.e + (unsigned)(u.m != SMALL);
}

static unsigned mask_bits(unsigned n, unsigned k) {
    Upper u = {SMALL,0};
    if (k > n-k) k = n-k;
    for (unsigned i = 1; i <= k; ++i) advance(&u,n-i+1,i);
    return cost(u);
}

static unsigned dense_bits(unsigned n) {
    Upper u = {SMALL,0};
    while (n) {
        advance(&u,257,1);
        --n;
    }
    return cost(u);
}

static int infer(Opening *s, unsigned tag, uint32_t bytes) {
    const unsigned n = s->remaining[0], f = s->remaining[1];
    const int roots = bytes < 32u*f;
    const unsigned m = roots ? f : n;
    Upper u = {SMALL,0};
    for (unsigned t = 0; t <= m/2; ++t) {
        if (t) advance(&u,m-t+1,t);
        const unsigned tail = (14u+cost(u))/8;
        for (unsigned side = 0; side < 2; ++side) {
            const unsigned h = side ? m-t : t;
            if (h%47u != tag) continue;
            if (roots && h && h < f && bytes == 32u*h+tail) {
                s->active[1] = (uint16_t)h;
                return 1;
            }
            if (!roots && 257u*h <= 256u*n && bytes == 32u*f+h+tail) {
                s->active[0] = (uint16_t)h;
                s->active[1] = (uint16_t)f;
                return 1;
            }
        }
    }
    return 0;
}

/* The reader receives zero bits after the given frame ends. */
static uint32_t bits(Opening *s, unsigned k) {
    uint32_t v = 0;
    while (k) {
        if (!s->avail) {
            if (s->bytes) {
                const int x = s->pull(s->source);
                if (x < 0 || x > 255) {
                    s->error = 1;
                    return 0;
                }
                s->octet = (uint8_t)x;
                s->avail = 8;
                --s->bytes;
            } else {
                ++s->virtual_bits;
                s->octet = 0;
                s->avail = 1;
            }
        }
        unsigned take = k < s->avail ? k : s->avail;
        unsigned skip = (unsigned)s->avail-take;
        const uint32_t b = ((uint32_t)s->octet >> skip) & ((1u<<take)-1);
        s->avail = (uint8_t)skip;
        v = (v<<take) | b;
        s->tail = ((s->tail<<take) | b) & UINT32_C(0x7fffffff);
        k -= take;
    }
    return v;
}

int opening_start(Opening *s, unsigned packets, unsigned gaps,
                  uint32_t bytes, ReadOctet pull, void *source) {
    *s = (Opening){0};
    if (!pull || !packets || packets > 1024 || gaps > 17408 ||
        bytes > 33u*packets+32u*gaps) return 0;
    s->pull = pull;
    s->source = source;
    s->bytes = bytes;
    unsigned n = 32u*packets;
    s->n = (uint16_t)n;
    s->remaining[0] = (uint16_t)n;
    s->remaining[1] = (uint16_t)gaps;
    if (!bytes) return 1;
    const unsigned first = bits(s,2);
    if (first == 3) {
        s->kind = DENSE;
        if (bytes != 32u*gaps+(10u+dense_bits(n))/8) return 0;
    } else {
        const unsigned tag = first*16u + bits(s,4);
        if (tag == 47) {
            s->kind = MIXED;
            const unsigned i = bits(s,15)+1u;
            const unsigned j = bits(s,15);
            if (i > n || j >= gaps) return 0;
            if (bytes != 32u*j+i+(44u+mask_bits(n,i)+mask_bits(gaps,j))/8) return 0;
            s->active[0] = (uint16_t)i;
            s->active[1] = (uint16_t)j;
        } else {
            s->kind = PURE;
            if (!infer(s,tag,bytes)) return 0;
        }
    }
    s->width = FULL;
    s->value = bits(s,32);
    return !s->error;
}

/* The nonempty interval [lo,hi) has already been selected. */
static int split(Opening *s, uint64_t lo, uint64_t hi) {
    if (lo > s->value || s->value >= hi || hi > s->width) return 0;
    uint64_t x = s->value-lo;
    s->width = hi-lo;
    unsigned k = 0;
    while (s->width < HALF) {
        s->width *= 2;
        ++k;
    }
    s->value = (uint32_t)((x << k) | bits(s,k));
    return !s->error;
}

static int present(Opening *s, unsigned kind, int *set) {
    const unsigned n = s->remaining[kind];
    if (!n) return 0;
    --s->remaining[kind];
    if (s->kind == EMPTY || s->kind == DENSE) {
        *set = s->kind == DENSE;
        return 1;
    }
    const uint64_t cut = (s->width*s->active[kind])/n;
    *set = s->value < cut;
    if (*set) {
        --s->active[kind];
        return split(s,0,cut);
    }
    return split(s,cut,s->width);
}

static uint8_t literal(Opening *s) {
    const uint64_t y = (uint64_t)s->value * 256 + bits(s,8);
    s->value = (uint32_t)(y % s->width);
    return (uint8_t)(y / s->width);
}

int opening_label(Opening *s, uint16_t *label) {
    int set;
    if (!present(s,0,&set)) return 0;
    if (s->kind == DENSE) {
        const uint64_t d = (257u*((uint64_t)s->value + 1)-1)/s->width;
        if (!split(s,s->width*d/257,s->width*(d+1)/257)) return 0;
        if (d) ++s->positives;
        *label = (uint16_t)d;
    } else {
        *label = set ? (uint16_t)(1u+literal(s)) : 0;
    }
    return !s->error;
}

int opening_root(Opening *s, uint8_t relative[32]) {
    int set;
    if (!present(s,1,&set)) return 0;
    uint8_t seen = 0;
    for (unsigned i = 0; i < 32; ++i) {
        relative[i] = set ? literal(s) : 0;
        seen |= relative[i];
    }
    return (!set || seen) && !s->error;
}

int opening_finish(Opening *s) {
    if (s->remaining[0] || s->remaining[1] || s->active[0] || s->active[1]) return 0;
    if (s->kind == DENSE && 257u*s->positives <= 256u*s->n) return 0;
    if (s->error || s->value >= HALF || s->tail || s->virtual_bits > 31) return 0;
    if (s->avail && bits(s,s->avail)) return 0;
    while (s->bytes) {
        if (bits(s,8) || s->error) return 0;
    }
    return !s->error;
}
