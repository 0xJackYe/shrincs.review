#ifndef PACKED_STATE_H
#define PACKED_STATE_H

#include <stddef.h>
#include <stdint.h>

enum { PACKED_KEYS = 32, PACKED_BYTES = 33 };
enum packed_status { PACKED_OK, PACKED_EXHAUSTED, PACKED_INVALID };

struct packed_update {
    uint8_t packet[PACKED_BYTES];
    uint8_t slot;
};

/*
 * Arithmetic only. Source and result must be disjoint. An error leaves result
 * untouched. On success the caller still has to commit the new packet durably
 * against the authenticated, current state before consuming the slot once.
 * No signing, storage, authentication, locking or timing guarantees here.
 */
enum packed_status packed_propose(const uint8_t *source, size_t length,
                                 size_t key, struct packed_update *result);

/*
 * Optional journal format, selected and authenticated outside this API.
 * Both calls have the same disjoint-buffer and commit requirements as above.
 * Mark only from idle state. Settle discards a marker without issuing a slot.
 * Only settle an authenticated current record after any live user of the
 * reserved slot is gone. Never interpret a persisted tag as an authorization.
 */
enum { PACKED_PHASES = 7 };

struct packed_settlement {
    uint8_t packet[PACKED_BYTES];
    uint8_t old_tag; /* 0 if idle, otherwise 1 + key + PACKED_KEYS * phase */
};

enum packed_status packed_mark(const uint8_t *source, size_t length, size_t key,
                               size_t phase, struct packed_update *result);

enum packed_status packed_settle(const uint8_t *source, size_t length,
                                 struct packed_settlement *result);

#endif
