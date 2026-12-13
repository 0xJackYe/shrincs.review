#include "packed_state.h"

/*
 * The packet is a 33-byte big-endian integer. Position i has weight 257^i.
 * Divide by 257, storing the quotient in place and returning the remainder.
 * For incoming remainder u and byte v, 256*u+v = 257*u + (v-u).
 */
static unsigned pop_digit(uint8_t *word)
{
    unsigned u = 0;
    for (size_t j = 0; j < PACKED_BYTES; ++j) {
        unsigned v = word[j];
        unsigned borrow = (v < u);
        word[j] = (uint8_t)(u - borrow);
        u = v + 257u * borrow - u;
    }
    return u;
}

/* The quotient always fits one byte since 257^32 > 256^32. */
static unsigned decode(const uint8_t *source, uint8_t *work,
                       size_t key, unsigned *slot)
{
    for (size_t j = 0; j < PACKED_BYTES; ++j)
        work[j] = source[j];
    for (size_t i = 0; i < PACKED_KEYS; ++i) {
        unsigned d = pop_digit(work);
        if (i == key)
            *slot = d;
    }
    return work[PACKED_BYTES - 1];
}

/* Multiply by 257 = 256 + 1. All uses fit by the packet and label bounds. */
static void times_base(uint8_t *word)
{
    unsigned carry = 0;
    for (size_t j = PACKED_BYTES; j-- > 0;) {
        unsigned v = word[j];
        unsigned low = v + carry;
        word[j] = (uint8_t)low;
        carry = v + (low >> 8);
    }
}

static void add_word(uint8_t *out, const uint8_t *a, const uint8_t *b)
{
    unsigned carry = 0;
    for (size_t j = PACKED_BYTES; j-- > 0;) {
        unsigned sum = (unsigned)a[j] + b[j] + carry;
        out[j] = (uint8_t)sum;
        carry = sum >> 8;
    }
}

enum packed_status packed_propose(const uint8_t *source, size_t length,
                                  size_t key, struct packed_update *result)
{
    if (!source || !result || length != PACKED_BYTES || key >= PACKED_KEYS)
        return PACKED_INVALID;

    uint8_t work[PACKED_BYTES];
    unsigned slot = 0;
    if (decode(source, work, key, &slot) != 0)
        return PACKED_INVALID;
    if (slot == 256)
        return PACKED_EXHAUSTED;

    /* Valid input left a zero quotient. Reuse it for the increment. */
    work[PACKED_BYTES - 1] = 1;
    for (size_t i = 0; i < key; ++i)
        times_base(work);
    add_word(result->packet, source, work);
    result->slot = (uint8_t)slot;
    return PACKED_OK;
}

enum packed_status packed_mark(const uint8_t *source, size_t length, size_t key,
                               size_t phase, struct packed_update *result)
{
    if (phase >= PACKED_PHASES)
        return PACKED_INVALID;
    enum packed_status status = packed_propose(source, length, key, result);
    if (status != PACKED_OK)
        return status;

    uint8_t delta[PACKED_BYTES] = {0};
    delta[PACKED_BYTES - 1] = (uint8_t)(1 + key + PACKED_KEYS * phase);
    for (size_t j = 0; j < PACKED_KEYS; ++j)
        times_base(delta);
    add_word(result->packet, result->packet, delta);
    return PACKED_OK;
}

static void subtract_word(uint8_t *out, const uint8_t *a, const uint8_t *b)
{
    unsigned borrow = 0;
    for (size_t j = PACKED_BYTES; j-- > 0;) {
        unsigned difference = 256u + a[j] - b[j] - borrow;
        out[j] = (uint8_t)difference;
        borrow = (difference < 256u);
    }
}

enum packed_status packed_settle(const uint8_t *source, size_t length,
                                 struct packed_settlement *result)
{
    if (!source || !result || length != PACKED_BYTES)
        return PACKED_INVALID;

    uint8_t work[PACKED_BYTES];
    unsigned digit = 0;
    unsigned tag = decode(source, work, 0, &digit);
    if (tag > PACKED_KEYS * PACKED_PHASES)
        return PACKED_INVALID;
    if (tag != 0) {
        size_t key = (tag - 1) % PACKED_KEYS;
        decode(source, work, key, &digit);
        if (digit == 0)
            return PACKED_INVALID;
    }

    /* The quotient left in work is the tag. Remove only its contribution. */
    for (size_t j = 0; j < PACKED_KEYS; ++j)
        times_base(work);
    subtract_word(result->packet, source, work);
    result->old_tag = (uint8_t)tag;
    return PACKED_OK;
}
