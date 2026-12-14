/* C99 field decoder for the synthetic batch-opening model.
 * The enclosing frame supplies its byte length and the ordered field types.
 * Only consume a result after the entire frame, including finish, checks out.
 * This is a format example. It makes no wallet or authorization decisions.
 */
#ifndef SAMPLE_OPENING_H
#define SAMPLE_OPENING_H

#include <stdint.h>

typedef int (*ReadOctet)(void *source);

typedef struct {
    ReadOctet pull;
    void *source;
    uint64_t width;
    uint32_t value, tail, bytes, virtual_bits;
    uint16_t remaining[2], active[2], n, positives;
    uint8_t octet, avail, kind, error;
} Opening;

int opening_start(Opening *s, unsigned packets, unsigned gaps,
                  uint32_t bytes, ReadOctet pull, void *source);
int opening_label(Opening *s, uint16_t *label);
int opening_root(Opening *s, uint8_t relative[32]);
int opening_finish(Opening *s);

#endif
