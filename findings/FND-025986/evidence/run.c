/* Synthetic batch runner. The selected packet list is pre-shared input,
 * independent of the bytes used for the opening. Each test supplies a
 * big-endian 16-bit packet count, 32-bit frame length, 32-bit indices and
 * the frame. The program outputs only big-endian raw fields in path order.
 */
#include "opening.h"
#include <stdio.h>
#include <stdlib.h>

static uint32_t requested[1024];
static Opening stream;

static int pull(void *source) {
    return fgetc((FILE *)source);
}

static uint32_t number(unsigned bytes) {
    uint32_t n = 0;
    for (unsigned i = 0; i < bytes; ++i) {
        int b = getchar();
        if (b == EOF) exit(2);
        n = n*256u+(uint32_t)b;
    }
    return n;
}

static int visit(unsigned h, unsigned a, unsigned b) {
    if (a == b) {
        uint8_t root[32];
        if (!opening_root(&stream,root)) return 0;
        return fwrite(root,1,32,stdout) == 32;
    }
    if (h == 0) {
        for (unsigned i = 0; i < 32; ++i) {
            uint16_t label;
            if (!opening_label(&stream,&label)) return 0;
            if (putchar(label >> 8) == EOF || putchar(label & 255) == EOF) return 0;
        }
        return 1;
    }
    unsigned mid = a;
    while (mid < b && ((requested[mid] >> (h-1)) & 1u) == 0) ++mid;
    if (!visit(h-1,a,mid)) return 0;
    return visit(h-1,mid,b);
}

int main(void) {
    size_t cases = 0;
    for (;;) {
        const int h = getchar();
        if (h == EOF) break;
        unsigned count = 256u*(unsigned)h+number(1);
        if (!count || count > 1024) return 2;
        uint32_t bytes = number(4);
        unsigned f = 27;
        for (unsigned i = 0; i < count; ++i) {
            requested[i] = number(4);
            if (requested[i] >= (1u<<27)) return 2;
            if (i) {
                if (requested[i] <= requested[i-1]) return 2;
                uint32_t x = requested[i]^requested[i-1];
                while (x) {
                    x >>= 1;
                    ++f;
                }
                f -= 2;
            }
        }
        if (!opening_start(&stream,count,f,bytes,pull,stdin) ||
            !visit(27,0,count) || !opening_finish(&stream)) {
            fprintf(stderr,"Stopped at case %zu\n",cases);
            return 1;
        }
        ++cases;
    }
    fprintf(stderr,"%zu frames, %zu bytes per Opening\n",cases,sizeof(stream));
    return ferror(stdin) || ferror(stdout) || fflush(stdout)==EOF;
}
