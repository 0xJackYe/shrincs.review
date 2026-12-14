/* Optional cross-check of every reachable (half-size, occupancy, group)
 * used by the C model. The oracle stores the full forward sequence.
 * Its last factor uses a quotient and remainder, avoiding a wide product. */
#define main snapshot_fixture_entry
#include "reference.c"
#undef main
#include <inttypes.h>

static u64 oracle[CEILING/2u+1u];

static u64 ceiling_product(u64 v, u64 n, u64 d) {
    const u64 scaled = (v%d)*n;
    return v/d*n + scaled/d + (scaled%d != 0u);
}

int main(void) {
    Model test = {0};
    u64 totals = 0, positions = 0;
    for (unsigned power = 0; power < 32u; ++power) {
        const u64 half = UINT64_C(1) << power;
        for (unsigned t = 0; t <= CEILING && t <= half; ++t) {
            ++totals;
            oracle[0] = Q;
            const unsigned k = t/2u;
            for (unsigned i = 1u; i <= k; ++i) {
                const u64 v = i == t-i ? 2u*oracle[i-1u] : oracle[i-1u];
                const u64 first = ceiling_product(v,i,t-i+1u);
                oracle[i] = Q + ceiling_product(first,half-t+i,half-i+1u);
            }
            for (unsigned i = k; i; --i) {
                const u64 y = lookup(&test,half,t,i,i==k ? 10000u : i+1u);
                assert(y==oracle[i] && Q<y && y<=(t+1u)*Q+2u*t);
                ++positions;
            }
        }
        if (power >= 14u) {
            printf("%u %" PRIu64 " %" PRIu64 "\n",power,totals,positions);
            fflush(stdout);
        }
    }
    assert(totals==360355u && positions==1667315737u);
    return 0;
}
